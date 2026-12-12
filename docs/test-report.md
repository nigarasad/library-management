# Test Plan and Test Report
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

## Results
**70 of 70 test cases passed.**

| ID | Req | Technique | Input | Expected | Actual | Result |
|---|---|---|---|---|---|---|
| TC-01 | FR-08 | Boundary value analysis | returned -1 days after due date (fine in qepik) | 0 | 0 | Pass |
| TC-02 | FR-08 | Boundary value analysis | returned 0 days after due date (fine in qepik) | 0 | 0 | Pass |
| TC-03 | FR-08 | Boundary value analysis | returned 1 days after due date (fine in qepik) | 20 | 20 | Pass |
| TC-04 | FR-08 | Boundary value analysis | returned 49 days after due date (fine in qepik) | 980 | 980 | Pass |
| TC-05 | FR-08 | Boundary value analysis | returned 50 days after due date (fine in qepik) | 1000 | 1000 | Pass |
| TC-06 | FR-08 | Boundary value analysis | returned 51 days after due date (fine in qepik) | 1000 | 1000 | Pass |
| TC-07 | FR-04 | Equivalence partitioning | loan starts 2026-03-01 | 2026-03-15 | 2026-03-15 | Pass |
| TC-08 | FR-04 | State transition testing | AVAILABLE -> ON_LOAN | accepted | accepted | Pass |
| TC-09 | FR-12 | State transition testing | AVAILABLE -> ON_HOLD | accepted | accepted | Pass |
| TC-10 | FR-17 | State transition testing | LOST -> AVAILABLE | accepted | accepted | Pass |
| TC-11 | FR-18 | State transition testing | WITHDRAWN -> AVAILABLE | rejected: a copy cannot go from WITHDRAWN to AVAILABLE | rejected: a copy cannot go from WITHDRAWN to AVAILABLE | Pass |
| TC-12 | FR-18 | State transition testing | ON_LOAN -> WITHDRAWN | rejected: a copy cannot go from ON_LOAN to WITHDRAWN | rejected: a copy cannot go from ON_LOAN to WITHDRAWN | Pass |
| TC-13 | FR-01 | Use-case testing | add new ISBN with 2 copies | [1, 2] | [1, 2] | Pass |
| TC-14 | FR-01 | Equivalence partitioning | add the same ISBN again | rejected: this ISBN already exists; use add-copy | rejected: this ISBN already exists; use add-copy | Pass |
| TC-15 | FR-02 | Equivalence partitioning | e-mail new@example.com | 4 | 4 | Pass |
| TC-16 | FR-02 | Equivalence partitioning | e-mail AYSEL@example.com | rejected: this e-mail is already registered | rejected: this e-mail is already registered | Pass |
| TC-17 | FR-02 | Equivalence partitioning | e-mail not-an-address | rejected: a name and a valid e-mail are required | rejected: a name and a valid e-mail are required | Pass |
| TC-18 | FR-03 | Use-case testing | search 'dun', 1 of 2 copies on loan | 1/2 | 1/2 | Pass |
| TC-19 | NFR-03 | Equivalence partitioning | search "' OR 1=1 --" | 0 | 0 | Pass |
| TC-20 | NFR-03 | Equivalence partitioning | search '%' | 0 | 0 | Pass |
| TC-21 | NFR-03 | Equivalence partitioning | search '_' | 0 | 0 | Pass |
| TC-22 | FR-05 | Boundary value analysis | member has 2 loans, borrows one more | 2026-03-15 | 2026-03-15 | Pass |
| TC-23 | FR-05 | Boundary value analysis | member has 3 loans, borrows one more | rejected: loan limit of 3 reached | rejected: loan limit of 3 reached | Pass |
| TC-24 | FR-06 | Boundary value analysis | owes 480 qepik, borrows | 2026-04-18 | 2026-04-18 | Pass |
| TC-25 | FR-06 | Boundary value analysis | owes 500 qepik, borrows | rejected: unpaid fines must be paid first | rejected: unpaid fines must be paid first | Pass |
| TC-26 | FR-07 | Use-case testing | return 3 days late (fine in qepik) | 60 | 60 | Pass |
| TC-27 | FR-07 | State transition testing | return the same copy again | rejected: this copy is not on loan | rejected: this copy is not on loan | Pass |
| TC-28 | FR-09 | Decision table | overdue=False, renewals used=0, reserved=False | 2026-03-29 | 2026-03-29 | Pass |
| TC-29 | FR-10 | Decision table | overdue=True, renewals used=0, reserved=False | rejected: an overdue loan cannot be renewed | rejected: an overdue loan cannot be renewed | Pass |
| TC-30 | FR-09 | Decision table | overdue=False, renewals used=2, reserved=False | rejected: renewal limit reached | rejected: renewal limit reached | Pass |
| TC-31 | FR-10 | Decision table | overdue=False, renewals used=0, reserved=True | rejected: another member has reserved this title | rejected: another member has reserved this title | Pass |
| TC-32 | FR-15 | Boundary value analysis | owes 200, pays 0 (qepik) | rejected: payment must be more than 0 and not more than is owed | rejected: payment must be more than 0 and not more than is owed | Pass |
| TC-33 | FR-15 | Boundary value analysis | owes 200, pays 1 (qepik) | 199 | 199 | Pass |
| TC-34 | FR-15 | Boundary value analysis | owes 200, pays 200 (qepik) | 0 | 0 | Pass |
| TC-35 | FR-15 | Boundary value analysis | owes 200, pays 201 (qepik) | rejected: payment must be more than 0 and not more than is owed | rejected: payment must be more than 0 and not more than is owed | Pass |
| TC-36 | FR-11 | Equivalence partitioning | reserve while a copy is available | rejected: a copy is available; borrow it instead | rejected: a copy is available; borrow it instead | Pass |
| TC-37 | FR-11 | Use-case testing | B then C reserve (queue positions) | 1,2 | 1,2 | Pass |
| TC-38 | FR-12 | State transition testing | copy returned with a queue | ON_HOLD | ON_HOLD | Pass |
| TC-39 | FR-12 | Use-case testing | second in queue tries to borrow | rejected: this copy is on hold for another member | rejected: this copy is on hold for another member | Pass |
| TC-40 | FR-12 | Use-case testing | first in queue borrows | 2026-03-17 | 2026-03-17 | Pass |
| TC-41 | FR-11 | Equivalence partitioning | borrower reserves the title they hold | rejected: this member already has a copy on loan | rejected: this member already has a copy on loan | Pass |
| TC-42 | FR-12 | State transition testing | holder borrows a different copy of the title; state of held copy | AVAILABLE | AVAILABLE | Pass |
| TC-43 | FR-13 | Boundary value analysis | hold made day 1, checked day 4 | ON_HOLD | ON_HOLD | Pass |
| TC-44 | FR-13 | Boundary value analysis | hold made day 1, checked day 5 | AVAILABLE | AVAILABLE | Pass |
| TC-45 | FR-14 | Use-case testing | first holder cancels; new holder | 3 | 3 | Pass |
| TC-46 | FR-16 | Use-case testing | report 2 days after due date | 1:2 | 1:2 | Pass |
| TC-47 | NFR-05 | Equivalence partitioning | e-mail present in report rows | False | False | Pass |
| TC-48 | FR-17 | State transition testing | copy on loan marked lost, fine | LOST 20 | LOST 20 | Pass |
| TC-49 | FR-17 | State transition testing | lost copy found | AVAILABLE | AVAILABLE | Pass |
| TC-50 | FR-18 | State transition testing | available copy withdrawn | WITHDRAWN | WITHDRAWN | Pass |
| TC-51 | NFR-02 | Equivalence partitioning | database compared after rejected commands | True | True | Pass |
| TC-52 | FR-15 | Use-case testing | full journey, final balance | Owes 0.00 AZN | Owes 0.00 AZN | Pass |
| TC-53 | NFR-04 | Equivalence partitioning | borrow 9 9 | exit 1, 1 line, Error: | exit 1, 1 line, Error: | Pass |
| TC-54 | NFR-04 | Equivalence partitioning | --date 31-03-2026 overdue | exit 1, 1 line, Error: | exit 1, 1 line, Error: | Pass |
| TC-55 | NFR-04 | Equivalence partitioning | borrow abc 1 | exit 1, 1 line, Error: | exit 1, 1 line, Error: | Pass |
| TC-56 | NFR-04 | Equivalence partitioning | pay 1 ten | exit 1, 1 line, Error: | exit 1, 1 line, Error: | Pass |
| TC-57 | NFR-01 | Boundary value analysis | search among 10,000 titles under 1 s | True | True | Pass |
| TC-58 | FR-13 | State transition testing | withdraw on day 10, hold expired on day 4 | accepted | accepted | Pass |
| TC-59 | NFR-04 | Equivalence partitioning | borrow a copy that is already on loan | rejected: this copy is not available (ON_LOAN) | rejected: this copy is not available (ON_LOAN) | Pass |
| TC-60 | FR-11 | Equivalence partitioning | reserve title whose only copy is withdrawn | rejected: the library has no copy of this title in circulation | rejected: the library has no copy of this title in circulation | Pass |
| TC-61 | FR-22 | Boundary value analysis | student has 4 loans, borrows one more | 2026-03-15 | 2026-03-15 | Pass |
| TC-62 | FR-22 | Boundary value analysis | student has 5 loans, borrows one more | rejected: loan limit of 5 reached | rejected: loan limit of 5 reached | Pass |
| TC-63 | FR-22 | Decision table | STUDENT, 3 days late (qepik) | 30 | 30 | Pass |
| TC-64 | FR-22 | Decision table | STANDARD, 3 days late (qepik) | 60 | 60 | Pass |
| TC-65 | FR-21 | Equivalence partitioning | register without a type | STANDARD | STANDARD | Pass |
| TC-66 | FR-23 | Equivalence partitioning | change type to 'vip' | rejected: member type must be STANDARD or STUDENT | rejected: member type must be STANDARD or STUDENT | Pass |
| TC-67 | FR-21 | Use-case testing | open a v1.0 database | STANDARD | STANDARD | Pass |
| TC-68 | FR-23 | Use-case testing | set-type from the command line | Member type changed | Member type changed | Pass |
| TC-69 | FR-17 | State transition testing | held copy marked lost; reservation status | accepted WAITING | accepted WAITING | Pass |
| TC-70 | FR-03 | Equivalence partitioning | search 'əli' for title 'Əli və Nino' | 1 | 1 | Pass |

## Code coverage
```
Name                        Stmts   Miss  Cover   Missing
---------------------------------------------------------
src/library/__init__.py         0      0   100%
src/library/__main__.py         3      3     0%   1-5
src/library/cli.py            103      8    92%   21, 23-24, 31, 120-122, 129
src/library/errors.py           1      0   100%
src/library/policy.py          21      0   100%
src/library/repository.py      25      0   100%
src/library/service.py        213      7    97%   19, 23, 144, 162, 205, 245, 275
src/library/states.py          13      0   100%
---------------------------------------------------------
TOTAL                         379     18    95%
```
Coverage shows which lines ran during the tests. It does not show that the results were checked, that all input values or orders of actions were tried, or that the requirements are right. Several defects below (for example D-05 and D-08) were in code or rules that looked covered. The uncovered lines are mostly rare error branches and `__main__.py`, which runs only in a separate process that coverage does not follow.

## Defect log
Severity: High = wrong stored data or a rule broken; Medium = wrong behaviour with a workaround; Low = message or convenience.

| ID | Description | Severity | How found | Fix (commit) |
|---|---|---|---|---|
| D-01 | `%` or `_` in a search matched every title | Medium | TC-20, TC-21 | Escape wildcards (`58b1a75`) |
| D-02 | A member could reserve a title they already had on loan, blocking their own renewal | Medium | TC-41 | Check open loans (`a86ee02`) |
| D-03 | Borrowing another copy left the first one held for the same member | High | TC-42 | Release the held copy (`c69c50a`) |
| D-04 | Bad command input printed usage text and exit code 2 (breaks NFR-04) | Low | TC-54, TC-55 | Own parser error method (`ba78b3d`) |
| D-05 | Some commands ignored expired holds, so a free copy could not be withdrawn | Medium | Code review, TC-58 | Expire holds first (`974a6d7`) |
| D-06 | Borrowing an unavailable copy showed an internal state message | Low | Code review, TC-59 | Clear message (`4b9f932`) |
| D-07 | A title with no copy in circulation could be reserved | Medium | Code review, TC-60 | Reject (`4d04a6c`) |
| D-08 | A held copy missing from the shelf could not be marked lost | High | Code review, TC-69 | Allow it and requeue the member (`56d689e`) |
| D-09 | Search ignored letter case only for English letters (`əli` did not find `Əli`) | Medium | Manual check in review, TC-70 | Case folding (`6915783`) |

**Analysis:** most defects (D-02, D-03, D-05, D-07, D-08) came from combinations of reservations with other actions. Single use cases worked; the interactions between them were not written in the requirements. All nine are fixed.
