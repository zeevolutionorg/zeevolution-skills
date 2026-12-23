# Diagnosing

A defect is found by search, not by inspiration. The symptom is where the failure became visible; the cause is usually somewhere earlier. Narrow the space between them with observations until one explanation is left, and only then change code.

The examples follow one system: a photo service that accepts an upload, saves a row, publishes a message, and has a worker that builds the thumbnail.

## State the symptom

Write what was expected, what happened, for which input, in which environment, running which version, and when. "Thumbnails are broken" can't be tested. "Photo 81, uploaded to the test environment at 14:02 UTC, has no thumbnail an hour later" can.

Then count. Three photos without a thumbnail and three thousand are different failures, and the distribution is evidence: all from one hour points to an event, a steady trickle points to a race or a rare input.

## Bisect the path

List every boundary the work crosses from input to result, including the parts this repository doesn't own: the broker, the relay, the proxy, the scheduler. Each boundary has a condition that must hold if everything before it worked. Find the last one that holds and the first one that doesn't. The defect is between them.

| Boundary | Condition | Observed |
|---|---|---|
| 1. Upload accepted | The access log has a `201` for photo 81 | Holds |
| 2. Row saved | The row exists | Holds |
| 3. Message on the topic | The topic's offset moved after 14:02 | **Fails** |
| 4. Worker read it | The worker logged photo 81 | Fails, as expected after 3 |

The thumbnail is missing in the worker, but the worker is innocent: the relay between 2 and 3 stopped. Reading the worker's code would never have shown that.

This is binary search. Checking the middle boundary first halves what is left, so eight boundaries take three observations, not eight. The same search works over history: `git bisect` finds the commit that broke a test in the logarithm of the number of commits.

## Know what a signal proves

Each signal answers one narrow question. Most wrong turns come from reading it as the answer to a wider one.

| Signal | What it proves | What it doesn't |
|---|---|---|
| The process is up and passes its liveness check | It answers that probe | That its background task is still running |
| The API answered `202 Accepted` | The request was taken | That the work finished |
| The row was committed | The state is durable | That anyone was told about it |
| The broker acknowledged the message | The broker has it | That a consumer processed it |
| No errors in the log | Nothing, by itself | That the code ran, or that the search was right |

Only the end of the path can confirm the whole path. That is the end-to-end argument: a check in the middle helps you locate a failure, and never replaces the check at the end.

An empty result needs a **control**. Before concluding "it never happened", run the same query for something you know happened. If that comes back empty too, the query is wrong, not the system.

## Test one hypothesis at a time

A hypothesis is useful when it predicts something you haven't looked at yet: "if the relay died at 14:00, no photo uploaded after 14:00 has a message". Look for the observation that would prove it false. One that only agrees with it may agree with three others as well.

- Change one variable per experiment. Two changes at once, and a good result doesn't say which one worked.
- Keep observations apart from inferences, in your notes and in the report: "the offset stopped at 14:00" is seen; "the relay lost its connection" is concluded.
- Save the evidence before a restart, a cleanup or a redeploy erases it.

## One symptom can have several causes

The mapping from cause to symptom is many-to-one. A missing thumbnail can come from a stopped relay, an unsupported format, or a worker that ran out of memory. Group the failures by what they have in common — the last boundary reached, the error, the hour — and explain each group.

Causes also hide each other. A stopped relay means no photo reaches the worker, so nobody sees that the worker rejects one format. After each fix, measure the symptom again, and treat what is left as a new search.

## Each environment is its own system

Two environments that run the same code still differ in configuration, credentials, data, history and traffic. A cause confirmed in one is only a hypothesis in the other. Check it there, with that environment's evidence, before saying "production has this too" or "production is safe".

The difference is also a tool. When one works and the other doesn't, list what differs and test the differences: it is a controlled experiment somebody already set up.

Put the environment, the version and the time zone next to every observation. A log in UTC compared with a report in local time invents a gap that isn't there.

## Fix the cause, then prove it

1. **Mitigate first when people are affected**, and call it that. Restarting the relay restores service; it doesn't explain why the relay stopped.
2. **Ask why it wasn't noticed.** The defect and the missing signal are two findings ([make it visible](failure-paths.md#make-it-visible)).
3. **Write the test that fails without the fix**, at the lowest level that can see it ([the test pyramid](test-pyramid.md)).
4. **Check the original symptom, where it was reported.** A green test isn't a thumbnail for photo 81.
5. **Repair what already failed.** A fix changes the future. The photos uploaded while the relay was down still need their thumbnails ([fixing data in place](../paradigms/declarative/database.md#fixing-data-in-place)).

If the cause isn't proven, say so: what was observed, which explanations remain, and which observation would separate them. That is a result. A confident guess is not.

## Applying it in each mode

| Mode | What to do |
|---|---|
| `develop` | For a defect, state the symptom, bisect the path and name the first boundary that fails before editing code. Report what was observed apart from what is inferred. Confirm the original symptom is gone, and say what happens to the items that already failed |
| `review-pr` | A `fix:` that doesn't name the cause, or that changes a place the evidence doesn't point at, is a question to the author. A fix with no test that fails without it is a major. A retry or a restart presented as the correction is a `suggestion:` to call it a mitigation |
| `review-code` | List the boundaries where work can stop with no signal, and what would show it |
| `review-inbox` | Apply the `review-pr` row while planning each PR |

## Sources

- Andreas Zeller, *Why Programs Fail*, 2nd ed. (Morgan Kaufmann, 2009): scientific debugging — hypothesis, prediction, experiment — and automated bisection by delta debugging.
- David J. Agans, *Debugging: The 9 Indispensable Rules* (AMACOM, 2002): "Quit Thinking and Look", "Divide and Conquer", "Change One Thing at a Time", "If You Didn't Fix It, It Ain't Fixed".
- J. H. Saltzer, D. P. Reed and D. D. Clark, "End-to-End Arguments in System Design" (*ACM Transactions on Computer Systems*, 1984): why a check at the ends can't be replaced by checks along the way.
- Betsy Beyer et al. (eds.), *Site Reliability Engineering* (O'Reilly, 2016), ch. 12 "Effective Troubleshooting".
- Richard I. Cook, "How Complex Systems Fail" (1998): failures need several contributing causes, and a single root cause is rarely the whole account.
