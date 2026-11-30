# PLM configuration control practice
Independent simulation, not Windchill administration experience.

| Step | Actor | Evidence to capture |
|---|---|---|
| Identify released baseline A | Configuration analyst | Part and revision record |
| Propose B | Designer | Change reason and affected items |
| Submit and review | Reviewer | History entries and impact assessment |
| Approve and release | Approver | Ordered transitions and timestamps |
| Audit | Analyst | Compare approved revision with synthetic BOM export |

## Negative tests
- Attempt DRAFT to RELEASED; expect rejection.
- Attempt to reopen RELEASED; expect rejection.
- Attempt A to A; expect rejection.

Run the existing tracker commands in the repository README using a fresh database. Record actual outputs and explain why actor labels do not enforce identity or access control. In a real PLM sandbox, separately practice checkout, check-in, iterations and role permissions; this CLI does not implement them.
