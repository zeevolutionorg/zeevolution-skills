# Knowledge map

What `strong-programmer` knows and how deep. Open a node only when the task needs it.

**Status:** ✅ detailed · 🌱 fundamentals only · 🔜 planned (no file yet — work from general knowledge and say so in the report) · — not applicable

## Paradigms and approaches

- 🌱 [Programming paradigms](paradigms/README.md) — imperative vs declarative, and how to tell which approach code is written in
  - 🌱 [Imperative](paradigms/imperative/README.md) — say *how*, step by step, changing state
    - 🌱 [Procedural](paradigms/imperative/procedural.md) — procedures over shared data
    - ✅ [Object-oriented](paradigms/imperative/object-oriented/README.md) — objects bundle state with behavior
      - ✅ [Principles: GoF principles, SOLID](paradigms/imperative/object-oriented/principles.md)
      - ✅ [Code smells and anti-patterns](paradigms/imperative/object-oriented/code-smells.md)
      - ✅ [Pattern misuse](paradigms/imperative/object-oriented/pattern-misuse.md) — the right pattern for the wrong problem
      - ✅ [Domain-driven design building blocks](paradigms/imperative/object-oriented/domain-driven-design.md)
      - ✅ [Design patterns](paradigms/imperative/object-oriented/design-patterns/README.md) — the 23 GoF patterns and how to choose
        - ✅ Creational — [Abstract Factory](paradigms/imperative/object-oriented/design-patterns/creational/abstract-factory.md) · [Builder](paradigms/imperative/object-oriented/design-patterns/creational/builder.md) · [Factory Method](paradigms/imperative/object-oriented/design-patterns/creational/factory-method.md) · [Prototype](paradigms/imperative/object-oriented/design-patterns/creational/prototype.md) · [Singleton](paradigms/imperative/object-oriented/design-patterns/creational/singleton.md)
        - ✅ Structural — [Adapter](paradigms/imperative/object-oriented/design-patterns/structural/adapter.md) · [Bridge](paradigms/imperative/object-oriented/design-patterns/structural/bridge.md) · [Composite](paradigms/imperative/object-oriented/design-patterns/structural/composite.md) · [Decorator](paradigms/imperative/object-oriented/design-patterns/structural/decorator.md) · [Facade](paradigms/imperative/object-oriented/design-patterns/structural/facade.md) · [Flyweight](paradigms/imperative/object-oriented/design-patterns/structural/flyweight.md) · [Proxy](paradigms/imperative/object-oriented/design-patterns/structural/proxy.md)
        - ✅ Behavioral — [Chain of Responsibility](paradigms/imperative/object-oriented/design-patterns/behavioral/chain-of-responsibility.md) · [Command](paradigms/imperative/object-oriented/design-patterns/behavioral/command.md) · [Interpreter](paradigms/imperative/object-oriented/design-patterns/behavioral/interpreter.md) · [Iterator](paradigms/imperative/object-oriented/design-patterns/behavioral/iterator.md) · [Mediator](paradigms/imperative/object-oriented/design-patterns/behavioral/mediator.md) · [Memento](paradigms/imperative/object-oriented/design-patterns/behavioral/memento.md) · [Observer](paradigms/imperative/object-oriented/design-patterns/behavioral/observer.md) · [State](paradigms/imperative/object-oriented/design-patterns/behavioral/state.md) · [Strategy](paradigms/imperative/object-oriented/design-patterns/behavioral/strategy.md) · [Template Method](paradigms/imperative/object-oriented/design-patterns/behavioral/template-method.md) · [Visitor](paradigms/imperative/object-oriented/design-patterns/behavioral/visitor.md)
    - 🌱 [Parallel](paradigms/imperative/parallel.md) — several steps at the same time; request context does not cross a later delivery
  - 🌱 [Declarative](paradigms/declarative/README.md) — say *what* you want; the runtime decides how
    - 🌱 [Logic](paradigms/declarative/logic.md) — facts and rules
    - 🌱 [Functional](paradigms/declarative/functional.md) — pure functions over immutable values
    - 🌱 [Database](paradigms/declarative/database.md) — set-based queries; column comments, readers that wait for the schema, and data fixes that are safe to run again

## Languages

- 🌱 [Language registry and version detection](languages/README.md)
  - ✅ [Kotlin features by version](languages/kotlin/versions.md)
  - ✅ [Kotlin for object-oriented code](languages/kotlin/object-oriented.md)
  - ✅ [Java features by version](languages/java/versions.md)
  - ✅ [Java for object-oriented code](languages/java/object-oriented.md)

| Language | Procedural | Object-oriented | Parallel | Logic | Functional | Database |
|---|---|---|---|---|---|---|
| 🌱 [Kotlin](languages/kotlin/README.md) | 🌱 | ✅ | 🌱 | — | 🌱 | — |
| 🌱 [Java](languages/java/README.md) | 🌱 | ✅ | 🌱 | — | 🌱 | — |

## Practices (any paradigm)

- ✅ [Pull requests](practices/pull-requests.md) — size, stacking, drafts, descriptions, reviewing; a reader of a new column stays a draft
- ✅ [Test names](practices/test-names.md) — `should <outcome> when <condition>`, in every mode
- ✅ [Writing for readers](practices/writing-for-readers.md) — code and comments are an essay for a person, not a lookup token; a comment that names the thread must be true
- ✅ [The test pyramid](practices/test-pyramid.md) — which test covers which responsibility: unit, narrow integration, contract, UI, end-to-end; prove the handoff, not the prelude; clear a static stand-in before the act
- ✅ [Validating your work](practices/validating-work.md) — run what CI runs; in `develop`, stay on the open PR's checks until green; tell a broken runner from a broken change
- ✅ [Diagnosing](practices/diagnosing.md) — bisect the path from input to result, know what a signal proves, one symptom with several causes, each environment on its own evidence
- ✅ [Failure paths](practices/failure-paths.md) — the point of no return, swallowed errors, retries, transaction boundaries; optional metadata must not fail the write; a failed call still leaves a record; locks that expire, retries that end in a state, alerts proven to fire, no personal data in errors
- ✅ [Contracts and rollouts](practices/public-contracts.md) — additive changes, finding consumers, switches and rollback; one source for a generated rule; a derived caller is not a client parameter; a refusal is its own error; retiring a switch
- ✅ [Self-review](practices/self-review.md) — read your own diff as a reviewer would, before opening the PR; leave a handler this change does not call untouched
- ✅ [Review inbox](practices/review-inbox.md) — every PR waiting on you: dry-run plan, thread follow-up, verdicts, stop-and-report
- ✅ [PR feedback](practices/pr-feedback.md) — `develop` answers comments on its own PR: accept, decline, ask or defer, dry-run first, never resolves the reviewer's thread unless you ask
- ✅ [Review comments](practices/review-comments.md) — inline on the line, polite and didactic, with an example and a suggested change
- ✅ [Working in an existing codebase](practices/existing-codebase.md) — read before you write, reuse its patterns, legacy code
- ✅ [Tidy First](practices/tidy-first/README.md) — small structural changes before, after, or instead of a behavior change
  - ✅ [The 15 tidyings](practices/tidy-first/tidyings.md)
  - ✅ [Managing tidyings](practices/tidy-first/managing.md)
- ✅ [Layers and hexagonal architecture](practices/layers-and-hexagonal/README.md) — the application core, ports and adapters, the dependency rule; temporary checks stay at the entry
  - ✅ [Layers in every paradigm](practices/layers-and-hexagonal/paradigms.md)
  - ✅ [Layers in Kotlin and Java](practices/layers-and-hexagonal/in-kotlin-and-java.md)
