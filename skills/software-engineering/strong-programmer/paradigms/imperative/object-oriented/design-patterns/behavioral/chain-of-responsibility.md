# Chain of Responsibility

## Intent

Give several objects a chance to handle a request, tried in order, so the sender never names the one that handles it.

## Problem it solves

A request can be answered by one of several candidates, and which one depends on the request and on what's configured at run time. A display-language lookup tries the user's saved preference first, then their organization's default, then the browser's `Accept-Language` header, and falls back to a default. An HTTP stack lets authentication, rate limiting and caching each answer a request or pass it on. The sender shouldn't know the candidates, and the list changes without changing the sender.

## Signals it's the wrong problem

- Every handler always runs, in a fixed order, and none can stop the request: that's a pipeline, or a plain sequence of calls.
- There is one handler, or the sender already knows which one applies: call it.
- The order decides the result, but it's spread over registrations nobody reads together, so reordering them changes behavior silently: list the handlers in one place, in order, with a test that pins it.
- The codebase already solves this another way — the web framework's filter or interceptor chain, a handler registry, a rules table. Add a handler there instead of a second chain ([working in an existing codebase](../../../../../practices/existing-codebase.md#extend-dont-fork)).
- See [pattern misuse](../../pattern-misuse.md).

## Structure

| Participant | Role |
|---|---|
| Handler | Declares how a request is handled; optionally holds the link to the next handler |
| Concrete handler | Handles the requests it's responsible for and passes the others to its successor |
| Client | Sends the request to the first handler in the chain |

## Consequences

- The sender and the handlers don't know each other; each handler knows at most its successor.
- Handlers can be added, removed or reordered at run time, by configuration.
- Nothing guarantees a handler: a request can fall off the end, so the chain needs a defined result for "nobody handled it".
- The behavior depends on the order, which lives in wiring code a reader may not find from the call site.
- A generic request type that every handler inspects and casts gives up type safety (GoF p. 348).

## Kotlin

When handlers are stateless and either answer or decline, the chain is a list of functions tried in order (KiA §8.1). `firstNotNullOfOrNull` (Kotlin 1.5) returns the first non-null answer.

```kotlin
data class LocaleRequest(val userId: String, val organizationId: String, val acceptLanguage: String?)

class LocaleLookup(
    private val handlers: List<(LocaleRequest) -> Locale?>,
    private val fallback: Locale,
) {
    fun localeFor(request: LocaleRequest): Locale =
        handlers.firstNotNullOfOrNull { it(request) } ?: fallback
}

val locales = LocaleLookup(listOf(preferences::localeFor, organizations::localeFor, ::fromAcceptLanguage), fallback = Locale.ENGLISH)
```

The order is now in one list, in one place. Keep handler classes with an explicit successor when a handler acts and then passes the request on, or wraps the rest of the chain — the shape of filters and interceptors.

## Java

Stateless handlers can be a list of `Function`s (Java 8) returning `Optional`, tried in order. `List.copyOf` needs Java 10.

```java
final class LocaleLookup {
    private final List<Function<LocaleRequest, Optional<Locale>>> handlers;
    private final Locale fallback;

    LocaleLookup(List<Function<LocaleRequest, Optional<Locale>>> handlers, Locale fallback) {
        this.handlers = List.copyOf(handlers);
        this.fallback = fallback;
    }

    Locale localeFor(LocaleRequest request) {
        for (Function<LocaleRequest, Optional<Locale>> handler : handlers) {
            Optional<Locale> locale = handler.apply(request);
            if (locale.isPresent()) {
                return locale.get();
            }
        }
        return fallback;
    }
}
```

Servlet filters and HTTP-client interceptors are the classic chain: each one can answer, change the request, or call the next one.

## Review checklist

- Can more than one handler answer, and does the sender really not know which? If every handler runs every time, it's a pipeline.
- Is the order written down in one place, and tested?
- What happens when no handler answers: a default, an error, or a silent drop?
- Does each handler either answer or pass the request on, and never both by accident?
- Is this the codebase's existing filter, interceptor or handler mechanism, not a second chain beside it?

## Related patterns

The chain often follows a [Composite](../structural/composite.md): a component's parent is its successor. [Command](command.md) can represent the request as an object, and [Template Method](template-method.md) often decides inside a handler whether to answer or forward. [Decorator](../structural/decorator.md) has the same wrapping shape, but every decorator acts; in a chain, one handler usually ends the request.

## Source

GoF, *Design Patterns*, Ch. 5, Chain of Responsibility, p. 223; "Discussion of Behavioral Patterns", p. 345.
