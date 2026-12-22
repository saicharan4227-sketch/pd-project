# PicoRV32 Benchmark Attribution & Runtime Expectations

- **Upstream Source:** [YosysHQ/picorv32](https://github.com/YosysHQ/picorv32) (`picorv32.v`, unmodified)
- **License:** ISC License — see [`COPYING`](COPYING) (Copyright (C) 2015–2021 Claire Xenia Wolf `<claire@yosyshq.com>`)
- **SHA-256 (`picorv32.v`):** `0836050971B3C6CDD28AC3B1E5719A67FB645161912BEF1E472E63995CEB0622`
- **SHA-256 (`COPYING`):** `041EBC727233E5BF096DD41260CBB81014D3D29CA007A15F3B1807D4E9FF288E`

## Execution Status (Honest Reporting)
- **Local Laptop Execution (`1.92 GB` Docker VM):** **NOT EXECUTED** (intentionally deferred to GitHub Actions to respect 8 GB host RAM limits).
- **Cloud GitHub Actions Workflow:** [`.github/workflows/benchmark_picorv32.yml`](../../.github/workflows/benchmark_picorv32.yml) — ready to dispatch on `ubuntu-latest` (2–4 vCPU, 16 GB RAM, `openroad/orfs:latest`).
- **Expected Runner Resources (estimate only, NOT measured run data):** ~10–25 minutes single RTL-to-GDSII pass, ~4–8 GB peak RAM on `sky130hd` (~10k–15k standard cells with default parameters and register-file FF array). For local/quick CI smoke testing, use `pipelined_alu8` or `rtl/samples/pipelined_fir4.v`.
