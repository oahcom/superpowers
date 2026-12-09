# Test-Driven Development (TDD)

Write the test first. Watch it fail. Write minimal code to pass. Refactor while green. If you did not watch the test fail, you have not proven it tests the right thing.

## The Iron Law

```text
NO PRODUCTION CODE WITHOUT A FAILING TEST FIRST
```

If production code was written before the test, delete the production code and start fresh from the test. Do not keep it as reference or adapt it while writing tests.

Ask the user before making exceptions (such as throwaway spikes, generated files, or static configuration).

## The RED-GREEN-REFACTOR Cycle

### 1. RED: Write One Focused Failing Test

- Test one clear behavior per test case (if the test name contains "and", split it).
- Use real production code paths rather than mocks wherever feasible.
- Derive assertions from the specification, not from implementation internals.

### 2. Verify RED: Watch It Fail Properly

Run the new test via `@Rmc` `exec_command` and confirm:

- It fails (not due to a syntax error or import typo).
- The failure message proves the missing feature or bug is what triggered the failure.
- If it passes immediately, you are testing existing behavior or a tautology; fix the test.

### 3. GREEN: Write Minimal Code

Write the simplest implementation that satisfies the test. Do not add speculative options, extra abstractions, or unrequested refactoring (YAGNI).

### 4. Verify GREEN: Watch the Full Suite Pass

Run the new test first, then run the full project test suite (bare `pytest`, `npm test`, `cargo test`, `go test ./...`, or the repo's standard command).

- Confirm 0 failures and clean output without unexpected warnings.
- A green single-file run is not a green suite. Report any failing test in the full suite by name; never omit a failure you observed.

### 5. REFACTOR: Clean Up While Green

Only after tests are green: remove duplication, improve naming, and extract helpers without adding new behavior. Re-run the suite after refactoring.

## Common Rationalizations to Reject

| Rationalization | Reality |
|---|---|
| "Too simple to test" | Simple code breaks too; a focused test takes seconds. |
| "I will test after implementation" | Tests written after pass immediately and prove nothing about catching bugs. |
| "Already manually verified" | Manual checks are ad-hoc, unrepeatable, and miss edge cases on future edits. |
| "Deleting already-written code is wasteful" | Sunk cost fallacy; untrusted code creates far more rework later. |
| "TDD slows me down" | Catching bugs before commit is faster than debugging regressions later. |

## TDD Completion Checklist

- Every new function, branch, or bug fix has a dedicated test.
- Every test was observed failing for the expected reason before implementation.
- Implementation is minimal and clean.
- The full project test suite passes with clean output.
- Tests exercise real behavior and cover realistic edge cases and errors.
