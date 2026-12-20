#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""
space.py — YAML search-space loader, encoder/decoder, and validity checks.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List

import numpy as np

try:
    import yaml  # type: ignore
    HAS_YAML = True
except ImportError:
    HAS_YAML = False


DEFAULT_YAML = Path(__file__).resolve().parent / "search_space.yaml"


@dataclass(frozen=True)
class ParamSpec:
    name: str
    kind: str  # "int" or "float"
    low: float
    high: float
    default: float
    description: str = ""


def _parse_yaml_minimal(text: str) -> List[ParamSpec]:
    specs: List[ParamSpec] = []
    cur: Dict[str, Any] = {}
    in_params = False
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line == "parameters:":
            in_params = True
            continue
        if line == "validity_rules:":
            break
        if not in_params:
            continue
        if line.startswith("- name:"):
            if cur:
                specs.append(ParamSpec(
                    name=str(cur["name"]),
                    kind=str(cur["type"]),
                    low=float(cur["low"]),
                    high=float(cur["high"]),
                    default=float(cur["default"]),
                    description=str(cur.get("description", "")),
                ))
            cur = {"name": line.split(":", 1)[1].strip()}
        elif ":" in line:
            k, v = line.split(":", 1)
            cur[k.strip()] = v.strip().strip('"').strip("'")
    if cur:
        specs.append(ParamSpec(
            name=str(cur["name"]),
            kind=str(cur["type"]),
            low=float(cur["low"]),
            high=float(cur["high"]),
            default=float(cur["default"]),
            description=str(cur.get("description", "")),
        ))
    return specs


def load_search_space(path: Path = DEFAULT_YAML) -> List[ParamSpec]:
    text = path.read_text(encoding="utf-8")
    if HAS_YAML:
        doc = yaml.safe_load(text)
        return [
            ParamSpec(
                name=p["name"],
                kind=p["type"],
                low=float(p["low"]),
                high=float(p["high"]),
                default=float(p["default"]),
                description=p.get("description", ""),
            )
            for p in doc["parameters"]
        ]
    return _parse_yaml_minimal(text)


def default_config(specs: List[ParamSpec]) -> Dict[str, Any]:
    out: Dict[str, Any] = {}
    for s in specs:
        out[s.name] = int(round(s.default)) if s.kind == "int" else round(float(s.default), 3)
    return repair_validity(out, specs)


def repair_validity(cfg: Dict[str, Any], specs: List[ParamSpec]) -> Dict[str, Any]:
    out = dict(cfg)
    for s in specs:
        v = float(out[s.name])
        v = max(s.low, min(s.high, v))
        out[s.name] = int(round(v)) if s.kind == "int" else round(v, 3)

    if "CORE_UTILIZATION" in out and "PLACE_DENSITY" in out:
        min_d = round(min(0.85, (float(out["CORE_UTILIZATION"]) / 100.0) + 0.10), 3)
        if float(out["PLACE_DENSITY"]) < min_d:
            out["PLACE_DENSITY"] = min_d
        if float(out["PLACE_DENSITY"]) > 0.85:
            out["PLACE_DENSITY"] = 0.85
    return out


def validate_config(cfg: Dict[str, Any], specs: List[ParamSpec]) -> List[str]:
    errors: List[str] = []
    for s in specs:
        if s.name not in cfg:
            errors.append(f"missing parameter {s.name}")
            continue
        v = float(cfg[s.name])
        if v < s.low - 1e-9 or v > s.high + 1e-9:
            # Allow PLACE_DENSITY repair headroom up to 0.85
            if s.name == "PLACE_DENSITY" and v <= 0.85 + 1e-9:
                continue
            errors.append(f"{s.name}={v} outside [{s.low}, {s.high}]")
    if "CORE_UTILIZATION" in cfg and "PLACE_DENSITY" in cfg:
        req_d = (float(cfg["CORE_UTILIZATION"]) / 100.0) + 0.10
        if float(cfg["PLACE_DENSITY"]) + 1e-6 < min(0.85, req_d):
            errors.append(f"PLACE_DENSITY={cfg['PLACE_DENSITY']} < min({req_d:.3f})")
    return errors


def encode(cfg: Dict[str, Any], specs: List[ParamSpec]) -> np.ndarray:
    vals = []
    for s in specs:
        span = s.high - s.low
        vals.append((float(cfg[s.name]) - s.low) / span if span > 0 else 0.0)
    return np.clip(np.array(vals, dtype=float), 0.0, 1.0)


def decode(vec: np.ndarray, specs: List[ParamSpec]) -> Dict[str, Any]:
    raw: Dict[str, Any] = {}
    for s, u in zip(specs, vec):
        v = s.low + float(np.clip(u, 0.0, 1.0)) * (s.high - s.low)
        raw[s.name] = int(round(v)) if s.kind == "int" else round(v, 3)
    return repair_validity(raw, specs)
