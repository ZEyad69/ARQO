# Product Discovery Notes

Status: paused (user interviews skipped by founder decision).

## Decisions

- **Initial direction (option C):** data quality as the foundation, plus
  "decision impact of data quality" as the differentiating feature.
- **Positioning:** not claimed as a new idea. Missing from analyst-level tools
  (Excel/CSV users), not from the research literature.
- **Candidate differentiators (to be validated with real users):**
  1. Impact range: how much a KPI changes depending on how data issues are handled.
  2. Arabic-aware cleaning (character normalization, name matching).
- **Primary user (MVP): data analysts** working with tabular data.
  Assumption (unvalidated): this segment has the more reliable demand.
- **Small business owners: can use ARQO, but are not the design target.**
  No dedicated interface in the MVP. Every result includes a plain-language
  summary, so a simplified experience can be added later if demand appears.
- **Deployment (MVP):** local, single-user. Authentication and cloud hosting are
  deferred to the end of the roadmap; they become mandatory before any
  multi-user or hosted deployment. `owner_id` is designed from the start.
- **Input methods (approved 2026-12-04):** file upload (CSV/Excel), pasted
  spreadsheet data, and direct entry in an editable table. All three use one
  pipeline. Direct entry is an additional input method, not a separate engine and
  not a spreadsheet application. A draft is a workspace, a commit approves a copy
  of the data, and cleaning operations are the changes made after commit, each
  needing approval. Build order: upload, paste, grid.
- **Release order:** MVP-1 is one dataset with the full quality-to-export journey.
  MVP-2 adds joins between files (user-chosen keys, with a join report and
  fan-out check). MVP-3 adds scenarios with user-defined formulas and
  assumptions. Prediction and causal estimation come later.
- **Metric definition (MVP-1):** a column plus an aggregation (SUM, COUNT, AVG).
  A simple expression between columns (e.g. price x quantity) is added if time
  allows, validated before use.
- **Evidence for every finding:** each quality issue carries the rule, affected
  rows, count, percentage and a sample. The quality score is secondary, with a
  documented formula. The quality engine therefore returns row-level results,
  not only aggregates.
- **Business impact layers:** (A) exact accounting with no assumptions,
  (B) a range under explicit, stated rules, (C) what cannot be determined from
  the file. Duplicates are reported as two scenarios: confirmed only, and
  confirmed plus suspected. Only issues that affect the chosen metric are shown.
- **Decision simulation:** user-defined data links, metric definitions and
  assumptions (driver-based model). Results are labeled either "calculated
  from your assumptions" or "estimated from your data" (never as predictions
  guaranteed to happen). Estimating relationships from history comes later.
- **Weak-evidence policy:** when the data cannot support a reliable causal
  estimate, ARQO shows both the user-assumed value and the data-estimated range,
  with an explicit evidence-quality label and the reason. The label comes from
  documented, testable criteria. A weak estimate is never shown as a single
  headline number. If data is insufficient, only the user assumption is used.
- **Causal methods (later phase):** start with a simple baseline; evaluate DML
  against it; Causal Forest and Uplift only if data and demand justify them.
- **Value proposition (hypothesis):** ARQO helps data analysts working with CSV
  and Excel files see which data problems affect the number they are about to
  report, and by how much, before they clean anything, instead of relying on a
  single quality score or guesswork.

## Evidence gathered so far

- Vendor surveys list source changes, inconsistent formats and missing data
  as common problems. Most surveys are published by vendors, so treat them as
  indicators, not neutral proof.
- Research shows missing data increases KPI uncertainty (NIST study).
- Regional evidence for the Middle East is weak (mostly promotional sources).

## Not yet verified

- User interviews were skipped by founder decision. All problem and feature
  assumptions remain unvalidated until a prototype can be shown to real users.
- Whether any existing tool already quantifies KPI impact for non-engineers.
- Whether open-source tools handle Arabic names and text well.
- Whether target users actually feel these problems.
- Whether analysts want paste and direct entry. Paste is closer to analyst work;
  direct entry may mainly serve the secondary segment and demonstrations.

## Validation plan (interview alternative)

Interviews were skipped. These lower-friction methods replace them in part.
None of them proves demand or willingness to pay.

1. **Public community listening** (now): read existing public complaints about
   messy data and wrong reports. Notes kept privately. Signal: recurring themes.
2. **Public messy datasets** (Phase 1-2): test whether quality issues change key
   numbers materially. Shares its checks with success criterion SC-3.
3. **Prototype feedback** (when a prototype exists): show it to about three
   analysts and record reactions, including whether they use paste or direct
   entry, and whether they can install Docker Desktop on a work machine.

Not planned yet: a landing page, since interest is not payment.

## Next

- Approve the documentation changes for the three input methods.
- Continue the Impact engine, then the ingestion slices (upload, paste, grid).
- Phase 1: system architecture, then backend and frontend foundation.
- Show a working prototype to real users as soon as one exists.
- Record any user feedback privately, not in this repository.