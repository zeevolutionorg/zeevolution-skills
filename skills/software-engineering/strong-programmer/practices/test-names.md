# Test names

A test name is a sentence. The class under test is the subject, and the name is the rest of the sentence. Use this in every mode: when you write a test (`develop`), and when you read one (`review-pr`, `review-code`). Which layer that test belongs on is [the test pyramid](test-pyramid.md). The sentence is for a person, not a lookup token ([writing for readers](writing-for-readers.md)).

## The sentence

Start the name with **should**. Then the outcome, then the condition:

```text
should <outcome> when <condition>
```

Read it after the class name. `BankAccount.shouldNotAllowWithdrawalsWhenBalanceIsEmpty` is the sentence "BankAccount should not allow withdrawals when the balance is empty" (*Software Engineering at Google*, chapter 12). Dan North's template is the same shape: "The class should do something," with the condition in the same sentence (`shouldFailWhenFirstNameIsMissing`, "Introducing BDD").

The outcome is what the test asserts. The condition is the state or the input that makes that outcome the right one. "When this is set, this should happen" states the same facts in the wrong order: the name no longer starts with *should*, so it no longer reads as a specification of the class.

Kotlin can keep the sentence as written:

```kotlin
fun `should reject when a national row is present at match rate 95`()
```

Java has to fold it into an identifier:

```java
void shouldRejectWhenANationalRowIsPresentAtMatchRate95()
```

A test that is always true still has a condition: name the moment you observe it. `should list only the status and reason pairs when the catalogs are read` says when. `should list only the status and reason pairs` does not.

## One behavior

If the name needs **and** between two expectations, it is probably two behaviors (*Software Engineering at Google*, chapter 12). Split it, and give each test its own should-when sentence. One outcome that mentions two facts of a single condition can stay one test. **And** between two expectations is the signal to split.

## When the file already has a form

A file that already names every test as one consistent sentence keeps that form. Don't mix should-when into that file, and don't rename its neighbors inside an unrelated change ([working in an existing codebase](existing-codebase.md)). A new file, and a file with no consistent form, uses should-when.

## Applying it in each mode

| Mode | What to do |
|---|---|
| `develop` | Name every new test should-when. If the name needs "and" between two expectations, split the test first |
| `review-pr` | A name that states neither the outcome nor the condition is a `suggestion:`. It is a must-fix only when the name hides which behavior failed, so a red test cannot be read. Leave formatting to the linter |
| `review-code` | The same suggestion. A batch of renames is its own test commit, not mixed into a behavior change |

## Sources

- [Introducing BDD — Dan North](https://dannorth.net/blog/introducing-bdd/): test names are sentences; the template is "The class should do something."
- [*Software Engineering at Google*, chapter 12](https://abseil.io/resources/swe-book/html/ch12.html): name the test after the behavior; read the class and the method as one sentence; "and" means split the test.
