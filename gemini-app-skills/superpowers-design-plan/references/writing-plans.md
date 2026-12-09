# Writing Implementation Plans

Write plans for an engineer (subagent, OpenCode-dispatched worker, or remote ChatGPT) who has not seen your conversation or the codebase. Assume they write idiomatic code once given exact interfaces, spec values, and tests. Document every decision they cannot infer on their own: exact file paths, names, signatures, pinned spec values, and verification commands.

Default plan location in a software repository: `docs/superpowers/plans/YYYY-MM-DD-<feature-name>.md` (user preferences override).

## Scope Check and File Structure

Before listing tasks:

- **Split independent subsystems**: If the spec covers multiple independent subsystems, split them into separate plans so each plan delivers working, testable software on its own.
- **Lock in file boundaries**: List every file to create or modify and its single clear responsibility. Prefer focused files that fit cleanly in one context window. Group files that change together by responsibility rather than arbitrary technical layers, while respecting existing repository conventions.

## Task Right-Sizing and Step Granularity

- **Task boundary**: A task is the smallest unit that carries its own test cycle and is worth an independent review gate. Fold setup, config, and documentation updates into the task whose deliverable needs them. Split only where a reviewer could meaningfully reject one task while approving its neighbor.
- **Step granularity**: Each step is one concrete action with a checkable outcome:
  1. Write the failing test (exact test name and assertions using hand-derived spec values).
  2. Run the test command to confirm it fails for the expected reason.
  3. Implement the minimal code to satisfy the signature and test.
  4. Run the test command (and relevant suite) to verify it passes.
  5. Commit the focused change.

## Required Plan Header

Start every implementation plan with this structure:

```markdown
# [Feature Name] Implementation Plan

**Goal:** [One sentence describing what this builds]

**Architecture:** [2-3 sentences summarizing the chosen approach]

**Tech Stack:** [Key languages, frameworks, and tools]

**Spec:** [Path to the approved design spec; executors read both]

## Global Constraints

- [Exact version floors, dependency limits, naming rules, platform rules, and invariants copied verbatim from the spec. Every task inherits these constraints.]

## Review Focus

- [Up to 5 realistic input classes or failure modes implied by the spec that could bite real users. State the condition and expected behavior, most likely first, and pin a test for each in its owning task.]
```

## Required Task Structure

Format each task so an isolated implementer can execute it without reading the entire plan:

```markdown
### Task N: [Component Name]

**Files:**

- Create: `exact/path/to/file.py`
- Modify: `exact/path/to/existing.py:123-145`
- Test: `tests/exact/path/to/test.py`

**Interfaces:**

- Consumes: [Exact signatures from earlier tasks]
- Produces: [Exact function/class names, parameter types, and return types used by later tasks]

- [ ] **Step 1: Write the failing test** (exact test code with literal spec assertions)
- [ ] **Step 2: Run test to verify RED** (exact command and expected failure reason)
- [ ] **Step 3: Implement `symbol(arg: Type) -> ReturnType` in `exact/path/to/file.py`** (exact signature, pinned values, and one-line approach; include a code block only when the algorithm is not determined by signature and tests)
- [ ] **Step 4: Run test to verify GREEN** (exact command and expected PASS)
- [ ] **Step 5: Commit** (exact `git add` and commit message)
```

## What Belongs in a Step (and What Does Not)

A step is complete when the implementer can write exactly one reasonable thing from it:

- **Test step**: Test name and assertions with literal expected values from the spec.
- **Code step**: Exact symbol signature, file path, and spec-pinned constants or copy. Do not transcribe entire function bodies that the signature and tests already determine.
- **Verification step**: Exact shell command and exact passing condition.
- **Cross-task reference**: Point to the producing task's `Interfaces` block instead of duplicating code.

Never write placeholder directives such as "TBD", "handle edge cases", "add appropriate validation", or "write tests for the above".

## 5-Point Plan Self-Review

Before presenting the plan, review it against the spec yourself:

1. **Spec coverage**: Every requirement in the spec maps to a concrete task.
2. **Step scan**: No step is vague (gap) and no step transcribes obvious code (bloat).
3. **Type and name consistency**: Signatures, types, and identifiers match identically across all tasks.
4. **Review Focus**: Every listed failure mode has a concrete test assigned to its owning task.
5. **Proportion**: The plan is concise relative to the spec; if code blocks dominate, replace obvious bodies with signatures and test assertions.

Fix any issues inline immediately.

## Execution Handoff in Gemini App

After saving and self-reviewing the plan, present the plan path to the user for confirmation and state the recommended execution mode:

- **Subagent / ChatGPT task-by-task delegation (recommended for multi-task or higher-risk plans)**: Dispatch isolated workers per task (via `invoke_subagent`, Windows OpenCode via `opencode-session-ops`, or remote ChatGPT via `so-mcp`), run independent per-task or whole-branch review, and verify on the target node via `@Rmc`.
- **Single-worker sequential execution (for small, tightly coupled plans)**: One dedicated implementer executes all tasks in sequence, followed by an independent cold-start review before integration.

Once the user confirms the plan and execution mode, transition to `references/orchestration-handoff.md` (and `opencode-session-ops` when dispatching via OpenCode or `so-mcp`).
