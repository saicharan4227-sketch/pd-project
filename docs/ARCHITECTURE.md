# Architecture Overview (`docs/ARCHITECTURE.md`)

```mermaid
flowchart LR
    RTL["Verilog / SV RTL + SDC"] --> ORFS["ORFS Cloud Runner (Yosys, OpenROAD, CUGR, TritonRoute, KLayout)"]
    ORFS --> STA["Post-Route OpenSTA (SPEF)"]
    STA --> PARSE["parse_reports.py + provenance.py"]
    PARSE --> GATE["Layer C: Schema + claim_audit + compare_runs"]
    GATE --> OPT["Layer A: Optimizer (default, random, sobol, gp_ei, tpe, successive_halving)"]
    OPT --> ECO["Layer B: Post-CTS Classifier + repair_timing Planner + Rollback"]
    GATE --> DASH["Dashboard (GitHub Pages, Schema-Checked)"]
    GATE --> DOCS["Generated Docs (ABLATION, RESULTS, BENCHMARK)"]
```

- **Layer A (`scripts/optimizer/`):** Flow-parameter search with hard feasibility constraints (`DRC = 0`, `antenna = 0`, `hold WNS >= 0`) and Pareto output.
- **Layer B (`scripts/eco/`):** Post-CTS timing path classifier with >80% identical-label discrimination guard, `repair_timing` option sets, placement legality check, and rollback.
- **Layer C (`scripts/verify/` & `schemas/`):** JSON Schema validation, provenance tracking, `compare_runs.py` fairness/noise/confound gate, and `claim_audit.py`.
- **CLI (`ptc`):** `doctor`, `validate`, `compare`, `report`, `autoclose` (exit codes `0` closed, `2` not closed, `3` tool error, `4` claim gate failed).
