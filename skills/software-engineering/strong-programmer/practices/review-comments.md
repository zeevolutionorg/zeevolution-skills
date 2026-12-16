# Review comments

How to write a review comment so the author understands it, agrees with it and can act on it. Used wherever a mode posts comments: `review-inbox` posts them, `review-pr` writes them in its report, `review-code` turns them into PR-sized fixes, and `develop` applies them when it reads its own diff and when it replies to comments on its PR ([PR feedback](pr-feedback.md)).

## Anchor it to the line

When a mode posts comments (`review-inbox`), every finding is an **inline comment** on the exact file and line (or line range) it is about. It is never a general PR comment. The review body holds only the summary, never a finding. In `review-pr` and `review-code` nothing is posted, so findings keep their file and line in the report.

- A finding that spans several places gets one comment on the primary line; the others point to it by file and line.
- A line that is not part of the diff cannot take an inline comment. In `review-inbox`, do not post the finding loose: list it under **Needs your decision** and let the user choose. Other modes keep it in the report with its file and line.

### Never at file level

A file-level comment (the connector's `subjectType: FILE`, or a finding written only in the review body) lands at the top of the file. The author has to scroll to find the code it is about, and cannot read the comment and the code side by side. It is not an inline comment. Do not use it as a shortcut when you have not got the line number: get the line number first.

How to find the line:

1. Read the diff with line numbers: `gh pr diff <n>`, or the `patch` of `gh api repos/<owner>/<repo>/pulls/<n>/files`. A hunk header `@@ -a,b +c,d @@` says the new file starts at line `c`; count down from it, counting added (`+`) and unchanged lines but not removed (`-`) lines.
2. Comment on the **new** code (`side: RIGHT`) with `line` set to that new-file line, and `subjectType: LINE`. Use `side: LEFT` only for a finding about a removed line. For a range, set `startLine` and `line`.
3. Check that the text on that line is the code the finding is about before you post it. A wrong line is as bad as no line.
4. Put the comment on the **line that would change**, so a `suggestion` block replaces exactly that line or range.
5. After posting, read the review back and confirm every comment has a line. A comment with none was filed at file level: delete the pending review and redo it.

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
