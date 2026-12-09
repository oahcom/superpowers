# Tool Mapping: Debugging, Testing, Verification, and Git via RMC

Use this mapping to execute all debugging, TDD, verification, and Git operations in Gemini App with `@Rmc`.

## Tool Table

| Engineering action | Gemini App + RMC equivalent |
|---|---|
| Inspect source files, logs, or test files | `@Rmc` `read` (batch up to 16 files per call; pass `device` and `cwd`) |
| Search symbols, error strings, or usages | `@Rmc` `search` (read-only regex or literal search without shell) |
| Apply surgical code or test edits | `@Rmc` `apply_patch` (`*** Begin Patch` / `*** End Patch`) |
| Create new test or helper files | `@Rmc` `write_file` (`create_parents: true`) |
| Run tests, linters, builds, git commands, or diagnostic probes | `@Rmc` `exec_command` (`device`, `cmd`, `cwd`, `yield_time_ms`) |
| Check or stop long-running remote processes | `@Rmc` `list_processes`, `write_stdin`, `terminate_process` |
| Confirm available remote hosts | `@Rmc` `list_devices`, `device_info` |
| Dispatch independent verification or review | `invoke_subagent` or `@Chatgpt Session Ops` (`so-mcp`, following `opencode-session-ops`) |

## RMC Execution Hygiene

- **One RMC call per turn**: Avoid concurrent `@Rmc` calls in the same turn so the gateway does not return transient 503 errors. Combine related shell checks with `&&` in one `exec_command` or batch reads in one `read` call.
- **Always pin `device` and `cwd`**: Never assume a remote command inherits a previous `cd` across separate `exec_command` invocations. Pass `cwd` explicitly every time.
- **Capture exact evidence**: Keep exit codes, failing/passing test counts, and 40-character `git rev-parse HEAD` SHAs directly from tool stdout.
