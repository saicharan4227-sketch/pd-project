# Resume Bullet Points (Strictly Based on Verified Cloud EDA Results)

Tailored for Physical Design, STA, Implementation, and EDA Software roles at **NVIDIA, Qualcomm, Synopsys, Infineon, AMD, and Power Integrations**.

> *Integrity note:* Every number below is taken directly from verified GitHub Actions OpenROAD/OpenSTA/Yosys Run #2 (`50495884417`) on SkyWater `sky130hd`. Always describe power as **estimated (pre-silicon)** and do not claim silicon tape-out.

---

### Option A — Physical Design / Timing Closure Engineer (NVIDIA, Qualcomm, AMD)
- **Built an automated cloud RTL-to-GDSII physical design & AI timing closure framework** (`Yosys`, `OpenROAD`, `OpenSTA`, `KLayout`, `sky130hd`, GitHub Actions) verified across two clean-room Verilog designs (`pipelined_alu8` and a 4-lane 16-bit signed `simd_mac_engine`, 11,675 logic cells, 727 FFs, 12.86 MB GDSII).
- **Eliminated 100% of setup timing violations on a 4-lane SIMD MAC engine at 6.5 ns target** using a Matérn-2.5 Gaussian Process + Expected Improvement optimizer across 9 PD knobs — recovering **WNS from −0.442 ns to +0.073 ns (+0.515 ns)**, **TNS from −2.341 ns to 0.000 ns**, raising **Fmax from 144.05 MHz to 155.59 MHz (+8.0%)**, and tightening pure spatial clock skew **−21.1% (49.4 ps → 39.0 ps)** with **0 DRC / 0 DRV / 0 hold violations**.
- **Quantified real PPA Pareto trade-offs** (`['iter00_baseline', 'iter04_gaussian']`), reducing standard-cell area slightly (`98,339 → 98,309 µm²`) and pre-silicon estimated internal power (`12.18 → 11.70 mW`) while transparently tracking +49.3% die area and +2.23% estimated total power (`21.53 → 22.01 mW`) required for timing closure.

### Option B — EDA / CAD / ML-for-Silicon Engineer (Synopsys, NVIDIA, AMD)
- **Engineered a Python/Tcl EDA automation & Bayesian optimization suite** integrating `OpenROAD`, `OpenSTA` (post-route SPEF signoff), `CUGR`, `KLayout`, and `scikit-learn` (GP-EI + Random Forest feature importance) inside containerized GitHub Actions CI with automated report parsing, chart generation, and an interactive browser dashboard.
- **Diagnosed critical-path & routing bottlenecks from raw tool logs**, identifying 18 violating synchronous endpoints (multiplier/reduction paths in `s2_pos_mask` and `s3_val/acc_reg`), resolving modern OpenSTA CLI regressions and CUGR congestion parsing, and confirming **0 global-route overflow** (peak layer usage **37.58%** `met1` / **40.96%** `met2`) plus automatic repair of 8 antenna violations via 5 jumpers and 4 diodes.

### Option C — Compact 3-Bullet Resume Block (1-Page Fresher / Intern Resume)
**AI-Assisted Timing Closure & PPA Optimization Framework** | *Verilog, Python, Tcl, OpenROAD, OpenSTA, Yosys, KLayout, Sky130HD* | [GitHub](https://github.com/saicharan4227-sketch/pd-project)
- Developed a fully automated cloud RTL-to-GDSII flow (`GitHub Actions`, `openroad/orfs`) verified on two original designs (`pipelined_alu8` → 4-lane 16-bit signed `simd_mac_engine`, 19/19 & 7/7 RTL tests passed, 0 DRC, 0 CUGR overflow, real 12.86 MB GDSII & KLayout renders).
- Built a Gaussian Process Bayesian optimizer (Matérn-2.5 + EI) over 9 synthesis/floorplan/CTS/routing knobs, closing **setup WNS from −0.442 ns to +0.073 ns**, **TNS from −2.341 ns to 0.000 ns**, boosting **Fmax by +8.0% (144.1 → 155.6 MHz)**, and lowering pure clock skew by **21.1% (49.4 → 39.0 ps)** vs. baseline.
- Created Python/OpenSTA parsers, PPA Pareto analysis, automated comparison plots, and an offline interactive HTML/JS dashboard comparing baseline vs. optimized timing, congestion, critical paths, and pre-silicon estimated power (**21.53 → 22.01 mW**).
