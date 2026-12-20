# Security Policy (`SECURITY.md`)

## Supported Branches
- `main` (released baseline)
- `autonomy-v3` (current hardened development branch)

## Frontend GitHub PAT Handling
The dashboard's **New Design & Run Optimization** tab lets users optionally trigger GitHub Actions runs using a **Fine-Grained Personal Access Token (PAT)**:
- Tokens are **never** hardcoded in HTML/JS/Python or committed to the repository.
- Tokens are stored only in browser **`sessionStorage`** (cleared when the tab closes), with a **Clear** button.
- Always scope PATs to **only** this repository with minimal permissions (`Contents: R/W`, `Actions: R/W`) and a short expiration (1–7 days).

## Reporting Vulnerabilities
If you find a secret leak or vulnerability, open a private security advisory on GitHub rather than posting credentials publicly.
