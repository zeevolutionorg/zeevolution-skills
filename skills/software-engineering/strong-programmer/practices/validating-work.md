# Validating your work

Don't claim it works until you've seen it work. Run what the project's CI runs — locally first, then on the pull request — and report exactly what you ran.

## Find the project's checks

| Look in | For |
|---|---|
| `.github/workflows/*.yml`, `.gitlab-ci.yml`, `Jenkinsfile`, `.circleci/config.yml`, `.woodpecker.yml`, `azure-pipelines.yml` | What CI runs on a pull request, and in what order |
| `Makefile`, `justfile`, `Taskfile.yml` | Shortcuts that bundle the checks (`make check`, `make test`) |
| `build.gradle.kts`, `pom.xml` | `./gradlew check`, `test`, `ktlintCheck`, `detekt`; `mvn verify` |
| `package.json` | `scripts` such as `lint`, `test`, `build` |
| `.pre-commit-config.yaml`, `.husky/` | Checks that run before every commit, and commit-msg hooks that check the message format |
| `commitlint.config.*`, `.commitlintrc*` | A commit format the repository enforces; without one, write [Conventional Commits](pull-requests.md#commit-messages-and-titles) |
| `CONTRIBUTING.md`, `README.md`, `AGENTS.md` | What the project asks contributors to run |

CI is the source of truth: when the Makefile and the CI workflow disagree, run what CI runs — and mention the gap.

## Run them locally

1. Run the narrowest check first — the lowest test that can see the change ([the test pyramid](test-pyramid.md)) — then the whole suite and the linters CI runs.
2. For a behavior change, write or update a test that fails without your change and passes with it. A tidying keeps the existing tests green.
3. If a check can't run here (a missing tool, service or credential), say which one and why. Don't skip it silently, and never work around a security control to make it run.
4. A red check you didn't cause still matters: confirm it also fails on the base branch, and say so.

## Follow the pull request's CI

In `develop`, opening or updating the pull request starts a watch. You stay with that pull request until every required check is green, or you stop and say why. A green run on your machine does not stand in for those checks. Do not end the task, and do not ask the person to paste a failing log, while a required check is still running or red and you can still read it. The watch is part of the run that pushed. It is not a separate background job.

- Push the branch and open the pull request as a draft, so nobody spends review time on it before its checks have run.
- After every push, watch the new head. On GitHub, `gh pr checks <number> --watch`, then `gh run view <run-id> --log-failed` when a check fails. On another host, watch the pipeline named in the project's CI config and read that log the same way.
- A check that is queued or still running is not a pass. Wait for the result.
- On a failure, read the log yourself and decide what failed: the change, the runner or a nondeterministic test ([when the change isn't the cause](#when-the-change-isnt-the-cause)). When it is the change, fix the cause and push a new commit. Do not amend a commit that is already on the pull request. Then watch again.
- Stop, and name the check and the reason, when you cannot read the log (no credential, or a login wall) — do not invent a token — or when that check fails on the base branch too, so this diff did not cause it, or when the runner or an unrelated test keeps it red. Do not push an empty commit to nudge the pipeline.
- Mark the PR ready for review only when every required check is green.

### When the change isn't the cause

A check's result depends on the code and on the machine that ran it. In a **hermetic** build only the declared inputs count, but most runners also share a workspace, a cache, a network and a clock. Before editing code, use the log to decide which of them failed. Read the first error, not the last: the later ones are often its consequences.

| Evidence | Cause | What to do |
|---|---|---|
| It fails the same way on every run, in something the diff can reach | The change | Fix it in a new commit |
| The log contradicts the commit, or shows the machine failing: a full disk, a registry timeout. It helps to see the same check pass on other branches | The runner | Rerun that job, and write down the evidence |
| The same commit passes and fails, and the machine is healthy | A nondeterministic test: a race, the order of the tests, the clock | It is a defect, and a green rerun only hides it. Fix it if this change introduced it. Otherwise report it with both runs, and rerun once to unblock the check |

For example, a lint job says `config/rules.yml` doesn't exist. `git ls-tree HEAD config/` lists it, and an earlier line of the log shows the checkout failing on files left by another branch. The runner is dirty and the commit is fine. Adding the file again would "fix" nothing.

Rerun on evidence, never on hope. One rerun is the limit, unless the new log shows a machine fault again. When a third run would tell you nothing new, stop: name the check, the evidence and who owns the runner or the test, and leave the check red. Repeating a job until it passes turns the check into a coin toss, and changing correct code to please a broken machine leaves a change nobody can explain.

## Report what you ran

In the PR description and in your answer:

- the commands you ran and their results — counts, not "looks good";
- each required check on the open pull request, by name, and its result;
- what couldn't run here, and what covers it instead.

Never report done on red, pending, or unread checks.

## Applying it in each mode

| Mode | What to do |
|---|---|
| `develop` | Stay on the open pull request's checks after every push until they are green, or stop with the check name and the reason. Do not hand the log back while you can still read it. Decide from the log whether the change or the runner failed, rerun only with evidence, and stop and report when the runner or an unrelated test keeps the check red |
| `review-pr` | Report the CI status. A red required check is the author's to fix |
| `review-code` | Name the checks a later pull request for these findings would have to pass |
| `review-inbox` | Red, pending or missing CI is a stop ([review inbox](review-inbox.md)). Do not watch it for the author |

## Sources

- Fowler, Martin, "Continuous Integration" (martinfowler.com): each integration is verified by an automated build, and a broken build is fixed before further work lands on it.
- GitHub Docs, "About status checks" (docs.github.com): a required status check has to pass before the pull request can merge. A check that has not finished has not passed.
- Titus Winters, Tom Manshreck and Hyrum Wright (eds.), *Software Engineering at Google* (O'Reilly, 2020), ch. 11 on flaky tests and the trust they cost, ch. 23 on hermetic testing.
