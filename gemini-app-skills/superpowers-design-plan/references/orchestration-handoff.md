# Orchestration Handoff, Parallel Dispatch, and Code Review Standards

Use this guide when handing off planned tasks to implementer subagents or remote ChatGPT workers, deciding when to parallelize work, requesting independent code review, and evaluating incoming review feedback.

For runtime operational mechanics (Windows OpenCode `oc_mgr.py`, `so-mcp` session reuse, distinct reviewer accounts, UUIDv4 `idempotency_key`, `chatgpt.job.wait` / `chatgpt.session.read` pagination, and `work_item.*` lifecycle), follow `opencode-session-ops`. For L0 anti-goal-drift memory anchors and scaffolding budget caps, follow `anti-goal-drift-orchestrator`.

## 1. Crafting Self-Contained Worker Briefs

Every worker (`invoke_subagent`, OpenCode, or remote ChatGPT) starts with a clean context. Never paste accumulated session history into a dispatch prompt. Include only:

1. **Task placement**: One line explaining how this task fits the feature.
2. **Exact task scope**: Allowed file paths, forbidden paths, exact interfaces (`Consumes` / `Produces`), and pinned spec values.
3. **Global constraints**: Copied verbatim from the plan or spec.
4. **Verification contract**: Exact commands to run and required evidence (exit codes, test counts, 40-char commit SHA).
5. **No nested subagents**: Workers implement and test directly; they do not spawn duplicate reviewers.

When dispatching to remote ChatGPT via `so-mcp`, follow `opencode-session-ops` P0 rules: place the live MCP tool reminder at the very top of the prompt, and inline redacted diffs (<= 32,768 chars) for unpushed local commits.

## 2. Parallel vs. Sequential Dispatch

Parallelize only when problem domains are strictly independent:

- **Dispatch in parallel when**: 2+ failures or tasks live in unrelated subsystems or files, share no mutable state, and do not depend on each other's outputs.
- **Keep sequential when**: Tasks edit overlapping files, share build/test state, or have a causal dependency where fixing one may resolve or alter the next.
- **RMC caution**: While multiple `invoke_subagent` calls can run concurrently, each agent should avoid parallel bursts of `@Rmc` calls on the same host to prevent 503 throttling.
- **Integration gate**: After parallel workers finish, inspect every summary, verify zero file conflicts, and run the full verification suite on the integrated tree.

## 3. Independent Code Review Standards

Require independent review after major tasks and before merging to the target branch. Never let the implementer's self-review replace an independent reviewer.

### What to Pass the Reviewer

- Exact git commit range (`BASE_SHA..HEAD_SHA`, recorded before the worker started; never blindly use `HEAD~1` on multi-commit work).
- Exact requirements or task brief and verbatim Global Constraints.
- Read-only instruction: the reviewer must not mutate the working tree, index, or branch state.
- No pre-judging: never tell a reviewer "do not flag X" or "treat Y as minor". Let the reviewer raise findings and adjudicate with evidence.

### Required Review Dimensions

Ask the reviewer to evaluate:

- **Spec compliance**: Every planned requirement and constraint is satisfied without silent omissions or unrequested scope creep.
- **Code quality and architecture**: Clear separation of concerns, sound error handling, DRY without premature abstraction, edge cases handled.
- **Testing honesty**: Tests verify real behavior against independent expectations, cover failure modes, and actually pass.
- **Severity calibration**: Categorize findings strictly as **Critical (Must Fix)**, **Important (Should Fix)**, or **Minor (Nice to Have)** with `file:line` references, impact, and a clear verdict (`Ready` / `With fixes` / `Not ready`).
- **Declined to judge**: List anything intentionally set aside as outside the spec so nothing is dropped silently.

### Fix-Loop Discipline

- Fix all Critical and Important findings before advancing.
- Re-review every fix on the updated commit SHA; do not skip re-review because a fix looks small.
- If a fix loop fails to converge after bounded rounds, stop and escalate or adjudicate rather than churning indefinitely (and apply `anti-goal-drift-orchestrator` relevance filtering at the L0 layer so out-of-model nitpicks do not hijack the main track).

## 4. Receiving and Evaluating Review Feedback

Treat review feedback as technical input to verify, never as a social interaction requiring flattery.

### Response Protocol

1. **Read completely** before reacting.
2. **Clarify unclear items first**: If 1-2 items in a multi-item review are ambiguous, ask for clarification before implementing partial fixes that may conflict.
3. **Verify against the codebase**: Check whether each suggestion is technically correct for this stack, preserves existing behavior, respects YAGNI (grep for actual usage before adding abstractions), and aligns with prior architectural decisions.
4. **Respond factually**:
   - If valid: fix it, verify with tests, and report what changed (`Fixed in <file:line>: ...`). Avoid performative phrases like "You're absolutely right!" or "Great point!".
   - If invalid or harmful: push back with concrete technical reasoning, code references, or test evidence.
   - If unverifiable: state what is missing and ask before guessing.
5. **Implement in order**: Blocking/security bugs first, then simple fixes, then complex refactors, testing each fix individually.
