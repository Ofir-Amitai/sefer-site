---
name: test-review
description: Audit a test suite for tests that cannot fail, break on harmless refactors, or run against fakes that differ from the real thing. Use when asked to review, audit, or "explore" tests, find weak or brittle tests, or check that mocks match reality.
---

# Test review

Find tests whose passing tells you nothing. Report findings; change tests only after the user approves, and follow the project's own rules on adding or editing tests.

## Steps

1. **Map the suite.** List every test file and its size. Done when each file is accounted for, including test helpers and fixtures that sit beside the tests.
2. **Read every test file in full**, plus the production code behind each fake, mock, or fixture. Done when each fake has been compared to the real implementation it stands in for.
3. **Classify each finding** into one of the three classes below, citing `file:line`, and give it a priority.
4. **Save the findings** to `test-review-findings.md` in the session's scratchpad directory: one line per finding with its number, priority, class, `file:line`, the failure it hides, and the proposed fix. A later "fix 2 and 5" reads this file, since a summarized conversation keeps only the labels. Done when every reported finding has its line.
5. **Report** grouped by priority, high first, numbered as in the file, naming the failure each finding hides. End by stating which findings you will fix next, then fix them: the user has repeatedly answered this report with "fix all", so ask only when a fix needs a product decision (whether a behaviour a fake exposed is intended). After the fixes, run the review again and keep fixing until a round finds nothing.

## Classes

### Tautological: passes even when the code breaks

- The expected value comes from the code under test (a production function, constant, or helper such as `reset()` compared to `reset()`).
- A loop skips what it cannot handle (`try?` plus `continue`, early `return`, `guard … else { continue }`) with only a loose count as the guard.
- The assertion is satisfiable by nearly any output (`contains("a")`, `XCTAssertNotNil`, any thrown error).
- One case stands in for a set (one flag checked where equality covers many).
- A test only mirrors the implementation line by line.

### Structure-sensitive: breaks on a refactor that changes no behaviour

- Assertions on log text, tags, call counts, or "which guard fired".
- Reads of private or internal state when a published result exists.
- Pinned constants that move with tuning: totals, prices, ordering already defined elsewhere, calibration outputs.
- Setup that depends on call order or on how many times a dependency is hit.

Prefer outputs a caller can observe: returned values, published sizes, state transitions, and relations between values.

### Fakes that differ from reality

For each fake, ask what the real one can do that the fake cannot:

- Failure: reads that return nothing, writes that drop, timeouts, partial results, cancellation.
- Side effects the real path triggers (permission prompts, notifications, network, keychain, clock).
- Defaults: an unscripted call that silently answers "empty" instead of failing the test.
- Shape: fixtures that differ from the real payload's fields, versions, or encoding.
- Leaks: tasks, timers, or global state (clocks, singletons, defaults) that outlive the test.
- Suite hygiene: tests excluded from the runner, or helpers compiled into the wrong target.

## Priority

Rate the failure the finding hides, not how bad the test looks:

- **high**: the test stays green while important code is broken: money, permissions, data writes, or keeping customers' data apart. Name the change to the production code that the test would miss; without one it is not high.
- **medium**: the same in less risky code, or a fake that hides a failure the real one can realistically have.
- **low**: the test breaks only on harmless refactors, or the suite is untidy.

## Fixing

For each fix, change the test so it can fail for the right reason: add a deliberate failing input, assert literal expectations, route side effects through an injected seam, and run the suite. A fake that exposes a real behaviour (for example, a failing store) gets a test that pins today's behaviour, and the report asks the user whether that behaviour is intended.
