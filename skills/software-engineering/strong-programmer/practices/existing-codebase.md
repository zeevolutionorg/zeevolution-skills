# Working in an existing codebase

A strong programmer changes a codebase the way it already works. A long-lived codebase already answers most of the questions a task raises — how errors travel, how dependencies are wired, how data is read, how tests are written — so reuse those answers. A new mechanism next to an old one doesn't replace it: it adds a second thing every reader must learn, and complexity grows unless someone does the work to reduce it (Lehman). Being able to use a newer idiom or pattern is not a reason to use it.

## Read before you write

Before writing code, find out how the codebase already does what the task needs.

| Look for | Where |
|---|---|
| How errors travel: exceptions, result types, error codes | The code next to your change, its callers, the error handlers at the edges |
| How dependencies are wired | Constructors, the dependency-injection configuration, factories, module setup |
| How data is read and written | Repositories, data-access objects, query builders, migrations |
| How external calls are made: the shared client and its retries, timeouts and auth | The clients that already call other services, and their configuration |
| Names and where files go | Sibling packages and files that do the same kind of job |
| How tests are written: the framework, fakes or mocks, fixtures, naming | The tests of the code next to your change |
| What's on its way out | `@Deprecated`, ADRs, `docs/`, `CONTRIBUTING`, `AGENTS.md`, migration tickets, TODOs with an issue link |

Then find two or three **precedents**: places that already make the same kind of change you're about to make — another adapter, another endpoint, another exporter. Read them and their tests. Run `git log` on them to see whether the pattern is still being written or is being removed. Name the precedent you followed, so the reviewer can compare.

## Conventions, accidents and debt

Not every pattern in a codebase deserves a copy. Decide which kind you're looking at.

| Kind | How to recognize it | What to do |
|---|---|---|
| Convention | Most code in the area does it one way; tests and docs assume it | Follow it, even where you'd have designed it differently |
| Accident | One or two places differ, with no reason in the history, the tests or the docs | Follow the majority; don't copy the outlier, and don't fix it inside an unrelated change |
| Debt with a direction | It's deprecated, or an ADR, ticket or doc names the replacement, or recent commits consistently use one; a migration is under way | New code uses the target; leave the old code to the migration |
| Hazard | The convention itself causes bugs, data loss or security issues: string-built SQL, swallowed exceptions | Don't copy it; write the new code safely inside the same structure, and raise the hazard as its own finding or issue |

Two cases have no clear majority:

- **Several ways already**, such as three error styles or two HTTP clients. Follow the one in the area you're changing, or the one recent commits use; never add another.
- **No precedent at all.** You are setting the convention: keep it simple, and say so under **Design choices** so the reviewer can weigh it.

When you can't tell which kind it is, ask. In a report, say which kind you assumed.

## Extend, don't fork

One way to do a thing, even an old one, beats two ways. Each parallel mechanism — a second error contract, a second client for the same service, a second registry, a second test style — makes readers learn both and callers translate between them. It usually ends half-migrated: the old code stays because nobody owns removing it, and the new code stays because something now depends on it. What's left behind hardens into a [lava flow](../paradigms/imperative/object-oriented/code-smells.md#object-oriented-anti-patterns): code nobody dares remove.

- Add an implementation to the existing abstraction before adding an abstraction: a class behind the existing interface, an enum constant, a handler in the existing registry.
- Match the neighbors: structure, names, error handling, logging, test style. One exception: commit messages and PR titles follow [Conventional Commits](pull-requests.md#commit-messages-and-titles) by default, even where the history doesn't, unless the user asks otherwise or the repository enforces another format.
- Keep the codebase's idioms. The language version says what compiles; the codebase says what fits. A newer idiom in one file is a second style — adopt it across an area deliberately, as its own change.
- A new library or framework for a job the codebase already does is a team decision, not part of a feature.
- The codebase's mechanism is often already the pattern: an interface with one implementation per case, picked from a registry, is Strategy. Before adding a pattern, look for the codebase's version of it — [pattern misuse](../paradigms/imperative/object-oriented/pattern-misuse.md) has the full check.

For example, a Kotlin service exports reports as CSV or PDF, and the task is to add XLSX. The service already has one way to pick an exporter:

```kotlin
enum class Format { CSV, PDF }

interface ReportExporter {
    val format: Format
    fun export(report: Report): ByteArray
}

class CsvExporter : ReportExporter { /* ... */ }
class PdfExporter : ReportExporter { /* ... */ }

class ReportService(exporters: List<ReportExporter>) {
    private val byFormat = exporters.associateBy { it.format }

    fun export(report: Report, format: Format): ByteArray = byFormat.getValue(format).export(report)
}
```

The fork adds a second way next to it, and a branch every later format will copy:

```kotlin
enum class Format { CSV, PDF, XLSX }

interface ExportStrategy { fun export(report: Report): ByteArray }
class XlsxExportStrategy : ExportStrategy { /* ... */ }
object ExportStrategyFactory { fun forFormat(format: Format): ExportStrategy = XlsxExportStrategy() }

// in ReportService
fun export(report: Report, format: Format): ByteArray =
    if (format == Format.XLSX) ExportStrategyFactory.forFormat(format).export(report)
    else byFormat.getValue(format).export(report)
```

The extension adds one enum constant and one class, and leaves `ReportService` alone:

```kotlin
enum class Format { CSV, PDF, XLSX }

class XlsxExporter : ReportExporter {
    override val format = Format.XLSX
    override fun export(report: Report): ByteArray { /* ... */ }
}
```

`XlsxExporter` is registered the way `CsvExporter` is, and its tests follow `CsvExporter`'s tests.

## When the existing way is the problem

Sometimes the codebase's way is what's wrong. Pick the cheapest option that works:

1. **Work within it and record the problem** — a follow-up issue, or a review finding. Most changes stop here. Recording it boards up the broken window; copying it breaks another.
2. **Contain it**: wrap the bad part behind a seam your new code calls, so it doesn't spread.
3. **Fix it in place**, everywhere it appears, as its own behavior-preserving `refactor:` change — before or after the feature, never mixed into it.
4. **Migrate deliberately** when it's too big for one change: agree on the target with the team (an ADR, or an issue with an owner), put the new way behind the interface callers already use, move callers over in small PRs, and delete the old way at the end. Inside a codebase this is branch by abstraction; at the scale of a whole system, the strangler fig.

Never introduce a new way for one case and leave "we'll move the rest later" without an owner and a plan.

## Legacy code

Old code that works carries knowledge nobody wrote down. Change it carefully:

- **Chesterton's fence.** Before removing or simplifying something that looks pointless — a strange check, a retry, a sleep, a special case — find out why it's there: `git log -L` or `git blame`, the linked ticket, the tests, the comments, the people. Remove it only when you know why it's there and that the reason no longer holds, and say what you found.
- **Pin behavior first.** Feathers defines legacy code as code without tests. Before changing it, write characterization tests that record what it does today, odd parts included. Changing an odd behavior is a behavior change: its own `fix:` commit, its own test, called out in the PR.
- **Change at a seam.** A seam is a place where behavior can change without editing the tangled code: a constructor parameter, an interface, an overridable method. Put new behavior in a new method or class the old code calls (sprout), or wrap the old call (wrap), instead of growing the tangled method.
- **Keep the diff proportional.** Unrelated cleanup goes in its own commits, ideally its own PR; a rewrite is never a side effect of a feature. Big-bang rewrites of working systems rarely pay off; replace in slices.
- **Observable behavior is a contract.** With enough callers, someone depends on behavior nobody documented — an error message, an ordering, a timing (Hyrum's law). Treat it as a contract until you've shown nobody relies on it.

## Applying it in each mode

- `develop`: name the precedents you followed under **Design choices** and in the PR description. Improvements to the existing way go in their own commits, ideally their own PRs (Tidy First, step 4 of the router).
- `review-pr`: check fit before style. A change that adds a second way to do something the codebase already does is a major finding: ask for the existing mechanism, or for the agreed migration plan. It's a blocker when it bypasses a safeguard the existing way provides — retries, auth, transactions, error reporting. Code that follows an established convention isn't a finding just because a newer idiom exists; at most it's a `suggestion:` for a codebase-wide change. New code that copies a hazard is a blocker when it risks security or data loss, a major otherwise; copying debt whose replacement is agreed is a major; other copied debt is a `suggestion:`.
- `review-code`: judge each area against the codebase's own conventions first, then against general practice. Recommend an incremental path — what to fix in place, what to migrate and in what order — never "rewrite it".

## Sources

- Michael Feathers, *Working Effectively with Legacy Code* (2004): legacy code as code without tests; the seam model (chapter 4); sprout and wrap (chapter 6); characterization tests (chapter 13).
- Martin Fowler, "Strangler Fig Application" (2004, titled "StranglerApplication" until 2019), and "Branch By Abstraction" (2014), on his website; branch by abstraction was named by Paul Hammant (2007).
- M. M. Lehman, "Programs, Life Cycles, and Laws of Software Evolution", *Proceedings of the IEEE* (1980): continuing change and increasing complexity.
- Andrew Hunt and David Thomas, *The Pragmatic Programmer* (1999): software entropy and broken windows.
- William J. Brown et al., *AntiPatterns* (1998): the Lava Flow antipattern — dead or obsolete code frozen in place.
- G. K. Chesterton, *The Thing* (1929): the fence.
- Hyrum Wright's observation, known as Hyrum's law: with enough users, every observable behavior is depended on by somebody.
