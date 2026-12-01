# State

## Intent

Let an object change its behavior when its internal state changes, by giving each state its own object, so that to callers it seems to change its class.

## Problem it solves

A shipment moves through a lifecycle — booked, in transit, received, cancelled — and what each operation does depends on where it is: cancelling a booked shipment is free, cancelling one in transit recalls it from the courier, and a received one can't be cancelled at all. The states and their legal transitions are domain rules the business names and changes. Without the pattern, every operation repeats the same conditional over a status field, and a new state means editing all of them (GoF applicability, p. 306). State gives each state its behavior and its next-state decisions in one place.

## Signals it's the wrong problem

- Two states and one operation that differs: a `Boolean` and an `if` read better than two state classes.
- The states have no behavior of their own; they're labels for display or filtering. An enum is enough.
- The transitions are data that changes often — configured per customer, edited by operations staff. A transition table or a workflow definition fits better than classes (GoF compare the table-driven alternative, p. 308).
- The "state" is really which algorithm a client picked, and it never changes by itself. Judge it as a [Strategy](strategy.md); often a function parameter is enough.
- The codebase already models lifecycles one way — a status enum with its transitions in one place, a state-machine library, a workflow engine. Add the state there ([working in an existing codebase](../../../../../practices/existing-codebase.md#extend-dont-fork)).
- See [pattern misuse](../../pattern-misuse.md).

## Structure

| Participant | Role |
|---|---|
| Context | What callers use; holds the current state and delegates state-specific requests to it |
| State | The interface every state implements: one operation per request whose behavior depends on the state |
| Concrete state | One per state: the behavior in that state, and which state comes next |

## Consequences

- Behavior for one state lives in one place; a new state is a new type, not an edit to every operation's conditional.
- Transitions become explicit and atomic: one reference changes, instead of several fields that can disagree.
- States without fields can be shared between contexts, as flyweights.
- More types, and when states choose their successors, each one knows about others. Deciding transitions in the context keeps states independent but brings the conditional back to one class.

## Kotlin

A sealed type of states, with each transition a function that returns the next state (KiA §4.1.5; `sealed interface` from Kotlin 1.5). States are immutable values, the caller keeps the current one, and a `when` expression that misses a state doesn't compile:

```kotlin
sealed interface Shipment {
    val id: ShipmentId

    data class Booked(override val id: ShipmentId) : Shipment
    data class InTransit(override val id: ShipmentId, val courier: String) : Shipment
    data class Received(override val id: ShipmentId, val at: Instant) : Shipment
    data class Cancelled(override val id: ShipmentId) : Shipment
}

fun Shipment.cancel(couriers: CourierDesk): Shipment = when (this) {
    is Shipment.Booked -> Shipment.Cancelled(id)
    is Shipment.InTransit -> Shipment.Cancelled(id).also { couriers.recall(id, courier) }
    is Shipment.Received -> error("shipment $id was received at $at; open a return instead")
    is Shipment.Cancelled -> this
}
```

The caller stores what comes back: `shipment = shipment.cancel(couriers)`. A state with no data can be a `data object` (Kotlin 1.9; a plain `object` before). When the `when` branches grow, move each operation into the state types as members — the GoF form — so a state's behavior reads in one place.

## Java

When the states carry no data, an enum with constant-specific methods is the compact form on any version:

```java
enum TicketStatus {
    OPEN {
        @Override TicketStatus assign() { return ASSIGNED; }
    },
    ASSIGNED {
        @Override TicketStatus resolve() { return RESOLVED; }
    },
    RESOLVED;

    TicketStatus assign() { throw new IllegalStateException(this + " ticket can't be assigned"); }

    TicketStatus resolve() { throw new IllegalStateException(this + " ticket can't be resolved"); }
}
```

When states carry data, use a sealed interface with one record per state (Java 17) and transitions in a pattern-matching `switch` with no `default` (Java 21). On Java 17–20, no `switch` over the states is checked, so put each operation on the state types instead; below Java 17, state classes behind an interface, or the enum.

## Review checklist

- Do the states have behavior of their own, or are they labels an enum would carry?
- Is every transition visible in one place, and are illegal ones rejected instead of silently ignored?
- Does adding a state fail to compile until every operation handles it — no `else` or `default` branch on the sealed type?
- Who decides the next state, the context or the states, and is that the same across the lifecycle?
- Is this the codebase's lifecycle mechanism, or a second one beside an existing status enum, state machine or workflow engine?

## Related patterns

[Strategy](strategy.md) has the same structure; the difference is who changes it: a client picks a strategy, while a state replaces itself as the lifecycle moves on. Stateless states are [Flyweight](../structural/flyweight.md)s, and often [Singleton](../creational/singleton.md)s — an `object` in Kotlin, an enum constant in Java. An [Interpreter](interpreter.md) can use State for its parsing contexts (p. 349).

## Source

GoF, *Design Patterns*, Ch. 5, State, p. 305.
