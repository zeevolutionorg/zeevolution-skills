# The 15 tidyings

Each tidying is small, structural and safe in a commit of its own (*Tidy First?*, ch. 1–15); where Fowler's catalog has a name for the same move, it follows the chapter, so you can name it in a finding. Examples alternate between Kotlin and Java and use nothing newer than Kotlin 1.3 or Java 8. How to chain and batch them is in [managing tidyings](managing.md).

## Guard clauses

- Turn a condition that wraps the rest of a function into an early return, so the main path isn't buried in nested `if`s (ch. 1; Fowler: Replace Nested Conditional with Guard Clauses).
- **When:** the outer conditions are preconditions — missing input, a limit exceeded, an unsupported case — checked before the real work.
- **Not when:** the branches are equal alternatives rather than a precondition and a main path, or the codebase keeps one return per function. A long stack of guards says the function does too much.

```kotlin
// before
if (upload.sizeBytes <= limits.maxBytes) {
    if (upload.contentType in limits.imageTypes) return thumbnails.render(upload)
}
return Thumbnail.PLACEHOLDER
// after
if (upload.sizeBytes > limits.maxBytes) return Thumbnail.PLACEHOLDER
if (upload.contentType !in limits.imageTypes) return Thumbnail.PLACEHOLDER
return thumbnails.render(upload)
```

## Dead code

- Delete code that nothing runs — commented-out code, unused private methods, unreachable branches; version control keeps it if you turn out to be wrong (ch. 2; Fowler: Remove Dead Code).
- **When:** a search of the code, its tests and its configuration finds no caller. Delete a little per commit, so a mistake is a one-commit revert.
- **Not when:** something can reach it without a visible call: reflection, a framework annotation, a public API other repositories use, a flag still on somewhere. Find out first ([Chesterton's fence](../existing-codebase.md#legacy-code)).

```java
// before
Loan lend(Copy copy, Member member) { return loans.open(copy, member); }
// Loan lendV1(Copy copy, Member member) { return legacyLoans.open(copy, member); }
private String legacyBarcode(Copy copy) { return "LIB-" + copy.getId(); }  // nothing calls it
// after
Loan lend(Copy copy, Member member) { return loans.open(copy, member); }
```

## Normalize symmetries

- When the same thing is done in several ways, pick one and use it everywhere, so a difference in the code always means a difference in behavior (ch. 3).
- **When:** you have to check whether two variations of the same job really differ.
- **Not when:** they do differ — `orEmpty().ifEmpty { … }` also replaces an empty string, so folding it into `?:` changes behavior. Pick the way the codebase already uses most, not a new one.

```kotlin
// before: three ways to default a value
val locale = form.locale ?: DEFAULT_LOCALE
val timeZone = if (form.timeZone != null) form.timeZone else DEFAULT_TIME_ZONE
val theme = form.theme.let { it ?: DEFAULT_THEME }
// after: the first way, everywhere
val locale = form.locale ?: DEFAULT_LOCALE
val timeZone = form.timeZone ?: DEFAULT_TIME_ZONE
val theme = form.theme ?: DEFAULT_THEME
```

## New interface, old implementation

- When an interface is awkward to call, write the one you wish you had and implement it by calling the old one; then move the callers over one at a time (ch. 4).
- **When:** getting the call right takes many arguments, conversions or a required order, and you're about to write it yet again.
- **Not when:** you'd leave the old and new calls side by side with no plan to move the other callers — that's a [second way](../existing-codebase.md#extend-dont-fork) to do the same thing.

```java
// before: every caller spells out the queue client's call
queue.publish("tickets", ticket.getId(), toJson(ticket), 0, true, Collections.emptyMap());
// after: the call you wish you had, implemented by the old one
void enqueue(Ticket ticket) {
    queue.publish("tickets", ticket.getId(), toJson(ticket), 0, true, Collections.emptyMap());
}
```

## Reading order

- Reorder the declarations in a file so a reader meets them in the order they need them — usually the entry point first, then what it calls (ch. 5).
- **When:** you had to jump around the file to follow one call.
- **Not when:** the codebase or its linter fixes an order (public before private, constants first); follow it. In a file many people are editing, a reorder collides with their work: keep it a commit of its own.

```kotlin
// before
private fun isAbnormal(reading: Reading): Boolean = reading.value !in reading.sensor.normalRange
fun check(reading: Reading): Alert? = if (isAbnormal(reading)) Alert(reading) else null
// after
fun check(reading: Reading): Alert? = if (isAbnormal(reading)) Alert(reading) else null
private fun isAbnormal(reading: Reading): Boolean = reading.value !in reading.sensor.normalRange
```

## Cohesion order

- Put elements that change together next to each other: two methods in the same class, two classes in the same package (ch. 6).
- **When:** a change keeps making you edit two distant places together. If you know how to remove the coupling instead, do that.
- **Not when:** the move crosses a module boundary or breaks a layout the codebase follows; moving code between files is a bigger change than reordering inside one.

```java
// before: describeRules() changes whenever validate() does, but sits apart from it
boolean validate(String password) { /* ... */ }
Account signUp(SignUpForm form) { /* ... */ }
String describeRules() { /* ... */ }
// after
boolean validate(String password) { /* ... */ }
String describeRules() { /* ... */ }
Account signUp(SignUpForm form) { /* ... */ }
```

## Move declaration and initialization together

- Declare a variable where it gets its value, just before it's first used, instead of at the top of the function (ch. 7; Fowler: Slide Statements).
- **When:** a `var` is declared early with a placeholder value and assigned much later.
- **Not when:** a statement in between reads the placeholder, or has a side effect the value depends on: moving the assignment would change behavior.

```kotlin
// before
var rowCount = 0
// ... twenty lines that don't use rowCount ...
rowCount = rows.count { it.isIncluded }
// after: the same twenty lines, then
val rowCount = rows.count { it.isIncluded }
```

## Explaining variables

- Once you understand part of a big expression, put it in a variable named after what it means (ch. 8; Fowler: Extract Variable).
- **When:** you had to work out what a sub-expression is for.
- **Not when:** the expression relies on `&&` or `||` short-circuiting — in `account != null && account.isVerified()`, pulling out the second half runs it before the null check — or the name would only restate the code.

```java
// before
return slot.getStart().isAfter(now) && slot.getBookedSeats() < slot.getCapacity();
// after
boolean upcoming = slot.getStart().isAfter(now);
boolean hasRoom = slot.getBookedSeats() < slot.getCapacity();
return upcoming && hasRoom;
```

## Explaining constants

- Replace a literal with a named constant, so the reader sees what the number means and every use changes together (ch. 9).
- **When:** a literal stands for a business rule or a limit, especially one that appears more than once.
- **Not when:** the value explains itself (`0`, `1`, `100` in a percentage), or the same number means two different things — that's two constants, not one.

```kotlin
// before
if (reading.celsius > 85.0) alerts.raise(reading)
// after
private const val MAX_SAFE_CELSIUS = 85.0  // top level, or in a companion object
if (reading.celsius > MAX_SAFE_CELSIUS) alerts.raise(reading)
```

## Explicit parameters

- Pass what a function needs as parameters instead of a map of options or a value it reads from global state: split it, so the old entry point gathers the values and a new body takes them explicitly; callers move over later (ch. 10; for the global-state case, Fowler: Replace Query with Parameter).
- **When:** you have to read the body to learn which keys it expects, or it reads an environment variable or a static setting deep inside.
- **Not when:** the options are open-ended by design — a plugin's settings passed through to code you don't own; make explicit only the keys this code reads.

```java
// before: reads options.get("format") and System.getenv("REPORT_TIME_ZONE") inside
byte[] export(Report report, Map<String, Object> options) { /* ... */ }
// after: the old entry point gathers the inputs; the body takes them explicitly
byte[] export(Report report, Map<String, Object> options) {
    ZoneId timeZone = ZoneId.of(System.getenv("REPORT_TIME_ZONE"));
    return export(report, (ExportFormat) options.get("format"), timeZone);
}
byte[] export(Report report, ExportFormat format, ZoneId timeZone) { /* ... */ }
```

## Chunk statements

- Put a blank line between the parts of a block that do different things — the cheapest tidying, and often the first step to an explaining variable or an extracted helper (ch. 11).
- **When:** a block runs several steps in a row with nothing to show where one ends.
- **Not when:** every line is its own step; blank lines everywhere hide the real breaks.

```kotlin
// before
val ticket = Ticket(request.subject, request.body, Priority.of(request))
val saved = tickets.save(ticket)
queue.assign(saved, rota.nextAgent())
// after
val ticket = Ticket(request.subject, request.body, Priority.of(request))
val saved = tickets.save(ticket)

queue.assign(saved, rota.nextAgent())
```

## Extract helper

- Move a block with one clear purpose and few ties to its surroundings into a function named after that purpose (ch. 12; Fowler: Extract Function).
- **When:** you can name what the block does and it uses only a few local variables; or two calls must always happen together, in order.
- **Not when:** the helper would need most of the caller's locals as parameters, or return several values; or the code is already split into pieces too small to follow — see one pile.

```java
// before
String name = upload.getFileName().replaceAll("[^A-Za-z0-9._-]", "_").toLowerCase(Locale.ROOT);
Path target = uploadDir.resolve(name);
// after
Path target = uploadDir.resolve(safeFileName(upload));
private static String safeFileName(Upload upload) {
    return upload.getFileName().replaceAll("[^A-Za-z0-9._-]", "_").toLowerCase(Locale.ROOT);
}
```

## One pile

- When code is split into so many small pieces that you can't follow it, inline them back into one function, then extract the parts that turn out to belong together (ch. 13; Fowler: Inline Function).
- **When:** following one behavior means hopping through tiny helpers that pass the same arguments along, share mutable state, or have names that don't help.
- **Not when:** the pieces are called from elsewhere, or their names really help. Inline only what you need to understand, and split again in the next commit.

```kotlin
// before
fun lateFee(loan: Loan) = capped(loan, loan.policy.dailyFeeCents * daysLate(loan))
private fun daysLate(loan: Loan) = maxOf(0L, ChronoUnit.DAYS.between(loan.dueDate, loan.returnedOn))
private fun capped(loan: Loan, fee: Long) = minOf(fee, loan.policy.maxFeeCents)
// after
fun lateFee(loan: Loan): Long {
    val daysLate = maxOf(0L, ChronoUnit.DAYS.between(loan.dueDate, loan.returnedOn))
    return minOf(loan.policy.dailyFeeCents * daysLate, loan.policy.maxFeeCents)
}
```

## Explaining comments

- Write down what the code can't say — usually why a non-obvious line is there — for the next reader (ch. 14).
- **When:** you had to dig through a ticket, `git blame` or a colleague to learn why; or you found a defect you can't fix in this change — a comment pointing at it beats leaving it buried.
- **Not when:** a better name or an explaining variable would say it.

```java
// before
if (Duration.between(now, slot.getStart()).toHours() < 2) return false;
// after
// Staff confirm every booking by phone and need two hours' notice; later ones go through the front desk.
if (Duration.between(now, slot.getStart()).toHours() < 2) return false;
```

## Delete redundant comments

- Delete a comment that says exactly what the code next to it says (ch. 15).
- **When:** the comment restates the line below it, or the function's name.
- **Not when:** it says *why*, or it's a doc comment a public API needs; trim that to what callers need to know.

```kotlin
// before
// increment the retry count
retries++
// after
retries++
```

## Sources

- Kent Beck, *Tidy First?* (O'Reilly, 2023), Part I, ch. 1–15.
- Martin Fowler, *Refactoring: Improving the Design of Existing Code*, 2nd ed. (2018): the catalog names given after the chapter numbers.
