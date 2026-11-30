# Abstract Factory

## Intent

Give clients one interface for creating a whole family of related objects, so they never name the concrete classes and never mix parts from two families.

## Problem it solves

An application works with one of several families of objects that only make sense together, and picks the family once — at startup, or per tenant. A shipping service supports two fictional carriers, Acme Freight and Harbor Post. Each carrier has its own label printer, rate quoter and tracker, and an Acme label with a Harbor tracking number is a bug. The code that ships an order should ask for "the carrier's" parts without knowing which carrier it got.

## Signals it's the wrong problem

- Only one product family exists, and no second one is in the code or in the ticket at hand. The factory interface is a name with nothing behind it; inject the products, or call their constructors at the edge.
- A factory per class "for testability" (`OrderServiceFactory`, `InvoiceRepositoryFactory`). Constructor injection already lets tests pass fakes; a one-product factory is at most a function.
- The products don't have to be used together. Inject each one on its own; there is no consistency to enforce.
- The codebase already solves this another way: the dependency-injection container picks implementations per profile or environment, or a module per carrier is wired at startup. Add the new family there instead of a second mechanism ([working in an existing codebase](../../../../../practices/existing-codebase.md#extend-dont-fork)).
- See [pattern misuse](../../pattern-misuse.md).

## Structure

| Participant | Role |
|---|---|
| Abstract factory | Declares one creation operation per kind of product |
| Concrete factory | Creates the products of one family; usually one instance per application |
| Abstract product | The interface of one kind of product |
| Concrete product | One family's implementation of a product |
| Client | Uses only the abstract factory and abstract products |

## Consequences

- Isolates concrete classes: product class names appear only inside the concrete factories, never in client code.
- Swapping families is easy: the concrete factory is named in one place, and the whole family changes at once.
- Enforces consistency: a client that gets its parts from one factory can't mix families.
- Adding a new *kind* of product is hard: it changes the factory interface and every concrete factory.
- More types to read than direct construction — paid for only when the families exist.

## Kotlin

Still a class-level design: an interface of factory functions, one implementation per family. A family with no configuration can be an `object` (KiA §4.4.1); one that needs credentials is a class created at startup and injected. All Kotlin 1.0.

```kotlin
interface CarrierFactory {
    fun labelPrinter(): LabelPrinter
    fun rateQuoter(): RateQuoter
    fun tracker(): Tracker
}

class AcmeFreightFactory(private val apiKey: String) : CarrierFactory {
    override fun labelPrinter(): LabelPrinter = AcmeLabelPrinter()
    override fun rateQuoter(): RateQuoter = AcmeRateQuoter(apiKey)
    override fun tracker(): Tracker = AcmeTracker(apiKey)
}

class Shipments(private val carrier: CarrierFactory) {
    fun ship(order: Order): Label =
        carrier.labelPrinter().print(order, carrier.rateQuoter().quote(order.parcel))
}
```

With one product and no family, a function-type parameter is the whole factory: `class LabelBatch(private val newPrinter: () -> LabelPrinter)` (KiA §8.1.1).

## Java

An interface with one creation method per product and one implementation per family, on any version; a dependency-injection configuration often plays the concrete factory's role. For a single product, a `Supplier<LabelPrinter>` (Java 8) replaces the factory interface.

```java
public final class HarborPostFactory implements CarrierFactory {
    @Override
    public LabelPrinter labelPrinter() {
        return new HarborLabelPrinter();
    }

    @Override
    public RateQuoter rateQuoter() {
        return new HarborRateQuoter();
    }

    @Override
    public Tracker tracker() {
        return new HarborTracker();
    }
}
```

## Review checklist

- Is there more than one family today, in the code or in the ticket at hand?
- Must the products be used together, or could each be injected on its own?
- Is the family chosen once, at the composition root, and not re-decided in business code?
- Is this a second mechanism beside the container profiles or factories the codebase already uses to pick implementations?
- When a new kind of product arrives, is changing every family acceptable?

## Related patterns

Concrete factories are usually built from [Factory Method](factory-method.md)s, or configured with [Prototype](prototype.md)s to copy. A concrete factory is often a [Singleton](singleton.md). [Builder](builder.md) also makes complex objects, but assembles one step by step and hands it over at the end; Abstract Factory returns each product at once.

## Source

GoF, *Design Patterns*, Ch. 3, Abstract Factory, p. 87.
