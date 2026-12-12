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
