# Interpreter

## Intent

Represent the sentences of a small language as a tree of objects, one kind of node per grammar rule, and evaluate the tree.

## Problem it solves

People or configuration express rules in a small language that the program must evaluate, and the grammar is simple and changes rarely. A pricing team writes promotion rules such as `total > 100 and country = PT`; a feature-flag service targets `plan in (pro, team) or beta`; a search box accepts `status:open AND tag:billing`. Each rule parses into a tree of a few node types, and evaluating it is a recursive walk over that tree.

## Signals it's the wrong problem

- The grammar is large, grows often, or must run fast: use a parser generator or an existing expression library, and translate the tree into another form when speed matters (GoF p. 245).
- The "rules" are strings matched with `contains` or regular expressions, with no grammar: write the grammar down first, or use plain configuration — a list of conditions — when nothing nests.
- The language only ever has one or two fixed shapes: a class with fields is clearer than a tree.
- The codebase already solves this another way — an expression engine, a rules library, a query language it already parses. Add the operator there instead of a second language ([working in an existing codebase](../../../../../practices/existing-codebase.md#extend-dont-fork)).
- See [pattern misuse](../../pattern-misuse.md).

## Structure

| Participant | Role |
|---|---|
| Abstract expression | The node type every part of the tree shares, with its evaluation operation |
| Terminal expression | A leaf: a literal, a variable, a field |
| Nonterminal expression | One per grammar rule — `and`, `or`, a comparison — holding its subexpressions and evaluating them recursively |
| Context | What evaluation reads: the order being priced, variable bindings |
| Client | Builds the tree, usually through a parser, and asks it to evaluate |

## Consequences

- The grammar is easy to implement and to extend: a new rule is a new node type.
- New ways to evaluate — printing, validating, type-checking — are easy too. With many of them, keep each operation in one place rather than on every node.
- Every rule is at least one class, so large grammars become hard to maintain.
- The pattern says nothing about parsing: something still has to build the tree.
- Walking the tree directly is slow for heavy use; translate it first when performance matters.

## Kotlin

A sealed expression tree (KiA §4.1.5) evaluated by a `when` expression keeps the grammar in one file, and adding a node type fails to compile wherever it isn't handled. Each new operation is one more function, not a method on every node.

```kotlin
sealed interface Rule {                                // Kotlin 1.5; a sealed class before
    data class TotalAbove(val cents: Long) : Rule
    data class CountryIs(val code: String) : Rule
    data class And(val left: Rule, val right: Rule) : Rule
    data class Or(val left: Rule, val right: Rule) : Rule
    data class Not(val rule: Rule) : Rule
}

fun Rule.matches(order: Order): Boolean = when (this) {
    is Rule.TotalAbove -> order.totalCents > cents
    is Rule.CountryIs -> order.country == code
    is Rule.And -> left.matches(order) && right.matches(order)
    is Rule.Or -> left.matches(order) || right.matches(order)
    is Rule.Not -> !rule.matches(order)
}
```

The parser that turns text into a `Rule` is separate. Past a handful of operators, generate it or use a library.

## Java

Sealed interfaces (Java 17) of records (Java 16) model the tree, and a pattern-matching `switch` with record patterns (Java 21) evaluates it, with the compiler checking every case. Below Java 21, put an evaluation method on each node class — the GoF form.

```java
sealed interface Rule permits TotalAbove, CountryIs, And, Or, Not {}
record TotalAbove(long cents) implements Rule {}
record CountryIs(String code) implements Rule {}
record And(Rule left, Rule right) implements Rule {}
record Or(Rule left, Rule right) implements Rule {}
record Not(Rule rule) implements Rule {}

final class Rules {
    static boolean matches(Rule rule, Order order) {
        return switch (rule) {
            case TotalAbove(long cents) -> order.totalCents() > cents;
            case CountryIs(String code) -> order.country().equals(code);
            case And(Rule left, Rule right) -> matches(left, order) && matches(right, order);
            case Or(Rule left, Rule right) -> matches(left, order) || matches(right, order);
            case Not(Rule inner) -> !matches(inner, order);
        };
    }
}
```

## Review checklist

- Is there a written grammar, and is it small enough to read in one screen?
- Is parsing separate from evaluation, with errors that point at the bad input?
- Is evaluation exhaustive — a sealed tree, no `else` or `default` hiding a new node type?
- When the input comes from users, is it bounded: nesting depth, size, and only the fields the language means to expose?
- Is this the codebase's only rule or expression language, not a second one beside an existing engine?

## Related patterns

The tree is a [Composite](../structural/composite.md). [Visitor](visitor.md) keeps each operation over the tree in one place; with a sealed tree and an exhaustive `when` or `switch`, a function does that job. [Flyweight](../structural/flyweight.md) shares repeated leaves, and [Iterator](iterator.md) can walk the tree.

## Source

GoF, *Design Patterns*, Ch. 5, Interpreter, p. 243.
