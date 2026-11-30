# Decorator

## Intent

Add a responsibility to one object at run time by wrapping it in another object with the same interface.

## Problem it solves

Some objects need extra behavior around their work — caching, retries, metrics, auditing — and the combination differs by caller or by deployment. A subclass per combination multiplies classes (`CachingRetryingExchangeRates`, `RetryingExchangeRates`, …). A decorator implements the same interface, holds the object it wraps, does its extra step before or after forwarding, and stacks with other decorators.

## Signals it's the wrong problem

- Only one combination is ever built, it never changes, and the extra step is never tested or reused apart from the work. One class reads more easily than a stack of one. A single decorator kept for its own tests is fine, without an abstract `Decorator` base class (GoF p. 179).
- The decorator changes the interface: other argument or result types, or methods dropped. That's an [Adapter](adapter.md), and callers can no longer use it in place of the original. Extra methods don't break that — GoF allow them (p. 176) — but callers that use them depend on that decorator being in the stack, so keep them rare.
- The order of the stack matters and nobody wrote it down: caching outside retries behaves differently from retries outside caching. Build the stack in one place and test that order.
- The codebase already has an interceptor or middleware chain for this — HTTP client interceptors, servlet filters, framework aspects, a resilience library's wrappers. Add one link to that chain instead of a second wrapping mechanism ([working in an existing codebase](../../../../../practices/existing-codebase.md#extend-dont-fork)).
- See [pattern misuse](../../pattern-misuse.md).

## Structure

| Participant | Role |
|---|---|
| Component | The interface clients use |
| Concrete component | The object that does the core work |
| Decorator | Implements the component interface, holds a component, and forwards to it |
| Concrete decorator | Adds one responsibility before or after forwarding |

## Consequences

- More flexible than inheritance: responsibilities are attached and removed at run time and mixed freely, even twice.
- Classes stay small: each concern is its own class, paid for only where it's used.
- A decorated object is not the object inside it: identity checks see the wrapper.
- Many small look-alike objects: easy to configure for those who know them, harder to learn and debug, since every call passes through each layer.

## Kotlin

Class delegation with `by` (KiA §4.3.3) generates the forwarding: override only the method you decorate.

```kotlin
interface ExchangeRates {
    fun rate(base: Currency, quote: Currency): BigDecimal
    fun supported(): Set<Currency>
}

class CachingExchangeRates(private val inner: ExchangeRates) : ExchangeRates by inner {
    private val cache = ConcurrentHashMap<Pair<Currency, Currency>, BigDecimal>()

    override fun rate(base: Currency, quote: Currency): BigDecimal =
        cache.getOrPut(base to quote) { inner.rate(base, quote) }
}
```

The flip side: a method added to the interface later is forwarded silently, undecorated. Build the stack in one place — `RetryingExchangeRates(CachingExchangeRates(HttpExchangeRates(client)))` — usually the composition root.

## Java

Java has no shortcut: implement the interface and forward every method by hand, on every version.

```java
public final class CachingExchangeRates implements ExchangeRates {
    private final ExchangeRates inner;
    private final Map<String, BigDecimal> cache = new ConcurrentHashMap<>();

    public CachingExchangeRates(ExchangeRates inner) {
        this.inner = inner;
    }

    @Override
    public BigDecimal rate(Currency base, Currency quote) {
        return cache.computeIfAbsent(base + "/" + quote, key -> inner.rate(base, quote));
    }

    @Override
    public Set<Currency> supported() {
        return inner.supported();
    }
}
```

When the addition is a derived operation every implementation should have — `convert` built on `rate` — a default method on the interface (Java 8) is simpler than a wrapper.

## Review checklist

- Does the decorator keep the component's interface, so callers can use it wherever they use the component?
- Does each decorator add one responsibility, and is the stack built in one place, with its order stated and tested?
- With Kotlin `by`: should any of the forwarded methods be decorated too, including ones added later?
- Is it named for what it adds (`CachingExchangeRates`), not `*Adapter` or `*Wrapper`?
- Is it the codebase's only wrapping mechanism for this concern, not a second one beside an existing interceptor or middleware chain?

## Related patterns

An [Adapter](adapter.md) changes an object's interface; a decorator keeps it and changes its responsibilities. A decorator looks like a [Composite](composite.md) with one child, but it adds behavior instead of aggregating. A [Proxy](proxy.md) can be built the same way and controls access instead. [Strategy](../behavioral/strategy.md) changes an object's internals where a decorator changes its outside; Strategy is the better choice when the component is too heavy to wrap.

## Source

GoF, *Design Patterns*, Ch. 4, Decorator, p. 175.
