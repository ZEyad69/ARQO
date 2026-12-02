from pathlib import Path

import pandas as pd
import pytest

from arqo.quality.rules import check_duplicate_rows, check_missing_values, run_checks

FIXTURE = Path(__file__).parent / "fixtures" / "sales_5rows.csv"


def load_fixture() -> pd.DataFrame:
    df = pd.read_csv(FIXTURE)
    df.index = pd.RangeIndex(1, len(df) + 1, name="row_id")
    return df


def test_missing_value_found_in_price_only():
    findings = check_missing_values(load_fixture())
    assert len(findings) == 1
    f = findings[0]
    assert f.columns == ["price"]
    assert f.confidence == "confirmed"
    assert f.affected_row_ids == [3]
    assert f.affected_count == 1
    assert f.affected_pct == 20.0


def test_duplicates_with_key_are_confirmed():
    findings = check_duplicate_rows(load_fixture(), key=["order_id"])
    assert len(findings) == 1
    f = findings[0]
    assert f.confidence == "confirmed"
    assert f.affected_row_ids == [4, 5]
    assert f.redundant_row_ids == [5]


def test_duplicates_without_key_are_only_suspected():
    findings = check_duplicate_rows(load_fixture())
    assert len(findings) == 1
    f = findings[0]
    assert f.confidence == "suspected"
    assert f.affected_row_ids == [4, 5]
    assert f.redundant_row_ids == [5]


def test_full_run_matches_hand_analysis():
    findings = run_checks(load_fixture(), key=["order_id"])
    assert {f.rule_id for f in findings} == {"missing_value", "duplicate_rows"}
    affected = set().union(*(f.affected_row_ids for f in findings))
    assert affected == {3, 4, 5}
    assert 5 - len(affected) == 2  # clean rows


def test_clean_data_has_no_findings():
    df = pd.DataFrame({"order_id": [1, 2], "price": [10.0, 20.0]})
    assert run_checks(df, key=["order_id"]) == []


def test_unknown_key_column_raises():
    with pytest.raises(ValueError):
        check_duplicate_rows(load_fixture(), key=["no_such_column"])