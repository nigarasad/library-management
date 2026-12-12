"""Unit tests: boundary value analysis of the lending rules."""
import pytest

from helpers import check, day
from library.policy import LoanPolicy


@pytest.mark.parametrize("tc,late,expected", [
    ("TC-01", -1, 0), ("TC-02", 0, 0), ("TC-03", 1, 20),
    ("TC-04", 49, 980), ("TC-05", 50, 1000), ("TC-06", 51, 1000),
])
def test_fine_boundaries(tc, late, expected):
    check(tc, "FR-08", "Boundary value analysis", f"returned {late} days after due date (fine in qepik)",
          expected, LoanPolicy().fine(day(0), day(late)))


def test_due_date():
    check("TC-07", "FR-04", "Equivalence partitioning", "loan starts 2026-03-01",
          "2026-03-15", LoanPolicy().due_date(day(0)))
