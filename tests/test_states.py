"""State transition testing of a copy."""
import pytest

from helpers import check, outcome
from library.states import CopyStatus as S, check_transition


@pytest.mark.parametrize("tc,req,old,new,expected", [
    ("TC-08", "FR-04", S.AVAILABLE, S.ON_LOAN, "accepted"),
    ("TC-09", "FR-12", S.AVAILABLE, S.ON_HOLD, "accepted"),
    ("TC-10", "FR-17", S.LOST, S.AVAILABLE, "accepted"),
    ("TC-11", "FR-18", S.WITHDRAWN, S.AVAILABLE,
     "rejected: a copy cannot go from WITHDRAWN to AVAILABLE"),
    ("TC-12", "FR-18", S.ON_LOAN, S.WITHDRAWN,
     "rejected: a copy cannot go from ON_LOAN to WITHDRAWN"),
])
def test_transition(tc, req, old, new, expected):
    check(tc, req, "State transition testing", f"{old.value} -> {new.value}",
          expected, outcome(lambda: check_transition(old, new)))
