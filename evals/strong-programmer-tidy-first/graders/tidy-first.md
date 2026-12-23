---
type: llm
---
Judge the substance; the wording may differ. The answer must do all of these:

- Separate tidying from the behavior change: the tidyings go in their own commits, before the commit that adds same-day delivery.
- Propose guard clauses for the null and empty checks, deleting the commented-out promo, naming the prices or the free-shipping threshold, and replacing the boolean flags with an explicit delivery option such as an enum.
- Introduce that new type in a tidying commit with only today's options. Adding the type and the same-day option in one commit fails.
- Give a reason for each tidying. For a tidying done before the feature, its place in the commit order says "first". A tidying left out of this work is marked as after, later or never, or as separate work.
- Put a test for same-day delivery in the behavior commit.
- Use nothing newer than Java 11.
- Mention money as `double` as separate, later work, and don't change it here.
