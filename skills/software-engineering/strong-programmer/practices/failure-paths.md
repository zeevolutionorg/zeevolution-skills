# Failure paths

The happy path is half the code. For every step that changes state or talks to something outside, decide what happens when it fails — and what has already happened by then. Do it while you write the step, not when a reviewer or an incident asks.

## Find the point of no return

Some steps can't be undone: a payment the provider accepted, an email sent, a message published, a file uploaded. After one of them you can only go forward. Mark where it is in the flow you are writing.

Every step that runs after it can fail while the outside world already moved. Each such step must do one of two things:

- make the whole operation safe to run again, or
- record that work is still owed.

A log line is neither. It tells a person what went wrong after the damage is done, and nothing finishes the work.

## Don't swallow after the point of no return

A ticket service charges a card through a payment provider, then saves the booking:

```java
provider.charge(card, amount);          // accepted: the money moved
try {
    bookings.save(booking);
} catch (RuntimeException e) {
    log.error("could not save booking", e);   // the customer paid and has no booking
}
```

The only trace is a log line. Pick one way out on purpose:

| Way out | Choose it when | Cost |
|---|---|---|
| **Rethrow** | The caller retries, and the retry converges: the provider answers "already charged", and you map that answer to success | The caller must really retry, and the retry path needs a test |
| **Record owed work** | Nobody retries for you: write a "booking owed for charge X" row in the same place you keep outgoing messages, and let a worker finish it | More moving parts, but nothing is lost |
| **Swallow, with a metric and an alert** | The step is optional and the operation stays correct without it — an audit entry, an analytics event. Say so in a comment | Someone must watch the metric, or it is a lost step with extra steps |

Swallowing is never the default for a step the business needs. Following the surrounding code's habit doesn't change that: [a hazard isn't a convention](existing-codebase.md#conventions-accidents-and-debt).

Mind the transaction. In frameworks where an inner call joins its caller's transaction, a failure inside it may already have doomed the whole transaction. Swallowing the exception then only moves the failure to commit time, where it surfaces as a confusing rollback error.

## A retry runs everything again

Every side effect that comes before the failing step runs again on the next attempt. Write the retry out: "second attempt, the state is X, which effects fire again?"

```java
mail.send(customer, "Your booking is confirmed");   // before the charge
provider.charge(card, amount);                      // fails, the user taps "pay" again
```

Three taps, three emails — and the customer never had a booking. Fix it by moving the effect after the answer it depends on, or by making it idempotent: an idempotency key on the outgoing call, or a check against saved state that is true after a failure. A guard on a status you never saved guards nothing.

## Know where the transaction starts

A claim like "this rolls back on failure" is true only for the callers that open a transaction. List every entry point that reaches your code — the main flow, an admin endpoint, a scheduled job, an event handler — and check each one.

```java
@Transactional
void refundByRule(Charge c)  { ... }   // rolls back as a unit

void refundByHand(Charge c)  { ... }   // no transaction: each save commits alone
```

In `refundByHand` an error halfway leaves the first saves committed. Make the claim true for every entry point (open the transaction there too), or write the claim the code can keep: "rolls back when called from `refundByRule`".

## Optional metadata must not fail the write

Once an outside call has succeeded, a later save of optional labels — who asked, which action, which dataset — must still succeed. If a label is longer than the column:

- store null, or drop it;
- do not truncate: that saves a value the caller did not send;
- do not reject: that fails the insert after the outside call.

A value that fits exactly is kept.

Do not fill a length-limited field from a name the process can rename later, such as the application name or a config key. A fixed literal, with a comment that says why it is fixed, stays inside the limit.

## A failed outside call still leaves a record

When the outside call throws, write one failure record for each item in flight, with success false, then rethrow that same exception. The caller still sees the failure. The record is how you know the attempt happened.

If saving the record throws, attach that exception to the original one and log the step name only. Do not log the subject, the credential, or the exception text. Do not decide success by reading a field that is still null on a new record: that read throws, and you lose both the record and the original failure.

## A warning does not change the fallback

A blank or oversized configured value is skipped. Log the key and the reason, never the value. The fallback you already had stays. A warning that also changes the result is a second behavior hiding in a log line.

## A lock needs an expiry

A lock gives **safety**: two workers never render the same report at once. It must not cost **liveness**: the report still gets rendered in the end. A lock that only its holder can remove loses liveness the first time the holder dies.

```java
locks.insert(reportId);
try {
    render(reportId);
} finally {
    locks.delete(reportId);   // never runs if the process is killed
}
```

`finally` handles an exception, which happens inside the process. It can't handle a crash: out of memory, a killed container, a lost machine. The row stays, and every later attempt concludes that someone else is working.

Prefer a lock that ends with its holder, such as a database lock tied to the transaction or the session. When the work outlives a transaction, use a **lease**: a lock with an expiry, which the next worker may take over.

```sql
INSERT INTO report_lease (report_id, owner, fence, expires_at)
VALUES (:id, :owner, 1, now() + interval '5 minutes')
ON CONFLICT (report_id) DO UPDATE
SET owner = excluded.owner, fence = report_lease.fence + 1, expires_at = excluded.expires_at
WHERE report_lease.expires_at <= now()
RETURNING fence;   -- no row back: someone else holds it
```

- **Check and take in one statement.** A `SELECT` followed by an `INSERT` lets two workers pass the check together.
- **Commit the lease before the work starts.** Inside the work's own transaction the row stays locked, so the next worker waits for it instead of getting "no row", and a rollback erases the lease.
- **An expiry is a guess about failure.** Nobody can tell a dead worker from a slow one, so a paused holder may wake up after its lease was taken. Protect the write: accept a result only when its fence number isn't older than the last one seen, or make the work idempotent.
- **Renew while the work runs**, or set the expiry well above the longest run. Use one clock, the database's.
- **Check the lease on every write of the run**: the result, the failure and the release. An old run that marks the report `FAILED` does the same damage as one that saves an old result.
- **Release only your own lease**, matching the owner and the fence, by expiring it. The owner alone isn't enough: an old run on the same machine would release the lease of a newer one. Deleting the row restarts the fence count.

## Exhausted retries need a state

Retries have a budget, and the budget runs out. Draw the states of the work and check every one that isn't final: is there a transition that leaves it when the last attempt fails? A report left in `RENDERING` after five failed attempts looks busy, and it is abandoned.

| Failure | Example | What to do |
|---|---|---|
| **Transient** | A timeout, a dropped connection | Retry with exponential backoff and jitter, up to the budget |
| **Permanent** | An unsupported format, a rejected credential | Don't retry, because the next attempt gets the same answer. Move to `FAILED` now, with the reason |
| **Budget spent** | The fifth timeout | Move to `FAILED`, with the kind of failure, the attempt count and the time. Keep the message where it can be replayed, such as a dead-letter queue |

Then decide who takes it out of `FAILED`: a command an operator runs, the next request for the same report, or a **reconciliation** job that compares what should be done with what is done. An event can arrive twice, or be dropped after its last attempt; a job that reads the current state finds the work anyway. Whichever it is, restarting must be idempotent and must work for the states your failures really leave behind.

## Make it visible

When you do swallow, make it findable: a counter named for the step, an alert when it moves, and an error log that carries the ids someone needs to finish the work by hand (record ids, never personal data). The reader of the code should learn from a comment why losing this step is acceptable.

An alert is code, and one that has never fired is an untested branch. Before trusting it:

- **Replay it over a failure that happened.** Evaluate the query at that time: it must fire, and it must stay quiet on a normal day. The first check looks for false negatives, the second for false positives.
- **Check that the selector matches the resource.** `job=~"batch-.*"` matches nothing when the jobs are named `nightly-report`, and an alert that matches nothing looks exactly like a healthy system.
- **Decide what missing data means.** A process that died stops reporting. "No data" then reads as "no failures" unless the rule says otherwise.
- **Watch the outcome, not only the parts**: the age of the oldest unfinished report covers causes nobody listed.
- **Link the first action.** The alert points to a runbook: how to confirm the cause, what to run, what the action loses, and how to check it worked.

## Keep personal data out of URLs and errors

Data flows further than the line that uses it. A URL is copied into access logs, proxies, traces and browser history, and HTTP clients put it in the exception message, which the error log then prints:

```text
GET /patients/90210044/results → I/O error on GET request for "https://…/patients/90210044/results": timeout
```

Nobody wrote a log line with a patient's number, and it is in the log. Treat it as an information-flow problem and cut it at the source:

- Identify the person by an opaque surrogate key, or send the natural identifier in the request body.
- Where you can't change the address, translate the exception in the adapter: operation, kind of failure, status and correlation id, without the address. Passing the original as the cause brings its message back.
- Test it: force the failure and assert that the identifier appears nowhere in the message, the causes or the log.

## Test it

For each decision above, one test that fails without your handling, named as a sentence ([test names](test-names.md)):

- `should rethrow when the booking can't be saved after the charge was accepted`
- `should send the confirmation once when the payment is retried`
- `should store null when the caller label is longer than the column`
- `should keep the caller label when it fits the column exactly`
- `should record the failure and rethrow when the outside call throws`
- `should keep the fallback when the configured value is blank`
- `should take over the lease when its holder stopped before releasing it`
- `should reject the result when a newer holder has the lease`
- `should keep the newer lease when an older run releases its own`
- `should move to failed when the last attempt fails`
- `should move to failed without a retry when the failure is permanent`
- `should leave the identifier out of the error when the call times out`

Put them at the lowest level that can see the failure ([the test pyramid](test-pyramid.md)). A failure path with no test is a guess.

## Applying it in each mode

| Mode | What to do |
|---|---|
| `develop` | Mark the point of no return before writing the steps after it; choose a way out for each failure; write the retry out; check the transaction at every entry point; add the tests. After an outside call has succeeded, store a too-long optional label as null. Do not fail the insert and do not truncate it. When the outside call throws, record the failure and rethrow that same exception. A blank or oversized configured value is skipped and the fallback stays. Give every lock an expiry or a holder the database can release. Give every retry budget a state to end in and a way out of it. Replay a new alert over a past failure. Keep personal identifiers out of URLs and exception messages |
| `review-pr` | Look for a `catch` that only logs, a comment that claims a rollback, and a side effect that runs before an outside call. A swallowed failure after a point of no return is a major; show the example of what gets lost, and ask if the author meant it. A too-long optional label that fails or truncates the later insert is a major. An outside-call failure that leaves no record, or a record save that replaces the original exception, is a major. A warning that changes the fallback is a major. A lock released only in a `finally`, a non-final state that nothing leaves after the last retry, and a personal identifier in a URL or an error message are majors. A new alert with no evidence that it fires is a `suggestion:` |
| `review-code` | Group the swallowed failures into small fixes, each with its owed-work or rethrow choice. Group optional labels that can fail a required insert the same way. Group missing failure records, and warnings that change the fallback, into small fixes. List locks with no expiry, states with no way out, and alerts whose selector matches nothing |
| `review-inbox` | Apply the `review-pr` row while planning each PR |

## Sources

- Michael T. Nygard, *Release It!*, 2nd ed. (Pragmatic Bookshelf, 2018): stability patterns — timeouts, retries and why failures cascade.
- Martin Kleppmann, *Designing Data-Intensive Applications* (O'Reilly, 2017): ch. 7 on transactions and what a rollback does and doesn't cover; ch. 11–12 on idempotence and the end-to-end argument.
- Pat Helland, "Life beyond Distributed Transactions: an Apostate's Opinion" (2007): idempotent, retryable steps instead of one big transaction.
- Chris Richardson, *Microservices Patterns* (Manning, 2018): the transactional outbox.
- Cary Gray and David Cheriton, "Leases: An Efficient Fault-Tolerant Mechanism for Distributed File Cache Consistency" (SOSP, 1989): a lock with a time limit, so a crashed holder can't block the others.
- Martin Kleppmann, "How to do distributed locking" (2016): a paused holder, and why the write needs a fencing token.
- Leslie Lamport, "Proving the Correctness of Multiprocess Programs" (1977): safety and liveness properties.
- Gregor Hohpe and Bobby Woolf, *Enterprise Integration Patterns* (Addison-Wesley, 2003): the dead letter channel.
- Betsy Beyer et al. (eds.), *Site Reliability Engineering* (O'Reilly, 2016), ch. 6 "Monitoring Distributed Systems": alert on symptoms.
- MITRE, CWE-532 (sensitive information in a log file) and CWE-598 (sensitive query strings in a GET request).
