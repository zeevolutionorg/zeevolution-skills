# The test pyramid

## The shape

Automated tests have different granularity. Mike Cohn's pyramid is the picture: many tests at the bottom, few at the top. This page follows Ham Vocke's [Practical Test Pyramid](https://martinfowler.com/articles/practical-test-pyramid.html). Keep two things from the original picture, and don't get attached to its layer names:

1. Write tests with different granularity.
2. The more high-level you get, the fewer tests you should have.

Write lots of small, fast unit tests, some coarser tests, and very few that run the application from end to end. The inverted shape — a test ice-cream cone, mostly slow high-level tests — is slow to run and painful to maintain.

Cohn's three names were unit, service, and user interface. "Service test" is hard to grasp, and a user-interface test does not have to sit at the top: a single-page interface can be unit tested. Use the names on this page, or the names the team already agreed, and keep each name's scope stable ([an existing codebase](existing-codebase.md)).

Name every test `should <outcome> when <condition>` ([test names](test-names.md)).

## Which test for which responsibility

Match the test to what that code is responsible for. A higher test exists only for what no lower test can see.

| Responsibility | What you are proving | The test |
|---|---|---|
| Domain logic, or any class's own decisions | Given these inputs, the result is that | Unit. Most of the suite |
| A controller, listener, or other driving adapter | Its own decisions | Unit. One narrower check then proves the route or message actually arrives |
| A boundary that serializes or deserializes: this service's HTTP API, a database, another API, a queue, the filesystem | Values that go out come back as the values you expect | Narrow integration. One boundary at a time |
| An interface another team provides or consumes | Both sides still honor what the consumer needs | Contract, written by the consumer |
| User-interface behavior | An input changes what the user sees | Unit, with the backend stubbed, when the technology allows. A browser test when it does not |
| A core user journey | The product's main value still works through the real system | End to end. A handful |
| "Does this feature work for the user?" | The scenario, from the user's steps | Acceptance. Orthogonal to the pyramid: write it as low as the design allows |
| Usability, whether it looks right, whether it would annoy a person | A person using a running system | Exploratory, and manual. Then automate the finding at the lowest layer that can catch it |

A pure rule needs no port and no double: call it and assert ([layers](layers-and-hexagonal/README.md)). A driven adapter — a repository, a client of another service — is the boundary row, not another copy of the domain test.

## Unit tests

The foundation. Narrowest scope, and they outnumber every other kind. On a decent machine, thousands run in a few minutes.

In a functional language a unit is a function. In an object-oriented language it ranges from one method to a class. There is no canonical definition; pick one and stay with it.

A solitary test replaces every collaborator with a test double. A sociable test talks to real collaborators and replaces only the slow ones, or the ones with large side effects: a database, the filesystem, a network call. Both are legitimate. Use a double when the real collaborator makes the test awkward. Keep the real one when it gives more confidence, and stub only the outermost part.

A mock and a stub are different test doubles. Don't use the words as synonyms. Either way the double answers the same calls as the thing it replaces, with the responses you set in the test. Don't hit a database, the filesystem, or HTTP from a unit test.

Test the public interface and the observable behavior: if the inputs are `x` and `y`, is the result `z`? Don't assert that one class was called and then another. A test that mirrors the internal structure breaks on every refactoring and stops being a safety net.

Don't test a private method. Wanting to is a design problem: the class is doing too much. Split it, move that behavior to the new class, and test it there through a public method. Protected and package-visible methods are reachable from a test in the same package; testing them is usually already too close to the implementation.

Don't test trivial code. Getters, setters, and implementations with no conditional logic earn nothing. Kent Beck's pass on that stands. A target of 100% coverage is not a reason to test them.

The same three steps structure every test, not only a unit test. Set up the data, call the code, assert the result: arrange, act, assert. Or given, when, then.

One condition per test. If the name needs "and" between two expectations, it is two tests.

Letting the unit tests lead the design (test-driven development) can produce both the design and the suite. It is not a silver bullet.

## Integration tests

Here an integration test is narrow. It tests one outside part at a time and replaces the other outside parts with test doubles. A test that boots the whole system and talks to every neighbor is an end-to-end test, not this.

Write one wherever the code serializes or deserializes:

- this service's own HTTP API
- a database
- another application's API
- a queue
- the filesystem

A database test starts a database, connects the code, writes, then reads the row back. Prefer a local instance of the database the application actually uses. A test of another service starts this application and a local instance, or a fake with the same interface, calls the code that reads the API, and checks the response was parsed. The test may be white-box: the application can be up while the parts that are not this boundary are still replaced.

Run that outside part locally. If you cannot run a third party locally, point at a dedicated test instance. Never point an automated test at the production system. A run that sprays requests into production fills its logs or takes it down.

Crossing the network to a real remote service is a broad integration test. It is slower, harder to write, and it fails when that service is down or changing. Prefer the local fake so the test stays yours.

These tests sit above unit tests. They are slower, because the test has to start the outside part. They buy the one thing a unit test cannot: confidence that this code really talks to that part.

A unit test of a controller proves the controller's decisions. It does not prove the route answers an HTTP request. Add one integration test for that, and stop. Don't re-check every branch over HTTP. The same split applies to a message listener or a scheduled job: unit-test the decision, and add one test that the message or the trigger arrives.

## Contract tests

When two applications share an interface, the provider serves data and the consumer processes it. On a queue the same split is publisher and subscriber. The specification of that interface is the contract. Typical shapes are HTTP with JSON, RPC, and events on a queue.

A long document thrown over the fence, then a manual system test, goes stale. Consumer-driven contract tests replace it. The consumer writes a test for every piece of data it needs, publishes the test, and the provider runs those tests continuously in its pipeline. The provider builds only what a consumer asked for. While the tests are green, the provider can change anything else. When they go red, the two teams talk before the change ships.

A naive contract test sends a request and asserts the response contains what the consumer needs, packaged so the other team can run it. Pact is the tool the article points at for writing both sides, stubbing the other service, and exchanging the tests. Use the mechanism the teams already run; introduce one only when they have no way to publish the contract.

A failing contract test is a signal to talk, not a surprise at release. Without it, two teams find out they diverged in a large manual test, or in production.

## User interface tests

A user interface is not only a web page. A REST API and a command line are user interfaces too.

Testing the interface and testing end to end are orthogonal. Driving the whole system often goes through the interface. Testing the interface does not require the whole system.

- Behavior of a single-page interface: unit tests, backend stubbed, with that framework's own helpers.
- A REST API or a command line as the interface: the narrow integration test around it. No browser.
- A server-rendered page: a browser driven by the WebDriver protocol.
- Layout: comparing screenshots can catch a broken page, and it is more brittle. The article names Galen, lineup, and jlineup. A computer is bad at deciding that something "looks good".
- Usability, and whether it looks right: not an automated test. Exploratory testing, a hallway test, a showcase with a user.

## End-to-end tests

Also called broad stack tests. They drive a deployed application through its interface and give the most confidence that the whole thing works. They are also flaky, slow, and expensive to own. Failures that are not real bugs come from browser quirks, timing, animations, and popups. Across many services, no single team obviously owns them, and a laptop often cannot start every service.

Keep them to the journeys that are the product's core value. On a shop, that is searching, putting an item in the basket, and checking out — and maybe one or two more. Every edge case already has a home lower down. More end-to-end tests than that cost more than they return: maintenance, false failures, and a suite people stop trusting.

Prefer a browser people actually use. Run it headless when the pipeline has no display. An end-to-end test through HTTP, with no page, is the same layer when HTTP is the product's interface.

## Acceptance tests

Further up, the question changes from "given `x` and `y`, is the result `z`?" to "can this user complete this task?". People call that a functional test or an acceptance test and then argue about the words. Pick one term in the team and write the test. Having it matters. The name does not.

Acceptance is orthogonal to the pyramid. The test is often high and goes through the interface. If the design lets you prove the same scenario lower down, do that. A low-level test is better than a high-level one.

Given, when, then turns the test toward the user's steps. A full behavior-driven tool is optional. A few helper functions cover most of it.

## Exploratory testing

Automation misses edge cases, bugs no unit test can see, and anything about design or usability. On a schedule, try to break a running system. Look for bugs, broken layout, slowness, and missing or misleading errors — anything that would annoy a user. Write down what you find.

Then automate that finding at the lowest layer that can catch it, so it cannot regress and the next debugging session is smaller. A bug that reached a person is feedback on the pipeline. Ask which automated test was missing, and add it.

## In the pipeline

Order the stages by speed and scope, not by the formal name of the test. The point is fast feedback. A broken unit test should fail in seconds, or a few minutes, not after an hour. Put the fast, narrow tests first. A narrow integration test that is as fast as a unit test can share that early stage. Put the slow, broad tests later so they don't hold the fast result back.

When you run the checks yourself, start with the lowest test that can see the change, then the wider suite ([validating your work](validating-work.md)).

## Avoiding duplication

Every test costs writing, reading, and running. Two rules:

1. If a higher-level test fails and no lower-level test fails, write the lower-level test.
2. Push a test as far down the pyramid as it can go.

A higher test stays only when it adds confidence the lower tests cannot. The controller's branches stay in the unit test. The HTTP test checks that the route responds, and nothing more. Delete a higher test that restates a lower one, including when the higher test was expensive to write. The time already spent is not a reason to keep it.

## Prove the handoff, not the prelude

A test that reads a request scope inside an early step, then throws before any message is written, does not prove the later delivery. Cover each seam at the lowest level that can see it ([request context](../paradigms/imperative/parallel.md)):

- the producer copies the bound values onto the message;
- the consumer binds them again before the work runs, and they are gone when handling returns;
- the client sends them once that scope is bound.

Do not add an end-to-end test when the existing one replaces the port that would show the effect. Say that split when you answer the review.

## A stand-in remembers

A static stand-in records every call until you clear it. Clear recorded calls before the act, or the captured argument belongs to an earlier test. A fixture that omits a field the production code reads makes the assertion see null: set the field. When the test asserts a warning, attach the appender before the call. Assert the saved values, not only that save was called.

## Clean test code

Test code gets the same care as production code. "It's only a test" is not a reason for a mess.

- One condition per test. That keeps it short and easy to reason about.
- Arrange, act, assert — or given, when, then.
- Readable beats an aggressive abstraction. Duplication is fine when it makes the test easier to read. Balance dry and damp.
- When unsure whether to extract a helper, wait for the third copy. Use before reuse.

## When the team already has names

The industry has not agreed what these words mean. One team's integration test is another team's end-to-end test, and the reality is a spectrum more than a set of buckets. Agree the scope inside the team and keep the names stable. If this codebase already uses one consistent set, use those names for the scopes above. Don't rename the suite to match this page inside an unrelated change.

## Applying it in each mode

| Mode | What to do |
|---|---|
| `develop` | For each new behavior, pick the lowest layer that can see it. A boundary that parses or writes data also gets a narrow integration test, and that test does not repeat the branches. A new end-to-end test has to be one of the few core journeys. Prove a later delivery at each seam, not with a prelude that throws before the message is written, and not with an end-to-end test whose port is replaced. Clear recorded calls on a static stand-in before the act, and set every fixture field the production code reads. One condition, named should-when |
| `review-pr` | A behavior that only a higher test covers, with no lower test, is a must-fix: write the lower test. A higher test that restates a lower one is a `suggestion:` to delete it or push it down. An automated test aimed at production is a must-fix. An end-to-end test for an edge case is a `suggestion:`. A test that stops before the handoff, offered as proof of the later delivery, is a must-fix: name the seam it misses. A test that captures a static stand-in without clearing it, or that leaves a fixture field unset and then expects a value, is a must-fix. Leave formatting to the linter |
| `review-code` | The same findings. A suite that is mostly slow high-level tests is the ice-cream cone: say so in the health verdict. Moving tests down, or deleting them, is its own test commit. A static stand-in that is never cleared is the same finding |
| `review-inbox` | Apply the `review-pr` row while planning each PR. A reply that the broad test replaces the port is not a fix unless the seams are tested |

## Sources

- [The Practical Test Pyramid — Ham Vocke](https://martinfowler.com/articles/practical-test-pyramid.html) (martinfowler.com, 2018). This page follows it: the shape, solitary and sociable units, narrow integration, consumer-driven contracts, the user interface as orthogonal to end-to-end tests, acceptance as orthogonal, exploratory testing, pipeline stages ordered by speed, and the two rules against duplication.
- Mike Cohn, *Succeeding with Agile*: the original pyramid, whose useful remainder is different granularity and fewer tests as you go up.
