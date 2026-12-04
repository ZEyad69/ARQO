# Database design (initial draft, Phase 0)

Status: draft for founder review. Decisions 2 and 3 are hypotheses that still need
benchmarking (see their review status).

## Decision 1: database runtime (development)

**Choice.** PostgreSQL 18 running in Docker for development.

**Reasoning (founder).** Practical, and Docker is assumed to be workable on most
machines. The second point is an unvalidated assumption.

**Evidence found.** Docker Desktop is free for personal use and small companies
(under 250 employees and under $10M revenue); larger organizations and government
entities need a paid subscription, even for command-line use. Whether target
analysts can install it at work is unknown.

**Alternatives considered.**
- SQLite for MVP-1 behind a repository interface: simpler and no Docker, but there
  is a risk of dialect differences (types, JSON) when moving to PostgreSQL later.
  The size of that risk has not been measured.
- PostgreSQL installed directly on Windows: no Docker, but harder to reproduce.

**Scope.** This is a development decision. Requiring Docker from end users is a
separate decision, not yet made.

**Mitigation.** Database access sits behind a small repository layer, which lowers
(but does not remove) the cost of switching. Decision 3 uses JSONB, a
PostgreSQL-specific type, which raises that cost; accepted for MVP-1.

**Revisit when.** A prototype is shown to analysts: ask whether they can install
Docker Desktop on their work machine. Also revisit if license terms change.

**Review status.** Chosen by the founder. Assumption about target machines is
unvalidated.

## Decision 2: where row-level evidence is stored

**Context.** Each finding must carry the exact affected rows. Files may have
millions of rows, so one finding can touch very large row sets.

**Decision (hypothesis, to be benchmarked in Phase 1).** Hybrid:
- PostgreSQL stores a per-finding summary: count, percentage, severity,
  explanation, a sample of up to 100 rows, plus the path and checksum of an
  evidence file.
- The full list of affected `row_id` values is stored in a side Parquet file.
- Each quality run records the rules version and the committed snapshot hash.

**Alternatives considered.**
- All row ids in a PostgreSQL table: simple queries, but very large and slow to write.
- Recompute on demand only: smallest database, but slower and depends on
  perfectly deterministic rules. Used instead as a verification test.
- Side file only, without a database summary: slower to browse findings.

**Consequences.**
- Storage sits behind a small repository interface so it can be changed after
  benchmarking.
- Write order: evidence file and checksum first, then the database record.
  Orphan files are cleaned up.
- Not measured yet: query and write performance on large files.
- Not verified yet: that pyarrow (Parquet) works for large files, missing values
  and Arabic text. A small integer column round trip was verified.

**Review status.** Proposed by the AI assistant before the accountability
framework was adopted. Not yet evaluated by the founder. To be benchmarked on a
large synthetic file in Phase 1 before it is treated as settled.

**Row identity.** A stable `row_id` is assigned at commit (1..n in display order)
and kept in every derived dataset. Operations and evidence refer to `row_id`,
never to row position or to a business key.

## Decision 3: where drafts are stored (approved 2026-12-04)

**Context.** Paste and direct entry create editable drafts that must be saved and
resumed. Committed row data lives in snapshot files, not in PostgreSQL.

**Choice.** One JSONB document per draft in PostgreSQL (column definitions plus
rows), with a revision counter and explicit size limits. Limits (rows, columns,
cell length, draft size, autosave delay) are set by measurement before the grid is
built. Committed data stays in snapshot files.

**Alternatives considered.**
- A draft file on disk: no JSON type dependency, but adds a second file lifecycle.
- Row-level draft tables: cheaper partial updates, more complex to build.

**Known weaknesses.**
- Each autosave rewrites the whole document. Not measured.
- JSONB is PostgreSQL-specific, which raises the cost of switching to SQLite
  (Decision 1).
- A draft is mutable state next to otherwise immutable data. Commit must be atomic:
  write the snapshot file and hash first, then record it.

**Review status.** Chosen by the founder as proposed by the AI assistant. Founder
reasoning to be added: ____. Not benchmarked.

**Revisit when.** Autosave latency is noticeable, the draft limit is reached too
often, or the database engine changes.

## Entities

```mermaid
erDiagram
    DATASETS ||--o| DATASET_DRAFTS : "has while draft"
    DATASETS ||--o| DATASET_SNAPSHOTS : "has once committed"
    DATASETS |o--o{ DATASETS : "parent of"
    DATASETS ||--o{ COLUMNS : has
    DATASETS ||--o{ METRIC_DEFINITIONS : defines
    DATASETS ||--o{ QUALITY_RUNS : "checked by"
    DATASETS ||--o{ OPERATIONS : "operation log"
    QUALITY_RUNS ||--o{ FINDINGS : produces
    QUALITY_RUNS ||--o{ IMPACT_REPORTS : "input to"
    METRIC_DEFINITIONS ||--o{ IMPACT_REPORTS : "measured in"
    FINDINGS |o--o{ OPERATIONS : "may motivate"

    DATASETS {
        uuid id PK
        string name
        string owner_id "fixed local value in MVP"
        string source_type "file_upload, pasted_text, manual_entry"
        string status "draft or committed"
        uuid derived_from_dataset_id FK "optional parent"
        timestamp created_at
    }
    DATASET_DRAFTS {
        uuid dataset_id PK
        json content "columns and rows, JSONB"
        int revision
        timestamp updated_at
    }
    DATASET_SNAPSHOTS {
        uuid id PK
        uuid dataset_id FK
        string snapshot_path "read-only"
        string format
        string content_hash
        int size_bytes
        int row_count
        string source_filename "optional"
        timestamp committed_at
    }
    COLUMNS {
        uuid id PK
        uuid dataset_id FK
        string name
        string declared_type "entered data"
        string inferred_type "files"
        string type_source "declared or inferred"
    }
    METRIC_DEFINITIONS {
        uuid id PK
        uuid dataset_id FK
        string column_name
        string aggregation "SUM, COUNT, AVG"
        string expression "optional, later"
    }
    QUALITY_RUNS {
        uuid id PK
        uuid dataset_id FK
        int based_on_sequence_no "0 means the snapshot"
        string rules_version
        string status
        timestamp started_at
    }
    FINDINGS {
        uuid id PK
        uuid quality_run_id FK
        string rule_id
        string column_name
        string severity
        string confidence "confirmed or suspected"
        int affected_count
        float affected_pct
        json sample
        string evidence_path
        string evidence_checksum
        string explanation
    }
    OPERATIONS {
        uuid id PK
        uuid dataset_id FK
        int sequence_no
        string op_type
        json params
        string status "proposed, approved, rejected, undone"
        uuid finding_id FK "optional"
        timestamp decided_at
    }
    IMPACT_REPORTS {
        uuid id PK
        uuid quality_run_id FK
        uuid metric_id FK
        json layer_a_exact
        json layer_b_range_under_rules "separate scenarios"
        json layer_c_not_determinable
        timestamp created_at
    }
```

## Notes

- Quality runs, operations and impact reports exist only for committed datasets.
- `COLUMNS` rows are created at commit. While a dataset is a draft, its columns
  live inside the draft document.
- Before/after comparison = two quality runs with the same `rules_version`,
  one on the snapshot (`based_on_sequence_no = 0`) and one after approved operations.
- The current dataset is derived from the committed snapshot plus approved
  operations in `sequence_no` order. Committed row data is not stored in PostgreSQL;
  only drafts are (Decision 3).
- Column types, indexes and constraints are decided in Phase 1 with migrations.

## Open questions

- Undo when a later operation depends on the undone one: block, or replay and warn?
- What happens to draft content after commit (kept until the user discards it, or
  cleared after the snapshot hash is verified), and the confirmation needed to
  discard a draft.
- Whether other PostgreSQL-specific types are used beyond JSONB.