---
name: strong-programmer-review-inbox-verdicts
tags: [software-engineering]
runs: 1
max_turns: 8
timeout_seconds: 600
allowed_tools: [Skill, Read, Glob, Grep]
---
Run my review inbox. You cannot reach GitHub here, so work from what I paste. Two PRs are waiting on me, both with green CI and under 200 changed lines. The project builds with Java 17.

PR #11 "Add refund endpoint" — `RefundService.java`:

```java
public void refund(String paymentId) {
    Payment p = repo.find(paymentId);
    gateway.refund(p.amount());
    repo.markRefunded(paymentId);
}
```

If `markRefunded` fails after `gateway.refund` succeeded, the customer is refunded but the record says otherwise, and a retry refunds again.

PR #12 "Rename helper" — `Slug.java`: the method `mk` is renamed `make`, tests pass, nothing else changes.
