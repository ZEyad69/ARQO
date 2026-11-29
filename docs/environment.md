# Development Environment

Versions below were verified by running the tool on the development machine
(Windows 11 Pro, 31.8 GB RAM) on 2026-11-28.

| Tool | Version |
|---|---|
| Windows | 11 Pro (10.0.26200) |
| Git | 2.55.0 |
| Python (used for ARQO) | 3.14.7 |
| uv | 0.13.10 |
| Node.js | 26.13.1 |
| npm | 11.20.0 |
| WSL | 3.0.5 |
| Docker | 29.9.3 |
| Docker Compose | v5.7.1 |

## Decisions

- **Repository layout:** a single monorepo at `C:\dev\arqo`.
- **Repository visibility:** private for now; it will be reviewed (full Git history) before any change to public.
- **Default branch:** `main`.
- **Python:** 3.14.7 for ARQO, in an isolated virtual environment (3.15.0 is also installed and left unchanged).
- **Docker Desktop:** starts automatically with Windows.
- **Not yet verified:** uv with Python 3.14.7 (a virtual environment has not been
  created), and running PostgreSQL in Docker (only `hello-world` was tested).
  Both are the first tasks of Phase 1.
## Rules

- Real datasets, secrets and `.env` files must never be committed.
- Only synthetic data is allowed in `tests/fixtures/`.