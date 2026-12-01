# Builder

## Intent

Keep the steps that assemble a complex object apart from the representation they produce, so one construction process can yield different results.

## Problem it solves

A process walks some input in steps and must produce different outputs from the same steps. An invoicing service renders an invoice as a PDF, a CSV and a plain-text email body: one director walks the header, the lines and the totals, and each builder turns those steps into its own format. A new format is a new builder; the walk doesn't change. The fluent builder common in Java code solves a different problem — creating an object with many optional parts without telescoping constructors — so judge each against the problem it actually solves ([absorbed by the language](../../pattern-misuse.md#absorbed-by-the-language)).

## Signals it's the wrong problem

- Two or three required properties. A constructor with named arguments (Kotlin) or a constructor, static factory or record (Java) says the same thing with less code.
- An immutable value object whose constructor already validates. The builder adds a mutable twin that can be left half-filled.
- The builder hides missing validation: `build()` fills a required part with a silent default (`timeZone = "UTC"`) or `null`, where the constructor would have refused.
- Only one representation and no steps: it isn't GoF's Builder. Judge it as a fluent builder for optional parts, and count the optional parts.
- The codebase already solves this another way — factory functions, `copy()` for variants, an existing test-data builder. Extend that instead of adding a second way to create the same objects ([working in an existing codebase](../../../../../practices/existing-codebase.md#extend-dont-fork)).
- See [pattern misuse](../../pattern-misuse.md).

## Structure

| Participant | Role |
|---|---|
| Builder | Declares one operation per part the director may ask for |
| Concrete builder | Builds and keeps its own representation, and hands it over at the end |
| Director | Runs the construction process through the builder interface |
| Product | What one concrete builder produces; products of different builders rarely share a type |

## Consequences

- The product's representation can change without touching the director: write another builder.
- Construction code is isolated: each concrete builder holds everything for one representation, and several directors can reuse it.
- Finer control: the product is built step by step and retrieved only when finished.
- The builder interface must be general enough for every representation, and each representation needs its own class.
- The fluent variant duplicates every field of the product, and builds invalid objects unless `build()` checks them.

## Kotlin

Named and default arguments replace the fluent builder (KiA §3.2.1–3.2.2); `copy()` makes variants of a data class (KiA §4.3.2); `apply` configures a mutable Java object right after creating it (KiA §5.5.2). All Kotlin 1.0.

```kotlin
data class ExportOptions(
    val includeHeader: Boolean = true,
    val maxRows: Int? = null,
    val compress: Boolean = false
)

val options = ExportOptions(includeHeader = false, compress = true)
val capped = options.copy(maxRows = 50000)
```

GoF's Builder is still an interface and a director. For nested structures written in code — HTML, a query, a test fixture tree — type-safe builders with lambdas with receiver read best (KiA §11.2).

```kotlin
interface InvoiceBuilder {
    fun header(invoice: Invoice)
    fun line(item: LineItem)
    fun totals(invoice: Invoice)
}

fun writeInvoice(invoice: Invoice, builder: InvoiceBuilder) { // the director
    builder.header(invoice)
    invoice.items.forEach { builder.line(it) }
    builder.totals(invoice)
}
```

## Java

For a few parts, a record (Java 16) or a final class, with static factories for named cases. A fluent builder still earns its place for many optional parts on every version — make `build()` check the required parts and invariants, and keep the product immutable.

```java
public record Parcel(int weightGrams, Dimensions size) {
    public Parcel {
        if (weightGrams <= 0) {
            throw new IllegalArgumentException("weight must be positive: " + weightGrams);
        }
        Objects.requireNonNull(size, "size");
    }

    public static Parcel letter(int weightGrams) {
        return new Parcel(weightGrams, Dimensions.LETTER);
    }
}
```

## Review checklist

- Is there a construction process in steps, or several representations? If neither, judge it as a fluent builder.
- Are there enough optional parts to justify a builder over named arguments, a constructor or a record?
- Does `build()` reject a missing required part or a broken invariant, instead of filling a silent default, and is the product immutable once built?
- Is this a second way to create these objects beside the factory functions or test-data builders the codebase already has?

## Related patterns

[Abstract Factory](abstract-factory.md) also makes complex objects, but returns each product at once; Builder assembles one and hands it over at the end. What a builder builds is often a [Composite](../structural/composite.md). [Factory Method](factory-method.md) and [Prototype](prototype.md) create an object in one call; Builder is for products assembled from parts.

## Source

GoF, *Design Patterns*, Ch. 3, Builder, p. 97.
