"""CR-01: member types."""
import sqlite3

import pytest

from helpers import check, day, outcome
from library.cli import main
from library.repository import Repository


@pytest.mark.parametrize("tc,held,expected", [
    ("TC-61", 4, "2026-03-15"), ("TC-62", 5, "rejected: loan limit of 5 reached"),
])
def test_student_limit(lib, tc, held, expected):
    lib.register_member("S", "s@example.com", "student")
    ids = lib.add_book("111", "Dune", "Herbert", 6)
    for copy_id in ids[:held]:
        lib.borrow(1, copy_id, day(0))
    check(tc, "FR-22", "Boundary value analysis", f"student has {held} loans, borrows one more",
          expected, outcome(lambda: lib.borrow(1, ids[-1], day(0))))


@pytest.mark.parametrize("tc,type_,expected", [("TC-63", "STUDENT", 30), ("TC-64", "STANDARD", 60)])
def test_fine_by_type(shelf, tc, type_, expected):
    shelf.set_member_type(1, type_)
    shelf.borrow(1, 1, day(0))
    check(tc, "FR-22", "Decision table", f"{type_}, 3 days late (qepik)", expected,
          shelf.return_copy(1, day(17)))


def test_types(shelf):
    check("TC-65", "FR-21", "Equivalence partitioning", "register without a type", "STANDARD",
          shelf.repo.one("SELECT type FROM member WHERE id = 1")[0])
    check("TC-66", "FR-23", "Equivalence partitioning", "change type to 'vip'",
          "rejected: member type must be STANDARD or STUDENT",
          outcome(lambda: shelf.set_member_type(1, "vip")))


def test_old_database_is_migrated(tmp_path):
    path = tmp_path / "old.db"
    old = sqlite3.connect(path)
    old.execute("CREATE TABLE member (id INTEGER PRIMARY KEY, name TEXT NOT NULL,"
                " email TEXT NOT NULL UNIQUE COLLATE NOCASE)")
    old.execute("INSERT INTO member(name, email) VALUES ('A', 'a@example.com')")
    old.commit()
    old.close()
    repo = Repository(str(path))
    check("TC-67", "FR-21", "Use-case testing", "open a v1.0 database", "STANDARD",
          repo.one("SELECT type FROM member")[0])
    repo.close()


def test_cli_set_type(tmp_path, capsys):
    db = str(tmp_path / "t.db")
    main(["--db", db, "add-member", "A", "a@example.com"])
    capsys.readouterr()
    main(["--db", db, "set-type", "1", "student"])
    check("TC-68", "FR-23", "Use-case testing", "set-type from the command line",
          "Member type changed", capsys.readouterr().out.strip())
