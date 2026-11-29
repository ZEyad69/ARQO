# Database design (initial draft, Phase 0)

Status: draft for founder review.

## Decision: where row-level evidence is stored

**Context.** Each finding must carry the exact affected rows. Files may have
millions of rows, so one finding can touch very large row sets.

**Decision (hypothesis, to be benchmarked in Phase 1).** Hybrid:
- PostgreSQL stores per-finding summary: count, percentage, severity,
  explanation, a sample of up to 100 rows, plus the path and checksum of an
  evidence file.
- The full list of affected `row_id` values is stored in a side Parquet file.
- Each quality run records the rules version and the original file hash.

**Alternatives considered.**
- All row ids in a PostgreSQL table: simple queries, but very large and slow to write.
- Recompute on demand only: smallest database, but slower and depends on
  perfectly deterministic rules. Used instead as a verification test.

**Consequences.**
- Storage sits behind a small repository interface so it can be changed after
  benchmarking.
- Write order: evidence file and checksum first, then the database record.
  Orphan files are cleaned up.
- Not measured yet: query and write performance on large files.

**Row identity.** A stable `row_id` is assigned at import and kept in every
derived dataset. Operations and evidence refer to `row_id`, never to row position
or to a business key.

## Entities

```mermaid
erDiagram
    DATASETS ||--|| DATASET_FILES : "has one original"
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
        timestamp created_at
    }
    DATASET_FILES {
        uuid id PK
        uuid dataset_id FK
        string original_path "read-only"
        string content_hash
        int size_bytes
        int row_count
    }
    COLUMNS {
        uuid id PK
        uuid dataset_id FK
        string name
        string inferred_type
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
        int based_on_sequence_no "0 means the original"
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
        json layer_b_range_under_rules
        json layer_c_not_determinable
        timestamp created_at
    }
```

## Notes

- Before/after comparison = two quality runs with the same `rules_version`,
  one on the original (`based_on_sequence_no = 0`) and one after approved operations.
- The current dataset is derived from the original plus approved operations in
  `sequence_no` order. Row data itself is not stored in PostgreSQL.
- Column types, indexes and constraints are decided in Phase 1 with migrations.