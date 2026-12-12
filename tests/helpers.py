"""Shared test data and the recorder that builds the test report."""
from datetime import date, timedelta

from library.errors import LibraryError

D = date(2026, 3, 1)
RESULTS: list[dict] = []


def day(n: int) -> date:
    return D + timedelta(days=n)


def outcome(action) -> str:
    """Run an operation and describe what happened as text."""
    try:
        value = action()
    except LibraryError as error:
        return f"rejected: {error}"
    return "accepted" if value is None else str(value)


def check(tc: str, req: str, technique: str, given: str, expected, actual) -> None:
    passed = str(expected) == str(actual)
    RESULTS.append(dict(tc=tc, req=req, technique=technique, input=given,
                        expected=str(expected), actual=str(actual), passed=passed))
    assert str(actual) == str(expected), f"{tc}: expected {expected!r}, got {actual!r}"
