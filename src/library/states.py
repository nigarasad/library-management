"""State machine of a physical book copy."""
from enum import Enum

from .errors import LibraryError


class CopyStatus(str, Enum):
    AVAILABLE = "AVAILABLE"
    ON_LOAN = "ON_LOAN"
    ON_HOLD = "ON_HOLD"
    LOST = "LOST"
    WITHDRAWN = "WITHDRAWN"


S = CopyStatus
TRANSITIONS = {
    S.AVAILABLE: {S.ON_LOAN, S.ON_HOLD, S.LOST, S.WITHDRAWN},
    S.ON_LOAN: {S.AVAILABLE, S.ON_HOLD, S.LOST},
    S.ON_HOLD: {S.ON_LOAN, S.AVAILABLE, S.ON_HOLD},
    S.LOST: {S.AVAILABLE, S.ON_HOLD, S.WITHDRAWN},
    S.WITHDRAWN: set(),
}


def check_transition(old: CopyStatus, new: CopyStatus) -> None:
    if new not in TRANSITIONS[old]:
        raise LibraryError(f"a copy cannot go from {old.value} to {new.value}")
