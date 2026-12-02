"""The result type returned by quality rules."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, computed_field

Confidence = Literal["confirmed", "suspected"]


class Finding(BaseModel):
    """One data quality problem, with the rows that prove it.

    affected_row_ids is the evidence: every row involved in the problem.
    redundant_row_ids is the effect: rows that would be removed by a fix
    (only used for duplicates).
    """

    model_config = ConfigDict(frozen=True)

    rule_id: str
    columns: list[str]
    confidence: Confidence
    affected_row_ids: list[int]
    redundant_row_ids: list[int] = Field(default_factory=list)
    total_rows: int
    explanation: str

    @computed_field
    @property
    def affected_count(self) -> int:
        return len(self.affected_row_ids)

    @computed_field
    @property
    def affected_pct(self) -> float:
        if self.total_rows == 0:
            return 0.0
        return 100.0 * self.affected_count / self.total_rows