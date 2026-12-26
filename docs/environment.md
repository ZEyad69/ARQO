# Development Environment

This document records the development environment and the current verification status. Versions are specific to the maintainer's machine and are not yet a supported installation specification for contributors.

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

Python library versions are not listed here. They are intended to be pinned by `uv.lock` once the backend project is initialized.

## Repository

- **Visibility:** public.
- **Default branch:** `main`.
- **Repository layout:** intended single monorepo.
- **Development setup:** still being established; there is not yet a complete contributor installation guide or runnable application.

## Decisions

- **Python:** 3.14.7 was used for environment experiments in an isolated virtual environment.
- **Docker Desktop:** used for local PostgreSQL development.
- **Database runtime (development):** PostgreSQL in Docker. See [database.md](database.md).
- **Compose file:** the development notes describe a `compose.yaml` at the repository root. Verify that it is present on the current branch before relying on these instructions.
- **Secrets:** real datasets, secrets, and `.env` files must never be committed. Only synthetic data is allowed in test fixtures.

## Verification status

**Verified during environment experiments**
- uv 0.13.10 with Python 3.14.7 created an isolated environment and installed pandas and numpy; both imported and ran in a temporary folder outside the repository.
- PostgreSQL 18.7 ran from the development Compose configuration, reported healthy, and published 127.0.0.1:55432.
- Data written to the database survived `docker compose down` and `docker compose up`. Restart persistence across Windows or Docker Desktop restarts was not tested.
- FastAPI, Pydantic, SQLAlchemy, Alembic, psycopg, pandas, and pyarrow installed and imported in a temporary folder. A local PostgreSQL connection succeeded with the correct password and was rejected with an incorrect password.
- A small integer-column Parquet write/read round trip returned equal data.

**Not yet verified**
- A running FastAPI application or Alembic migration.
- A project-level dependency lockfile and reproducible setup from a clean clone.
- pytest execution and automated test coverage.
- Parquet behavior with large files, missing values, and Arabic text.
- Persistence after a Windows or Docker Desktop restart.
- A complete end-to-end application workflow.

## Contributor setup

There is currently no supported end-to-end setup procedure. The versions above describe the maintainer's experiments, not a guarantee that a fresh clone can be run by another contributor. A verified setup guide will be added with the first runnable application foundation.

## Security and data handling

- Never commit credentials, API keys, personal data, or private datasets.
- Use synthetic fixtures for tests and examples.
- Keep local environment files out of version control.
- Report suspected vulnerabilities privately using GitHub's **Report a vulnerability** feature when it is enabled for the repository.
