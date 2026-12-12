# Traceability Matrix

| Requirement | Use case | Design (class diagram) | Code | Test cases |
|---|---|---|---|---|
| FR-01 | UC01 | LibraryService, Repository | service.add_book, add_copy | TC-13, TC-14 |
| FR-02 | UC02 | LibraryService | service.register_member | TC-15, TC-16, TC-17 |
| FR-03 | UC03 | LibraryService | service.search | TC-18, TC-70 |
| FR-04 | UC04 | LoanPolicy, CopyStatus | service.borrow, policy.due_date | TC-07, TC-08 |
| FR-05 | UC04 | LoanPolicy | service.borrow | TC-22, TC-23 |
| FR-06 | UC04, UC06 | LoanPolicy | service._check_not_blocked | TC-24, TC-25 |
| FR-07 | UC05 | LibraryService, CopyStatus | service.return_copy | TC-26, TC-27 |
| FR-08 | UC05 | LoanPolicy | policy.fine | TC-01, TC-02, TC-03, TC-04, TC-05, TC-06 |
| FR-09 | UC06 | LoanPolicy | service.renew | TC-28, TC-30 |
| FR-10 | UC06 | LibraryService | service.renew | TC-29, TC-31 |
| FR-11 | UC07 | LibraryService | service.reserve | TC-36, TC-37, TC-41, TC-60 |
| FR-12 | UC04, UC05 | CopyStatus | service._offer_to_queue, borrow | TC-09, TC-38, TC-39, TC-40, TC-42 |
| FR-13 | UC12 | LoanPolicy | service.expire_holds | TC-43, TC-44, TC-58 |
| FR-14 | UC08 | LibraryService | service.cancel_reservation | TC-45 |
| FR-15 | UC09 | LibraryService | service.pay_fine, cli.to_qepik | TC-32, TC-33, TC-34, TC-35, TC-52 |
| FR-16 | UC11 | LibraryService | service.overdue | TC-46 |
| FR-17 | UC10 | CopyStatus | service.mark_lost, mark_found | TC-10, TC-48, TC-49, TC-69 |
| FR-18 | UC10 | CopyStatus | service.withdraw, states | TC-11, TC-12, TC-50 |
| FR-19 | - | - | not implemented (Could) | **none** |
| FR-20 | - | - | not implemented (Won't) | **none** |
| FR-21 | UC02 | MemberType | service.register_member, repository._migrate | TC-65, TC-67 |
| FR-22 | UC04, UC05 | LoanPolicy (Strategy) | policy.POLICIES | TC-61, TC-62, TC-63, TC-64 |
| FR-23 | UC13 | MemberType | service.set_member_type | TC-66, TC-68 |
| NFR-01 | UC03 | Repository | service.search | TC-57 |
| NFR-02 | all | Repository | repository.transaction | TC-51 |
| NFR-03 | UC03 | Repository | service.search, repository | TC-19, TC-20, TC-21 |
| NFR-04 | all | CLI, Parser | cli.main, cli.Parser | TC-53, TC-54, TC-55, TC-56, TC-59 |
| NFR-05 | UC11 | LibraryService | service.overdue, cli.execute | TC-47 |
| NFR-06 | all | all modules | standard library only | **none** |
| NFR-07 | all | all modules | tests/ | **none** |

Sequence diagrams are numbered like the use cases (UC04 is shown in diagram UC04).

## Gaps
- **Requirements without a test case:** FR-19, FR-20, NFR-06, NFR-07.
  FR-19 and FR-20 are not implemented. NFR-06 was checked by running the whole suite on Python 3.10 and 3.13. NFR-07 is checked by the coverage run.
- **Test cases without a requirement:** none.
