# Requirements: MVP-1 (draft)

Status: draft for founder review. User needs and priorities are assumptions
that have not been validated with real users (interviews were skipped).

## 1. Scope

- **Primary user:** data analysts working with CSV/Excel files.
- **Deployment:** local, single-user. No login, no hosting. `owner_id` exists in
  the data model from the start (fixed local value).
- **Input:** one file per analysis (CSV or Excel).
- **Out of scope for MVP-1:** joining multiple files, scenario simulation,
  prediction and causal estimation, AI assistant, schema monitoring across
  versions, database connectors, authentication, cloud hosting.

## 2. Principles (apply to every requirement)

1. The original file is never modified.
2. No data change without explicit user approval.
3. Every finding has evidence the user can inspect.
4. Results are labeled: calculated exactly, calculated under a stated rule, or
   not determinable. Nothing is presented as a guaranteed outcome.
5. Every result can be reproduced from the original file plus the recorded steps.
6. Every result has a technical detail layer and a plain-language summary.

## 3. Functional requirements

### FR-1 Import and protect the original
- Accept CSV and Excel files up to a defined size limit (value to be decided).
- Store a read-only original copy and a content hash.
- Reject corrupted or unsupported files with a clear message.
- *Acceptance:* a file edited after import does not change the stored original;
  a corrupted file produces an error, not a crash.

### FR-2 File summary
- Show columns, inferred types, row count and a sample of rows.
- *Acceptance:* on a known test file, columns, types and row count match the
  expected values exactly.

### FR-3 Metric definition
- Must: one column plus an aggregation (SUM, COUNT, AVG).
- Should (if time allows): a simple expression between columns (e.g. price x quantity),
  validated before use (columns exist, types are numeric).
- *Acceptance:* computed values match hand-calculated results on a test file.

### FR-4 Quality findings with evidence
- Detect: missing values, duplicate rows, invalid dates, inconsistent category
  spellings.
- Each finding includes: rule, column, affected row identifiers, count and
  percentage, severity, a sample, and the explanation.
- Distinguish **confirmed violations** from **statistical suspicion**. A duplicate
  is confirmed only when a unique identifier exists; otherwise it is "suspected".
- Quality score is secondary, with a documented formula.
- *Acceptance:* on a synthetic file with known injected issues, every injected
  issue is reported and no unexpected row is flagged as confirmed.

### FR-5 Business impact
For the chosen metric, show three layers:
- **A. Exact accounting:** number and share of rows with issues, and their
  contribution to the metric as recorded. No assumptions.
- **B. Range under explicit rules:** how the metric changes under stated
  handling rules (e.g. remove confirmed duplicates; exclude rows missing price).
- **C. Not determinable:** items that cannot be known from the file (e.g. the true
  value of a missing price, possibly missing whole rows), stated as such.
- Show only issue types that actually affect the chosen metric.
- *Acceptance:* layer A and B numbers match hand calculations on a test file;
  layer C items are listed and never given a single "best guess" number.

### FR-6 Cleaning with preview and comparison
- Operations: handle missing values, remove duplicates, convert types,
  standardize text, normalize categories.
- For each operation: preview, then user approves or rejects.
- Before/after: rerun the same rules and show the difference, plus **side
  effects** (row count, untouched-column distributions, metric values).
- Distinguish "fixed" from "deleted". Deleted rows are always shown.
- *Acceptance:* a rejected operation leaves data unchanged; side effects are
  reported on a test file with known expected changes.

### FR-7 Change tracking and undo
- Every operation is recorded (type, columns, rule, timestamp).
- The current dataset is derived from original + ordered operation log.
- Undo removes an operation and replays the rest.
- *Acceptance:* replaying the log on the original reproduces the cleaned dataset
  exactly; undoing then redoing gives the same result.

### FR-8 Export
- Export the cleaned file plus a report: findings, decisions, operation log,
  impact layers and the final metric.
- *Acceptance:* the report can be used to reproduce the cleaned file from the
  original.

## 4. Non-functional requirements (initial)

- Runs locally on Windows 11 with the documented environment.
- Test data in the repository is synthetic only.
- Errors are shown safely, without exposing internals.
- Performance target for file size: to be measured, not assumed.

## 5. Open decisions

- Undo when a later operation depends on the undone one: block, or replay and warn?
- File size limit and row-count limit.
- Exact quality score formula and its documentation.
- Which duplicate-detection keys the user can select.

## 6. Known risks

- Metric impact depends on stated rules; wrong rules give wrong ranges.
- User-defined expressions can be incorrect; the expression is always shown
  next to the result.
- All priorities are unvalidated with real users.

## 7. Success criteria (MVP-1)

All criteria are checked on **synthetic reference files** whose correct results
are known in advance (issues are injected by us). Real-world performance is
reported separately and never claimed as perfect.

### SC-1 Detection correctness
- On each reference file, the quality engine reports **every injected confirmed
  issue**, and flags **no clean row** as confirmed.
- For suspected issues (statistical suspicion), we measure and report false
  positives and false negatives on the reference files. Numeric thresholds are
  set after the first measurement, not before.
- *Check:* automated test comparing engine output to the injection list.

### SC-2 Original file integrity
- After any sequence of operations (including undo and export), the content hash
  of the original file is unchanged.
- No operation changes data before reaching the status "approved".
- Allowed violations: **zero**.
- *Check:* automated test that compares the hash before and after.

### SC-3 Business impact correctness
- Layer A (exact accounting) and Layer B (range under stated rules) match
  **hand-calculated values** on reference files.
- Layer C items (not determinable) are listed and never replaced by a single
  best-guess number.
- *Check:* tests with values calculated by hand before the code is written.

### Covered elsewhere, not headline criteria
- Reproducibility: replaying the operation log on the original gives an identical
  cleaned file (FR-7, FR-8).

### Not yet measured
- Ease of use (time for a new analyst to reach the quality report). To be
  measured with real users once a prototype exists. No number is claimed now.