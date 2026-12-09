# Tool Mapping: Gemini App + RMC + ChatGPT Session Ops

Use this mapping whenever design, planning, or handoff steps refer to abstract actions.

## Tool Table

| Abstract action | Gemini App tool |
|---|---|
| Read files on a remote node | `@Rmc` `read` (batch up to 16 paths in one call; always pass `device`) |
| Search filenames or text on a remote node | `@Rmc` `search` (read-only, no shell required) |
| Create or write a spec or plan file on a remote node | `@Rmc` `write_file` (`create_parents: true`, `overwrite: true` if updating) |
| Edit an existing file on a remote node | `@Rmc` `apply_patch` (`*** Begin Patch` / `*** End Patch`) |
| Run git or verification commands on a remote node | `@Rmc` `exec_command` (issue one RMC call per turn to avoid 503 contention) |
| List registered remote nodes | `@Rmc` `list_devices` |
| Dispatch a Gemini child subagent | `invoke_subagent` (monitor via `conversations:list(only_return_subagents=true)` and `conversations:read`) |
| Dispatch a remote ChatGPT designer or reviewer | `@Chatgpt Session Ops`: `chatgpt.session.list` -> reuse or `chatgpt.session.create` -> `chatgpt.session.send` -> `chatgpt.job.wait` -> `chatgpt.session.read` |
| Track formal WorkItem spec and acceptance | `@Chatgpt Session Ops`: `work_item.list`, `work_item.create`, `work_item.spec.create`, `session.link`, `work_item.pr.bind`, `work_item.accept`, `work_item.finish` |
| Store orchestrator anchors or decisions | `memory_save`, `memory_view`, `memory_search` |
| Ask the user a bounded choice (2-5 options) | `ask_question` |
| Search or inspect external docs | `google:search`, `google:browse` |

## Practical Rules

- **Single RMC call per turn**: Avoid concurrent `@Rmc` calls in the same turn to prevent transient 503 responses. Use batched `read` or multi-file `apply_patch` instead.
- **No local CLI visual servers**: Do not look for local browser companion scripts or local session hooks. Present layout sketches as concise text blocks, Markdown tables, or Mermaid diagrams directly in chat.
- **Defer `so-mcp` and OpenCode ops contracts**: For `idempotency_key` rules, account pinning for independent reviewers, pagination offsets, and Windows OpenCode supervision (`oc_mgr.py`), follow `opencode-session-ops`.
