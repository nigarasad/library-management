"""Use cases of the library. One public method per operation."""
from datetime import date, timedelta

from .errors import LibraryError
from .policy import POLICIES, LoanPolicy, MemberType
from .repository import Repository
from .states import CopyStatus, check_transition


class LibraryService:
    def __init__(self, repo: Repository, policy: LoanPolicy = LoanPolicy()):
        self.repo = repo
        self.policy = policy

    # ---- catalogue and members -------------------------------------
    def add_book(self, isbn: str, title: str, author: str, copies: int = 1) -> list[int]:
        isbn, title, author = isbn.strip(), title.strip(), author.strip()
        if not (isbn and title and author):
            raise LibraryError("ISBN, title and author are required")
        if self.repo.one("SELECT 1 FROM book WHERE isbn = ?", isbn):
            raise LibraryError("this ISBN already exists; use add-copy")
        if copies < 1:
            raise LibraryError("at least one copy is required")
        with self.repo.transaction():
            self.repo.run("INSERT INTO book VALUES (?, ?, ?)", isbn, title, author)
            return [self._new_copy(isbn) for _ in range(copies)]

    def add_copy(self, isbn: str, today: date) -> int:
        self.expire_holds(today)
        self._book(isbn)
        with self.repo.transaction():
            copy_id = self._new_copy(isbn)
            self._offer_to_queue(copy_id, today)
            return copy_id

    def register_member(self, name: str, email: str, type: str = "STANDARD") -> int:
        name, email = name.strip(), email.strip()
        member_type = self._member_type(type)
        if not name or "@" not in email:
            raise LibraryError("a name and a valid e-mail are required")
        if self.repo.one("SELECT 1 FROM member WHERE email = ?", email):
            raise LibraryError("this e-mail is already registered")
        with self.repo.transaction():
            return self.repo.run("INSERT INTO member(name, email, type) VALUES (?, ?, ?)",
                                 name, email, member_type.value)

    def set_member_type(self, member_id: int, type: str) -> None:
        member_type = self._member_type(type)
        self._member(member_id)
        with self.repo.transaction():
            self.repo.run("UPDATE member SET type = ? WHERE id = ?", member_type.value, member_id)

    def search(self, text: str) -> list[dict]:
        escaped = text.strip().replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
        like = f"%{escaped.casefold()}%"
        rows = self.repo.all(
            "SELECT b.isbn, b.title, b.author,"
            " COALESCE(SUM(c.status = 'AVAILABLE'), 0) AS available,"
            " COALESCE(SUM(c.status <> 'WITHDRAWN'), 0) AS total"
            " FROM book b LEFT JOIN copy c ON c.isbn = b.isbn"
            " WHERE fold(b.title) LIKE ? ESCAPE '\\' OR fold(b.author) LIKE ? ESCAPE '\\'"
            " OR fold(b.isbn) LIKE ? ESCAPE '\\'"
            " GROUP BY b.isbn ORDER BY b.title",
            like, like, like)
        return [dict(r) for r in rows]

    # ---- circulation ------------------------------------------------
    def borrow(self, member_id: int, copy_id: int, today: date) -> date:
        self.expire_holds(today)
        self._member(member_id)
        copy = self._copy(copy_id)
        self._check_not_blocked(member_id)
        open_loans = self.repo.one(
            "SELECT COUNT(*) FROM loan WHERE member_id = ? AND returned_on IS NULL", member_id)[0]
        limit = self._policy_for(member_id).max_loans
        if open_loans >= limit:
            raise LibraryError(f"loan limit of {limit} reached")
        if copy["status"] not in (CopyStatus.AVAILABLE, CopyStatus.ON_HOLD):
            raise LibraryError(f"this copy is not available ({copy['status']})")
        hold = self.repo.one(
            "SELECT * FROM reservation WHERE copy_id = ? AND status = 'READY'", copy_id)
        if copy["status"] == CopyStatus.ON_HOLD and (not hold or hold["member_id"] != member_id):
            raise LibraryError("this copy is on hold for another member")
        # A READY hold on another copy of the same title is satisfied by this loan.
        other = self.repo.one(
            "SELECT * FROM reservation WHERE member_id = ? AND isbn = ? AND status = 'READY'",
            member_id, copy["isbn"])
        due = self.policy.due_date(today)
        with self.repo.transaction():
            self._set_status(copy_id, CopyStatus.ON_LOAN)
            self.repo.run(
                "INSERT INTO loan(copy_id, member_id, loaned_on, due_on) VALUES (?, ?, ?, ?)",
                copy_id, member_id, today.isoformat(), due.isoformat())
            if other:
                self.repo.run("UPDATE reservation SET status = 'FULFILLED' WHERE id = ?",
                              other["id"])
                if other["copy_id"] != copy_id:
                    self._set_status(other["copy_id"], CopyStatus.AVAILABLE)
                    self._offer_to_queue(other["copy_id"], today)
        return due

    def return_copy(self, copy_id: int, today: date) -> int:
        """Close the loan and return the fine charged, in qepik."""
        self.expire_holds(today)
        loan = self._open_loan(copy_id)
        with self.repo.transaction():
            fine = self._close_loan(loan, today)
            self._set_status(copy_id, CopyStatus.AVAILABLE)
            self._offer_to_queue(copy_id, today)
        return fine

    def renew(self, copy_id: int, today: date) -> date:
        self.expire_holds(today)
        loan = self._open_loan(copy_id)
        self._check_not_blocked(loan["member_id"])
        due = date.fromisoformat(loan["due_on"])
        if today > due:
            raise LibraryError("an overdue loan cannot be renewed")
        if loan["renewals"] >= self.policy.max_renewals:
            raise LibraryError("renewal limit reached")
        isbn = self._copy(copy_id)["isbn"]
        if self.repo.one("SELECT 1 FROM reservation WHERE isbn = ? AND status = 'WAITING'", isbn):
            raise LibraryError("another member has reserved this title")
        new_due = self.policy.due_date(due)
        with self.repo.transaction():
            self.repo.run("UPDATE loan SET due_on = ?, renewals = renewals + 1 WHERE id = ?",
                          new_due.isoformat(), loan["id"])
        return new_due

    # ---- reservations -----------------------------------------------
    def reserve(self, member_id: int, isbn: str, today: date) -> int:
        """Join the queue and return the position in it."""
        self.expire_holds(today)
        self._member(member_id)
        self._book(isbn)
        if self.repo.one("SELECT 1 FROM copy WHERE isbn = ? AND status = 'AVAILABLE'", isbn):
            raise LibraryError("a copy is available; borrow it instead")
        if not self.repo.one(
                "SELECT 1 FROM copy WHERE isbn = ? AND status IN ('ON_LOAN','ON_HOLD')", isbn):
            raise LibraryError("the library has no copy of this title in circulation")
        if self.repo.one(
                "SELECT 1 FROM reservation WHERE member_id = ? AND isbn = ?"
                " AND status IN ('WAITING','READY')", member_id, isbn):
            raise LibraryError("this member has already reserved the title")
        if self.repo.one(
                "SELECT 1 FROM loan l JOIN copy c ON c.id = l.copy_id"
                " WHERE l.member_id = ? AND c.isbn = ? AND l.returned_on IS NULL", member_id, isbn):
            raise LibraryError("this member already has a copy on loan")
        with self.repo.transaction():
            self.repo.run(
                "INSERT INTO reservation(isbn, member_id, status) VALUES (?, ?, 'WAITING')",
                isbn, member_id)
        return self.repo.one(
            "SELECT COUNT(*) FROM reservation WHERE isbn = ? AND status = 'WAITING'", isbn)[0]

    def cancel_reservation(self, member_id: int, isbn: str, today: date) -> None:
        self.expire_holds(today)
        res = self.repo.one(
            "SELECT * FROM reservation WHERE member_id = ? AND isbn = ?"
            " AND status IN ('WAITING','READY')", member_id, isbn)
        if not res:
            raise LibraryError("no active reservation found")
        with self.repo.transaction():
            self._end_reservation(res, "CANCELLED", today)

    def expire_holds(self, today: date) -> int:
        expired = self.repo.all(
            "SELECT * FROM reservation WHERE status = 'READY' AND expires_on < ?",
            today.isoformat())
        with self.repo.transaction():
            for res in expired:
                self._end_reservation(res, "EXPIRED", today)
        return len(expired)

    # ---- fines, losses, reports -------------------------------------
    def balance(self, member_id: int) -> int:
        self._member(member_id)
        return self.repo.one(
            "SELECT COALESCE(SUM(amount), 0) FROM fine_entry WHERE member_id = ?", member_id)[0]

    def pay_fine(self, member_id: int, amount: int, today: date) -> int:
        owed = self.balance(member_id)
        if amount <= 0 or amount > owed:
            raise LibraryError("payment must be more than 0 and not more than is owed")
        with self.repo.transaction():
            self.repo.run("INSERT INTO fine_entry(member_id, amount, created_on) VALUES (?, ?, ?)",
                          member_id, -amount, today.isoformat())
        return owed - amount

    def mark_lost(self, copy_id: int, today: date) -> None:
        self.expire_holds(today)
        copy = self._copy(copy_id)
        with self.repo.transaction():
            if copy["status"] == CopyStatus.ON_LOAN:
                self._close_loan(self._open_loan(copy_id), today)
            # A member waiting to collect this copy goes back to the queue.
            self.repo.run(
                "UPDATE reservation SET status = 'WAITING', copy_id = NULL, expires_on = NULL"
                " WHERE copy_id = ? AND status = 'READY'", copy_id)
            self._set_status(copy_id, CopyStatus.LOST)

    def mark_found(self, copy_id: int, today: date) -> None:
        self.expire_holds(today)
        if self._copy(copy_id)["status"] != CopyStatus.LOST:
            raise LibraryError("this copy is not marked as lost")
        with self.repo.transaction():
            self._set_status(copy_id, CopyStatus.AVAILABLE)
            self._offer_to_queue(copy_id, today)

    def withdraw(self, copy_id: int, today: date) -> None:
        self.expire_holds(today)
        self._copy(copy_id)
        with self.repo.transaction():
            self._set_status(copy_id, CopyStatus.WITHDRAWN)

    def overdue(self, today: date) -> list[dict]:
        rows = self.repo.all(
            "SELECT m.id AS member_id, m.name, b.title, l.copy_id, l.due_on FROM loan l"
            " JOIN member m ON m.id = l.member_id JOIN copy c ON c.id = l.copy_id"
            " JOIN book b ON b.isbn = c.isbn"
            " WHERE l.returned_on IS NULL AND l.due_on < ? ORDER BY l.due_on",
            today.isoformat())
        return [dict(r) | {"days_late": (today - date.fromisoformat(r["due_on"])).days}
                for r in rows]

    # ---- helpers ----------------------------------------------------
    def _policy_for(self, member_id: int) -> LoanPolicy:
        return POLICIES[MemberType(self._member(member_id)["type"])]

    def _member_type(self, text: str) -> MemberType:
        try:
            return MemberType(text.strip().upper())
        except ValueError:
            raise LibraryError("member type must be STANDARD or STUDENT") from None

    def _member(self, member_id: int):
        row = self.repo.one("SELECT * FROM member WHERE id = ?", member_id)
        if not row:
            raise LibraryError("member not found")
        return row

    def _book(self, isbn: str):
        row = self.repo.one("SELECT * FROM book WHERE isbn = ?", isbn)
        if not row:
            raise LibraryError("title not found")
        return row

    def _copy(self, copy_id: int):
        row = self.repo.one("SELECT * FROM copy WHERE id = ?", copy_id)
        if not row:
            raise LibraryError("copy not found")
        return row

    def _open_loan(self, copy_id: int):
        self._copy(copy_id)
        row = self.repo.one(
            "SELECT * FROM loan WHERE copy_id = ? AND returned_on IS NULL", copy_id)
        if not row:
            raise LibraryError("this copy is not on loan")
        return row

    def _new_copy(self, isbn: str) -> int:
        return self.repo.run("INSERT INTO copy(isbn, status) VALUES (?, 'AVAILABLE')", isbn)

    def _set_status(self, copy_id: int, new: CopyStatus) -> None:
        check_transition(CopyStatus(self._copy(copy_id)["status"]), new)
        self.repo.run("UPDATE copy SET status = ? WHERE id = ?", new.value, copy_id)

    def _check_not_blocked(self, member_id: int) -> None:
        if self.balance(member_id) >= self.policy.block_at_fine:
            raise LibraryError("unpaid fines must be paid first")

    def _close_loan(self, loan, today: date) -> int:
        if today < date.fromisoformat(loan["loaned_on"]):
            raise LibraryError("the date is before the loan date")
        policy = self._policy_for(loan["member_id"])
        fine = policy.fine(date.fromisoformat(loan["due_on"]), today)
        self.repo.run("UPDATE loan SET returned_on = ? WHERE id = ?", today.isoformat(), loan["id"])
        if fine:
            self.repo.run(
                "INSERT INTO fine_entry(member_id, loan_id, amount, created_on) VALUES (?, ?, ?, ?)",
                loan["member_id"], loan["id"], fine, today.isoformat())
        return fine

    def _offer_to_queue(self, copy_id: int, today: date) -> None:
        """Hold a free copy for the first waiting member, if there is one."""
        isbn = self._copy(copy_id)["isbn"]
        first = self.repo.one(
            "SELECT * FROM reservation WHERE isbn = ? AND status = 'WAITING' ORDER BY id LIMIT 1",
            isbn)
        if first:
            expires = today + timedelta(days=self.policy.hold_days)
            self._set_status(copy_id, CopyStatus.ON_HOLD)
            self.repo.run(
                "UPDATE reservation SET status = 'READY', copy_id = ?, expires_on = ? WHERE id = ?",
                copy_id, expires.isoformat(), first["id"])

    def _end_reservation(self, res, status: str, today: date) -> None:
        self.repo.run("UPDATE reservation SET status = ? WHERE id = ?", status, res["id"])
        if res["status"] == "READY":
            self._set_status(res["copy_id"], CopyStatus.AVAILABLE)
            self._offer_to_queue(res["copy_id"], today)
