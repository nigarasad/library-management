"""System tests through the command line."""
import os
import subprocess
import sys
import time
from pathlib import Path

import pytest

from helpers import check
from library.cli import main

SRC = str(Path(__file__).parents[1] / "src")


def run(db, *args):
    env = os.environ | {"PYTHONPATH": SRC}
    return subprocess.run([sys.executable, "-m", "library", "--db", str(db), *args],
                          capture_output=True, text=True, env=env)


def test_full_journey(tmp_path, capsys):
    db = str(tmp_path / "t.db")
    for args in (["add-book", "111", "Dune", "Herbert"], ["add-member", "Aysel", "a@example.com"],
                 ["add-member", "Babek", "b@example.com"], ["search", "Dune"],
                 ["--date", "2026-03-01", "borrow", "1", "1"],
                 ["--date", "2026-03-02", "renew", "1"],
                 ["--date", "2026-03-03", "reserve", "2", "111"],
                 ["--date", "2026-03-04", "cancel", "2", "111"],
                 ["--date", "2026-03-31", "overdue"], ["--date", "2026-03-31", "return", "1"],
                 ["balance", "1"], ["pay", "1", "0.40"], ["add-copy", "111"],
                 ["lost", "2"], ["found", "2"], ["withdraw", "2"]):
        assert main(["--db", db, *args]) == 0, args
    capsys.readouterr()
    main(["--db", db, "balance", "1"])
    check("TC-52", "FR-15", "Use-case testing", "full journey, final balance", "Owes 0.00 AZN",
          capsys.readouterr().out.strip())


@pytest.mark.parametrize("tc,args", [
    ("TC-53", ["borrow", "9", "9"]),
    ("TC-54", ["--date", "31-03-2026", "overdue"]),
    ("TC-55", ["borrow", "abc", "1"]),
    ("TC-56", ["pay", "1", "ten"]),
])
def test_errors_are_one_line(tmp_path, tc, args):
    r = run(tmp_path / "t.db", *args)
    lines = r.stderr.strip().splitlines()
    check(tc, "NFR-04", "Equivalence partitioning", " ".join(args), "exit 1, 1 line, Error:",
          f"exit {r.returncode}, {len(lines)} line, {lines[0].split()[0]}")


def test_search_speed(lib):
    with lib.repo.transaction():
        for i in range(10_000):
            lib.repo.run("INSERT INTO book VALUES (?, ?, 'A')", str(i), f"Title {i}")
            lib.repo.run("INSERT INTO copy(isbn, status) VALUES (?, 'AVAILABLE')", str(i))
    start = time.perf_counter()
    lib.search("Title 999")
    took = time.perf_counter() - start
    check("TC-57", "NFR-01", "Boundary value analysis", "search among 10,000 titles under 1 s",
          True, took < 1)
