#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""
strategies.py — Unified optimizer strategy interface for Layer A.

Strategies:
  - default             : fixed baseline config from search_space.yaml
  - random              : seeded uniform random search (control baseline)
  - sobol               : low-discrepancy quasi-random sequence (scipy Sobol or Halton fallback)
  - gp_ei               : Matérn-2.5 Gaussian Process + Expected Improvement
  - tpe                 : Optuna Tree-structured Parzen Estimator (with NumPy density-ratio fallback)
  - successive_halving  : multi-fidelity pruning based on post-place proxy WNS + rank correlation report
"""

from __future__ import annotations

import math
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional, Tuple

import numpy as np

from .space import ParamSpec, decode, default_config, encode

try:
    from scipy.stats import qmc, spearmanr  # type: ignore
    HAS_SCIPY = True
except ImportError:
    HAS_SCIPY = False

try:
    from sklearn.gaussian_process import GaussianProcessRegressor
    from sklearn.gaussian_process.kernels import ConstantKernel, Matern, WhiteKernel
    from sklearn.preprocessing import StandardScaler
    HAS_SKLEARN = True
except ImportError:
    HAS_SKLEARN = False

try:
    import optuna  # type: ignore
    HAS_OPTUNA = True
except ImportError:
    HAS_OPTUNA = False


def _halton_sample(index: int, base: int) -> float:
    f = 1.0
    r = 0.0
    i = index
    while i > 0:
        f /= base
        r += f * (i % base)
        i //= base
    return r


PRIMES = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43]


def _normal_pdf(z: np.ndarray) -> np.ndarray:
    return np.exp(-0.5 * z * z) / math.sqrt(2.0 * math.pi)


def _normal_cdf(z: np.ndarray) -> np.ndarray:
    return 0.5 * (1.0 + np.vectorize(math.erf)(z / math.sqrt(2.0)))


def spearman_rank_correlation(xs: List[float], ys: List[float]) -> Optional[float]:
    """Spearman rank correlation rho between proxy WNS and final routed WNS."""
    if len(xs) < 3 or len(xs) != len(ys):
        return None
    if HAS_SCIPY:
        corr = spearmanr(xs, ys).statistic
        return None if np.isnan(corr) else round(float(corr), 4)
    # Pure NumPy rank correlation fallback
    def _ranks(vals: List[float]) -> np.ndarray:
        order = np.argsort(vals)
        ranks = np.empty(len(vals), dtype=float)
        ranks[order] = np.arange(len(vals), dtype=float)
        return ranks

    rx, ry = _ranks(xs), _ranks(ys)
    if np.std(rx) == 0 or np.std(ry) == 0:
        return None
    return round(float(np.corrcoef(rx, ry)[0, 1]), 4)


class OptimizerStrategy(ABC):
    name: str

    def __init__(self, specs: List[ParamSpec], seed: int = 42) -> None:
        self.specs = specs
        self.seed = seed
        self.rng = np.random.default_rng(seed)
        self.history: List[Tuple[Dict[str, Any], float]] = []

    @abstractmethod
    def suggest(self, step: int) -> Dict[str, Any]:
        raise NotImplementedError

    def observe(self, cfg: Dict[str, Any], objective: float) -> None:
        """Observe evaluated configuration (HIGHER objective = BETTER)."""
        self.history.append((cfg, float(objective)))


class DefaultStrategy(OptimizerStrategy):
    name = "default"

    def suggest(self, step: int) -> Dict[str, Any]:
        return default_config(self.specs)


class RuleBasedUtilSweepStrategy(OptimizerStrategy):
    """
    Deterministic engineering rule-based baseline: sweeps CORE_UTILIZATION
    from conservative-high toward moderate headroom while coupling PLACE_DENSITY
    and toggling ABC_AREA / TNS_END_PERCENT systematically.
    """
    name = "rule_based"

    def suggest(self, step: int) -> Dict[str, Any]:
        cfg = default_config(self.specs)
        by_name = {s.name: s for s in self.specs}
        if "CORE_UTILIZATION" in by_name:
            lo, hi = int(by_name["CORE_UTILIZATION"].low), int(by_name["CORE_UTILIZATION"].high)
            # Sweep linearly from high util down to low util over 20 steps, wrapping with ABC toggle
            frac = (step % 10) / 9.0
            util = int(round(hi - frac * (hi - lo)))
            cfg["CORE_UTILIZATION"] = util
            if "PLACE_DENSITY" in by_name:
                p_lo, p_hi = by_name["PLACE_DENSITY"].low, by_name["PLACE_DENSITY"].high
                target_d = min(p_hi, max(p_lo, round(util / 100.0 + 0.14, 3)))
                cfg["PLACE_DENSITY"] = target_d
        if "ABC_AREA" in by_name:
            cfg["ABC_AREA"] = 1 if (step // 10) % 2 == 1 else 0
        if "TNS_END_PERCENT" in by_name:
            cfg["TNS_END_PERCENT"] = int(by_name["TNS_END_PERCENT"].high)
        from .space import repair_validity
        return repair_validity(cfg, self.specs)


class RandomStrategy(OptimizerStrategy):
    name = "random"

    def suggest(self, step: int) -> Dict[str, Any]:
        return decode(self.rng.random(len(self.specs)), self.specs)


class SobolStrategy(OptimizerStrategy):
    name = "sobol"

    def __init__(self, specs: List[ParamSpec], seed: int = 42) -> None:
        super().__init__(specs, seed)
        self._samples: Optional[np.ndarray] = None
        if HAS_SCIPY:
            engine = qmc.Sobol(d=len(specs), scramble=True, seed=seed)
            self._samples = engine.random_base2(m=7)  # 128 low-discrepancy points

    def suggest(self, step: int) -> Dict[str, Any]:
        if self._samples is not None and step < len(self._samples):
            return decode(self._samples[step], self.specs)
        # Deterministic scrambled Halton fallback
        idx = step + 1 + (self.seed % 17)
        vec = np.array([_halton_sample(idx, PRIMES[d % len(PRIMES)]) for d in range(len(self.specs))])
        return decode(vec, self.specs)


class GpEiStrategy(OptimizerStrategy):
    name = "gp_ei"

    def __init__(self, specs: List[ParamSpec], seed: int = 42, n_warmup: int = 3) -> None:
        super().__init__(specs, seed)
        self.n_warmup = n_warmup
        self._sobol = SobolStrategy(specs, seed=seed)

    def suggest(self, step: int) -> Dict[str, Any]:
        if not HAS_SKLEARN or len(self.history) < self.n_warmup:
            return self._sobol.suggest(step)

        X = np.vstack([encode(c, self.specs) for c, _ in self.history])
        y = np.array([v for _, v in self.history], dtype=float)
        best_y = float(np.max(y))

        scaler = StandardScaler()
        Xs = scaler.fit_transform(X)
        C = self.rng.random((512, len(self.specs)))
        dists = np.min(np.linalg.norm(C[:, None, :] - X[None, :, :], axis=2), axis=1)
        keep = dists > 0.06
        if np.any(keep):
            C = C[keep]
        Cs = scaler.transform(C)

        kernel = ConstantKernel(1.0, (1e-2, 1e2)) * Matern(length_scale=1.0, nu=2.5) + WhiteKernel(noise_level=1e-2)
        gp = GaussianProcessRegressor(kernel=kernel, normalize_y=True, n_restarts_optimizer=2, random_state=self.seed)
        gp.fit(Xs, y)
        mu, sigma = gp.predict(Cs, return_std=True)
        sigma = np.maximum(sigma, 1e-6)
        xi = 0.01 * max(1.0, abs(best_y))
        z = (mu - best_y - xi) / sigma
        ei = (mu - best_y - xi) * _normal_cdf(z) + sigma * _normal_pdf(z)
        return decode(C[int(np.argmax(ei))], self.specs)


class TpeStrategy(OptimizerStrategy):
    name = "tpe"

    def __init__(self, specs: List[ParamSpec], seed: int = 42, gamma: float = 0.25) -> None:
        super().__init__(specs, seed)
        self.gamma = gamma
        self._study = None
        if HAS_OPTUNA:
            optuna.logging.set_verbosity(optuna.logging.WARNING)
            sampler = optuna.samplers.TPESampler(seed=seed)
            self._study = optuna.create_study(direction="maximize", sampler=sampler)

    def suggest(self, step: int) -> Dict[str, Any]:
        if HAS_OPTUNA and self._study is not None:
            trial = self._study.ask()
            raw: Dict[str, Any] = {}
            for s in self.specs:
                if s.kind == "int":
                    raw[s.name] = trial.suggest_int(s.name, int(s.low), int(s.high))
                else:
                    raw[s.name] = trial.suggest_float(s.name, s.low, s.high)
            self._last_trial = trial
            from .space import repair_validity
            return repair_validity(raw, self.specs)

        # Lightweight NumPy TPE-style density ratio fallback (l(x)/g(x))
        if len(self.history) < 4:
            return decode(self.rng.random(len(self.specs)), self.specs)
        X = np.vstack([encode(c, self.specs) for c, _ in self.history])
        y = np.array([v for _, v in self.history], dtype=float)
        n_good = max(2, int(math.ceil(self.gamma * len(y))))
        order = np.argsort(y)[::-1]
        X_good = X[order[:n_good]]
        X_bad = X[order[n_good:]]
        if len(X_bad) == 0:
            return decode(self.rng.random(len(self.specs)), self.specs)

        C = self.rng.random((256, len(self.specs)))
        bw = 0.20
        d_g = np.mean(np.exp(-0.5 * np.sum(((C[:, None, :] - X_good[None, :, :]) / bw) ** 2, axis=2)), axis=1) + 1e-9
        d_b = np.mean(np.exp(-0.5 * np.sum(((C[:, None, :] - X_bad[None, :, :]) / bw) ** 2, axis=2)), axis=1) + 1e-9
        idx = int(np.argmax(d_g / d_b))
        return decode(C[idx], self.specs)

    def observe(self, cfg: Dict[str, Any], objective: float) -> None:
        super().observe(cfg, objective)
        if HAS_OPTUNA and self._study is not None and hasattr(self, "_last_trial"):
            self._study.tell(self._last_trial, objective)


class SuccessiveHalvingStrategy(OptimizerStrategy):
    name = "successive_halving"

    def __init__(self, specs: List[ParamSpec], seed: int = 42, eta: int = 2) -> None:
        super().__init__(specs, seed)
        self.eta = max(2, eta)
        self._sobol = SobolStrategy(specs, seed=seed)

    def suggest(self, step: int) -> Dict[str, Any]:
        return self._sobol.suggest(step)

    def prune_candidates(
        self,
        candidates_with_proxy: List[Tuple[str, float]],
        keep_fraction: float = 0.5,
    ) -> Tuple[List[str], List[str]]:
        """
        Keep top `keep_fraction` candidates ranked by post-place proxy WNS (higher = better).
        Returns (promoted_ids, pruned_ids).
        """
        ranked = sorted(candidates_with_proxy, key=lambda x: x[1], reverse=True)
        n_keep = max(1, int(math.ceil(len(ranked) * keep_fraction)))
        promoted = [rid for rid, _ in ranked[:n_keep]]
        pruned = [rid for rid, _ in ranked[n_keep:]]
        return promoted, pruned


def build_strategy(name: str, specs: List[ParamSpec], seed: int = 42) -> OptimizerStrategy:
    registry = {
        "default": DefaultStrategy,
        "random": RandomStrategy,
        "rule_based": RuleBasedUtilSweepStrategy,
        "sobol": SobolStrategy,
        "gp_ei": GpEiStrategy,
        "tpe": TpeStrategy,
        "successive_halving": SuccessiveHalvingStrategy,
    }
    if name not in registry:
        raise ValueError(f"Unknown strategy '{name}'. Expected one of: {sorted(registry)}")
    return registry[name](specs, seed=seed)
