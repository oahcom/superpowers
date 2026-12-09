# Systematic Debugging

Always find the root cause before attempting fixes. Treating symptoms guarantees rework and hidden regressions.

## The Iron Law

```text
NO FIXES WITHOUT ROOT CAUSE INVESTIGATION FIRST
```

Do not propose or apply fixes until Phase 1 is complete.

## When to Apply

Apply to every technical failure: test failures, production bugs, unexpected behavior, performance regressions, build errors, and integration issues. Apply it especially under time pressure, when a "quick fix" looks obvious, or when previous fixes already failed.

## The Four Phases

Complete each phase before advancing to the next.

### Phase 1: Root Cause Investigation

1. **Read error messages completely**: Read full stack traces, line numbers, file paths, and error codes without skimming.
2. **Reproduce consistently**: Identify exact reproduction steps and verify whether the failure is deterministic. If not reproducible, gather more data instead of guessing.
3. **Inspect recent changes**: Check `git diff`, recent commits, dependency updates, config edits, and environment differences via `@Rmc` `exec_command`.
4. **Instrument multi-component boundaries**: When a failure crosses layers (CI -> build -> package, API -> service -> DB), log exact inputs, outputs, and environment state at each boundary, run once to isolate which layer breaks, and then investigate only that layer.
5. **Trace data flow backward**: When a bad value appears deep in a call stack, trace upward to its original trigger using `references/root-cause-tracing.md` and fix at the source.

### Phase 2: Pattern Analysis

1. **Find working examples**: Locate similar working code in the same repository.
2. **Read reference code completely**: Do not skim reference implementations; read every line before comparing.
3. **List every difference**: Note every difference between working and broken paths without assuming small differences do not matter.
4. **Verify dependencies and assumptions**: Check required config, environment variables, ordering, and state preconditions.

### Phase 3: Hypothesis and Minimal Testing

1. **State one explicit hypothesis**: Write down "I believe X is the root cause because Y."
2. **Test one variable at a time**: Make the smallest possible change or probe to test that single hypothesis. Never bundle multiple speculative changes.
3. **Evaluate honestly**: If confirmed, proceed to Phase 4. If disproved, revert the probe and form a new hypothesis. If you do not understand part of the system, state that clearly and investigate further.

### Phase 4: Root-Cause Implementation

1. **Write a failing reproduction test first**: Follow `references/test-driven-development.md` to pin the bug in an automated test (or focused repro script if no test suite exists).
2. **Apply one minimal fix**: Fix the root cause only. Do not bundle unrelated refactors or "while I'm here" cleanups.
3. **Verify thoroughly**: Run the reproduction test and the full project test suite (`references/verification-before-completion.md`). Add structural guards if invalid data crossed boundaries (`references/defense-in-depth.md`).
4. **Enforce the 3-fix architectural stop rule**: Count how many fixes you have attempted.
   - If fewer than 3 failed: return to Phase 1 with the new evidence.
   - If 3 or more failed: **STOP**. Do not attempt Fix #4. Repeated failures where each fix exposes new coupling or symptoms elsewhere signal an architectural defect. Discuss the architecture with the user before writing more code.

## Common Rationalizations to Reject

| Rationalization | Reality |
|---|---|
| "Issue is simple, skip the process" | Simple bugs have root causes too; systematic checks take seconds. |
| "Emergency, no time to investigate" | Systematic debugging is faster than guess-and-check thrashing. |
| "Try multiple fixes at once to save time" | Bundling changes hides what worked and introduces new bugs. |
| "Write the test after confirming the fix" | Test-first proves the reproduction actually catches the bug. |
| "One more fix attempt" (after 2+ failures) | 3+ failed fixes indicate an architectural mismatch; escalate and rethink. |

## When Investigation Shows an External or Environmental Cause

Only after completing Phases 1-3 with evidence should you conclude an issue is truly external or timing-dependent. Document what you verified, add resilient handling (retries, timeouts, clear error messages), and add diagnostic logging for future runs.
