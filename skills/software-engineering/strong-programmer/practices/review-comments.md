# Review comments

How to write a review comment so the author understands it, agrees with it and can act on it. Used wherever a mode posts comments: `review-inbox` posts them, `review-pr` writes them in its report, `review-code` turns them into PR-sized fixes, and `develop` applies them when it reads its own diff and when it replies to comments on its PR ([PR feedback](pr-feedback.md)).

## Anchor it to the line

When a mode posts comments (`review-inbox`), every finding is an **inline comment** on the exact file and line (or line range) it is about. It is never a general PR comment. The review body holds only the summary, never a finding. In `review-pr` and `review-code` nothing is posted, so findings keep their file and line in the report.

- A finding that spans several places gets one comment on the primary line; the others point to it by file and line.
- A line that is not part of the diff cannot take an inline comment. In `review-inbox`, do not post the finding loose: list it under **Needs your decision** and let the user choose. Other modes keep it in the report with its file and line.

## Be polite and didactic

- Phrase it as a question or an offer, not an order: "Would it help to…?", "What do you think about…?".
- Say **why it matters** in the reader's terms, not just what to change. The author may know the code better than you; give them the reason so they can disagree with it.
- Open with something specific that is good when there is something to praise. Never add filler praise.
- Assume good intent. Comment on the code, never on the person.

## Explain, show, suggest

Each comment has three parts, short. Scale it to the label: a `nit:` can be one line.

1. **The problem** and **why it matters** (what breaks, for whom, when).
2. **A practical example** of the failure: the input or the sequence that triggers it.
3. **A suggested change** in the project's language version. Use a GitHub `suggestion` block when the fix fits inside the changed lines; otherwise a short snippet.

## Labels

| Label | Meaning | Must fix? |
|---|---|---|
| `blocker:` | Cannot merge as is | Yes |
| `major:` | A real defect or risk | Yes |
| `suggestion:` | A better way, optional (minor) | No |
| `nit:` | Taste or naming | No |

The colon forms are the comment prefixes. Only blockers and majors are must-fix. Everything else never blocks.

## One example

````text
major: If the gateway times out, this loop retries forever and each pass can charge the customer again.

Would you consider bounding it? For example, an order that times out on the first try is charged on every retry until the process dies.

```suggestion
for (int attempt = 1; attempt <= MAX_ATTEMPTS; attempt++) {
    try {
        return gateway.charge(order.total(), order.id());
    } catch (GatewayTimeoutException e) {
        if (attempt == MAX_ATTEMPTS) throw e;
    }
}
throw new IllegalStateException("unreachable");
```

Passing `order.id()` as an idempotency key also lets the gateway ignore a repeated charge.
````

## Applying it in each mode

| Mode | What to do |
|---|---|
| `develop` | When you read your own diff, write each finding the way you would want to receive it, then fix it. When you reply to a reviewer on your PR, write the reply the same way: what changed and the commit, or a reasoned decline with an example ([PR feedback](pr-feedback.md)) |
| `review-pr` | Nothing is posted: label each finding, give the reason, an example and a suggested change, and keep file and line in the report |
| `review-code` | Nothing is posted: group findings into PR-sized fixes, each written like a comment, with file and line |
| `review-inbox` | Post every finding as an inline comment on its line; the review body is only the summary |

## Sources

- Google, "How to write code review comments", in *Google Engineering Practices* (google.github.io/eng-practices): be kind, explain the reasoning, label severity.
- GitHub Docs, "Incorporating feedback in your pull request": suggested changes.
