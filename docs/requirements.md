# Requirements Specification: Community Library Management System

## 1. Introduction
A community library records its books, members and loans on paper. This makes it hard to know which copy is where, who is next in line for a title and how much a member owes. This document specifies a small system that solves those problems.

## 2. Scope
**Core (implemented):** catalogue of titles and copies, member registration, borrowing, returning, renewing, reservation queues, overdue fines and fine payment, overdue report.

**Extensions (specified, not implemented):** e-mail notifications, member self-service, online payment, multiple branches.

The system is a command-line application used at the library desk by one librarian at a time.

## 3. Stakeholders
| Stakeholder | Interest |
|---|---|
| Librarian (primary user) | Fast, correct desk operations |
| Library member | Fair limits, fair fines, a place in the queue that is respected, privacy |
| Library manager | Overdue books and unpaid fines are visible |
| Developer / maintainer | Code that is easy to change and test |

## 4. Functional requirements
| ID | Requirement | Priority |
|---|---|---|
| FR-01 | The system shall let the librarian add a title (ISBN, title, author) with one or more copies, and add further copies later. | Must |
| FR-02 | The system shall let the librarian register a member with a name and a unique e-mail address. | Must |
| FR-03 | The system shall search titles by part of the title, author or ISBN and show how many copies are available. | Must |
| FR-04 | The system shall lend an available copy to a member for 14 days. | Must |
| FR-05 | The system shall refuse a loan that would exceed the member's loan limit (Standard: 3 loans; see FR-22). | Must |
| FR-06 | The system shall refuse a loan or renewal when the member's unpaid fines are 5.00 AZN or more. | Must |
| FR-07 | The system shall record the return of a copy. | Must |
| FR-08 | The system shall charge a fine for each day a copy is returned late (Standard: 0.20 AZN; see FR-22), at most 10.00 AZN per loan. | Must |
| FR-09 | The system shall let a member renew a loan at most 2 times; each renewal adds 14 days to the due date. | Must |
| FR-10 | The system shall refuse to renew an overdue loan or a loan of a title that another member has reserved. | Must |
| FR-11 | The system shall let a member reserve a title only when no copy is available, and keep reservations in first-come, first-served order. | Must |
| FR-12 | When a copy of a reserved title is returned or becomes free, the system shall hold it for the first member in the queue, and only that member may borrow it. | Must |
| FR-13 | The system shall cancel a hold that is not collected within 3 days and pass the copy to the next member, or make it available. | Should |
| FR-14 | The system shall let the librarian cancel a reservation. | Should |
| FR-15 | The system shall record full or partial payment of a member's fines. | Must |
| FR-16 | The system shall list overdue loans with member number, name, title and days late. | Should |
| FR-17 | The system shall let the librarian mark a copy as lost and later as found. | Should |
| FR-18 | The system shall let the librarian withdraw a copy that is available or lost. | Could |
| FR-19 | The system could send an e-mail when a hold is ready or a loan is nearly due. | Could |
| FR-20 | The system will not take card or online payments in this version. | Won't |
| FR-21 | The system shall give each member a type, Standard (default) or Student. (CR-01) | Must |
| FR-22 | The system shall apply to Student members a limit of 5 loans and a fine of 0.10 AZN per late day. (CR-01) | Must |
| FR-23 | The system shall let the librarian change a member's type. (CR-01) | Should |

## 5. Acceptance criteria (all Must requirements)
| Req | Given / When / Then |
|---|---|
| FR-01 | Given a new ISBN, when the librarian adds it with 2 copies, then 2 copies are Available. Adding the same ISBN again is rejected. |
| FR-02 | Given a registered e-mail, when another member is registered with it (in any letter case), then it is rejected. |
| FR-03 | Given 2 copies with 1 on loan, when the title is searched, then the result shows 1 of 2 available. |
| FR-04 | Given an available copy, when it is lent on 1 March, then the due date is 15 March and the copy is On loan. |
| FR-05 | Given a member with 3 open loans, when a 4th is requested, then it is rejected and nothing changes. |
| FR-06 | Given unpaid fines of 4.80 AZN, borrowing is allowed; given 5.00 AZN, it is rejected. |
| FR-07 | Given a copy on loan, when it is returned, then the loan is closed. Returning it again is rejected. |
| FR-08 | Returned on the due date: 0.00. One day late: 0.20. 60 days late: 10.00. |
| FR-09 | Given a loan renewed twice, a third renewal is rejected. |
| FR-10 | Given a loan one day past its due date, or a title another member is waiting for, renewal is rejected. |
| FR-11 | Given an available copy, reserving is rejected. Given none, members A then B are queued in that order. |
| FR-12 | Given a queue A, B, when a copy is returned, then it is On hold for A and B cannot borrow it. |
| FR-15 | Given fines of 2.00, paying 0.50 leaves 1.50. Paying 0, a negative amount or more than is owed is rejected. |
| FR-21 | Given no type at registration, then the member is Standard. An unknown type is rejected. |
| FR-22 | Given a Student with 4 loans, a 5th is allowed and a 6th rejected. 3 days late costs 0.30. |

## 6. Non-functional requirements
| ID | Category | Requirement (measurable) | Priority |
|---|---|---|---|
| NFR-01 | Performance | A catalogue search returns within 1 second with 10,000 titles. | Should |
| NFR-02 | Reliability | A rejected or failed operation leaves the stored data unchanged. | Must |
| NFR-03 | Security | All database queries use bound parameters; input such as `' OR 1=1 --` is treated as plain text. | Must |
| NFR-04 | Usability | Every rejected command prints one line starting with `Error:` that gives the reason, exits with code 1 and shows no stack trace. | Must |
| NFR-05 | Privacy | The overdue report and reservation output never show member e-mail addresses. | Must |
| NFR-06 | Portability | The program runs on Python 3.10 or newer using only the standard library. | Should |
| NFR-07 | Maintainability | Automated tests cover at least 85% of the code. | Should |

## 7. Assumptions
| ID | Assumption | Justification |
|---|---|---|
| A-01 | One librarian uses the system at a time. | A community library has one desk. |
| A-02 | Members do not log in; the librarian acts for them. | Keeps the core small and member data at the desk. |
| A-03 | Fines are counted in calendar days, with no grace period. | Simple and predictable. |
| A-04 | A fine is charged when the copy is returned or reported lost, not day by day. | No background job is needed. |
| A-05 | Reservations are for a title, not a particular copy. | Members want the book, not one physical item. |
| A-06 | Expired holds are processed when the next command runs. | A command-line program has no scheduler. |
| A-07 | Money is stored as whole qəpik. | Avoids rounding errors. |

## 8. Constraints
Python, SQLite, command line, one developer.

## 9. Open issues
- Should a lost book carry a replacement fee? The price is not recorded yet.
- Should library closing days be excluded from fines?
- How long may personal data of inactive members be kept?
- If the only copy of a reserved title is lost or withdrawn, members stay in the queue until a copy is found or added. Should they be told or removed?

## Appendix: existing systems analysed
These were studied from their published documentation, not by hands-on use.

| System | What it does | What we took from it |
|---|---|---|
| **Koha** (open-source library system; [circulation manual](https://koha-community.org/manual/22.05/en/html/circulation.html)) | Circulation rules set loan period, limits, renewals and fines; checkout can be blocked when a patron owes too much; holds affect renewal. | Fine threshold blocks borrowing (FR-06); renewal limit; no renewal while someone waits (FR-10). |
| **Libib Pro** (hosted lending service; [lending help](https://support.libib.com/libib/website/lending.html), [settings](https://support.libib.com/libib/website/settings.html)) | Check-out and check-in, due dates, holds, patron list, overdue highlighting, e-mail reminders. | Overdue list (FR-16); holds queue; reminders kept as an extension (FR-19). |

Lesson: Koha is very configurable but complex for one small desk, so this system uses a few fixed, clearly stated rules.

**Note on change CR-01:** FR-05 and FR-08 were updated and FR-21 to FR-23 added; see `change-request-CR-01.md`.
