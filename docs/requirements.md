# Requirements: MVP-1 (draft)

Status: draft for founder review. User needs and priorities are assumptions
that have not been validated with real users (interviews were skipped).
Items in section 9 are proposed and not yet approved.

## 1. Scope

- **Primary user:** data analysts working with tabular data (CSV/Excel files,
  pasted spreadsheet data, or small tables typed in directly).
- **Deployment:** local, single-user. No login, no hosting. `owner_id` exists in
  the data model from the start (fixed local value).
- **Input:** one dataset per analysis, created by one of three methods: file
  upload (CSV or Excel), pasted tabular text, or direct entry in an editable
  table. All three produce the same committed snapshot and use the same
  pipeline. Direct entry is an additional input method, not a separate engine.
- **Out of scope for MVP-1:** joining multiple files, scenario simulation,
  prediction and causal estimation, AI assistant, schema monitoring across
  versions, database connectors, authentication, cloud hosting, and spreadsheet
  features (formulas, cell formatting, multiple sheets, fill-down, range paste
  inside the grid, sorting or filtering in the grid, real-time collaboration).

## 2. Principles (apply to every requirement)

1. A committed dataset (the stored original of an uploaded file, or a committed
   draft) is never modified.
2. After commit, no data change without explicit user approval. Editing a draft
   is data entry, not cleaning, and needs no approval.
3. Every finding has evidence the user can inspect.
4. Results are labeled: calculated exactly, calculated under a stated rule, or
   not determinable. Nothing is presented as a guaranteed outcome.
5. Every result can be reproduced from the committed snapshot plus the recorded
   steps.
6. Every result has a technical detail layer and a plain-language summary.
7. The input method (`source_type`) is recorded and shown in reports. Manually
   entered data is asserted by the user, not observed from a system.

## 3. Functional requirements

### FR-1 Provide data and commit
- Three input methods feed one pipeline:
  - **Upload:** CSV and Excel, up to a size limit (value decided by measurement).
  - **Paste:** a "Paste data" dialog. The backend parses the text and shows a
    preview. Pasting creates a draft.
  - **Direct entry:** create a table with named, typed columns and edit it in a
    grid. This creates a draft.
- A **draft** is editable, saved automatically, resumable, and not analyzed.
- Grid operations in MVP-1: edit a cell, add and delete rows, add, rename and
  delete columns, set a column's declared type.
- **Structural errors block** (empty or duplicate column names, limits exceeded).
  **Value-level problems** (for example a value that does not match the declared
  type) are accepted and flagged, never silently changed.
- Before commit, the user sees a preview and the validation results. Commit is
  blocked only by structural errors.
- **Commit** freezes the data into an immutable snapshot: content hash, stable
  `row_id` (1..n in display order), recorded `source_type`. A draft's content is
  not removed before the snapshot hash is verified.
- An uploaded file is stored read-only as its snapshot.
- Committed datasets are not editable. **Duplicate as draft** creates a new draft
  dataset linked to its parent. The parent is unchanged.
- *Acceptance:*
  - A file edited after import does not change the stored snapshot.
  - A corrupted or unsupported file produces an error, not a crash.
  - A structural error blocks commit with a clear message.
  - A value that does not match its declared type is flagged and kept unchanged.
  - Editing a committed dataset is rejected.
  - Duplicate as draft yields an editable copy and the parent's hash is unchanged.

### FR-2 Dataset summary
- Show columns, types (declared for entered data, inferred for files, with the
  type source), row count and a sample of rows. Same view for all input methods.
- *Acceptance:* on a known test dataset, columns, types and row count match the
  expected values exactly.

### FR-3 Metric definition
- Must: one column plus an aggregation (SUM, COUNT, AVG).
- Should (if time allows): a simple expression between columns (for example
  price x quantity), validated before use (columns exist, types are numeric).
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
- **B. Range under explicit rules:** how the metric changes under stated handling
  rules. Duplicates are reported as two separate scenarios: (1) remove confirmed
  duplicates only, (2) remove confirmed and suspected duplicates.
- **C. Not determinable:** items that cannot be known from the file (for example
  the true value of a missing price, possibly missing whole rows), stated as such.
- Show only issue types that actually affect the chosen metric.
- *Acceptance:* layer A and B numbers match hand calculations on a test file;
  layer C items are listed and never given a single "best guess" number.

### FR-6 Cleaning with preview and comparison
- Applies to committed datasets only.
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
- The current dataset is derived from the committed snapshot plus ordered
  approved operations.
- Undo removes an operation and replays the rest.
- *Acceptance:* replaying the log on the snapshot reproduces the cleaned dataset
  exactly; undoing then redoing gives the same result.

### FR-8 Export
- Export the cleaned file plus a report: source type, findings, decisions,
  operation log, impact layers and the final metric.
- *Acceptance:* the report can be used to reproduce the cleaned file from the
  committed snapshot.

## 4. Non-functional requirements (initial)

- Runs locally on Windows 11 with the documented environment.
- Test data in the repository is synthetic only.
- Errors are shown safely, without exposing internals.
- Limits (rows, columns, cell length, paste size, draft size, autosave delay) and
  performance targets are set by measurement, not assumed.
- All validation logic lives in the backend. The frontend displays and sends.

## 5. Open decisions

- Undo when a later operation depends on the undone one: block, or replay and warn?
- File size limit and row-count limit.
- Exact quality score formula and its documentation.
- Which duplicate-detection keys the user can select.
- Grid library: chosen after a spike (license terms, paste support, keyboard
  navigation, accessibility, right-to-left text, bundle size). None selected yet.
- What happens to draft content after commit, and the confirmation needed to
  discard a draft.

## 6. Known risks

- Metric impact depends on stated rules; wrong rules give wrong ranges.
- User-defined expressions can be incorrect; the expression is always shown
  next to the result.
- All priorities are unvalidated with real users. Demand for paste and direct
  entry is also unvalidated; direct entry may mainly serve the secondary user
  segment and demonstrations.
- Grid scope can grow into a spreadsheet application. The exclusions in section 1
  are the guard.
- Drafts stored as JSONB may grow large; limits are required (see section 4).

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

### SC-2 Committed data integrity
- After any sequence of operations (including undo and export), the content hash
  of the committed snapshot is unchanged. The guarantee starts at commit.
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
- Reproducibility: replaying the operation log on the snapshot gives an identical
  cleaned file (FR-7, FR-8).

### Not yet measured
- Ease of use (time for a new analyst to reach the quality report). To be
  measured with real users once a prototype exists. No number is claimed now.

## 8. Implementation status (MVP-1)

| Requirement | Status |
|---|---|
| FR-1 provide data and commit | Not started (ingestion module not built) |
| FR-4 findings with evidence | Partial: two rules (missing values, duplicate rows), each returning row-level evidence |
| SC-1 detection correctness | Checked on one 5-row synthetic file only |

**Finding model.** Each finding carries `affected_row_ids` (evidence: every row
involved) and `redundant_row_ids` (effect: rows a fix would remove, for duplicates).
Counts and percentages are derived from these lists. Severity is not assigned yet.

**Known limitations of the current rules**
- Placeholders such as "N/A" or "-" are not detected as missing.
- Rows that share a key but differ in other columns are not flagged.
- Severity is not assigned (documented criteria needed first).
- Invalid dates and inconsistent category spellings are not implemented.
- Duplicate detection relies on pandas, which treats empty cells in the same
  column as equal. Not yet covered by a test.
- `row_id` is assigned by the caller. The ingestion module will own it, at commit.

## 9. Proposed, not yet approved

- **P1 Raw-first parsing.** Read every cell as text first, then infer or apply
  declared types. Parse problems are recorded, not coerced. No silent
  normalization (for example leading zeros, or non-ASCII digits such as
  Arabic-Indic numerals). Conversions happen only as approved cleaning operations.
- **P2 SC-4 equivalence.** The same 5-row content entered by upload, paste and
  direct entry produces identical `row_id` values and identical findings.
- **P3 Draft revision counter.** Prevents two browser tabs from silently
  overwriting each other's edits.
- **P4 Export safety option.** Handling of cells that start with `=`, `+`, `-` or
  `@` when exporting (spreadsheet formula injection). Neutralizing them changes
  exported values, so it needs an explicit user-visible option.
- **P5 Parse options.** Record delimiter, encoding, sheet and header row for
  uploads so a file is read the same way every time.