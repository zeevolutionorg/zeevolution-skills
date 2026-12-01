# Visitor

## Intent

Keep an operation over a structure of objects in one class of its own, outside the classes it works on, so new operations can be added without changing those classes.

## Problem it solves

A document library models content as a stable set of block types — paragraph, image, section, table — and other modules compile against it. Many unrelated operations walk those blocks: HTML rendering, plain-text export, word count, a check for images without a description. As methods on the block classes they would tangle unrelated concerns and change a shared library for every new feature. Visitor keeps each operation in one class and leaves the blocks alone. It is right when the block types rarely change and the operations keep growing (GoF applicability, p. 333), and the language can't check a match over the types for you: Java before 21, or a hierarchy that can't be sealed.

## Signals it's the wrong problem

- The hierarchy is sealed, or could be, and the language checks matches over it: a Kotlin `when` expression over a sealed type, a Java 21 pattern-matching `switch`. The visitor interface and `accept` methods are ceremony the compiler now does.
- The hierarchy changes often. Every new element type edits the visitor interface and every visitor (GoF's main caveat, p. 336); put the operations on the classes instead.
- One operation only: a method on each class is simpler.
- The visitor is bypassed — `instanceof` and casts call `visitX` directly — so neither double dispatch nor the compiler checks anything.
- The codebase already dispatches over this hierarchy one way, with visitors or with exhaustive `when` / `switch`. Add the operation the same way; one hierarchy with both forms makes readers learn two ([working in an existing codebase](../../../../../practices/existing-codebase.md#extend-dont-fork)).
- See [pattern misuse](../../pattern-misuse.md#overkill).

## Structure

| Participant | Role |
|---|---|
| Visitor | Declares one visit operation per element class |
| Concrete visitor | One operation over the whole structure, with one method per element class; may accumulate a result as it goes |
| Element | Declares `accept(visitor)` |
| Concrete element | Implements `accept` by calling the visitor's method for its own class: the second dispatch |
| Object structure | Holds or enumerates the elements; often a composite |

## Consequences

- A new operation is one new class; related code stays together and unrelated code stays apart.
- A new element class is expensive: the visitor interface and every visitor change.
- A visitor can accumulate state while it walks, and can visit types with no common parent.
- Elements often expose state publicly so visitors can do their job, which weakens encapsulation.
- Double dispatch is indirection: a reader follows `accept` into `visit` to find the code that runs.

## Kotlin

A sealed hierarchy matched with `when` used as an expression replaces Visitor for types you own (KiA §4.1.5; `sealed interface` from Kotlin 1.5). Each operation is a function, and a new case fails to compile in every `when` that doesn't handle it:

```kotlin
sealed interface Block
data class Paragraph(val text: String) : Block
data class Image(val description: String) : Block
data class Section(val title: String, val blocks: List<Block>) : Block

fun plainText(block: Block): String = when (block) {
    is Paragraph -> block.text
    is Image -> "[image: ${block.description}]"
    is Section -> block.title + "\n" + block.blocks.joinToString("\n", transform = ::plainText)
}
```

Only `when` expressions are checked on every version; `when` statements over a sealed type are checked from Kotlin 1.7. Don't add an `else` branch: it switches the check off. Keep the GoF Visitor for many operations over a stable hierarchy you can't seal, such as a library's types that already offer `accept` and a visitor interface.

## Java

A sealed interface of records (Java 17) matched with a pattern-matching `switch` and record patterns (Java 21), with no `default`, so a new case breaks the build where it isn't handled:

```java
sealed interface Block permits Paragraph, Image, Section {}
record Paragraph(String text) implements Block {}
record Image(String description) implements Block {}
record Section(String title, List<Block> blocks) implements Block {}

final class Blocks {
    static String plainText(Block block) {
        return switch (block) {
            case Paragraph(var text) -> text;
            case Image image -> "[image: " + image.description() + "]";
            case Section(var title, var blocks) -> title + "\n" + blocks.stream().map(Blocks::plainText).collect(Collectors.joining("\n"));
        };
    }
}
```

On Java 17–20, `sealed` closes the hierarchy but no `switch` over it is checked, so the classic Visitor — `accept` on each type, one `visit` per type — is still how the compiler catches a missed case. It also stays right for hierarchies you can't seal.

## Review checklist

- How many operations walk this hierarchy, and which changes more often: the element types or the operations?
- Can the hierarchy be sealed, and does the project's version check matches over it (Kotlin `when` expressions, Java 21 `switch`)? Then the visitor is ceremony.
- Does every element's `accept` call its own `visit` method, with no `instanceof` dispatch beside it?
- Does the visitor force elements to expose state that should stay private?
- Is this the hierarchy's only dispatch mechanism, or a second one beside existing visitors or exhaustive `when` / `switch`?

## Related patterns

Visitors often walk a [Composite](../structural/composite.md). An [Interpreter](interpreter.md) can run its operations as visitors over the syntax tree. An [Iterator](iterator.md) can only reach elements that share a type, while a visitor handles unrelated ones (p. 336).

## Source

GoF, *Design Patterns*, Ch. 5, Visitor, p. 331.
