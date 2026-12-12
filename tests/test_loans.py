"""Integration tests: service + repository + database."""
import pytest

from helpers import check, day, outcome


def status(lib, copy_id=1):
    return lib.repo.one("SELECT status FROM copy WHERE id = ?", copy_id)[0]


def test_add_book(lib):
    ids = lib.add_book("111", "Dune", "Herbert", 2)
    check("TC-13", "FR-01", "Use-case testing", "add new ISBN with 2 copies", "[1, 2]", ids)
    check("TC-14", "FR-01", "Equivalence partitioning", "add the same ISBN again",
          "rejected: this ISBN already exists; use add-copy",
          outcome(lambda: lib.add_book("111", "Dune", "Herbert")))


@pytest.mark.parametrize("tc,email,expected", [
    ("TC-15", "new@example.com", "4"),
    ("TC-16", "AYSEL@example.com", "rejected: this e-mail is already registered"),
    ("TC-17", "not-an-address", "rejected: a name and a valid e-mail are required"),
])
def test_register(shelf, tc, email, expected):
    check(tc, "FR-02", "Equivalence partitioning", f"e-mail {email}", expected,
          outcome(lambda: shelf.register_member("New", email)))


def test_search(shelf):
    shelf.add_copy("111", day(0))
    shelf.borrow(1, 1, day(0))
    row = shelf.search("dun")[0]
    check("TC-18", "FR-03", "Use-case testing", "search 'dun', 1 of 2 copies on loan",
          "1/2", f"{row['available']}/{row['total']}")


@pytest.mark.parametrize("tc,text", [("TC-19", "' OR 1=1 --"), ("TC-20", "%"), ("TC-21", "_")])
def test_search_is_plain_text(shelf, tc, text):
    check(tc, "NFR-03", "Equivalence partitioning", f"search {text!r}", 0, len(shelf.search(text)))


@pytest.mark.parametrize("tc,held,expected", [
    ("TC-22", 2, "2026-03-15"),
    ("TC-23", 3, "rejected: loan limit of 3 reached"),
])
def test_loan_limit(shelf, tc, held, expected):
    ids = shelf.add_book("222", "Emma", "Austen", held)
    for copy_id in ids:
        shelf.borrow(1, copy_id, day(0))
    check(tc, "FR-05", "Boundary value analysis", f"member has {held} loans, borrows one more",
          expected, outcome(lambda: shelf.borrow(1, 1, day(0))))


@pytest.mark.parametrize("tc,days_late,expected", [
    ("TC-24", 24, "2026-04-18"),                                  # owes 4.80
    ("TC-25", 25, "rejected: unpaid fines must be paid first"),   # owes 5.00
])
def test_fine_block(shelf, tc, days_late, expected):
    shelf.borrow(1, 1, day(0))
    back = day(14 + days_late)
    shelf.return_copy(1, back)
    check(tc, "FR-06", "Boundary value analysis", f"owes {days_late * 20} qepik, borrows",
          expected, outcome(lambda: shelf.borrow(1, 1, day(34 if days_late == 24 else 39))))


def test_return(shelf):
    shelf.borrow(1, 1, day(0))
    check("TC-26", "FR-07", "Use-case testing", "return 3 days late (fine in qepik)", 60,
          shelf.return_copy(1, day(17)))
    check("TC-27", "FR-07", "State transition testing", "return the same copy again",
          "rejected: this copy is not on loan", outcome(lambda: shelf.return_copy(1, day(17))))


# Decision table for renewal: overdue? limit reached? someone waiting?
@pytest.mark.parametrize("tc,overdue,used,waiting,expected", [
    ("TC-28", False, 0, False, "2026-03-29"),
    ("TC-29", True, 0, False, "rejected: an overdue loan cannot be renewed"),
    ("TC-30", False, 2, False, "rejected: renewal limit reached"),
    ("TC-31", False, 0, True, "rejected: another member has reserved this title"),
])
def test_renew(shelf, tc, overdue, used, waiting, expected):
    shelf.borrow(1, 1, day(0))
    for _ in range(used):
        shelf.renew(1, day(1))
    if waiting:
        shelf.reserve(2, "111", day(1))
    check(tc, "FR-10" if (overdue or waiting) else "FR-09", "Decision table",
          f"overdue={overdue}, renewals used={used}, reserved={waiting}",
          expected, outcome(lambda: shelf.renew(1, day(15 if overdue else 2))))


@pytest.mark.parametrize("tc,amount,expected", [
    ("TC-32", 0, "rejected: payment must be more than 0 and not more than is owed"),
    ("TC-33", 1, "199"), ("TC-34", 200, "0"),
    ("TC-35", 201, "rejected: payment must be more than 0 and not more than is owed"),
])
def test_payment(shelf, tc, amount, expected):
    shelf.borrow(1, 1, day(0))
    shelf.return_copy(1, day(24))
    check(tc, "FR-15", "Boundary value analysis", f"owes 200, pays {amount} (qepik)",
          expected, outcome(lambda: shelf.pay_fine(1, amount, day(24))))


def test_queue(shelf):
    check("TC-36", "FR-11", "Equivalence partitioning", "reserve while a copy is available",
          "rejected: a copy is available; borrow it instead",
          outcome(lambda: shelf.reserve(2, "111", day(0))))
    shelf.borrow(1, 1, day(0))
    check("TC-37", "FR-11", "Use-case testing", "B then C reserve (queue positions)", "1,2",
          f"{shelf.reserve(2, '111', day(1))},{shelf.reserve(3, '111', day(1))}")
    shelf.return_copy(1, day(2))
    check("TC-38", "FR-12", "State transition testing", "copy returned with a queue",
          "ON_HOLD", status(shelf))
    check("TC-39", "FR-12", "Use-case testing", "second in queue tries to borrow",
          "rejected: this copy is on hold for another member",
          outcome(lambda: shelf.borrow(3, 1, day(2))))
    check("TC-40", "FR-12", "Use-case testing", "first in queue borrows", "2026-03-17",
          outcome(lambda: shelf.borrow(2, 1, day(2))))


def test_own_loan_cannot_be_reserved(shelf):
    shelf.borrow(1, 1, day(0))
    check("TC-41", "FR-11", "Equivalence partitioning", "borrower reserves the title they hold",
          "rejected: this member already has a copy on loan",
          outcome(lambda: shelf.reserve(1, "111", day(1))))


def test_borrowing_another_copy_releases_hold(shelf):
    shelf.borrow(1, 1, day(0))
    shelf.reserve(2, "111", day(0))
    shelf.return_copy(1, day(1))          # copy 1 is held for member 2
    shelf.add_copy("111", day(1))         # copy 2 is free
    shelf.borrow(2, 2, day(1))
    check("TC-42", "FR-12", "State transition testing",
          "holder borrows a different copy of the title; state of held copy",
          "AVAILABLE", status(shelf, 1))


@pytest.mark.parametrize("tc,when,expected", [("TC-43", 4, "ON_HOLD"), ("TC-44", 5, "AVAILABLE")])
def test_hold_expiry(shelf, tc, when, expected):
    shelf.borrow(1, 1, day(0))
    shelf.reserve(2, "111", day(0))
    shelf.return_copy(1, day(1))          # may be collected until day 4
    shelf.expire_holds(day(when))
    check(tc, "FR-13", "Boundary value analysis", f"hold made day 1, checked day {when}",
          expected, status(shelf))


def test_cancel(shelf):
    shelf.borrow(1, 1, day(0))
    shelf.reserve(2, "111", day(0))
    shelf.reserve(3, "111", day(0))
    shelf.return_copy(1, day(1))
    shelf.cancel_reservation(2, "111", day(1))
    holder = shelf.repo.one("SELECT member_id FROM reservation WHERE status = 'READY'")[0]
    check("TC-45", "FR-14", "Use-case testing", "first holder cancels; new holder", 3, holder)


def test_overdue(shelf):
    shelf.borrow(1, 1, day(0))
    rows = shelf.overdue(day(16))
    check("TC-46", "FR-16", "Use-case testing", "report 2 days after due date", "1:2",
          f"{rows[0]['member_id']}:{rows[0]['days_late']}")
    check("TC-47", "NFR-05", "Equivalence partitioning", "e-mail present in report rows",
          False, any("@" in str(v) for r in rows for v in r.values()))


def test_lost_found_withdraw(shelf):
    shelf.borrow(1, 1, day(0))
    shelf.mark_lost(1, day(15))
    check("TC-48", "FR-17", "State transition testing", "copy on loan marked lost, fine", "LOST 20",
          f"{status(shelf)} {shelf.balance(1)}")
    shelf.mark_found(1, day(16))
    check("TC-49", "FR-17", "State transition testing", "lost copy found", "AVAILABLE", status(shelf))
    shelf.withdraw(1, day(16))
    check("TC-50", "FR-18", "State transition testing", "available copy withdrawn", "WITHDRAWN",
          status(shelf))


def test_rejected_operation_changes_nothing(shelf):
    before = list(shelf.repo.db.iterdump())
    outcome(lambda: shelf.borrow(99, 1, day(0)))
    outcome(lambda: shelf.withdraw(99, day(0)))
    check("TC-51", "NFR-02", "Equivalence partitioning", "database compared after rejected commands",
          True, before == list(shelf.repo.db.iterdump()))


def test_expired_hold_processed_before_withdraw(shelf):
    shelf.borrow(1, 1, day(0))
    shelf.reserve(2, "111", day(0))
    shelf.return_copy(1, day(1))
    check("TC-58", "FR-13", "State transition testing", "withdraw on day 10, hold expired on day 4",
          "accepted", outcome(lambda: shelf.withdraw(1, day(10))))


def test_borrow_message_for_copy_on_loan(shelf):
    shelf.borrow(1, 1, day(0))
    check("TC-59", "NFR-04", "Equivalence partitioning", "borrow a copy that is already on loan",
          "rejected: this copy is not available (ON_LOAN)",
          outcome(lambda: shelf.borrow(2, 1, day(0))))


def test_reserve_title_with_no_usable_copy(shelf):
    shelf.withdraw(1, day(0))
    check("TC-60", "FR-11", "Equivalence partitioning", "reserve title whose only copy is withdrawn",
          "rejected: the library has no copy of this title in circulation",
          outcome(lambda: shelf.reserve(2, "111", day(0))))


def test_held_copy_can_be_reported_lost(shelf):
    shelf.borrow(1, 1, day(0))
    shelf.reserve(2, "111", day(0))
    shelf.return_copy(1, day(1))
    result = outcome(lambda: shelf.mark_lost(1, day(2)))
    waiting = shelf.repo.one("SELECT status FROM reservation WHERE member_id = 2")[0]
    check("TC-69", "FR-17", "State transition testing", "held copy marked lost; reservation status",
          "accepted WAITING", f"{result} {waiting}")


def test_search_non_english_letters(lib):
    lib.add_book("1", "Əli və Nino", "Qurban Səid")
    check("TC-70", "FR-03", "Equivalence partitioning", "search 'əli' for title 'Əli və Nino'",
          1, len(lib.search("əli")))
