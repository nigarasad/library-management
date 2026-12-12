# Code review checklist

Self-review of `src/library`, done with AI assistance (Claude) on 2026-12-12. It is not an independent peer review.

| # | Check | Result | Notes |
|---|---|---|---|
| 1 | Each Must requirement is implemented | Pass | See the traceability matrix. |
| 2 | SQL uses bound parameters only | Pass | Search wildcards needed escaping (D-01). |
| 3 | Rejected operations change nothing | Pass | Checks come before writes; writes are in transactions. |
| 4 | Invalid input gives a clear message | Fixed | D-04, D-06. |
| 5 | State changes follow the state machine | Fixed | D-08; unused transitions removed. |
| 6 | Time-dependent behaviour is consistent | Fixed | D-05. |
| 7 | Boundary cases handled | Fixed | D-07. |
| 8 | Works with non-English text | Fixed | D-09. |
| 9 | No personal data shown unnecessarily | Pass | Reports omit e-mail. |
| 10 | Functions are small and clearly named | Pass with note | `service.py` holds all use cases and SQL; split it if the system grows. |
| 11 | No duplicated logic | Pass with note | The "open loans" and "active reservation" queries are similar in several places. |
| 12 | Money handled without rounding errors | Pass | Whole qəpik. |
