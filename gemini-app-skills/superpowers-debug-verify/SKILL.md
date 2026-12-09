---
name: superpowers-debug-verify
description: Use when diagnosing bugs, test failures, flaky behavior, implementing features or fixes with strict TDD, verifying completion with fresh command evidence, or managing Git worktrees and branch finish via RMC in Gemini App. Enforces root-cause-first debugging, RED-GREEN-REFACTOR, evidence-before-claims, and safe Git integration.
---

# Superpowers Debug, Test, and Verify

Use this skill whenever you investigate a failure, write tests or implementation code, claim a task is complete, or set up and finish a Git worktree or development branch on a remote node via `@Rmc`.

## Why This Discipline Exists

Guess-and-check patches mask root causes and introduce regressions. Tests written after implementation confirm what the code happens to do rather than what it must do. Completion claims made without fresh command output hide broken builds and failing suites. This skill replaces ad-hoc shortcuts with repeatable engineering gates.

## Role and Skill Boundaries

Keep responsibilities sharp across the Gemini App skill suite:

- **Use `superpowers-design-plan` first** when requirements are open, architecture is undecided, or a multi-step plan has not been written yet.
- **Use `opencode-session-ops`** when supervising Windows OpenCode (`oc_mgr.py`), orchestrating `so-mcp` sessions/WorkItems, or running multi-round PR convergence loops.
- **Use `anti-goal-drift-orchestrator`** only at the L0 orchestrator layer for durable memory anchors and scaffolding budget limits; never pass it verbatim to implementer subagents.
- **Use this skill (`superpowers-debug-verify`)** for execution-level engineering rigor: debugging, TDD, test design, pre-completion verification, and RMC Git worktree/branch hygiene.

## The Three Iron Laws

Never violate these non-negotiable rules:

1. **No fixes without root cause investigation first**: Complete Phase 1 evidence gathering (errors, reproduction, recent diffs, boundary instrumentation, backward data-flow tracing) before proposing any code change. If 3+ fixes fail, stop and question the architecture with the user.
2. **No production code without a failing test first**: Write one focused failing test, watch it fail for the expected reason, write the minimal code to make it pass, verify the full project suite passes, then refactor while staying green. If production code was written before the test, delete it and restart with TDD.
3. **No completion claims without fresh verification evidence**: Never state that tests pass, a build succeeds, a linter is clean, or a bug is fixed unless you ran the exact verification command in the current turn, read the full output, and confirmed exit code 0 with zero unmentioned failures.

## Core Workflows

### 1. Systematic Debugging (Any Bug, Failure, or Flake)

Load `references/systematic-debugging.md` before proposing fixes.

- **Phase 1 (Root Cause)**: Read full error messages and stack traces, reproduce reliably, inspect `git diff` / recent commits, instrument multi-component boundaries, and trace bad values backward to their origin (`references/root-cause-tracing.md`).
- **Phase 2 (Pattern Analysis)**: Compare broken code against working references in the same codebase and list every difference and dependency.
- **Phase 3 (Hypothesis and Minimal Test)**: Form one explicit hypothesis and test one variable at a time.
- **Phase 4 (Root-Cause Fix and Hardening)**: Write a failing reproduction test first, apply a single minimal fix, add multi-layer validation where invalid data crossed boundaries (`references/defense-in-depth.md`), and replace arbitrary sleeps in flaky async tests with condition polling (`references/condition-based-waiting.md`).

### 2. Strict Test-Driven Development

Load `references/test-driven-development.md` and `references/writing-good-tests.md` when implementing features, bug fixes, or refactors.

- Name the exact production break a test catches before writing the test body.
- Derive expected values independently (hand-checked literals or fixtures, never computed by the code under test).
- Exercise real code paths; mock only slow or external boundaries, and never assert on mock existence.
- Run the full project test suite, not just the single new test file, before calling the task done.

### 3. Verification Before Completion

Load `references/verification-before-completion.md` before committing, opening a PR, or reporting completion.

- Identify the exact command that proves each claim (tests, lint, build, typecheck, validator, or git diff).
- Run the full command fresh via `@Rmc` `exec_command` (one RMC call per turn to avoid 503 contention).
- Read complete output and exit code; report exact observed numbers, commands, and SHAs.
- Treat words like "should", "probably", "seems to", or "looks fixed" as hard stop signals to run verification first.

### 4. Git Worktree Setup and Branch Finish via RMC

Load `references/git-worktree-and-branch.md` when starting isolated feature work or integrating a completed branch.

- Detect existing worktrees and submodules first (`git rev-parse --git-dir`, `--git-common-dir`, `--show-superproject-working-tree`).
- Verify any project-local worktree directory (`.worktrees/` or `worktrees/`) is git-ignored before creating a worktree.
- Verify a clean test baseline before starting feature edits.
- Before integrating a finished branch, run the full test suite, confirm the base branch, present clear integration options (merge locally, push/PR, keep as-is), and require explicit typed `discard` confirmation before deleting any branch or worktree.

## Reference Files to Load On Demand

Use `get_skill_resources` to load only the reference files needed for your active step:

| Reference file | When to load |
|---|---|
| `references/tool-mapping.md` | When mapping debugging, test, and git actions to `@Rmc` and Gemini App tools. |
| `references/systematic-debugging.md` | Whenever encountering any bug, test failure, build failure, or unexpected behavior. |
| `references/root-cause-tracing.md` | When an error manifests deep in a call stack or an unknown test pollutes shared state. |
| `references/defense-in-depth.md` | After fixing a root cause caused by invalid data, to add multi-layer structural validation. |
| `references/condition-based-waiting.md` | When fixing flaky async tests or removing arbitrary `sleep` / `setTimeout` delays. |
| `references/test-driven-development.md` | Before writing implementation code for any feature, bug fix, or behavior change. |
| `references/writing-good-tests.md` | When authoring or reviewing tests, adding mocks, or running a mutation check. |
| `references/verification-before-completion.md` | Before claiming success, committing, pushing, opening a PR, or handing off work. |
| `references/git-worktree-and-branch.md` | When creating an isolated Git worktree or finishing, merging, or cleaning up a branch via `@Rmc`. |

## Red Flags

Stop immediately and return to the required gate if you catch yourself doing any of these:

- Proposing a patch before reading the full stack trace, reproducing the issue, and tracing the bad value to its source.
- Attempting a 4th consecutive fix after 3 failed attempts without questioning the underlying architecture.
- Writing production code first and rationalizing that you will add tests afterward.
- Declaring a test suite or build green based on a previous run, a partial test subset, or a subagent's unverified summary.
- Force-removing a dirty worktree (`--force`) or force-pushing a rejected branch without explicit user approval.
