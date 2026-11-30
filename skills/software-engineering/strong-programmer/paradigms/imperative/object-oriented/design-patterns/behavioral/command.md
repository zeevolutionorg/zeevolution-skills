# Command

## Intent

Turn a request into an object, so it can be passed around, queued, logged, replayed or undone like any other value.

## Problem it solves

An operation has to outlive the moment it's asked for, or be handled as data. A document editor keeps a history of edits so it can undo and redo them. A back-office tool queues "re-run import 42" to run later on a worker and records each request for audit. A menu entry or a keyboard shortcut triggers whatever action it was configured with, and the editor's history can undo it. The code that triggers the request doesn't know how it's carried out, and the request has a lifetime of its own.

## Signals it's the wrong problem

- A command class wraps one method call that runs right away, with no queue, history, undo, retry or log: call the method, or pass a lambda.
- Each command class only implements `execute()`: no undo, and it's never logged, replayed or serialized. Keeping it in a menu or an in-memory queue doesn't change that — it's a function with a class around it; use `() -> Unit` or a `fun interface` (Kotlin), `Runnable` (Java) ([absorbed by the language](../../pattern-misuse.md#absorbed-by-the-language)).
- "Undo" means loading an earlier version from the database: that's persistence or history, not a command's job.
- The codebase already solves this another way — a job queue, a message broker with typed messages, a scheduler or task abstraction from its framework. Add a job type there instead of a second queue of commands ([working in an existing codebase](../../../../../practices/existing-codebase.md#extend-dont-fork)).
- See [pattern misuse](../../pattern-misuse.md).

## Structure

| Participant | Role |
|---|---|
| Command | Declares the operation to run, and `undo` when undo is supported |
| Concrete command | Binds a receiver to an action and its arguments; keeps what undo needs |
| Receiver | Knows how to do the work; any class can be one |
| Invoker | Holds commands and runs them: a button, a queue worker, an undo history |
| Client | Creates the command and gives it its receiver |

## Consequences

- The invoker is decoupled from the receiver and from the operation.
- Commands are values: they can be stored, queued, sent to another process, and combined into a macro command.
- New commands don't change existing classes.
- Undo needs each command to keep enough state to reverse itself. Repeated undo and redo can drift from the original state; a [Memento](memento.md) avoids that (GoF p. 239).
- One class per action adds up. When the command is only "run this later", a function value does the same job.

## Kotlin

A command that only runs is a function value: `() -> Unit`, or a `fun interface` (Kotlin 1.4) when the role needs a name (KiA §8.1). Keep a type when the command needs undo, or must be logged, replayed or serialized. Data classes in a sealed hierarchy (KiA §4.1.5, §4.3.2) are commands as data — easy to log and serialize — executed by one `when` that the compiler checks.

```kotlin
sealed interface ImportCommand {                      // Kotlin 1.5; a sealed class before
    val importId: String

    data class Rerun(override val importId: String, val reason: String) : ImportCommand
    data class Cancel(override val importId: String) : ImportCommand
}

class ImportCommandHandler(private val imports: ImportService) { // run by the worker that drains the queue
    fun execute(command: ImportCommand) = when (command) { // an expression: a new command won't compile until handled
        is ImportCommand.Rerun -> imports.rerun(command.importId, command.reason)
        is ImportCommand.Cancel -> imports.cancel(command.importId)
    }
}
```

## Java

`Runnable`, `Supplier` or `Callable` written as lambdas (Java 8) cover commands that only run. For commands that are data, a sealed interface (Java 17) of records (Java 16) executed by a pattern-matching `switch` (Java 21) keeps every case handled. Below Java 21, give each command class its own `execute` method — the GoF form.

```java
sealed interface ImportCommand permits Rerun, Cancel {}

record Rerun(String importId, String reason) implements ImportCommand {}

record Cancel(String importId) implements ImportCommand {}

final class ImportCommandHandler {
    private final ImportService imports;

    ImportCommandHandler(ImportService imports) {
        this.imports = imports;
    }

    void execute(ImportCommand command) {
        switch (command) {
            case Rerun r -> imports.rerun(r.importId(), r.reason());
            case Cancel c -> imports.cancel(c.importId());
        }
    }
}
```

## Review checklist

- Does the command need undo, or must it be logged, replayed or serialized? If it only runs — now, or later from a menu or an in-memory queue — a method call or a function value is enough.
- Does undo restore the receiver exactly, and is it tested by doing, undoing and redoing?
- Can a queued or logged command still be read after the next deploy? Is its format versioned?
- Does it carry ids and values, not live objects such as open connections or managed entities?
- Is this the codebase's job queue or task mechanism, not a second one beside it?

## Related patterns

A [Composite](../structural/composite.md) of commands is a macro command. A [Memento](memento.md) keeps the state a command needs to undo, and a command copied before it goes on the history acts as a [Prototype](../creational/prototype.md). [Strategy](strategy.md) looks the same once both are function values, but a strategy is an algorithm its context calls, and a command is a request someone triggers.

## Source

GoF, *Design Patterns*, Ch. 5, Command, p. 233.
