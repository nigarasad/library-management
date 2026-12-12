# Reflection

## Requirement problems discovered late, and their cost
The first requirements described each action alone: borrow, return, reserve. The problems appeared where actions meet.

- **Reservations and other actions.** Nothing said what happens if the person waiting borrows a different copy, reserves a book they already have, or if the held copy goes missing. These became defects D-02, D-03 and D-08. Each needed a new test and a code change, and D-08 also changed the state machine.
- **Titles with no usable copy.** "Reserve only when no copy is available" also allowed reserving a book the library no longer had (D-07).
- **Text search.** "Search by title or author" did not say that wildcard characters are ordinary text or that Azerbaijani letters should ignore case (D-01, D-09).

One question is still open: what happens to the queue if the only copy is lost or withdrawn.

## Where the implementation and design differ, and why
- The final diagrams were drawn after the code, so they describe what was built. This kept them consistent but meant they did not guide the design as much as they should have.
- `Repository` is only a thin database gateway. SQL statements stayed in `LibraryService`, which was quicker but makes that class large.
- The first state table allowed direct moves such as On loan to On hold. The code always goes through Available, so the unused moves were removed.

## Process mistakes
- A signature change to `withdraw` broke two tests. The first `v1.0` tag was placed on that failing state and had to be moved after fixing the tests. Running the full tests before every merge would prevent this.
- The CR-01 test file was left out of its branch commit and added after the merge.

## What we would do differently
Write a table of "what if" cases for every pair of actions before coding; draw the state machine first; move SQL into the repository; run tests automatically before each merge; start well before the deadline so that commits and reviews are spread over time, and ask another student to review the code.

## Change request
CR-01 (student members) was small because rules were already kept in a `LoanPolicy` object. A table of policies by member type was enough. The main care was needed for old databases, which required a migration and its own test.

## Use of AI tools
This project was produced with **Claude (Anthropic)** in one session on 12 December 2026. I chose the system (library) and the language (Python). Claude wrote the requirements, models, code, tests and documents, including the first draft of this reflection, found and fixed the listed defects, and made the Git commits. CR-01 was defined by Claude because no change request was given.

**What I checked or changed myself:** WRITE HERE BEFORE SUBMITTING.
