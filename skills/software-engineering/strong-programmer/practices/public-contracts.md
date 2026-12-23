# Contracts and rollouts

Other people's code depends on yours. Change what they see only in ways that keep them working, and ship risky behavior so that turning it off is cheap.

## What counts as a contract

Anything someone else has code, scripts or dashboards for:

- an HTTP response: its fields, their nesting, the status codes, whether an error has a body;
- request rules: which fields are required, which values are accepted;
- an event's payload and its status or type values;
- a table or file that another team reads;
- a published API spec, and a locked or generated one above all;
- the names of flags and settings that operators set.

Hyrum's law: with enough users, every observable behavior gets depended on, whether you promised it or not. "It's only an internal endpoint" is a reason to check the consumers, not to skip it.

## Change it additively

| Change | Effect on callers | Do this instead |
|---|---|---|
| Add an optional field | Compatible | Fine |
| Move or rename a field, or nest it under a new object | Breaks every reader of the old place | Keep the old field and add the new one beside it; remove the old one in a later release |
| Remove a field or a value | Breaks readers | Deprecate first, say when it goes, remove later |
| Add a required request field or a stricter rule | Breaks senders that don't send it | Accept it and default it; require it only for new callers |
| Add a status or enum value | Breaks readers that handle each value | Announce it; check who reads the field |
| Give an error response a body, or change its status | Usually compatible; check parsers that expect it empty | Say it in the description |

An order endpoint used to answer `{"id": 42, "status": "PAID"}`. A change that answers `{"order": {"id": 42, "status": "PAID"}, "outcome": "OK"}` makes a script that reads `status` get nothing — and treat every order as unpaid. The compatible shape is `{"id": 42, "status": "PAID", "outcome": "OK"}`.

Steps:

1. **Find the consumers.** Search the repository, the generated clients, the contract tests and the spec; ask the owning team when the endpoint is public.
2. **Prefer additive.** Expand, migrate the callers, then contract: three steps, usually three releases.
3. **If it must break**, give it a new version or route, deprecate the old one, and mark the commit: `feat(api)!:` or a `BREAKING CHANGE:` footer ([commit messages](pull-requests.md#commit-messages-and-titles)).
4. **Say who is affected** in the PR description, in a sentence a reviewer can check.

## One source for a generated rule

A length, a pattern or an allowed token that both the validator and the published spec enforce lives in one constant. Both use it. Document the error status and the error body. Regenerate the spec with the task that writes it. Do not hand-edit it, and do not assume the default test filter runs the generator.

A missing or blank optional field proceeds. A present value that fails the token rule is a client error.

A token rule that treats the first character differently from the rest says so. Too long, a disallowed character, and a first character that is not a letter or digit are three messages. Report every bad field, not only the first. The value type cannot hold an invalid token. Do not widen the pattern so one message hides a case the rule names. Write the allowed case as the positive branch: `if (allowed) { … } else { … }`. A negated condition with an else is the form the linter rejects, and disabling the rule is not the fix.

A field the server derives is not a client parameter. The calling service comes from the gateway or mesh identity. Say that on the operation, in the sentence the generator copies into the spec. Remove the parameter from every sender in the same change. Do not replace it with another value the client chooses, such as the application name.

An identity the server cannot read does not fail the call. Log a reason, without the header and without the exception text, store null, and continue. A present client-supplied token that fails the rule is still a client error: that value was the client's to send. A token with no issuer must not drop a mesh identity that arrived beside it. Reading the identity does not authorize the call. Limit the read to the paths that need it. A path the security chain ignores still needs its own read, and a later authentication filter must not clear what you just set. Do not scan a whole library to obtain the one bean you need.

The stored service id is trustworthy only when the hop in front of the process strips a client-supplied certificate header and sets it from the peer. A request that arrives without that strip can name any service. Write that limit in the comment. Do not write that the hop was confirmed unless someone who owns it confirmed it.

## A refusal is its own error

An error tells the caller what to do next, so two failures that need different reactions need different errors. A deliberate refusal is neither bad input nor an outage: sending the same request again won't help, and there is nothing in it to correct.

| What happened | What the caller should do | HTTP status |
|---|---|---|
| The request is malformed or breaks a field rule | Correct it | `400` or `422` |
| It was understood, and a rule refuses it: gift cards aren't sold in this country yet | Stop, and tell the user why | `403` |
| It clashes with the current state | Read again, then decide | `409` |
| The service can't answer right now | Retry later, with backoff | `503` |

Report the refusal as a `400` and a developer hunts for the wrong field. Report it as a `503` and the client retries forever. Give it a stable machine-readable code, so that callers branch on the code and never on the message. Check what the answer reveals too: a `403` where a missing resource gives `404` confirms that the resource exists.

## Roll out dark

New behavior with real consequences — money, messages, deleted data — ships behind a switch that starts off.

- **Plumbing first.** Land the code with the switch off, in its own PR, so reviewing the risky logic doesn't also mean reviewing the wiring.
- **Read the switch at call time.** Turning it off takes effect on the next call, with no deploy.
- **Fall back to the known-good path.** If the switch can't be read, use the last behavior that was validated, and log that you did. During the rollout that is the old path. Once the new one is validated everywhere it is the new path, and a default that still points at the old one is a trap.
- **Widen in steps:** a test environment, an allow list, a percentage, everyone. Choose the percentage from a stable id, so one customer always takes one path.
- **Rollback is "switch off".** Keep the old path until the new one has run everywhere; deleting the old path and the switch is its own later change ([tidy **after**](tidy-first/README.md#first-after-later-never)).
- **Expect mixed paths.** A retry can take a different path than the first attempt when the switch flipped in between. Check that each path accepts the state the other leaves behind.
- **Write the rollback in the PR:** which switch, which value, what happens to work already in flight.

## Retire the switch

A switch is a branch with two costs. The code has two behaviors to understand, and *n* independent switches give up to 2ⁿ combinations, of which the tests cover a few. It pays while the outcome is uncertain and is debt afterwards.

- **Finish by making the new path the code.** Once it is validated for everyone, delete the switch, the old path and the tests that pin the old path. A switch left at 100% is a condition that is always true, waiting for someone to set it to false.
- **Before turning one off, trace what depends on it.** Search every read of it, then follow the calls and the events that only happen behind it. Turning off `catalog_import`, because the import is no longer wanted, also stops the price refresh that ran at the end of each import. If two flows share a switch and only one should stop, separate them first.
- **Run the off state before you rely on it.** Nobody has executed that path since the rollout began, and the data has changed since. Test it with today's data, in a test environment.
- **Tell a release switch from an operational setting.** A release switch decides whether a behavior exists, and has an end date. A setting tunes a behavior that stays, such as a batch size or a waiting period, and keeps its place in the configuration. Deleting the switch is no reason to hard-code the setting.

| | Release switch | Operational setting |
|---|---|---|
| Question it answers | Is the new checkout on? | How long is a cart kept? |
| Lifetime | Days or weeks, then deleted | As long as the behavior |
| When the rollout ends | Remove it, with the old path | Keep it, with a safe default |

## Applying it in each mode

| Mode | What to do |
|---|---|
| `develop` | Before changing a response, event or spec, find the consumers and choose the additive shape; put risky behavior behind a switch that starts off, with the last validated behavior as the fallback; state the rollback in the description. A generated spec and its validator share one constant for each limit, and you regenerate the spec with the task that writes it. A server-derived caller is documented on the operation and removed from every sender. An unreadable identity is stored as null and the call continues. A token with no issuer keeps the mesh identity beside it. Give a deliberate refusal its own error. Delete a switch once its behavior is validated for everyone, and trace what depends on it before turning it off |
| `review-pr` | Compare the response, event and spec before and after. A changed shape on an existing contract with no word about consumers is a major; offer the additive shape and ask if the consumers are covered. A hand-edited generated spec, or a limit the validator and the spec can drift on, is a major. A client parameter for a value the server derives, or a failure status when the credential cannot be parsed, is a major. Dropping a mesh identity because the token has no issuer is a major. A comment that says the front hop was confirmed, when it was not, is a must-fix. A refusal reported as bad input or as an outage is a major. A switch turned off with no word about what else reads it is a major. A new switch with no plan to remove it is a `suggestion:` |
| `review-code` | List contracts that have no spec or no contract test, switches whose old path is long dead, and generated specs that are hand-edited. List identity reads that fail the call, that scan a whole library for one bean, or that a later filter clears |
| `review-inbox` | Apply the `review-pr` row while planning each PR |

## Sources

- Hyrum Wright, "Hyrum's Law" (hyrumslaw.com) and *Software Engineering at Google* (O'Reilly, 2020), ch. 1.
- Tom Preston-Werner, *Semantic Versioning 2.0.0* (semver.org): what a breaking change is.
- Danilo Sato, "ParallelChange" (martinfowler.com): expand, migrate, contract.
- Pete Hodgson, "Feature Toggles (aka Feature Flags)" (martinfowler.com): release toggles and how long to keep them, and how they differ from ops toggles.
- R. Fielding et al., RFC 9110, *HTTP Semantics* (2022), §15.5–15.6: what `400`, `403`, `404`, `409` and `503` tell the client.
