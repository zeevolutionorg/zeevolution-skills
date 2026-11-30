# Adapter

## Intent

Let a class you can't or shouldn't change work with code that expects a different interface, by putting a converter between them.

## Problem it solves

Your code is written against an interface you own — an `AddressLookup` that turns a postal address into coordinates — and the class that does the work has another shape: a vendor's maps SDK, a generated client, another team's module. Its types, units and errors aren't yours: a query string instead of an address, coordinates in ten-millionths of a degree, failures as status codes. Changing that class isn't possible, or would pull its vocabulary into your code. The adapter implements your interface in terms of the other one and translates all three, so callers never see the mismatch.

## Signals it's the wrong problem

- The adaptee already implements the target interface. A wrapper that forwards each call unchanged adapts nothing: delete it, in its own `refactor:` commit. Don't propose another wrapper or pattern for behavior it might need later.
- The "adapter" keeps the interface and adds caching, retries or logging. That's a [Decorator](decorator.md); name it for what it adds.
- You're adapting your own code that you could simply change. Rename the method or change its signature instead of wrapping it.
- The codebase already has an anti-corruption layer or a client wrapper for this vendor. Add the missing call there instead of a second translation of the same API ([working in an existing codebase](../../../../../practices/existing-codebase.md#extend-dont-fork)).
- See [pattern misuse](../../pattern-misuse.md).

## Structure

| Participant | Role |
|---|---|
| Target | The interface your code is written against |
| Client | Calls the target and never sees the adaptee |
| Adaptee | The existing class with the incompatible interface |
| Adapter | Implements the target by calling the adaptee, converting arguments, results and errors |

## Consequences

- Your code depends on your interface, not the vendor's; replacing the vendor means writing one new adapter.
- An object adapter (composition) works with the adaptee and any subclass of it, but can't easily change the adaptee's behavior. A class adapter (inheritance) can override it, but is bound to one concrete class.
- The work ranges from renaming an operation to translating a whole protocol. The more it translates — units, errors, paging — the more it needs its own tests.
- The adapter is not an adaptee: code that expects the original interface can't use it.

## Kotlin

An extension function (KiA §3.3) is enough for a conversion or a different call shape, like `toGeoPoint()` below, but it can't make a type implement an interface. That still takes a wrapper class. A class adapter is rarely possible anyway: classes are final by default (KiA §4.1.2), and Kotlin has no private inheritance, so subclassing the adaptee would also expose its whole API.

```kotlin
class OrbitraAddressLookup(private val orbitra: OrbitraMapsClient) : AddressLookup {
    override fun locate(address: PostalAddress): GeoPoint? {
        val result = orbitra.geocode(query = address.singleLine())
        return when (result.status) {
            200 -> result.place.toGeoPoint()
            404 -> null
            else -> throw GeocodingUnavailable("Orbitra returned status ${result.status}")
        }
    }
}

private fun OrbitraPlace.toGeoPoint() = GeoPoint(latitude = latE7 / 1e7, longitude = lngE7 / 1e7)
```

Orbitra's types stop at `OrbitraAddressLookup`: `AddressLookup`'s signatures never mention them, callers get degrees, and a missing address is `null` rather than a status code.

## Java

For an ordinary interface there is no shortcut: on every version, an object adapter is a class that implements the target and holds the adaptee.

```java
public final class OrbitraAddressLookup implements AddressLookup {
    private final OrbitraMapsClient orbitra;

    public OrbitraAddressLookup(OrbitraMapsClient orbitra) {
        this.orbitra = orbitra;
    }

    @Override
    public Optional<GeoPoint> locate(PostalAddress address) {
        OrbitraGeocodeResult result = orbitra.geocode(address.singleLine());
        if (result.status() == 404) {
            return Optional.empty();
        }
        if (result.status() != 200) {
            throw new GeocodingUnavailable("Orbitra returned status " + result.status());
        }
        return Optional.of(new GeoPoint(result.latE7() / 1e7, result.lngE7() / 1e7));
    }
}
```

`Optional` needs Java 8. So does the shortcut for a functional-interface target, where a method reference is the whole adapter: `Supplier<Instant> now = clock::instant`.

## Review checklist

- Does the adaptee's interface really differ from the target? If it already implements it, the adapter goes.
- Does the adapter only convert — names, units, errors, paging — and supply at most what the target requires and the adaptee lacks, with no caching, retries or logging?
- Do the adaptee's types stop at the adapter, with none in the target's signatures?
- Is the conversion tested against the adaptee's real behavior, such as a recorded response or a contract test?
- Is this the only translation layer for this vendor or module, not a second one beside an existing client wrapper?

## Related patterns

[Bridge](bridge.md) has a similar shape but is designed up front so two sides can vary; an adapter reconciles two interfaces that already exist. A [Decorator](decorator.md) keeps the interface and adds behavior, and a [Proxy](proxy.md) keeps it and controls access. A [Facade](facade.md) defines a new, simpler interface over several objects instead of matching an existing one.

Ports and Adapters applies this pattern at the boundary of a whole application: [layers and hexagonal architecture](../../../../../practices/layers-and-hexagonal/README.md).

## Source

GoF, *Design Patterns*, Ch. 4, Adapter, p. 139.
