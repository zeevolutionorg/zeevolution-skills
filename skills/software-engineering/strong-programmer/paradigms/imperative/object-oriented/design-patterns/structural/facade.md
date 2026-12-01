# Facade

## Intent

Give a subsystem one simpler entry point, so most clients don't have to know its parts.

## Problem it solves

A subsystem is made of several classes — for shipping: rate quotes, carrier booking, label printing, tracking. Most callers just want to ship an order, and shouldn't have to learn which five objects to call in which order. A facade offers that higher-level operation and coordinates the parts. Clients that need finer control can still use the parts directly.

## Signals it's the wrong problem

- Every facade method forwards one call to the same subsystem class. That's the Middle Man smell ([code smells](../../code-smells.md#smells)): remove the facade, in its own `refactor:` commit, and let callers use the class.
- The facade grows business rules — pricing, validation, decisions — and turns into a god class. A facade coordinates; the rules belong to the subsystem's objects.
- The subsystem is one class. There is nothing to simplify.
- The codebase already has an entry point for this subsystem: an application service, a module's public API, a client the other modules use. Add the operation there instead of a second front door ([working in an existing codebase](../../../../../practices/existing-codebase.md#extend-dont-fork)).
- See [pattern misuse](../../pattern-misuse.md).

## Structure

| Participant | Role |
|---|---|
| Facade | Knows which subsystem objects handle a request, and calls them in the right order |
| Subsystem classes | Do the work; don't know the facade exists |
| Client | Calls the facade; may still use subsystem classes when it needs more control |

## Consequences

- Clients deal with fewer objects, and the subsystem is easier to use.
- Coupling gets weaker: the parts can change behind the facade without touching clients. Facades help layer a system and can break circular dependencies between subsystems.
- A facade doesn't stop clients from reaching the parts unless the language hides them: you choose between ease of use and generality.
- One more class to read. If it only forwards, it's indirection with nothing behind it.

## Kotlin

A small class over the subsystem; when it holds no state and needs no fake in tests, a top-level function does the same job. When other modules should reach the subsystem only through the facade, mark its classes `internal` (KiA §4.1.3). A public class can't take `internal` types in a public constructor, so the facade's constructor is `internal` too, and the module's own wiring builds it.

```kotlin
class Shipping internal constructor(
    private val rates: RateQuotes,
    private val carriers: CarrierBooking,
    private val labels: LabelPrinter,
) {
    fun ship(order: Order): Shipment {
        val quote = rates.cheapestFor(order.parcel, order.address)
        val booking = carriers.book(quote)
        labels.print(booking.label)
        return Shipment(order.id, booking.trackingCode)
    }
}

internal class RateQuotes(private val carriers: List<CarrierApi>) { /* ... */ }
```

The trailing comma in the parameter list needs Kotlin 1.4. `internal` is public in bytecode, so Java code in other modules can still reach these classes.

## Java

In one package, make the subsystem classes package-private and only the facade public; this works on every version. Across packages, a module (Java 9) exports only the facade's package.

```java
module example.shipping {
    exports example.shipping;
}
```

`example.shipping` holds `Shipping` and the types its methods use; `example.shipping.carriers` and `example.shipping.labels` stay inside the module. As in Kotlin, the module's own wiring builds `Shipping`, since its constructor takes unexported types. Exports are enforced only on the module path; on the class path, which many applications still use, `module-info.java` hides nothing.

## Review checklist

- Does each facade operation simplify something — coordinate several parts, hide an order of calls — or does it only forward one call?
- Is the facade free of business rules that belong to the subsystem's objects?
- Are the subsystem's parts hidden where they should be (`internal`, package-private, module exports), or deliberately left open for the clients that need them?
- Do the subsystem classes stay unaware of the facade, with no references back to it?
- Is it the subsystem's only front door, not a second one beside an existing service or module API?

## Related patterns

An [Abstract Factory](../creational/abstract-factory.md) can create subsystem objects behind a facade, or hide platform-specific classes instead of one. [Mediator](../behavioral/mediator.md) also centralizes work, but its colleagues know it and talk through it; a facade's subsystem doesn't know the facade. An [Adapter](adapter.md) makes an existing interface fit, where a facade defines a new one. Usually one facade object is needed, so it's often a [Singleton](../creational/singleton.md) — better, one instance created at startup and injected.

## Source

GoF, *Design Patterns*, Ch. 4, Facade, p. 185.
