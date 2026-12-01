# Development Environment

Versions below were verified by running the tool on the development machine
(Windows 11 Pro, 31.8 GB RAM). Dates are given where they differ.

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
| PostgreSQL (Docker image `postgres:18`) | 18.7 (verified 2026-12-01) |

## Decisions

- **Repository layout:** a single monorepo at `C:\dev\arqo`.
- **Repository visibility:** private for now; it will be reviewed (full Git history) before any change to public.
- **Default branch:** `main`.
- **Python:** 3.14.7 for ARQO, in an isolated virtual environment (3.15.0 is also installed and left unchanged).
- **Docker Desktop:** starts automatically with Windows.
- **Database runtime (development):** PostgreSQL in Docker. See `database.md`.

## Verification status

**Verified**
- 2026-11-29: uv 0.13.10 with Python 3.14.7 creates an isolated environment and
  installs pandas 3.1.1 and numpy 2.5.5, which import and run (tested in a
  temporary folder outside the repository).
- 2026-12-01: a PostgreSQL 18.7 container started from the official
  `postgres:18` image, published port 127.0.0.1:55432, logged that it was ready
  to accept connections, and answered a `SELECT version()` query run with `psql`
  inside the container.

**Not yet verified**
- A connection to PostgreSQL through the published port from outside the
  container (for example from Python).
- FastAPI, SQLAlchemy, Alembic, Pydantic and pyarrow with Python 3.14.7.

## Rules

- Real datasets, secrets and `.env` files must never be committed.
- Only synthetic data is allowed in `tests/fixtures/`.