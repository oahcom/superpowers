# Gemini App + RMC + Chatgpt Session Ops Tool Mapping

Superpowers skills describe abstract actions ("read a file", "run a shell command", "dispatch a subagent") so the upstream `skills/*/SKILL.md` files remain harness-agnostic. In a Gemini App environment equipped with `@Rmc` (remote machine control) and `@Chatgpt Session Ops` (`so-mcp`), those actions map to the native tools below.

## Core Action Mapping

| Action skills request | Gemini App + RMC + `so-mcp` equivalent |
|---|---|
| Read a file or batch of files | `@Rmc` `read` (`device`, `paths` up to 16 files per call, `cwd`, `start_line`, `end_line`, `max_bytes`) |
| Create or overwrite a file | `@Rmc` `write_file` (`device`, `path`, `content`, `create_parents`, `overwrite`, optional `expected_sha256`) |
| Edit an existing file in place | `@Rmc` `apply_patch` (`device`, `cwd`, `patch` using `*** Begin Patch` / `*** End Patch`) |
| Search file contents or find files by name | `@Rmc` `search` (`device`, `path`, `glob`, `pattern`, read-only without shell) |
| Run a shell command on a target host | `@Rmc` `exec_command` (`device`, `cmd`, `cwd`, `yield_time_ms`, `timeout_seconds`) |
| Discover available remote hosts / OS identity | `@Rmc` `list_devices` and `device_info` |
| Poll or stop a managed remote command | `@Rmc` `list_processes`, `write_stdin`, `terminate_process` |
| Invoke a skill | `lookup_skills` (load `SKILL.md`) and `get_skill_resources` (fetch bundled `references/*.md` on demand) |
| Dispatch a Gemini child subagent | `invoke_subagent` (asynchronous child conversation; check status via `conversations:list(only_return_subagents=true)`, inspect output via `conversations:read`, steer via `send_message`) |
| Dispatch or review via remote ChatGPT | `@Chatgpt Session Ops` (`chatgpt.session.list`, `chatgpt.session.create`, `chatgpt.session.send`, `chatgpt.job.wait`, `chatgpt.session.read`) |
| Track formal multi-step delivery state | `@Chatgpt Session Ops` `work_item.*` (`work_item.list`, `work_item.create`, `work_item.spec.create`, `session.link`, `work_item.pr.bind`, `work_item.accept`, `work_item.finish`) |
| Persist cross-session state or anchors | `memory_save`, `memory_view`, `memory_search`, `memory_list`, `memory_delete` |
| Ask bounded clarifying questions | `ask_question` (for 2-5 structured choices) or concise plain-text questions |
| Web search and page inspection | `google:search` and `google:browse` |
| Local sandbox computation or file preview | `execute_bash`, `write_to_file`, `view_file`, `google:show_file` (sandbox VM only, separate from remote `@Rmc` hosts) |

## Operational Constraints for Gemini App + RMC

- **Specify `device` explicitly**: Every `@Rmc` call must target an exact registered node ID from `list_devices` (for example `vm-43-ubuntu` or `oachom-local`).
- **Avoid parallel RMC bursts**: Issue one `@Rmc` tool call per turn when interacting with remote hosts to avoid gateway 503 throttling. Batch multi-file reads in a single `read(paths=[...])` call and batch multi-file edits in a single `apply_patch` call.
- **No local CLI hook or browser-server assumptions**: Gemini App does not run local shell session-start hooks, does not expand local `GEMINI.md` `@`-includes, and does not host local browser companion scripts. Use `lookup_skills` / `get_skill_resources` for skill loading and plain text sketches or native Gemini App visuals for design discussions.
- **Distinguish sandbox VM from remote hosts**: Local sandbox tools (`execute_bash`, `write_to_file`, `view_file`) operate only inside Gemini's isolated container, not on remote repositories. Use `@Rmc` for all operations on remote Linux or Windows machines.

## Responsibility Boundaries with Companion Skills

The `oahcom/superpowers` Gemini App adaptation provides two orthogonal engineering methodology skills under `gemini-app-skills/` and deliberately avoids duplicating existing operational or governance skills:

| Skill | Scope and responsibility | Out of scope (defer elsewhere) |
|---|---|---|
| `superpowers-design-plan` | Requirement discovery, brainstorming, architecture trade-offs, written design specs, bite-sized TDD/YAGNI/DRY implementation plans, and subagent/review handoff contracts. | Runtime OpenCode CLI control, `so-mcp` session ops details, L0 goal-drift governance. |
| `superpowers-debug-verify` | 4-phase systematic debugging, root-cause tracing, defense-in-depth, condition-based waiting, strict RED-GREEN-REFACTOR TDD, verification before completion, and RMC-based git worktree and branch lifecycle. | Multi-round PR convergence orchestration, Windows OpenCode supervision. |
| `opencode-session-ops` (user skill) | Controlling Windows OpenCode on `oachom-local` via `oc_mgr.py`, `so-mcp` session reuse, explicit distinct-account reviewer pinning, UUIDv4 `idempotency_key` contracts, `chatgpt.job.wait` / `chatgpt.session.read` pagination, `work_item.*` lifecycle, and CST daily release-branch convergence. | Engineering design/planning methodology, TDD/debugging techniques. |
| `anti-goal-drift-orchestrator` (user skill) | L0 orchestrator-only anti-drift discipline: durable memory goal anchors, 2-round scaffolding budget cap, downstream relevance filtering, and zero governance files in target repositories. | Never passed verbatim to implementer subagents; never replaces engineering implementation skills. |

## Upstream Sync Policy

Keep all upstream `skills/*/SKILL.md` files unmodified so `oahcom/superpowers` can cleanly merge future updates from `obra/superpowers`. All Gemini App + RMC + `so-mcp` adaptations live exclusively in this reference file, `gemini-app-skills/`, `scripts/validate_gemini_app_skills.py`, and the top section of `README.md`.
