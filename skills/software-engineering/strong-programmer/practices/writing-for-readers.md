# Writing for readers

## The reader

Code is an essay. That includes the names, the comments, the test names, and the commit message. Donald Knuth's "Literate Programming" (1984) asks for a change of attitude: instead of imagining that the main task is to instruct a computer, concentrate on explaining to human beings what you want a computer to do. The programmer, he writes, is an essayist, concerned with exposition and style, who chooses names carefully and introduces each concept in the order a person understands.

Harold Abelson and Gerald Jay Sussman put the same claim in the preface to *Structure and Interpretation of Computer Programs*: programs must be written for people to read, and only incidentally for machines to execute.

An agent reads this too. A person also reads it: a reviewer, a teammate, and you, months later. The person is the audience to satisfy. A machine does not forget a ticket number. A person does.

## Who that reader is

An essay starts by deciding who is reading and what they already know. The reader of this code was not in the meeting and was not in the chat where the shorthand was coined. They know the language and the words this codebase already uses. They do not know today's ticket, the number of a decision record, a private acronym, or the cell of a document they would have to go and find.

Write for that person. If they cannot learn the point from the words on the screen, the sentence failed, however obvious it was to the author.

## Say it in words they already have

Brian Kernighan and P. J. Plauger, *The Elements of Programming Style*: say what you mean, simply and directly. Write clearly — don't be too clever. A clever fragment that the reader has to decode may not even say what you thought it said, and the computer will run it anyway.

George Orwell, "Politics and the English Language" (1946): never use a jargon word, a scientific word, or a foreign phrase when an everyday equivalent will do. Never use a long word where a short one will do. If a word can be cut, cut it. Break a rule rather than write something clumsy or false.

A decision-record number, a ticket key, and an internal code are that kind of jargon. Use one only when the same sentence says what it means. The identifier the code already uses is not jargon: the reader can see it. A parenthesis that only holds a lookup token is.

```kotlin
// a national hit soft-rejects and the walk continues
fun decideNational(row: SanctionRow): Decision

// ADR-016
fun decideNational(row: SanctionRow): Decision
```

The first comment tells a person who was not in the room. The second sends them looking for a document they may not find.

Use names that mean something (Kernighan and Plauger). A name is a sentence the reader meets before the comment. If the name needs a legend, the name is the problem. A test name is the same kind of sentence ([test names](test-names.md)).

A name also makes a promise, and two things break it:

- **It hides an effect.** `validateOrder` that also reserves the stock lies to every caller. Name the effect (`reserveStock`), or split the question from the command.
- **It sits at the wrong level of abstraction.** A type and its message are as general as every case that can produce them. `UnsupportedCurrencyException` is thrown by the checkout, the refund and the import, so its message can't say "checkout accepts only euros". The type says "currency not supported: CHF", and the caller adds what is true only there.

Before you keep a name, read each place that uses it and ask whether the sentence is still true.

## A comment has to earn its place

Kernighan and Plauger, again:

- Make sure the comment and the code agree. A comment that has drifted is worse than none, because the reader trusts it.
- Don't echo the code. Make every comment count.
- Don't comment bad code — rewrite it. A comment pasted over an unclear name or a clever trick preserves the trick.

A comment earns its lines by saying what the code cannot: why this shape, what would surprise the reader, what was tried and rejected, which invariant is easy to break. A restatement of the next line does not.

A comment that names where the work runs — "on the same thread", "before the response", "only from this job" — has to be true for every caller. Check the consumer, the job and the other entry points ([request context](../paradigms/imperative/parallel.md)). A comment that has drifted is worse than none.

An identity comment says where the value comes from and what the read does not do: the persisted caller is the service id from the gateway or mesh, not a label the client sends, and the read does not authorize the call. A sentence that says a hop was confirmed, when nobody confirmed it, has drifted before it shipped.

## Order for a person

Knuth: introduce a concept in the order a person understands it, not in the order a compiler happens to require it. A reader should meet the idea, then the name, then the detail. A file that opens with three private helpers and buries the decision they serve makes the reader reconstruct the essay backwards.

The same order applies to a comment above a block. Lead with the outcome. The ticket, the meeting, and the document number, if they are still worth keeping, come after the sentence that makes them unnecessary.

## When the codebase already has a word

A word the team uses every day is the reader's word. Prefer it ([an existing codebase](existing-codebase.md)). Don't invent a plainer synonym for a domain term the code already speaks, and don't rename a neighbor's comments inside an unrelated change.

A word that only today's author can expand is not a domain term. Replace it, or define it in the same sentence.

## Applying it in each mode

| Mode | What to do |
|---|---|
| `develop` | Before a name or a comment, ask whether a person who was not in the room can learn the point from the words alone. If a token needs a lookup, replace it or define it in that sentence. Read each use of a new name and check that it is still true there. Comment only what the code cannot say. An identity comment names the source and says the read does not authorize the call. One tidying commit when the only change is wording |
| `review-pr` | A name or a comment whose meaning is a ticket, a decision-record number, or a private code, and that meaning is not in the same sentence, is a `suggestion:`. It is a must-fix only when the reader cannot tell what the code does without the lookup. A name that hides an effect is a major. A comment that contradicts the code is a must-fix, including one that names the wrong thread or delivery, and one that says a hop was confirmed when it was not. Leave formatting to the linter |
| `review-code` | The same findings. A sweep of lookup-tokens is its own commit, not mixed into a behavior change. A comment that claims a confirmation nobody gave is a must-fix |
| `review-inbox` | Apply the `review-pr` row while planning each PR |

## Sources

- [Literate Programming — Donald E. Knuth](http://literateprogramming.com/knuthweb.pdf) (1984): the programmer is an essayist; explain to human beings what you want a computer to do; choose names with care; introduce concepts in an order suited to a person.
- Harold Abelson and Gerald Jay Sussman, preface to *Structure and Interpretation of Computer Programs* (1984): programs must be written for people to read, and only incidentally for machines to execute.
- Brian W. Kernighan and P. J. Plauger, *The Elements of Programming Style*, 2nd ed. (1978): say what you mean, simply and directly; write clearly, don't be too clever; names that mean something; comments that agree with the code, add something, and never paper over bad code.
- Bertrand Meyer, *Object-Oriented Software Construction*, 2nd ed. (1997): command-query separation — asking a question shouldn't change the answer.
- George Orwell, "Politics and the English Language" (1946): prefer the short, everyday word; cut a word that can be cut; a jargon word needs an everyday equivalent.
