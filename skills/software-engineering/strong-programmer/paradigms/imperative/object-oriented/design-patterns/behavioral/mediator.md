# Mediator

## Intent

Put the rules for how a group of objects interact into one object, so the objects stop referring to each other directly.

## Problem it solves

Several objects must coordinate in well-defined but intricate ways, and wiring them to each other directly makes a web nobody can follow or reuse. In a checkout form, choosing a country changes the shipping options, which change the total, which enables or disables the pay button. In a warehouse scheduler, docks, trucks and pickers must agree on a time slot. One coordinator that owns those rules keeps each participant simple and reusable, and puts the interaction in one place to read and test.

## Signals it's the wrong problem

- The mediator only forwards: each method calls one colleague and returns. That's the Middle Man smell ([code smells](../../code-smells.md#smells)).
- It has grown every rule of the module and a dozen dependencies: a [god class](../../code-smells.md#object-oriented-anti-patterns). GoF warn that the mediator can become a monolith (p. 277).
- Two or three objects call each other in a fixed, known order inside one module: direct calls are clearer.
- A new static, process-wide event bus anyone can post to: hidden dependencies and global state. Inject the coordinator instead; where the codebase already routes these events through such a bus, add to it and raise the global state as its own finding.
- The codebase already solves this another way — an application service or use case that coordinates these objects, a workflow engine, an event bus it already uses. Add the interaction there instead of a second coordinator ([working in an existing codebase](../../../../../practices/existing-codebase.md#extend-dont-fork)).
- See [pattern misuse](../../pattern-misuse.md).

## Structure

| Participant | Role |
|---|---|
| Mediator | Declares how colleagues report what happened to them |
| Concrete mediator | Knows the colleagues and implements the coordination rules |
| Colleague | Knows only its mediator, and tells it when something happens instead of calling other colleagues |

## Consequences

- Colleagues are decoupled and reusable; changing the interaction means changing one class.
- Many-to-many links become one-to-many, which is easier to follow than Observer's connections spread across subjects and observers (GoF p. 346).
- The interaction becomes a concept with a name, which can be tested on its own.
- Control is centralized: the mediator can grow more complex than any colleague.
- A generic `notify(event)` protocol that colleagues use for everything gives up type safety (GoF p. 348).

## Kotlin

Kotlin has no shortcut: Mediator is still a class-level design. Give each colleague a function type (KiA §8.1) or a narrow interface to report to, and keep the rules in one class.

```kotlin
class CountryPicker(private val onChange: (String) -> Unit) {
    fun select(country: String) = onChange(country)
}

class CheckoutForm(
    private val shipping: ShippingOptions,
    private val summary: OrderSummary,
    private val payButton: PayButton,
) {
    fun countryChanged(country: String) {
        shipping.showOptionsFor(country)
        summary.updateShipping(shipping.cheapest())
        payButton.enabled = summary.isComplete()
    }
}

val picker = CountryPicker(onChange = form::countryChanged) // knows a function, not the form
```

Where many parts emit and react to events asynchronously, as in a UI, a `SharedFlow` owned by the mediator can carry them (kotlinx.coroutines 1.4). It's a library: check its version, not Kotlin's.

## Java

The same in Java: one coordinating class, and colleagues that report through a narrow interface or a functional interface (Java 8).

```java
final class CountryPicker {
    private final Consumer<String> onChange;

    CountryPicker(Consumer<String> onChange) {
        this.onChange = onChange;
    }

    void select(String country) {
        onChange.accept(country);
    }
}

// Wiring: the picker knows a Consumer, not the form or the other widgets.
CountryPicker picker = new CountryPicker(checkoutForm::countryChanged);
```

Avoid static event buses: they hide who reacts to what, and they share state across tests.

## Review checklist

- Does the mediator hold real coordination rules, or does it only forward calls?
- Do colleagues talk only to the mediator, or do some still call each other directly?
- Is it focused on one interaction, not every rule of the module?
- Is it injected and owned by one feature, not a static, process-wide bus?
- Is this the codebase's existing coordinator — an application service, a workflow — not a second one beside it?

## Related patterns

A [Facade](../structural/facade.md) also stands in front of a group of objects, but its protocol is one-way: it calls the subsystem, and the subsystem never calls back; a mediator's colleagues and the mediator talk both ways (GoF p. 282). [Observer](observer.md) competes with it: Observer spreads the communication out, Mediator centralizes it (GoF p. 346). Colleagues can still report to their mediator through Observer (p. 282).

## Source

GoF, *Design Patterns*, Ch. 5, Mediator, p. 273; "Discussion of Behavioral Patterns", p. 345.
