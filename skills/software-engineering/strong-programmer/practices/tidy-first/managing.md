# Managing tidyings

How to keep tidying cheap and easy to review: in its own commits, in short chains and small batches, for minutes rather than days — and what to do when it gets tangled with a behavior change (*Tidy First?*, Part II, and ch. 22 from Part III). The tidyings themselves are in [the 15 tidyings](tidyings.md); when to do them is in [first, after, later, never](README.md#first-after-later-never).

## Separate tidying

Tidyings go in their own commits, ideally their own PRs, and never in the commit that changes behavior (ch. 16).

- A reviewer can check a pure tidying for "nothing changed" and approve it quickly. A mixed diff makes them read every line for behavior.
- Keep the tidyings per PR few, and one kind per commit, so each diff tells one story.
- A tidying commit is `refactor:` — `style:` when it only touches formatting, `docs:` when it only touches comments — and the behavior change after it is `feat:` or `fix:` ([commit messages](../pull-requests.md#commit-messages-and-titles)).
- In a stack, the tidying PR sits below the behavior PR, so it can merge first even if the behavior change waits.

```text
refactor(loans): guard clauses in renew
refactor(loans): name the renewal-limit and waiting-hold conditions
feat(loans): block a renewal while another member's hold is waiting
```

## Chaining

One tidying often sets up the next, and a short chain turns into a bigger structural improvement (ch. 17). Common chains:

| After | Often next |
|---|---|
| Guard clauses | Explaining variables for the conditions, then Extract helper |
| Chunk statements | Explaining variables, Extract helper or Explaining comments for each chunk |
| Dead code | Reading order and Cohesion order: with less code, the right order shows |
| Normalize symmetries | Reading order: once parallel pieces look alike, they can sit together in a predictable order |
| New interface, old implementation | Move the callers over, then inline or delete the old interface |
| One pile | Chunk statements, then Extract helper along better lines |

- Each step is its own commit, with the tests green after it.
- Stop when the change you came for is easy. The chain serves the behavior change; it isn't a goal of its own.
- Don't change too much, too fast. A tidying that fails costs more than a series of small ones that worked: if a step breaks something, revert it and take a smaller one.

## Batch sizes

The more tidyings in one batch, the more it costs (ch. 18):

- it waits longer before it's integrated, and is more likely to collide with someone else's work;
- one of the tidyings is more likely to change behavior by accident, and that's harder to find;
- it's more tempting to tidy just because, not because the next change needs it.

Smaller batches pay a fixed cost more often: review, CI, deployment. Where review is slow, programmers batch more to avoid it. The better fix is to make that fixed cost small: a tidying PR that is small, purely structural and labelled as such gets reviewed in minutes. Keep a tidying batch fix-sized — under 200 changed lines — and on one theme, especially where review is slow.

## Rhythm

Tidying before a behavior change takes minutes to an hour (ch. 19). If it's taking longer, you've probably lost track of the smallest set of structure changes this behavior change needs: stop, commit what's done, make the behavior change, and note the rest as after or later.

A little tidying around each behavior change beats a long tidying phase followed by a long feature phase.

## Getting untangled

When tidyings and a behavior change end up mixed in one working copy, there are three ways out (ch. 20):

| Option | Trade-off |
|---|---|
| Ship it as it is | Quick, but impolite: the reviewer must check every line for behavior, and mistakes hide |
| Untangle it into separate commits or PRs | Polite, but splitting a mixed diff can be a lot of work; `git add -p` helps only when tidying and behavior sit in different hunks |
| Start over, tidying first | More work, but it leaves a clean chain of commits, and redoing the change with what you learned often shows a better way |

Usually, start over: keep the tangled branch as a reference, start a new branch from the base, make the tidyings as their own commits, then redo the behavior change on top. In `develop`, don't ship a mixed commit. If the user wants it shipped as it is, say in the PR description which commits mix structure and behavior.

## Beneficially relating elements

Beck defines software design as "beneficially relating elements" (ch. 22):

- **Elements** nest: tokens, expressions, statements, functions, objects and modules, systems. Each has a boundary.
- **Relationships** connect them: one element invokes, publishes to, listens to or refers to another.
- **Design moves** are few: create or delete elements, create or delete relationships, and increase the benefit of a relationship.

For example, a caller that computes `slot.capacity - slot.bookedSeats` has two relationships with `Slot`; calling `slot.seatsLeft()` instead leaves one, at the cost of one more method on `Slot` — the move behind Feature Envy in [code smells](../../paradigms/imperative/object-oriented/code-smells.md). Tidying makes these moves at the small end, on statements, functions and classes, so that the next behavior change touches as few elements as possible — ideally one.

Layers are the large-scale version: [layers and hexagonal architecture](../layers-and-hexagonal/README.md).

## Sources

- Kent Beck, *Tidy First?* (O'Reilly, 2023), Part II, ch. 16–20, and Part III, ch. 22.
- Paweł Kardaś, [reading notes on *Tidy First?*](https://github.com/pkardas/notes/blob/master/books/tidy-first.md).
