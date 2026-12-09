---
name: superpowers-design-plan
description: Use before building new features, designing architecture, or writing multi-step implementation plans in Gemini App with RMC and ChatGPT Session Ops (so-mcp). Covers requirement discovery, brainstorming, trade-off analysis, written specs, bite-sized TDD/YAGNI/DRY task plans, and subagent/reviewer handoff contracts.
---

# Superpowers Design and Plan

Use this skill to move from an ambiguous idea or requirement to an approved design spec and an executable, bite-sized implementation plan ready for delegation to subagents, OpenCode, or remote ChatGPT workers.

## Why This Discipline Exists

Jumping straight into implementation locks in unexamined assumptions, produces oversized tasks that reviewers cannot verify cleanly, and wastes execution cycles on rework. Separating intent discovery, approach selection, spec approval, and task-level planning ensures every downstream worker receives unambiguous interfaces, exact values, and concrete verification steps.

## Role and Skill Boundaries

Respect the separation of concerns across the Gemini App skill ecosystem:

- **L0 Orchestrator vs. Implementer**: When operating as the L0 orchestrator, do not write production code directly. Produce the design spec, implementation plan, and crisp task briefs, then hand off execution to child subagents (`invoke_subagent`), Windows OpenCode, or remote ChatGPT (`so-mcp`).
- **Defer runtime ops to `opencode-session-ops`**: Use `opencode-session-ops` for Windows OpenCode (`oc_mgr.py`) control, `so-mcp` session reuse, distinct reviewer account pinning, UUIDv4 `idempotency_key` rules, `chatgpt.job.wait` / `chatgpt.session.read` contracts, and `work_item.*` lifecycle steps.
- **Defer anti-drift governance to `anti-goal-drift-orchestrator`**: When running multi-round orchestration as L0, maintain durable goal anchors in persistent memory (`memory_save` / `memory_view`) and never create governance or memo files inside target repositories. Never pass `anti-goal-drift-orchestrator` verbatim to implementer subagents.
- **Defer debugging, TDD execution, and git finish to `superpowers-debug-verify`**: Once a plan is being implemented or a failure occurs, switch to `superpowers-debug-verify`.

## Mandatory Workflow

Follow these four stages in order. Do not skip directly to implementation unless the user explicitly opts out of design discussion or requests a throwaway spike.

### Stage 1: Inspect Context Before Asking

Read referenced files, specs, and relevant repository paths first using `@Rmc` `read` or `search`. Never ask questions that the codebase or user context already answers.

- Batch up to 16 related files in a single `@Rmc` `read` call rather than issuing parallel RMC calls.
- Explain how the relevant parts work today and what the requested change touches before asking for decisions.

### Stage 2: Brainstorm and Converge on an Approach

Load `references/brainstorming.md` when requirements are open, ambiguous, or span architectural trade-offs.

- Ask one focused question at a time until intent, goals, non-goals, and anti-goals are clear.
- Present 2-3 concrete approaches grounded in the actual codebase, state trade-offs and your recommendation, and get the user's pick before writing the design doc.
- Size the work honestly: a small change gets a short design; a multi-part project gets a full written design spec (default path in a software repo: `docs/superpowers/specs/YYYY-MM-DD-<topic>-design.md`, unless the user specifies otherwise).
- For full project specs, run an independent builder check (via `invoke_subagent` or a fresh remote ChatGPT session) before handing the spec to the user so missing decisions surface early.
- Wait for explicit user approval of the design spec before planning or building.

### Stage 3: Write a Bite-Sized Implementation Plan

Load `references/writing-plans.md` once the design is approved (or when a clear spec already exists).

- Map exact file boundaries and responsibilities before defining tasks.
- Break work into independently testable tasks sized for a single review gate.
- Enforce **DRY**, **YAGNI**, **TDD** (failing test first, verify fail, minimal code, verify pass, commit), and explicit **Global Constraints** + **Review Focus** failure modes.
- Include an **Interfaces** block (`Consumes` / `Produces` with exact names and signatures) on every task so isolated workers never guess neighboring contracts.
- Run the 5-point plan self-review (spec coverage, step unambiguity, type consistency, review focus coverage, proportion) before presenting the plan.

### Stage 4: Prepare Execution and Review Handoff

Load `references/orchestration-handoff.md` when preparing to dispatch tasks, run parallel independent investigations, request code review, or evaluate incoming review feedback.

- Give every worker a self-contained task brief with exact scope, allowed/forbidden paths, global constraints, and required verification evidence. Never paste accumulated session history into worker prompts.
- Dispatch parallel agents only when problem domains are genuinely independent with zero shared mutable state or overlapping files.
- Require independent code review against both spec compliance and code quality before advancing or merging.
- Evaluate all review feedback technically against the real codebase before acting; never use performative agreement or implement unverified suggestions blindly.

## Hard Gates

Enforce these non-negotiable gates:

1. **No implementation before design approval**: Do not scaffold, install dependencies, or write product code until the user approves the short or full design spec (exceptions: explicit user opt-out, or an explicitly approved throwaway spike).
2. **No vague plan steps**: Never ship plan steps containing "TBD", "handle edge cases", or "add appropriate tests". Every step must leave only one reasonable action for the implementer.
3. **No unverified review acceptance**: Never rubber-stamp review comments without checking them against the codebase, tests, and YAGNI.
4. **No governance pollution in target repos**: Keep orchestrator anchors and memos in `memory_save`, never as tracked or untracked files inside the target repository.

## Reference Files to Load On Demand

Use `get_skill_resources` to load only the reference files needed for the current step:

| Reference file | When to load |
|---|---|
| `references/tool-mapping.md` | When translating abstract file, shell, subagent, memory, or `so-mcp` actions into exact Gemini App tool calls. |
| `references/brainstorming.md` | At the start of any open-ended feature, architecture discussion, spec writing, or independent builder check. |
| `references/writing-plans.md` | After design approval, when decomposing a spec into bite-sized TDD/YAGNI/DRY tasks and self-reviewing the plan. |
| `references/orchestration-handoff.md` | When crafting worker/reviewer briefs, deciding parallel vs. sequential dispatch, requesting code review, or processing review feedback. |

## Red Flags

Stop and correct course if you notice any of these warning signs:

- Writing code or dispatching an implementer before the user approved the chosen approach and design.
- Presenting a plan that is longer than the implementation it describes (transcribing full bodies instead of signatures, assertions, and exact spec values).
- Pasting multi-turn conversation history into a subagent or ChatGPT prompt instead of a clean task brief.
- Dispatching two implementers in parallel against overlapping files or shared state.
- Replying to code review comments with flattery instead of technical verification and concrete fixes or reasoned pushback.
