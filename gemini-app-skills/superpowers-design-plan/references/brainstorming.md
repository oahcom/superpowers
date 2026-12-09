# Brainstorming and Design Convergence

Use this guide before building features, changing architecture, or writing a multi-step plan. The goal is to uncover what the user actually wants and why, compare real approaches, and get approval on a clear written design before any implementation starts.

## First: Assess What You Already Know

Before replying, check whether the request is already completely specified:

- **Everything that matters is explicit and small** (for example, changing a single constant or color): execute directly and report what changed.
- **Anything non-trivial is open**: start the design conversation.

Required order before implementation:

1. Inspect existing code and user-provided context first.
2. Lay out 2-3 real approaches in their own message and have the user pick one.
3. Write the design doc (short for a small change, full for a project).
4. Run an independent builder check (for a full project spec).
5. Obtain user approval of the design doc.
6. Transition to `references/writing-plans.md`.

Two explicit exceptions allow skipping this gate: the user opts out of design questions and asks you to proceed immediately, or the user approves a throwaway spike to learn something uncertain (keep spikes labeled throwaway; turning a spike into production work returns through the design gate).

## Look Before You Ask

When working on an existing repository or user-provided documents, read the relevant files via `@Rmc` `read` / `search` before your first response. Keep reading until you can explain how the affected area works today and what the change touches. Never ask what the codebase or context already answers, and never reopen settled decisions.

## Shaping the First Message

- **When the user provided a detailed request or spec**: Summarize your understanding in roughly 200 words (what they want, who it serves, and why), add concrete findings from the codebase (including constraints, conflicts, or cheaper paths), and invite corrections. If the "why" is still missing, ask one open question about it. If one open decision materially changes what gets built, ask about that single decision with concrete options and trade-offs. If nothing is open and only one sensible approach exists, include the short design directly and ask for approval.
- **When the request is brief or open-ended**: Ask one open question in the user's own terms about the single biggest unsettled choice, explaining how the answer changes what gets built.
- **When the user did not explicitly ask for brainstorming**: End the first message with a brief one-line offer to dive straight in if they prefer.

## Running the Conversation

- **Ask one question at a time**: Only ask when the answer changes what gets built and neither the request nor the repo answers it. For process details or safe defaults, state your call and reasoning as a proposal they can correct.
- **Get them describing first**: Before knowing the "why", ask open questions without steering menus. Once intent is clear, sketch concrete choices with trade-offs and state your recommendation.
- **Respect how-vs-outcome cues**: If the user discusses trade-offs or tooling, present options with your pick. If the user focuses purely on outcomes, make sensible technical calls aligned with the existing stack and state each call in one line (recorded as your call, not as something they chose).
- **Cover the essential territory naturally** (never as a rigid questionnaire): what makes this work distinct, why now and what success looks like, goals/non-goals/anti-goals, prior art, current state, and critical constraints.
- **Play back in chunks**: After understanding each major piece, play it back in 200-300 words, clearly separating what the user stated from your proposals, and ask what is wrong or missing.
- **Show structure in text**: When a layout, screen, flow, or architecture is easier to see than read, sketch it directly in chat with concise text wireframes, Markdown tables, or Mermaid diagrams. Do not rely on external local browser servers.

## Lay Out Approaches Before Writing the Spec

Once requirements are clear and before drafting the spec, send a dedicated message comparing 2-3 viable approaches:

- Drop weak approaches that violate the user's intent or conflict with existing architecture.
- Ground each remaining option in the real codebase with concrete trade-offs (complexity, risk, maintenance, performance).
- Recommend one option and explain why.
- If only one sensible approach exists, state why alternatives do not fit.

## Size the Work

| Size | Design doc format |
|---|---|
| Small change | Short design: a few concise lines per section summarizing intent, constraints, chosen approach, and why other options were rejected. Goes straight to the user without a builder check. |
| Project | Full written design covering intent and why, goals/non-goals/anti-goals, constraints, approaches considered and chosen, user-decided parts of the "how", and what is intentionally left to the builder. |

If a request spans multiple independent projects, call that out, agree on an order, and brainstorm them one at a time.

Default spec location in a software repository: `docs/superpowers/specs/YYYY-MM-DD-<topic>-design.md` (user preferences override).

## Independent Builder Check (Project Specs)

Before handing a full project design spec to the user, dispatch a fresh reviewer (via `invoke_subagent` or a fresh remote ChatGPT session via `so-mcp`) with the prompt below so hidden ambiguities are caught early:

```text
You are a senior engineer in [DOMAIN]. You have been handed a design document and asked to write an implementation plan without talking to the author.

Read [DOCUMENT_PATH].

Report only the questions you still need answered before you can plan this well: places where you would have to guess and a wrong guess would matter. For each item, state the question and how the answer changes the plan, ranked by importance.

Skip anything the document explicitly leaves to the builder, anything you can reasonably decide yourself, and wording nitpicks.

If nothing important is left, reply "nothing important left".
```

Sort the builder's questions into three buckets:

- **Already answered** by the conversation or repo: write the answer into the spec.
- **Minor**: settle it yourself and mark it explicitly in the spec as your call.
- **User decision required**: bring all items in one concise message (most important first), update the spec with the user's answers, and present the final spec along with a short list of your own calls for visibility.

## Design Approval Gate

Wait for explicit approval of the written design doc before moving to `references/writing-plans.md`. Verbal enthusiasm for an early idea is not approval of a spec that has not yet been written.
