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
- **Compose file:** `compose.yaml` at the repository root. Named volume, port bound
  to 127.0.0.1 only, password read from the git-ignored `.env`
  (`.env.example` is committed). PostgreSQL 18 mounts its volume at
  `/var/lib/postgresql` (changed from `/var/lib/postgresql/data` in earlier versions).

## Verification status

**Verified**
- 2026-11-29: uv 0.13.10 with Python 3.14.7 creates an isolated environment and
  installs pandas 3.1.1 and numpy 2.5.5, which import and run (tested in a
  temporary folder outside the repository).
- 2026-12-01: PostgreSQL 18.7 (official `postgres:18` image) runs from
  `compose.yaml`, reports healthy, and publishes 127.0.0.1:55432 (a TCP
  connection to the port succeeds).
- 2026-12-01: data written to the database survives `docker compose down` and
  `docker compose up` (volume persistence). Not tested: Windows or Docker Desktop
  restart.

**Not yet verified**
- A password-authenticated connection through the published port from outside the
  container (for example from Python). The `psql` checks so far ran inside the
  container and may not exercise password authentication.
- FastAPI, SQLAlchemy, Alembic, Pydantic and pyarrow with Python 3.14.7.

## Rules

- Real datasets, secrets and `.env` files must never be committed.
- Only synthetic data is allowed in `tests/fixtures/`.