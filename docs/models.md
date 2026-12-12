# Analysis and Design Models

## Use case diagram
Shows the 13 things the system does and who starts them. It records the decision that members do not log in; Time represents hold expiry.

![Use case diagram](diagrams/01_usecase.png)

## Use case descriptions

### UC04 Borrow copy (FR-04, FR-05, FR-06, FR-12, FR-22)
**Actor:** Librarian. **Preconditions:** the member and the copy are registered.

**Main flow:** 1. Librarian enters the member number and copy number. 2. System processes expired holds. 3. System checks unpaid fines, the loan limit for the member type and the copy status. 4. System records the loan, marks the copy On loan and shows the due date.

**Alternative flows:** 3a. Unpaid fines are 5.00 AZN or more: rejected. 3b. Loan limit reached: rejected. 3c. Copy is on loan, lost, withdrawn or held for someone else: rejected. 3d. The member has a hold on this title: the reservation is fulfilled; if a different copy was held, that copy is freed.

**Postconditions:** success: one open loan exists and the copy is On loan. Rejection: the request changes nothing.

### UC05 Return copy (FR-07, FR-08, FR-12, FR-22)
**Actor:** Librarian. **Preconditions:** the copy exists.

**Main flow:** 1. Librarian enters the copy number. 2. System finds the open loan. 3. System calculates the fine from the due date and member type. 4. System closes the loan, records any fine and marks the copy Available. 5. System shows the fine.

**Alternative flows:** 2a. The copy is not on loan: rejected. 4a. A member is waiting: the copy becomes On hold for the first one for 3 days.

**Postconditions:** the loan is closed; the copy is Available or On hold.

### UC06 Renew loan (FR-06, FR-09, FR-10)
**Actor:** Librarian. **Preconditions:** the copy is on loan.

**Main flow:** 1. Librarian enters the copy number. 2. System checks fines, due date, renewal count and waiting reservations. 3. System adds 14 days to the due date and shows it.

**Alternative flows:** 2a. Unpaid fines of 5.00 AZN or more: rejected. 2b. Loan overdue: rejected. 2c. Already renewed twice: rejected. 2d. Another member is waiting: rejected.

**Postconditions:** success: new due date stored, renewal count increased. Rejection: the loan is unchanged.

### UC07 Reserve title (FR-11)
**Actor:** Librarian. **Preconditions:** the member and title are registered.

**Main flow:** 1. Librarian enters member number and ISBN. 2. System checks that no copy is available. 3. System adds the member to the queue and shows the position.

**Alternative flows:** 2a. A copy is available: rejected, borrow instead. 2b. No copy is in circulation: rejected. 2c. The member already has this title on loan or reserved: rejected.

**Postconditions:** success: a Waiting reservation exists.

### Other use cases
| Use case | Goal | Main alternative |
|---|---|---|
| UC01 Add title or copy | Put books in the catalogue | Duplicate ISBN rejected |
| UC02 Register member | Create a member | Duplicate or invalid e-mail rejected |
| UC03 Search catalogue | Find titles and availability | No titles found |
| UC08 Cancel reservation | Leave the queue | No active reservation |
| UC09 Pay fine | Reduce the balance | Invalid amount rejected |
| UC10 Manage lost or withdrawn copy | Keep copy status true | Transition not allowed |
| UC11 View overdue report | See late loans | Nothing overdue |
| UC12 Expire holds | Free uncollected copies | No expired holds |
| UC13 Change member type | Standard or Student | Unknown type rejected |

## Domain model
Shows the business concepts without implementation detail. A title (Book) is separated from a physical Copy, so loans refer to copies and reservations to titles.

![Domain model](diagrams/02_domain.png)

## State machine: Copy
Copy is the most important entity because borrowing, holds and losses all change it. Every transition names its requirement; a returned copy passes through Available before being held.

![State machine: Copy](diagrams/03_state_copy.png)

## Entity-relationship diagram, conceptual
Shows the entities and cardinalities, one per domain concept. Fines and payments are one ledger, Fine entry.

![Entity-relationship diagram, conceptual](diagrams/04_erd_conceptual.png)

## Entity-relationship diagram, logical
Shows the SQLite tables and keys. The balance is not stored; it is the sum of fine entries.

![Entity-relationship diagram, logical](diagrams/05_erd_logical.png)

**Normalization (3NF).** Each table has a single-column key, values are atomic, and non-key columns describe only that key, with two deliberate redundancies:

- `copy.status`: On loan and On hold could be derived from `loan` and `reservation`. It is stored so availability is quick to read and Lost and Withdrawn have a home. It is changed only in the same transaction as the related rows.
- `fine_entry.member_id`: for a fine it repeats `loan.member_id`, so it is a transitive dependency. It is kept because payments have no loan, and one column gives the balance for both.

## Design class diagram
Shows the classes and modules as built. LoanPolicy is a Strategy chosen by member type; LibraryService is a service layer; Repository is a thin database gateway (SQL statements stay in the service).

![Design class diagram](diagrams/06_class.png)

## Architecture: layers
Shows that lending rules do not depend on the command line or the database, so they can be unit tested.

![Architecture: layers](diagrams/07_architecture.png)

## Sequence diagram UC01: Add title or copy
Shows the messages for "Add title or copy". Business rules are checked in LibraryService, so the command line stays thin.

![Sequence diagram UC01: Add title or copy](diagrams/uc01.png)

## Sequence diagram UC02: Register member
Shows the messages for "Register member". Business rules are checked in LibraryService, so the command line stays thin.

![Sequence diagram UC02: Register member](diagrams/uc02.png)

## Sequence diagram UC03: Search catalogue
Shows the messages for "Search catalogue". Business rules are checked in LibraryService, so the command line stays thin.

![Sequence diagram UC03: Search catalogue](diagrams/uc03.png)

## Sequence diagram UC04: Borrow copy
Shows borrowing, including the error path. All checks happen before anything is written.

![Sequence diagram UC04: Borrow copy](diagrams/uc04.png)

## Sequence diagram UC05: Return copy
Shows the messages for "Return copy". Business rules are checked in LibraryService, so the command line stays thin.

![Sequence diagram UC05: Return copy](diagrams/uc05.png)

## Sequence diagram UC06: Renew loan
Shows the messages for "Renew loan". Business rules are checked in LibraryService, so the command line stays thin.

![Sequence diagram UC06: Renew loan](diagrams/uc06.png)

## Sequence diagram UC07: Reserve title
Shows the messages for "Reserve title". Business rules are checked in LibraryService, so the command line stays thin.

![Sequence diagram UC07: Reserve title](diagrams/uc07.png)

## Sequence diagram UC08: Cancel reservation
Shows the messages for "Cancel reservation". Business rules are checked in LibraryService, so the command line stays thin.

![Sequence diagram UC08: Cancel reservation](diagrams/uc08.png)

## Sequence diagram UC09: Pay fine
Shows the messages for "Pay fine". Business rules are checked in LibraryService, so the command line stays thin.

![Sequence diagram UC09: Pay fine](diagrams/uc09.png)

## Sequence diagram UC10: Manage lost or withdrawn copy
Shows the messages for "Manage lost or withdrawn copy". Business rules are checked in LibraryService, so the command line stays thin.

![Sequence diagram UC10: Manage lost or withdrawn copy](diagrams/uc10.png)

## Sequence diagram UC11: View overdue report
Shows the messages for "View overdue report". Business rules are checked in LibraryService, so the command line stays thin.

![Sequence diagram UC11: View overdue report](diagrams/uc11.png)

## Sequence diagram UC12: Expire holds
Shows expiry running when the next copy command arrives, which avoids a background scheduler.

![Sequence diagram UC12: Expire holds](diagrams/uc12.png)

## Sequence diagram UC13: Change member type
Shows the messages for "Change member type". Business rules are checked in LibraryService, so the command line stays thin.

![Sequence diagram UC13: Change member type](diagrams/uc13.png)

## Design alternatives considered
| Decision | Chosen | Rejected | Reason |
|---|---|---|---|
| Interface | Command line | Web application | Effort goes into rules and tests, not screens. |
| Storage | SQLite | JSON file | Transactions protect data when an operation fails (NFR-02). |
| Fines | Ledger of entries | One balance column | Keeps history; the balance cannot drift. |
| Member rules | Policy object per type | if/else on type | A new type needs one new entry. |
