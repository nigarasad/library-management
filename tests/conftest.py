import json
from pathlib import Path

import pytest

from helpers import RESULTS
from library.repository import Repository
from library.service import LibraryService


@pytest.fixture
def lib():
    repo = Repository()
    yield LibraryService(repo)
    repo.close()


@pytest.fixture
def shelf(lib):
    """One title with one copy (copy 1) and members 1, 2, 3."""
    lib.add_book("111", "Dune", "Herbert")
    for name in ("Aysel", "Babek", "Ceyla"):
        lib.register_member(name, f"{name.lower()}@example.com")
    return lib


def pytest_sessionfinish(session):
    Path("results.json").write_text(json.dumps(RESULTS, indent=1))
