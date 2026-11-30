# Strategy

## Intent

Put each algorithm of a family behind one interface, so that the code using it doesn't change when the algorithm does, and the algorithm can be chosen at run time.

## Problem it solves

A search service ranks results with one of several algorithms, chosen at run time per tenant or per request from configuration: by relevance, by recency, by popularity. Each algorithm has its own settings and often its own state — a relevance model loaded at startup, popularity counts refreshed every hour — and new ones arrive regularly. The search code should depend on "a ranking", not on each algorithm. That is Strategy (GoF applicability, p. 316): a family of algorithms, chosen at run time, each one replaceable without touching the caller.

## Signals it's the wrong problem

- One implementation and nothing that selects another: a class named `*Strategy` for a single algorithm. [Pattern misuse](../../pattern-misuse.md) has this example.
- Several stateless classes with one method each, used as plain functions — `ImmediateRetry`, `OneSecondDelay`, `DoublingDelay`. These are lambdas: of a function type in Kotlin, of a functional interface in Java 8 and later.
- The strategies differ only by a number: that's one function with a parameter, not a family of algorithms.
- Callers can't choose without knowing each algorithm's internals. GoF advise Strategy only when the variation matters to clients (p. 318).
- The codebase already picks an implementation per case — an interface with a registry, an enum mapped to implementations, a dependency-injection qualifier. Add one implementation there instead of a new `*Strategy` interface and factory ([working in an existing codebase](../../../../../practices/existing-codebase.md#extend-dont-fork)).

## Structure

| Participant | Role |
|---|---|
| Strategy | The interface every algorithm implements |
| Concrete strategy | One algorithm, with its own configuration or state |
| Context | Holds a strategy chosen by a client or by configuration, calls it, and passes it the data it needs |

## Consequences

- Algorithms vary independently of the context; a new one is a new implementation, and the conditional that picked among them goes away.
- An alternative to subclassing the context once per algorithm, which would fix the choice at compile time.
- Whoever chooses must know how the strategies differ.
- One interface for all algorithms means simple strategies receive data they ignore.
- More objects; stateless strategies can be shared.

## Kotlin

Function types and lambdas absorb a stateless strategy: `(Int) -> Duration` is the whole interface for a retry delay (KiA §8.1; §8.1.6 makes this point about Strategy). A `fun interface` (Kotlin 1.4) gives the role a domain name and still takes lambdas:

```kotlin
fun interface RetryDelay {
    fun before(attempt: Int): Duration
}

val immediately = RetryDelay { Duration.ZERO }
fun fixed(delay: Duration) = RetryDelay { delay }
fun doubling(first: Duration) = RetryDelay { attempt -> first.multipliedBy(1L shl (attempt - 1)) }

class TrackingPoller(private val delay: RetryDelay) { /* waits delay.before(attempt) between tries */ }
// TrackingPoller(doubling(Duration.ofMillis(200))), TrackingPoller(immediately)
```

Keep a class when a strategy holds configuration, state or collaborators; it can still implement the `fun interface`. Replacing stateless strategy classes with lambdas is a `refactor:` commit, or `refactor!:` with a `BREAKING CHANGE:` footer when those classes are part of a published API that other teams compile against ([commit messages](../../../../../practices/pull-requests.md#commit-messages-and-titles)).

## Java

A lambda for a functional interface (Java 8): a standard one such as `Comparator<T>` or `LongUnaryOperator` for plumbing, your own when the role deserves a name in the domain. Strategies with state stay classes behind the same interface (`Map.copyOf` below needs Java 10):

```java
@FunctionalInterface
interface Ranking {
    double score(SearchHit hit);
}

final class Search {
    private final Map<RankingMode, Ranking> rankings;

    Search(Map<RankingMode, Ranking> rankings) {
        this.rankings = Map.copyOf(rankings);
    }

    double score(RankingMode mode, SearchHit hit) {
        return rankings.get(mode).score(hit);
    }
}
// new Search(Map.of(RankingMode.RELEVANCE, new RelevanceModel(weights), RankingMode.NEWEST, hit -> -hit.ageInDays()))
```

## Review checklist

- Do at least two algorithms exist today, and does something choose between them at run time?
- Is each strategy stateless with one method? Then a lambda of a function type or functional interface reads better than a class.
- Does the shared interface fit every algorithm, or do most of them ignore what they're given?
- Is the choice made in one place — configuration, a registry, the composition root — and not repeated at each call site?
- Is this the codebase's selection mechanism, or a second one beside an interface-and-registry that already picks per case?

## Related patterns

[State](state.md) has the same structure, but a state replaces itself while a strategy is chosen from outside. [Template Method](template-method.md) varies part of an algorithm through inheritance; Strategy varies all of it through delegation (p. 330). Stateless strategies make good [Flyweight](../structural/flyweight.md)s. A [Decorator](../structural/decorator.md) changes an object's skin; a strategy changes its guts (p. 179).

## Source

GoF, *Design Patterns*, Ch. 5, Strategy, p. 315.
