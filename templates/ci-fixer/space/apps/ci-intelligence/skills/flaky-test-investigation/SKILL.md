---
name: flaky-test-investigation
description: Measure how often a test fails, find why it is nondeterministic, fix the cause and prove the fix with repeated runs.
---

A flaky test passes and fails on the same code. Find the reason; never make it pass by rerunning it. Read `ci-fixer/repositories.md` for known flakes and `ci-fixer/memory.md` for the rerun limit.

## 1. Measure before changing anything

Collect evidence of both outcomes at the same commit: attempts of the same run, recent runs on the base branch and other pull requests, and the team's flaky-test source if connected (Trunk, Buildkite Test Engine, CircleCI test insights or Bitrise test results). Record the failure rate as failures over runs, with dates.

Reproduce locally from a disposable checkout of the failing commit inside the workspace, not `/tmp`. Run from this skill's directory:

```sh
python3 -I scripts/repeat.py --runs 20 --timeout 300 --budget 1200 --out flake-runs -- npm test -- tests/checkout.test.ts
```

The command runs without a shell. Put pipes, `cd` or variables in a script you wrote and pass that. Compare the failure signatures: several different signatures can mean several problems. If it never fails, vary one factor at a time with `--env` and the test runner's options: random order and seed, parallel workers, single worker, the whole file or suite instead of one test, a constrained CPU, `TZ`, `LANG` and a date near midnight or a month end. Rerun on CI only within the saved limit.

## 2. Find the cause

| Pattern | What to look for |
| --- | --- |
| Async timing | Fixed sleeps, unawaited promises, polling without a condition, assertions before an event or write finishes |
| Order and shared state | Globals, singletons, caches, environment variables, database rows, files, ports or mocks left by another test |
| Time and randomness | `now()`, time zones, daylight saving, month ends, unseeded random data, generated IDs |
| Unordered results | Sets, maps, hash ordering, concurrent results, queries without an order |
| Concurrency in the product | A real race in the code under test. This is a product bug, not a test problem |
| External dependencies | Real network calls, third-party services, shared test environments, rate limits |
| Resources | Memory, CPU starvation, file descriptors, parallel workers competing for one resource |
| Environment | Differences in runner image, locale, architecture or tool versions between passing and failing runs |

Confirm the cause by making it fail on purpose: force the order, delay the write, freeze the clock or pin the seed. A cause you can trigger is proven; a plausible story is not.

## 3. Fix it properly

Wait for the actual condition or event, inject or freeze the clock, seed randomness, isolate and reset state, sort before comparing, stub the network at the boundary, or fix the race in the product code. Do not raise a timeout, add a sleep, retry the test, loosen the assertion, skip or quarantine it. Quarantine is the owner's decision: propose it only with an issue link and a plan to remove it, and keep it visible in the team's flaky-test tool.

## 4. Prove it

Run the same command after the fix with the baseline:

```sh
python3 -I scripts/repeat.py --runs 60 --baseline 7/20 --budget 1800 -- npm test -- tests/checkout.test.ts
```

Report before and after rates and `chanceUnchanged`, the probability that the old failure rate would also have passed every run. Claim a fix only with zero failures and a `chanceUnchanged` under 0.05; `runsFor95` gives the runs needed. If the budget runs out first, report the measured result as partial. Also run the surrounding suite once. Then follow `ci-repair` from step 4 to deliver and confirm on CI, and update the flaky test's rate and date in `ci-fixer/repositories.md`.
