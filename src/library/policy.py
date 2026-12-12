"""Lending rules. Pure values and functions, no database."""
from dataclasses import dataclass
from datetime import date, timedelta
from enum import Enum


@dataclass(frozen=True)
class LoanPolicy:
    loan_days: int = 14
    max_loans: int = 3
    max_renewals: int = 2
    fine_per_day: int = 20       # qepik
    max_fine: int = 1000         # qepik
    block_at_fine: int = 500     # qepik
    hold_days: int = 3

    def due_date(self, start: date) -> date:
        return start + timedelta(days=self.loan_days)

    def fine(self, due: date, returned: date) -> int:
        days_late = max((returned - due).days, 0)
        return min(days_late * self.fine_per_day, self.max_fine)


class MemberType(str, Enum):
    STANDARD = "STANDARD"
    STUDENT = "STUDENT"


# Strategy: one policy object per member type.
POLICIES = {
    MemberType.STANDARD: LoanPolicy(),
    MemberType.STUDENT: LoanPolicy(max_loans=5, fine_per_day=10),
}
