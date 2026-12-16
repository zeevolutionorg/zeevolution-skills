# Self-review

Before you validate and open a pull request, read your own diff the way a reviewer who wasn't there would. Every problem you find now costs you a minute; found later, it costs a reviewer's attention, a round trip and sometimes an incident.

## How

1. Read `git diff` from top to bottom, in the order the reviewer will meet it — not the order you wrote it.
2. For each file, go through the table below.
3. Fix what you find in the right commit, then read the diff again. Fixes create new diffs.
4. Write down what you couldn't settle: it goes to the reviewer as a question, not a hidden assumption.

## What to look for

| Look for | Ask | Then |
|---|---|---|
| **Size** | Over the limits in [pull requests](pull-requests.md#when-you-open-one)? | Split before opening. A natural order: tidyings, then plumbing with the switch off, then the risky logic, then the contract change |
| **Unused code** | Does every new class, method, field, import and constructor dependency have a caller in production code? A call from a test doesn't count | Delete it, and its tests with it |
| **Duplicates** | Did I repeat a list, constant or rule that exists — or that I wrote a screen earlier? | Keep one and reuse it: the helper you just added is the first place to look |
| **Failure paths** | Does a new `catch` only log? Does a side effect run before a call that can fail? | [Failure paths](failure-paths.md) |
| **Contracts** | Did the shape of a response, event, spec or setting change for someone who already uses it? | [Contracts and rollouts](public-contracts.md) |
| **Claims** | Is every comment and description sentence true for every caller: "rolls back", "never null", "only called from X", "on the same thread", "the later call sees this", "the hop was confirmed"? | Check each against the code paths, including the consumer and the job, then fix the code or the sentence. A confirmation nobody gave is a false claim |
| **Allowed branch** | Did a check write `if (!allowed) else`? | Invert it so the allowed case is the positive branch. Keep the messages. Disabling the linter rule is not the fix |
| **Handlers you don't need** | Did this change edit a handler, route or job it does not call? | Leave it unchanged. Reformatting it still counts as touching it, and a review of that handler includes the authorization it already had |
| **Tidying mixed in** | Did I reformat, rename or re-wrap a file I also changed for behavior? | Move it to its own commit, first — [Tidy First](tidy-first/README.md) |
| **Names and tests** | Do the tests read `should <outcome> when <condition>`, one behavior each? Do the commit types match what changed? | [Test names](test-names.md), [commit messages](pull-requests.md#commit-messages-and-titles) |

## Delete what you don't use

Code you add "just in case" has a price. A reader asks where it is used and finds nowhere; a test keeps it alive; a mock must be wired in every new test. A service that takes an `AnnualCutoff` it never reads sends the next reader hunting for annual logic that isn't there.

Version control remembers what you delete. The exception is a published API that others may call: leave that and [deprecate it](public-contracts.md#change-it-additively).

When two helpers say the same thing — an `isRefundStarted()` on the status enum and a hard-coded set of the same four statuses in a service — keep the helper and delete the copy. Next month's new status then lands in one place, not two.

## Tell the reviewer where to look hard

Choose the two or three places where a mistake would cost most — money, data, a contract, a transaction — and put them in the PR description, so the reviewer starts there ([where to start reading](pull-requests.md#when-you-open-one)):

| Where | What changed | What to check |
|---|---|---|
| `PaymentService.charge` | Saves the booking after the provider accepts | A failed save is rethrown, not logged |
| `OrderController` | Response now also carries `outcome` | Old fields stay at the root |

Add the open questions: "I assumed the admin endpoint runs without a transaction — is that right?" A question you ask yourself in the description is one the reviewer doesn't have to find.

## Applying it in each mode

| Mode | What to do |
|---|---|
| `develop` | Self-review after the last commit and before validating; list what you fixed under **Self-review** in the report, and the open questions in the PR description. Do it again for the commits that answer review comments, before pushing them ([PR feedback](pr-feedback.md)). Leave a handler this change does not call untouched, including its formatting. Check a "same thread" comment against the consumer. Invert a negated condition that has an else |
| `review-pr` | The same table, from the reviewer's side: label each finding, and say what is done well alongside what to fix. A drive-by edit of an unused handler is a `suggestion:` to revert that hunk. A false "same thread" claim is a must-fix. A negated condition with an else, left so the linter fails, is a must-fix: invert the branch |
| `review-code` | Use the table as the list of smells to sweep for, starting where the risk is. Sweep for handlers edited without a caller in the change, and for comments that name the wrong delivery |
| `review-inbox` | Apply the `review-pr` row while planning each PR |

## Sources

- Google, "The Standard of Code Review" and "What to look for in a code review", in *Google Engineering Practices* (google.github.io/eng-practices).
- Karl E. Wiegers, *Peer Reviews in Software* (Addison-Wesley, 2002): personal reviews before peer reviews.
- Kent Beck, *Tidy First?* (O'Reilly, 2023): keeping structure and behavior apart so each can be reviewed on its own terms.
