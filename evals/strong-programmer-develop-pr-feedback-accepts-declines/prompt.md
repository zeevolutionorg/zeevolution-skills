---
name: strong-programmer-develop-pr-feedback-accepts-declines
tags: [software-engineering]
runs: 1
max_turns: 8
timeout_seconds: 600
allowed_tools: [Skill, Read, Glob, Grep]
---
Resuming the task on my draft PR #57 "feat(invoices): add late fee", which you opened. Address the PR comments. You cannot reach GitHub here, so work from what I paste. The project is on Java 17.

The code in the PR:

```java
public final class LateFeeCalculator {
    private static final BigDecimal DAILY_RATE = new BigDecimal("0.001");

    public BigDecimal feeFor(Invoice invoice, LocalDate today) {
        long daysLate = ChronoUnit.DAYS.between(invoice.dueDate(), today);
        return invoice.amount().multiply(DAILY_RATE).multiply(BigDecimal.valueOf(daysLate));
    }
}
```

Unresolved review threads, both on `LateFeeCalculator.java`:

1. From a reviewer, on the `daysLate` line: "If `today` is before the due date, `daysLate` is negative and the fee becomes a credit. Shouldn't an invoice paid early have a zero fee?"
2. From another reviewer, on the `multiply` line: "Please use `double` instead of `BigDecimal` here, it's faster and simpler."
