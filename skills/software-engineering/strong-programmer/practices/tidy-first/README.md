# Tidy First

A tidying is a small structural change that makes the next behavior change easier; the question is always *whether* to tidy, and *when* — the question mark in the title of Kent Beck's *Tidy First?*. The moves themselves are in [the 15 tidyings](tidyings.md); how to sequence and batch them is in [managing tidyings](managing.md).

## Structure vs behavior

Every change is one of two kinds (*Tidy First?*, ch. 23):

- **Behavior** is what the code computes. Beck characterizes it by input/output pairs — these inputs give these outputs — and invariants — rules that always hold. Users see behavior changes.
- **Structure** is how the code is arranged: names, order, functions, classes, modules and how they depend on each other. A structure change leaves behavior alone; it changes only how hard the next change will be.

Behavior is the value the software delivers today. Structure is the option to change that behavior cheaply tomorrow.

Keep the two apart:

- **One kind per commit.** Never mix structure and behavior in a commit or a review finding, and keep them in separate pull requests when you can. A reviewer can check a pure tidying for "nothing changed" quickly; a mixed diff makes them read every line for behavior, and the change that matters hides among the tidyings.
- **The tests tell you which kind it was.** After a tidying, the existing tests pass without changing any expected result. If you had to change an expected value, it was a behavior change.
- **Make it safe to check.** Prefer the IDE's automated refactorings (rename, extract, inline). Where the code has no tests and the move isn't automated, pin today's behavior first with characterization tests ([legacy code](../existing-codebase.md#legacy-code)).
- **A smell fix is a tidying; a bug fix isn't.** Fixing a code smell is structural ([keep it structural](../../paradigms/imperative/object-oriented/code-smells.md#how-to-use-this-list)). A bug you find while tidying is a behavior change: note it and finish the tidying. Fix it in its own `fix:` commit, with a test, when it's small and in the code you're changing; otherwise record it — an issue, the report — and leave it out of this change.

## First, after, later, never

Ask the question for each tidying you notice, not for the code as a whole (ch. 21):

| When | Pick it if | Example |
|---|---|---|
| **First** | The tidying makes this change easier and pays for itself within it: the code becomes clear enough to change, or the change gets smaller. You know what to tidy and how, and it's cheap | Before adding a waitlist rule to a booking check written as one long `&&`, name its parts with explaining variables, so the new rule is one more named condition |
| **After** | The change is done and you'll be back in this code soon. Tidying now, while you still understand it, costs less than relearning it next time | You added a renewal limit to library loans and saw the due-date arithmetic copied into three places that next week's holiday-calendar change touches too: normalize them in a follow-up commit |
| **Later** | It's worth doing but doesn't pay off in this change: a big batch with no immediate payoff, a payoff that comes eventually, work that splits into small pieces. Write it down and batch it | Every exporter reads its settings from a global map: an issue for a series of small explicit-parameter PRs |
| **Never** | The code won't change again, or there's nothing to learn from improving it | A batch job that's deleted after next month's migration; generated code |

Tidy first only what the change in hand needs; everything else is after, later or never. When you're unsure, it's later: write it down where the team will find it — an issue, a TODO with the issue link, the report's **Tidy First** section.

## The economics

Beck frames the decision in money (ch. 24–28):

- **A dollar today is worth more than a dollar tomorrow.** Behavior that ships sooner earns sooner, and money spent later costs less. On its own, this argues for changing behavior now and tidying after, or never.
- **Structure is an option.** A good structure earns nothing by itself; it buys the right to make future behavior changes cheaply. Options are worth more when the future is uncertain: when you can't tell which change comes next, structure that keeps many of them cheap is worth more.
- **Reconcile the two for each change.** Tidy first when the tidying plus the now-easier change costs less than the change alone: you win in this change. When it doesn't, tidying first is a bet on the changes after this one; make it only when they're likely and near. Otherwise, tidy after, or later.
- **Most tidyings are reversible.** You can inline the helper you extracted as easily as you extracted it, so tidyings deserve little ceremony: small commits and a quick review, no design debate. Behavior changes often can't be taken back — a migration has already rewritten the rows — and neither can structure changes that others depend on: a published API, a stored format, a service boundary. Review those like behavior.

## Coupling and cohesion

Why some changes stay small and others cascade (ch. 29–32):

- **Coupling.** Two elements are coupled with respect to a change if changing one requires changing the other — Beck's definition, built on Yourdon and Constantine's *Structured Design*. Coupling is always about a particular change: a password validator and the sign-up hint that describes its rules are coupled with respect to the password rules, not with respect to a new log line in either.
- **Constantine's equivalence.** The cost of software is roughly the cost of changing it. Most of that cost comes from a few big changes, and changes get big because coupling makes them cascade. So the cost of software is, roughly, its coupling.
- **Decoupling costs too.** An interface, an indirection, a mapping layer, a second module — each costs something to build and to read. Remove the coupling that the changes you actually make keep hitting, and live with the rest; much existing coupling was a reasonable choice when it was made.
- **Cohesion.** Put elements that change together close together: in the same function, class, file or package. When you can't remove a coupling, make it local — [cohesion order](tidyings.md#cohesion-order), or extract the coupled parts into an element of their own — so the next change touches one place.

A second way to do the same job is coupling by another name: every later change to that job has to be made, or translated, in both ([extend, don't fork](../existing-codebase.md#extend-dont-fork)).

At the architecture scale, the same idea is the dependency rule: [layers and hexagonal architecture](../layers-and-hexagonal/README.md).

## In each mode

In every mode, tidy toward the codebase's conventions, not your preferences: a tidying that introduces a new style is a second way to do the same thing ([working in an existing codebase](../existing-codebase.md)).

- `develop`: tidy first only what this change needs. Each tidying is its own commit — in its own PR when you can — and the behavior commit comes last, with its test. When the new behavior needs a new shape, such as an enum or a parameter object in place of flags, the shape is a tidying too: add it first with only today's cases, keep the callers working, and let the behavior commit add the new case. A tidying commit is `refactor:` — `style:` or `docs:` when it only touches formatting or comments — and the behavior change after it is `feat:` or `fix:` ([commit messages](../pull-requests.md#commit-messages-and-titles)). Reformatting or re-wrapping a file you also change for behavior is a tidying too: its own `style:` commit, first, so the behavior diff shows only the real change. Under **Tidyings** in the report, list every tidying you noticed: the ones you did, in commit order, each with one line on how it makes this change easier, and the ones you left, each labelled after, later or never, with a one-line reason.
- `review-pr`: when a PR mixes tidying and behavior, suggest splitting it, tidyings below and the behavior change on top (`suggestion:`). A `refactor:` commit that changes behavior is a major ([reading commit messages](../pull-requests.md#when-you-review-one)): reviewers skim it as safe, and release tooling releases nothing for it. Tidying ideas go under the report's **Tidy First** section, each with the tidying's name, where it applies, its label — first, after, later or never — and why, and never as blockers.
- `review-code`: group the tidyings into small "later" batches the team can open as PRs, each on one theme.

Tidying PRs are usually fix-sized: under 200 changed lines.

## Sources

- Kent Beck, *Tidy First? A Personal Exercise in Empirical Software Design* (O'Reilly, 2023): ch. 21 "First, After, Later, Never"; ch. 23 "Structure and Behavior"; ch. 24–28 on time value, options and reversible structure changes; ch. 29–32 on coupling, Constantine's equivalence and cohesion.
- Edward Yourdon and Larry L. Constantine, *Structured Design* (1979): the idea of coupling that Beck builds on.
- Paweł Kardaś, [reading notes on *Tidy First?*](https://github.com/pkardas/notes/blob/master/books/tidy-first.md), chapter by chapter up to ch. 24.
