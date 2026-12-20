# 30 Technical Interview Questions & Answers (VLSI Physical Design, STA & EDA/AI)

Tailored for interviews at **NVIDIA, Qualcomm, Synopsys, Infineon, AMD, and Power Integrations**.

---

## Section A: Static Timing Analysis (STA) & Timing Closure

### 1. Define Setup Time, Hold Time, WNS, and TNS.
- **Setup time ($t_{su}$):** Minimum time data must remain stable *before* the active capture clock edge. Required: $T_{\text{clk}} + t_{\text{skew}} - t_{\text{unc}} - t_{su} \ge t_{\text{cq}} + t_{\text{comb}} + t_{\text{net}}$.
- **Hold time ($t_h$):** Minimum time data must remain stable *after* the active capture clock edge. Required: $t_{\text{cq}} + t_{\text{comb}} + t_{\text{net}} \ge t_{\text{skew}} + t_{\text{unc}} + t_h$.
- **WNS (Worst Negative Slack):** Most negative slack across all violating paths in a corner/group; determines maximum achievable frequency ($F_{\max} = \frac{1}{T_{\text{clk}} - \text{WNS}_{\text{setup}}}$).
- **TNS (Total Negative Slack):** Sum of all negative slacks across all violating endpoints; measures *breadth* of timing failure and closure effort.

### 2. Why is a Hold violation generally considered more catastrophic than a Setup violation?
A setup violation can often be worked around post-silicon by slowing down the clock frequency ($T_{\text{clk}}$ appears in the setup equation). A hold violation is **frequency-independent** (both launch and capture refer to the same clock edge in single-cycle paths), so lowering frequency does *not* fix it — the chip fails functionally at any speed.

### 3. Why do we check Setup at worst-case (slow/SS, high-T, low-V) and Hold at best-case (fast/FF, low-T, high-V)?
At classical planar nodes (such as `sky130hd`), SS / low-V / high-T maximizes cell delay (worst setup) while FF / high-V / low-T minimizes delay (worst hold). At advanced FinFET/GAA nodes (sub-28 nm, 7 nm/5 nm/3 nm), **temperature inversion** can make low temperature *slower* than high temperature for low-$V_{\text{th}}$ cells due to competing mobility and $V_{\text{th}}$ effects, so signoff checks *both* cold and hot corners via multi-corner multi-mode (MCMM) analysis.

### 4. What happens if you run Hold repair before Setup repair?
Hold repair inserts delay buffers on short paths. If a short path shares a segment with a setup-critical path, or adds load/routing congestion before setup paths are sized and buffered, you degrade setup slack and create ping-pong iterations. Standard PD flow fixes DRVs → Setup → Hold (preserving setup margin during hold repair, as in `repair_timing -hold -setup_margin ...`).

### 5. What is Clock Skew vs. Clock Jitter vs. Clock Uncertainty?
- **Clock skew:** Spatial difference in arrival time of the same clock edge between launch and capture flip-flops (caused by unequal CTS path delays).
- **Clock jitter:** Temporal cycle-to-cycle variation of clock edge arrival from the PLL/oscillator (impacts setup more than same-edge hold).
- **Clock uncertainty:** Guardband applied in SDC (`set_clock_uncertainty`) modeling jitter, pre-CTS skew estimate, OCV margin, and crosstalk margin.

### 6. What is Useful Skew and when is it risky?
Intentionally delaying the capture clock (positive skew) to borrow time for a critical setup path, or pulling launch earlier. Risk: reduces hold margin on the same path and eats into setup margin of the *next* pipeline stage launched by that capture flop. It also makes silicon more sensitive to OCV/crosstalk variation.

### 7. What is On-Chip Variation (OCV), AOCV, and POCV/SOCV?
- **OCV:** Applies fixed global derates (e.g., ±5–10%) to launch vs. capture paths to model manufacturing variation. Often pessimistic on deep paths.
- **AOCV (Advanced OCV):** Derate factor depends on logic depth and physical distance (random variations average out over long paths).
- **POCV/SOCV (Parametric/Statistical OCV):** Models cell delay as a Gaussian distribution ($\mu, \sigma$) and propagates statistical mean/variance (RSS sum for $\sigma$), closely matching silicon correlation at advanced nodes.

### 8. Explain CRPR (Clock Reconvergence Pessimism Removal).
When launch and capture clock paths share a common buffer tree before diverging, applying late derate to launch and early derate to capture artificially assumes the *same* physical gate is simultaneously slow and fast. CRPR calculates and removes that impossible pessimism along the common clock path.

### 9. Name 6 techniques to fix Setup violations at different stages of the flow.
1. **RTL/Architecture:** Pipelining, retiming, reducing mux/logic depth, operand isolation.
2. **Synthesis:** Restructure combinational trees, map to faster/multi-Vt cells (LVT/ULVT), high-effort timing optimization.
3. **Placement:** Lower congestion, tighten critical-path cell clustering, increase `TNS_END_PERCENT`, pin swapping, clone high-fanout nets.
4. **CTS:** Useful skew (with hold safety check), reduce clock insertion delay/skew.
5. **Routing:** Promote critical nets to wider/upper metal layers (lower $R$, NDR rules), reduce vias.
6. **ECO/Resizer:** Upsize drivers, insert buffers on long RC wires, swap HVT→SVT/LVT (mind leakage trade-off!).

### 10. How do you fix Max Slew, Max Capacitance, and Max Fanout (DRV) violations?
By running `repair_design`: buffer insertion (splits long wire/fanout load), driver upsizing (reduces output transition time), logic cloning (duplicates high-fanout source cell), or re-routing on lower-capacitance upper layers. DRVs must be clean because Liberty NLDM/CCS lookup tables become inaccurate outside characterized slew/load ranges.

---

## Section B: Floorplanning, Placement, CTS & Routing

### 11. What determines Core Utilization and Aspect Ratio?
Available die budget, routing metal stack density, macro count/pin accessibility, IR drop, and congestion. High utilization (>70–75% on planar nodes or crowded macro channels) leaves too little whitespace for CTS/timing buffers and detours global routes, causing DRC explosion. Aspect ratio affects wirelength distribution and clock tree symmetry (often near 1.0 unless I/O/die constraints dictate otherwise).

### 12. Why does `PLACE_DENSITY` need headroom above `CORE_UTILIZATION`?
`CORE_UTILIZATION` is the ratio of initial standard cell area to core area. Subsequent stages (buffering, DRV repair, CTS, hold fixing) add cells, and placement padding prevents pin congestion. Setting `PLACE_DENSITY` slightly above utilization prevents illegal over-packing while still allowing smooth spreading.

### 13. What is the difference between Global Placement, Legalization, and Detailed Placement?
- **Global placement:** Solves continuous analytical optimization (e.g., wirelength + density penalty via Nesterov/gradient methods) allowing temporary cell overlaps.
- **Legalization:** Snaps cells to standard-cell rows/sites removing all overlaps while minimizing displacement.
- **Detailed placement:** Discrete local swaps/reordering on legal sites to refine HPWL, pin access, and timing.

### 14. What are tap cells, endcap cells, and filler/decap cells?
- **Tap cells:** Connect N-well to $V_{DD}$ and P-substrate to $V_{SS}$ periodically to prevent latch-up.
- **Endcap cells:** Terminate standard-cell rows to protect well spacing and lithography regularity.
- **Filler cells:** Close row gaps for continuous N-well/implant rails and DRC compliance.
- **Decap cells:** Add local MOS capacitance between power and ground rails to suppress dynamic IR drop ($L\,di/dt$ and $IR$ droop).

### 15. How does Clock Tree Synthesis (CTS) minimize skew and insertion delay simultaneously?
CTS clusters sinks (flops) geometrically/capacitively (`CTS_CLUSTER_SIZE`, `CTS_CLUSTER_DIAMETER`), builds balanced H-tree/buffered-tree topologies matching delay across branches, constrains max transition/cap, and uses matched symmetric buffers/inverters. Shorter insertion delay also reduces OCV sensitivity and clock dynamic power!

### 16. Why is Routing Congestion dangerous for Timing Closure?
When routing demand exceeds track supply in GCells (overflow > 0), the router detours nets around hotspots onto longer paths and adds extra vias. This increases both $R$ and $C$ unpredictably, creating post-route timing regressions that pre-route placement estimators never predicted, plus DRC shorts/spacing violations.

### 17. What does `ROUTING_LAYER_ADJUSTMENT` control in OpenROAD?
It reserves a fraction of routing tracks on metal layers during global routing (e.g., 0.25–0.40 headroom) to account for pin access, vias, and local detailed-routing blockages so global route predictions correlate better with detailed route DRC feasibility.

### 18. Explain the difference between Global Routing (GRT) and Detailed Routing (DRT).
- **Global Routing:** Partitions die into coarse GCells and assigns net topologies minimizing overflow and wirelength.
- **Detailed Routing:** Assigns exact metal tracks, polygons, and vias obeying foundry DRC rules (spacing, width, enclosure, EOL, via rules).

### 19. What is Antenna Violation and how is it fixed?
During plasma etching in fabrication, long floating metal segments connected to thin transistor gate oxide collect charge and can blow out the gate (antenna effect). Fixes: insert reverse-biased antenna diode near gate pin, or "layer jump" (route a short bridge on a higher metal layer before final etch).

### 20. What is IR Drop (Static vs. Dynamic) and how does it hurt Timing?
- **Static IR drop:** Average $I_{\text{avg}} \cdot R_{\text{grid}}$ voltage drop from power grid resistance.
- **Dynamic IR drop:** Transient voltage droop during simultaneous switching ($I(t) \cdot R + L \frac{dI}{dt}$).
Lower effective $V_{DD}$ weakens transistor drive current, slowing cell delays — causing unexpected silicon timing failures even if nominal STA passed.

---

## Section C: Power, Area & AI/ML for EDA

### 21. Break down Total CMOS Power.
$$P_{\text{total}} = P_{\text{dynamic}} + P_{\text{short-circuit}} + P_{\text{leakage}}$$
- **Switching (dynamic):** $\alpha C_L V_{DD}^2 f$
- **Internal (short-circuit + cell cap):** energy dissipated inside cell during transitions
- **Leakage (static):** subthreshold leakage (exponential in $-V_{\text{th}}/nV_T$), gate oxide tunneling, junction leakage.

### 22. Why must you distinguish OpenSTA Estimated Power from Measured Silicon Power?
OpenSTA vectorless `report_power` uses static Liberty energy tables with assumed default toggle activity (e.g., 10–20%) and omits workload-dependent switching bursts, real glitching, IR droop effects, and silicon process corners. Measured silicon power comes from physical lab characterization (or, pre-silicon, VCD/SAIF-annotated dynamic power gives much closer estimates).

### 23. What are the biggest Power Optimization levers in Physical Design?
Clock gating (cuts clock network + flop switching — often 30–50% of dynamic power), multi-Vt cell swapping (HVT on non-critical paths), buffer downsizing on positive-slack paths, reducing wirelength/capacitance, voltage islands/DVFS, and operand isolation.

### 24. Why did you choose Bayesian Optimization (Gaussian Process + EI) over Grid Search or RL?
Full RTL-to-GDSII runs are expensive black-box evaluations (minutes to hours per point). Grid search suffers exponentially from dimensionality ($O(k^d)$). Bayesian Optimization builds a probabilistic surrogate ($\mu, \sigma$) from very few samples (even 5–15 runs) and balances exploration vs. exploitation analytically via Expected Improvement. Deep RL typically needs thousands of rollouts unless heavily transfer-learned.

### 25. Why use a Matérn-2.5 kernel in the Gaussian Process?
Compared to an RBF (squared exponential) kernel, which assumes infinitely smooth ($C^\infty$) responses, Matérn-2.5 assumes twice-differentiable functions — far better suited to EDA responses that exhibit sharp cliffs (e.g., when utilization hits routing overflow or resizer saturates).

### 26. What is a Pareto Frontier and why is it essential in PPA optimization?
A solution is Pareto-optimal if no other run improves one objective (e.g., WNS, power, or area) without worsening at least one other. Presenting a single scalarized "best" hides architectural trade-offs; a Pareto frontier lets product teams choose a high-frequency point for datacenter GPUs vs. a low-power point for mobile/edge SoCs.

### 27. How does `simd_mac_engine`'s microarchitecture stress Timing Closure?
Its 4 parallel signed 16×16 multipliers (Stage 2) create wide fan-in/fan-out partial-product trees, heavy local routing congestion, and high dynamic switching power; Stage 3's balanced 40-bit reduction adder + saturating accumulator feedback creates tight carry-chain critical paths; Stage 4's programmable barrel shifter stresses mux depth and wire delay.

### 28. Why do commercial EDA tools (Synopsys Fusion Compiler / DSO.ai, Cadence Cerebrus) still struggle with ML generalization across blocks?
Netlist topology, macro floorplans, clock domains, PDK metal stacks, and corner constraints shift dramatically between designs (distribution shift). Models trained purely on one block rarely transfer zero-shot; practical AI-EDA combines per-design online Bayesian/RL exploration with physics-informed graph/feature priors.

### 29. How do you ensure reproducibility and fairness when comparing Baseline vs. AI-Optimized runs?
Fix the RTL, SDC constraints, PDK/Liberty corner, tool container digest (`openroad/orfs`), seed, and post-route signoff script (`post_route_sta.tcl` with routed `SPEF`). Only vary the declared physical-design knob vector, archive raw reports/logs/GDSII, and never compare pre-route baseline against post-route optimized metrics.

### 30. What would you do next to take this framework closer to commercial Tape-out Signoff?
1. Add **VCD/SAIF activity-annotated** power analysis (from gate-level simulation).
2. Add **multi-corner multi-mode (MCMM)** STA (SS/TT/FF corners, cold/hot).
3. Integrate **KLayout/Magic DRC + Netgen LVS** signoff checks in CI.
4. Add **PDN IR-drop analysis** (`analyze_power_grid` in OpenROAD).
5. Expand optimization to **Graph Neural Network (GNN)** timing/congestion prediction directly from placement netlists to prune bad candidates *before* detailed routing!
