# CR-01: Member types (student members)

**Source:** self-defined change request (the assignment gave no specific one). **Status:** implemented.

## Request
"Students borrow more for their studies but can pay less. Add a Student member type with a loan limit of 5 and a late fine of 0.10 AZN per day. Other members stay as they are (Standard: 3 loans, 0.20 AZN per day)."

## Impact analysis (written before implementation)
| Artifact | Impact |
|---|---|
| Requirements | FR-05 and FR-08 change from fixed values to values per member type. New FR-21, FR-22, FR-23. |
| Use cases | Register member, Borrow and Return change. New use case Change member type. |
| Domain model, ERD | Member gets the attribute `type`. |
| Class diagram | New enum MemberType; the service selects a LoanPolicy per member (Strategy). |
| Sequence diagrams | Borrow and Return read the member type before applying a rule. |
| State machine | No change. |
| Database | New column `member.type`, default STANDARD. Existing databases must be migrated. |
| Code | policy.py, repository.py, service.py, cli.py. |
| Tests | Existing tests must still pass unchanged (Standard is the default). New tests for Student boundaries and migration. |

**Effort:** small. **Risks:** old databases fail without migration; a student changed to Standard may hold more than 3 loans.

**Decision for that risk:** existing loans are kept; no new loan is allowed until the number is below the limit. A fine uses the member's type on the day of return.

**Rejected alternative:** `if member.type == "STUDENT"` checks inside the service. Every new type would mean editing several methods; a table of policies needs one new entry.
