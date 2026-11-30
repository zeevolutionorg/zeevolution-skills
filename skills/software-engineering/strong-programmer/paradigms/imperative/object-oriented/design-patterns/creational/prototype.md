# Prototype

## Intent

Create new objects by copying a configured example instead of naming a class, so the kinds of objects on offer can be chosen — and added — at run time.

## Problem it solves

The objects to create are decided at run time, or differ only in a few combinations of state. In a fictional invoicing app, users save invoice templates — payment terms, a footer, tax lines — and every new invoice starts as a copy of the chosen template. Adding a template is data, not a new class. GoF also use it to avoid a hierarchy of factories that mirrors the hierarchy of products.

## Signals it's the wrong problem

- The objects are cheap to build from a constructor or a factory. Copying adds a copy contract every class must keep, for nothing.
- Copying a mutable object graph where building a fresh one is clearer. Every copy forces a decision about what is shared and what is duplicated.
- The copy skips a check: Kotlin's `copy()` can stay public when the constructor is private, so it bypasses a validating factory function — the version details are in [Kotlin pitfalls](../../../../../languages/kotlin/object-oriented.md#pitfalls).
- Java's `Cloneable` and `clone()` as the mechanism: shallow by default, and the copy is made without running a constructor.
- The codebase already solves this another way: templates stored as data and built by a factory, or a fixture builder in the tests. Extend that instead of adding copy methods beside it ([working in an existing codebase](../../../../../practices/existing-codebase.md#extend-dont-fork)).
- See [pattern misuse](../../pattern-misuse.md).

## Structure

| Participant | Role |
|---|---|
| Prototype | Declares the operation that copies itself |
| Concrete prototype | Implements the copy |
| Client | Creates new objects by asking a prototype to copy itself |
| Prototype registry (optional) | Holds the available prototypes by key, so they can be added and removed at run time |

## Consequences

- Hides concrete classes from clients, like [Abstract Factory](abstract-factory.md) and [Builder](builder.md).
- Products can be added and removed at run time by registering prototypes.
- New kinds of objects come from new values or new structures, not new classes.
- No creator hierarchy parallel to the products, unlike [Factory Method](factory-method.md).
- Every class must copy itself correctly, which is hard for existing classes, parts that can't be copied, and circular references. Shallow or deep is a decision for every field.

## Kotlin

`copy()` on a `data class` is the prototype operation, with named arguments for the changes (KiA §4.3.2, Kotlin 1.0). It is shallow: properties of mutable types stay shared between the copy and the original. `copy()` is generated for each data class and isn't part of any interface, so code that holds only an abstract type can't call it; there, GoF's form — a copy operation declared on the interface — is still needed.

```kotlin
data class InvoiceTemplate(
    val paymentTermsDays: Int,
    val footer: String,
    val taxLines: List<TaxLine>
)

val standard = InvoiceTemplate(paymentTermsDays = 30, footer = "Thank you", taxLines = listOf(vat))
val wholesale = standard.copy(paymentTermsDays = 60)
```

Sharing `taxLines` is safe only if nobody mutates the list. A read-only `List` isn't immutable — another reference may still change it (KiA §6.3.2) — so copy input you store with `toList()`.

## Java

A copy constructor or a static `copyOf`, on any version. Records (Java 16) are shallowly immutable, so "copy with a change" is a method that returns a new record, and mutable components are copied in the compact constructor. Avoid `Cloneable`.

```java
public record InvoiceTemplate(int paymentTermsDays, String footer, List<TaxLine> taxLines) {
    public InvoiceTemplate {
        taxLines = List.copyOf(taxLines);
    }

    public InvoiceTemplate withPaymentTermsDays(int days) {
        return new InvoiceTemplate(days, footer, taxLines);
    }
}
```

`List.copyOf` (Java 10) makes the shared list safe. Below Java 16, a final class with final fields and the same `withX` methods.

## Review checklist

- Is the kind of object decided at run time, or construction costly enough to copy? If not, call the constructor.
- What do the copy and the original share, and is every shared part immutable?
- Does copying skip a check the constructor or a factory makes?
- Is `Cloneable` / `clone()` used where a copy constructor or a `withX` method would do?
- Is this a second mechanism beside the templates, factories or fixture builders the codebase already uses?

## Related patterns

Prototype competes with [Abstract Factory](abstract-factory.md) and combines with it: a factory can hold prototypes and copy them. GoF also suggest it for designs built mostly from [Composite](../structural/composite.md)s and [Decorator](../structural/decorator.md)s, where copying a configured structure is easier than rebuilding it. Prototype can use a [Singleton](singleton.md) in its implementation (p. 81); for a registry, prefer one instance created at startup and injected.

## Source

GoF, *Design Patterns*, Ch. 3, Prototype, p. 117.
