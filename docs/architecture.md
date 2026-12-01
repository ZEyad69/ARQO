# Architecture (initial draft, Phase 0)

Status: draft for founder review.

## Decision: modular monolith

**Context.** One developer, local single-user deployment, and a requirement that
each engine be independently testable.

**Decision.** One FastAPI application. Each engine is a separate Python package
with a small public interface (inputs and outputs defined). Business logic never
lives in the frontend or in API route handlers.

**Alternatives considered.**
- Microservices: strong isolation, but adds networking, multi-service deployment
  and distributed debugging that this project does not need.
- Frontend/backend split only: already part of this decision, but says nothing
  about how the backend is organized internally.

**Consequences.**
- Engines are tested as plain functions, without running servers.
- Module boundaries are enforced by discipline, not by the platform. We will add
  a test that fails when a module imports another module's internals
  (design to be decided in Phase 1).
- An engine can be extracted into its own service later if needed. Not verified.

## Components (MVP-1)

| Module | Responsibility | Input | Output |
|---|---|---|---|
| Ingestion and profiling | Accept the file, store a read-only original and its hash, infer columns and types | CSV/Excel file | Dataset record, profile |
| Quality engine | Run rules and return findings with row-level evidence | Dataset | Findings (rule, column, row identifiers, counts, severity) |
| Impact engine | Compute the chosen metric and its three layers (exact, range under rules, not determinable) | Dataset, metric definition, findings | Impact report |
| Cleaning and operation log | Preview, apply on approval, record every operation, undo by replay | Dataset, findings, approved operations | Cleaned dataset, operation log |
| Report and export | Produce the cleaned file and a reproducible report | All of the above | Files |
| Persistence | PostgreSQL for metadata, findings and logs; file store for originals | | |

Deferred on purpose (not built in MVP-1): schema monitoring across versions,
scenario simulation, prediction and causal estimation, AI assistant,
authentication, hosting.

## Dependencies between modules

```mermaid
flowchart TD
    UI["Frontend<br/>React + TypeScript"] --> API["API layer<br/>FastAPI"]
    API --> ING["Ingestion and profiling"]
    API --> QUA["Quality engine"]
    API --> IMP["Impact engine"]
    API --> CLE["Cleaning and operation log"]
    API --> REP["Report and export"]
    ING --> STORE[("PostgreSQL<br/>and file store")]
    QUA --> STORE
    IMP --> STORE
    CLE --> STORE
    REP --> STORE
    IMP --> QUA
    CLE --> QUA
```

### Quality and Impact

Direction: Impact depends on Quality (IMP --> QUA). Quality never depends on Impact.
Reason: The impact engine needs to know which rows have issues, and whether each
issue is confirmed or only suspected, before it can compute how much of the metric
rests on those rows. That information is produced by the quality engine as
row-level findings. Impact receives the findings as input data. It does not
import or call the quality engine's internals.

## Rules

1. Routes validate input and call engine functions. No calculations in routes.
2. The frontend displays results. It does not compute metrics.
3. Engines return row-level results, not only aggregates.
4. The original file is never modified by any module.
5. Every engine function is covered by tests with known expected results.

## Decision: synchronous SQLAlchemy (provisional)

**Choice.** Synchronous SQLAlchemy and plain `def` FastAPI routes for MVP-1.

**Reasoning (AI proposal, approved provisionally by founder).** The main workload is CPU-bound
pandas processing, which gains nothing from `await`. Synchronous code is simpler
to test. FastAPI allows mixing, so `async def` can still be used later for
network-bound work such as an AI provider.

**Known weaknesses.** Threads share Python's GIL, so a heavy job may slow other
requests; not measured. More importantly, long quality runs should not execute
inside an HTTP request at all. How long jobs run (background task, progress,
cancellation) is an open decision.

**Revisit when.** A small benchmark shows a heavy pandas route degrades a light
route running in parallel, or when multi-user or hosted deployment is planned.

## Decision: backend code layout (by engine)

**Choice.** Packages by engine under `backend/src/arqo/` (ingestion, quality,
impact, cleaning, reporting), plus adapter packages `api` and `db`. Engines never
import adapters or web/database libraries; adapters call engines.

**Reasoning (founder).** Most suitable now, and it can evolve later.

**Evaluation.** The "evolve later" claim holds only if the boundary holds, which
is why an automated boundary test (`backend/tests/test_architecture.py`) was added
first. Not verified by measurement: how costly a later move to a stricter
core/adapters layout would be.

**Alternatives considered.** By technical layer (engines tangled in one services
package); strict core/adapters (more abstraction than MVP-1 needs).

**Known weaknesses.** The boundary is enforced by a test on import names, not by
the platform. It does not catch dynamic imports.

**Revisit when.** A second adapter is needed (for example a command-line
interface or another storage backend), or boundary violations keep recurring.

## Decision: synchronous SQLAlchemy (provisional)

**Choice.** Synchronous SQLAlchemy and plain `def` FastAPI routes for MVP-1.

**Reasoning (AI proposal, approved provisionally by founder).** The main workload
is CPU-bound pandas processing, which gains nothing from `await`. Synchronous
code is simpler to test. FastAPI allows mixing, so `async def` can still be used
later for network-bound work such as an AI provider.

**Known weaknesses.** Threads share Python's GIL, so a heavy job may slow other
requests; not measured. More importantly, long quality runs should not execute
inside an HTTP request at all. How long jobs run (background task, progress,
cancellation) is an open decision.

**Revisit when.** A small benchmark shows a heavy pandas route degrades a light
route running in parallel, or when multi-user or hosted deployment is planned.