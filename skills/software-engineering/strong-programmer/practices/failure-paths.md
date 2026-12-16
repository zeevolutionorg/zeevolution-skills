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

## Make it visible

When you do swallow, make it findable: a counter named for the step, an alert when it moves, and an error log that carries the ids someone needs to finish the work by hand (record ids, never personal data). The reader of the code should learn from a comment why losing this step is acceptable.

## Test it

For each decision above, one test that fails without your handling, named as a sentence ([test names](test-names.md)):

- `should rethrow when the booking can't be saved after the charge was accepted`
- `should send the confirmation once when the payment is retried`
- `should store null when the caller label is longer than the column`
- `should keep the caller label when it fits the column exactly`
- `should record the failure and rethrow when the outside call throws`
- `should keep the fallback when the configured value is blank`

Put them at the lowest level that can see the failure ([the test pyramid](test-pyramid.md)). A failure path with no test is a guess.

## Applying it in each mode

| Mode | What to do |
|---|---|
| `develop` | Mark the point of no return before writing the steps after it; choose a way out for each failure; write the retry out; check the transaction at every entry point; add the tests. After an outside call has succeeded, store a too-long optional label as null. Do not fail the insert and do not truncate it. When the outside call throws, record the failure and rethrow that same exception. A blank or oversized configured value is skipped and the fallback stays |
| `review-pr` | Look for a `catch` that only logs, a comment that claims a rollback, and a side effect that runs before an outside call. A swallowed failure after a point of no return is a major; show the example of what gets lost, and ask if the author meant it. A too-long optional label that fails or truncates the later insert is a major. An outside-call failure that leaves no record, or a record save that replaces the original exception, is a major. A warning that changes the fallback is a major |
| `review-code` | Group the swallowed failures into small fixes, each with its owed-work or rethrow choice. Group optional labels that can fail a required insert the same way. Group missing failure records, and warnings that change the fallback, into small fixes |
| `review-inbox` | Apply the `review-pr` row while planning each PR |

## Sources

- Michael T. Nygard, *Release It!*, 2nd ed. (Pragmatic Bookshelf, 2018): stability patterns — timeouts, retries and why failures cascade.
- Martin Kleppmann, *Designing Data-Intensive Applications* (O'Reilly, 2017): ch. 7 on transactions and what a rollback does and doesn't cover; ch. 11–12 on idempotence and the end-to-end argument.
- Pat Helland, "Life beyond Distributed Transactions: an Apostate's Opinion" (2007): idempotent, retryable steps instead of one big transaction.
- Chris Richardson, *Microservices Patterns* (Manning, 2018): the transactional outbox.
