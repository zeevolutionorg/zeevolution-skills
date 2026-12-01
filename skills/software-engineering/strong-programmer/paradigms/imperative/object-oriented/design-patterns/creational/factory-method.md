# Factory Method

## Intent

Declare an operation that creates an object and let subclasses decide which class it returns, so the code that uses the object never names the concrete class.

## Problem it solves

A class knows *when* to create an object but not *which* class — typically a framework or a shared base class that application code extends. GoF's example is an application framework that opens documents but can't know each application's document class. A fictional report-export job runs the same steps for every format — fetch, write, upload — while each kind of job creates its own writer.

Static and companion factories (`Duration.ofSeconds(…)`, `List.of(…)`) are named constructors: they validate, name a case, cache, or return a subtype. That's useful, but it's not this pattern, where subclasses choose the class.

## Signals it's the wrong problem

- A subclass hierarchy that exists only to vary one `new`. Pass the product, or a function that creates it, instead; GoF name subclassing the creator just to get one product as the pattern's main drawback (p. 109, p. 135).
- A "factory" that always returns the same class: a constructor with an extra hop. GoF note the pattern isn't needed when the instantiated class never changes (p. 136).
- A `create(type)` with one `when` or `switch` is fine in one place. Flag it when the same branch on the type is repeated in several classes, or sits beside a registry the codebase already uses to pick an implementation per case.
- The codebase already solves this another way: the dependency-injection container, a registry of implementations, or the framework's own creation hook. Add the case there instead of a second mechanism ([working in an existing codebase](../../../../../practices/existing-codebase.md#extend-dont-fork)).
- See [pattern misuse](../../pattern-misuse.md).

## Structure

| Participant | Role |
|---|---|
| Product | The interface of the objects the factory method creates |
| Concrete product | One implementation of it |
| Creator | Declares the factory method, may give it a default, and calls it in its own operations |
| Concrete creator | Overrides the factory method to return a concrete product |

## Consequences

- The creator works only with the product interface, so any concrete product fits without editing it.
- A hook for subclasses: a default product that a subclass can replace with an extended one.
- Connects parallel class hierarchies: each class creates its matching collaborator, such as a shape and its editing handle.
- Clients may have to subclass the creator just to get one product — another class to evolve.
- The choice is fixed at compile time by inheritance; it can't change at run time.

## Kotlin

Kotlin classes are final by default (KiA §4.1.2), so GoF's form needs an `abstract` or `open` creator. When the subclass exists only for that override, a function-type parameter does the job (KiA §8.1). Companion-object factory functions (KiA §4.4.2) and top-level functions are the named-constructor kind. All Kotlin 1.0.

```kotlin
abstract class ExportJob {
    protected abstract fun createWriter(): ReportWriter // the factory method
    fun run(report: Report): ByteArray = createWriter().write(report)
}

class CsvExportJob : ExportJob() {
    override fun createWriter(): ReportWriter = CsvWriter()
}

// Same variation, no subclass per format:
class ExportRunner(private val newWriter: () -> ReportWriter) {
    fun run(report: Report): ByteArray = newWriter().write(report)
}

val csvRunner = ExportRunner(::CsvWriter)
```

## Java

Static factory methods (`of`, `from`, `ofCents`) are named constructors on any version, like `List.of` (Java 9). To vary the created class without a subclass, take a `Supplier<T>` (Java 8) and pass a constructor reference.

```java
public final class ExportJob {
    private final Supplier<ReportWriter> newWriter;

    public ExportJob(Supplier<ReportWriter> newWriter) {
        this.newWriter = newWriter;
    }

    public byte[] run(Report report) {
        return newWriter.get().write(report);
    }
}

// new ExportJob(CsvWriter::new)
```

## Review checklist

- Does a subclass exist only to override the creation method? Pass the product or a creating function instead.
- Does the factory method ever return more than one class?
- Is it GoF's Factory Method or a named constructor? Judge each by its own purpose.
- Does a static or companion factory add something a constructor can't — a check, a name, a cache, a subtype?
- Is this a second way to create these objects beside the container or registry the codebase already uses?

## Related patterns

[Abstract Factory](abstract-factory.md) is usually a set of factory methods. Factory methods are often called from a [Template Method](../behavioral/template-method.md). [Prototype](prototype.md) avoids the creator subclasses, but every product needs a copy operation.

## Source

GoF, *Design Patterns*, Ch. 3, Factory Method, p. 107.
