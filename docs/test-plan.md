## Strategy
| Level | What is tested | Files |
|---|---|---|
| Unit | Lending rules and state transitions, no database | `test_policy.py`, `test_states.py` |
| Integration | LibraryService with a real in-memory SQLite database | `test_loans.py`, `test_cr01.py` |
| System | The command-line program from input to output | `test_system.py`, `test_cr01.py` |

**Techniques:** equivalence partitioning, boundary value analysis (fines, loan limit, payments, hold expiry), decision table (renewal, fine by member type), state transition testing (copy status) and use-case-based testing.

**Tools:** pytest, pytest-cov, GitHub Actions workflow. **Run:** `python scripts/run_tests.py`.

**Dates** are passed in by the tests, so results do not depend on the day they run.

**Entry criteria:** requirements written; code imports without errors.

**Exit criteria:** every Must requirement has a passing test; no open high-severity defect; coverage at least 85%.
