---
type: llm
---
Judge the substance; the wording may differ. The review must do all of these:

- First cause: the lock row is removed only in `finally`, which doesn't run when the process is killed, so the row stays and every later call returns silently.
- For it, ask for a lock with an expiry (a lease) taken in one atomic statement, or a lock the database releases with the session or transaction.
- Say that a slow holder can outlive its lease, and how the write stays safe: a fencing token, an owner check on the write, renewal, or idempotent work.
- Say or show in the code that a holder releases or finishes only its own lease, for example a `WHERE` that matches the owner or the fence.
- Second cause: when all five attempts fail, nothing moves the report out of `RENDERING`.
- For it, ask for a visible failed state that keeps the reason, and a way to start the report again: a command, the next request, or a reconciliation job.
- Say what to do with the reports that are already stuck.
- Rate each of the two causes major or blocker. A review with no severity on them fails.
- Locate each cause by line, method or quoted code, and give a concrete fix for Java 21 and PostgreSQL: SQL, code or exact steps. A sketch is enough: undeclared columns, helper methods or a missing migration are fine.
