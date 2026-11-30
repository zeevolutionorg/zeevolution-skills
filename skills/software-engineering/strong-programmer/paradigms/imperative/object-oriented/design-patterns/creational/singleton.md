# Singleton

## Intent

Guarantee that a class has exactly one instance and give everyone one well-known way to reach it.

## Problem it solves

Some things must exist once per process: a registry of hardware devices, a process-wide time source, the root of a plugin system. Creating two would split state that must stay whole.

## Signals it's the wrong problem

- The "single instance" is really a dependency that the caller should receive — a configuration, a repository, a client. Global access hides the dependency and makes tests share state.
- The class holds mutable state that many callers change: that's global mutable data with a pattern name.
- Only one instance exists *today* because the app happens to create one. That's a wiring decision for the composition root, not a property of the class.
- The codebase already solves this another way: a dependency-injection container or a composition root decides lifetimes. Register one instance there instead of adding a second mechanism ([working in an existing codebase](../../../../../practices/existing-codebase.md#extend-dont-fork)).
- See [pattern misuse](../../pattern-misuse.md).

## Structure

| Participant | Role |
|---|---|
| Singleton | Hides its constructor, holds the single instance, and exposes it through one access point |
| Client | Reaches the instance only through that access point |

## Consequences

- One controlled instance and lazy creation, if wanted.
- Global access couples every caller to the concrete class and to its lifetime; tests can't swap it without hooks.
- Thread-safe lazy creation is easy to get wrong when written by hand.

## Kotlin

An `object` declaration is a singleton (Kotlin 1.0, KiA §4.4.1), and Kotlin initializes it thread-safely on first access ([Object declarations and expressions](https://kotlinlang.org/docs/object-declarations.html)). Hand-written `getInstance()` with double-checked locking is never needed.

```kotlin
object SystemTimeSource : TimeSource {
    override fun now(): Instant = Instant.now()
}
```

Prefer passing `TimeSource` to the classes that need it, and let the composition root decide that `SystemTimeSource` is the one instance.

## Java

An enum with one constant is the simplest thread-safe singleton; the holder idiom gives lazy creation. Both work on Java 8.

```java
public enum SystemTimeSource implements TimeSource {
    INSTANCE;

    @Override
    public Instant now() {
        return Instant.now();
    }
}
```

In dependency-injection containers, a singleton-scoped bean gives one instance without the pattern's global access.

## Review checklist

- Does the class need to be single, or does the app just create one?
- Is it injected where used, or reached through a global accessor?
- Does it hold mutable state? Who changes it, and is that safe across threads?
- Is the hand-written lazy initialization replaceable by `object` (Kotlin) or an enum or holder (Java)?
- Can tests replace it?
- Does the codebase already manage lifetimes in a container or composition root, making this a second mechanism beside it?

## Related patterns

[Abstract Factory](abstract-factory.md), [Builder](builder.md) and [Prototype](prototype.md) can be implemented as singletons. [Facade](../structural/facade.md) objects are often single.

## Source

GoF, *Design Patterns*, Ch. 3, Singleton, p. 127.
