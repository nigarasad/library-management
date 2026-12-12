"""Command-line interface. Parses input, calls the service, prints results."""
import argparse
import sqlite3
import sys
from datetime import date
from decimal import Decimal, InvalidOperation

from .errors import LibraryError
from .repository import Repository
from .service import LibraryService


def money(qepik: int) -> str:
    return f"{qepik / 100:.2f} AZN"


def to_qepik(text: str) -> int:
    try:
        value = Decimal(text) * 100
        if value != value.to_integral_value():
            raise LibraryError("an amount can have at most 2 decimal places")
        return int(value)
    except (InvalidOperation, ValueError, OverflowError):
        raise LibraryError(f"not a valid amount: {text}") from None


class Parser(argparse.ArgumentParser):
    """Report bad input like every other rejected command."""

    def error(self, message):
        self.exit(1, f"Error: {message}\n")


def build_parser() -> argparse.ArgumentParser:
    p = Parser(prog="library")
    p.add_argument("--db", default="library.db", help="database file")
    p.add_argument("--date", type=date.fromisoformat, help="pretend today is YYYY-MM-DD")
    sub = p.add_subparsers(dest="command", required=True)

    def cmd(name, *args):
        c = sub.add_parser(name)
        for arg, kind in args:
            c.add_argument(arg, type=kind)
        return c

    cmd("add-book", ("isbn", str), ("title", str), ("author", str)).add_argument(
        "--copies", type=int, default=1)
    cmd("add-copy", ("isbn", str))
    cmd("add-member", ("name", str), ("email", str)).add_argument("--type", default="STANDARD")
    cmd("set-type", ("member_id", int), ("type", str))
    cmd("search", ("text", str))
    cmd("borrow", ("member_id", int), ("copy_id", int))
    for name in ("return", "renew", "lost", "found", "withdraw"):
        cmd(name, ("copy_id", int))
    cmd("reserve", ("member_id", int), ("isbn", str))
    cmd("cancel", ("member_id", int), ("isbn", str))
    cmd("balance", ("member_id", int))
    cmd("pay", ("member_id", int), ("amount", str))
    cmd("overdue")
    return p


def execute(lib: LibraryService, a: argparse.Namespace, today: date) -> str:
    c = a.command
    if c == "add-book":
        ids = lib.add_book(a.isbn, a.title, a.author, a.copies)
        return f"Added. Copy numbers: {', '.join(map(str, ids))}"
    if c == "add-copy":
        return f"Added copy {lib.add_copy(a.isbn, today)}"
    if c == "add-member":
        return f"Member number: {lib.register_member(a.name, a.email, a.type)}"
    if c == "set-type":
        lib.set_member_type(a.member_id, a.type)
        return "Member type changed"
    if c == "search":
        lib.expire_holds(today)
        rows = lib.search(a.text)
        return "\n".join(
            f"{r['isbn']} | {r['title']} | {r['author']} | {r['available']} of {r['total']} available"
            for r in rows) or "No titles found"
    if c == "borrow":
        return f"Due on {lib.borrow(a.member_id, a.copy_id, today)}"
    if c == "return":
        return f"Returned. Fine: {money(lib.return_copy(a.copy_id, today))}"
    if c == "renew":
        return f"Renewed. Due on {lib.renew(a.copy_id, today)}"
    if c == "reserve":
        return f"Reserved. Queue position: {lib.reserve(a.member_id, a.isbn, today)}"
    if c == "cancel":
        lib.cancel_reservation(a.member_id, a.isbn, today)
        return "Reservation cancelled"
    if c == "balance":
        lib.expire_holds(today)
        return f"Owes {money(lib.balance(a.member_id))}"
    if c == "pay":
        return f"Paid. Still owes {money(lib.pay_fine(a.member_id, to_qepik(a.amount), today))}"
    if c == "lost":
        lib.mark_lost(a.copy_id, today)
        return "Marked as lost"
    if c == "found":
        lib.mark_found(a.copy_id, today)
        return "Marked as found"
    if c == "withdraw":
        lib.withdraw(a.copy_id, today)
        return "Withdrawn"
    lib.expire_holds(today)
    rows = lib.overdue(today)
    return "\n".join(
        f"member {r['member_id']} {r['name']} | {r['title']} (copy {r['copy_id']})"
        f" | {r['days_late']} days late" for r in rows) or "Nothing is overdue"


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    repo = None
    try:
        repo = Repository(args.db)
        print(execute(LibraryService(repo), args, args.date or date.today()))
        return 0
    except (LibraryError, sqlite3.Error, OverflowError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    finally:
        if repo:
            repo.close()


if __name__ == "__main__":
    sys.exit(main())
