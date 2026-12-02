"""Quality rules. Input: a DataFrame whose index is the stable row_id.

Known limitations (documented, not hidden):
- Placeholders such as "N/A" or "-" are not detected as missing.
- Rows sharing a key but differing in other columns are not flagged.
- Severity is not assigned yet (needs documented criteria).
"""

import pandas as pd

from arqo.quality.findings import Finding


def _ids(index: pd.Index, mask: pd.Series) -> list[int]:
    return [int(i) for i in index[mask.to_numpy()]]


def check_missing_values(df: pd.DataFrame) -> list[Finding]:
    """One finding per column that has empty cells. Always confirmed."""
    findings = []
    for column in df.columns:
        mask = df[column].isna()
        if not mask.any():
            continue
        findings.append(
            Finding(
                rule_id="missing_value",
                columns=[column],
                confidence="confirmed",
                affected_row_ids=_ids(df.index, mask),
                total_rows=len(df),
                explanation=(
                    f"Column '{column}' has empty cells. "
                    "The true value is not recoverable from this file."
                ),
            )
        )
    return findings


def check_duplicate_rows(
    df: pd.DataFrame, key: list[str] | None = None
) -> list[Finding]:
    """Rows identical in every column.

    Confirmed only when a key is given, is not empty in those rows, and the user
    treats it as unique. Otherwise suspected: they may be separate real events.
    """
    if key:
        unknown = [c for c in key if c not in df.columns]
        if unknown:
            raise ValueError(f"Unknown key column(s): {unknown}")
        key_present = df[key].notna().all(axis=1)
    else:
        key_present = pd.Series(False, index=df.index)

    identical = df.duplicated(keep=False)
    extra_copy = df.duplicated(keep="first")

    findings = []
    cases = [
        (
            "confirmed",
            identical & key_present,
            list(key or []),
            f"Rows share the same {key} and every other column is identical. "
            "Assumes the key is meant to be unique (declared by the user).",
        ),
        (
            "suspected",
            identical & ~key_present,
            list(df.columns),
            "Rows are identical in every column, but no unique identifier proves "
            "they are the same record. They may be separate real events.",
        ),
    ]
    for confidence, mask, columns, explanation in cases:
        if not mask.any():
            continue
        findings.append(
            Finding(
                rule_id="duplicate_rows",
                columns=columns,
                confidence=confidence,
                affected_row_ids=_ids(df.index, mask),
                redundant_row_ids=_ids(df.index, mask & extra_copy),
                total_rows=len(df),
                explanation=explanation,
            )
        )
    return findings


def run_checks(df: pd.DataFrame, *, key: list[str] | None = None) -> list[Finding]:
    return [*check_missing_values(df), *check_duplicate_rows(df, key=key)]