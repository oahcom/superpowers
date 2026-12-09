# Verification Before Completion

Evidence comes before claims, always. Never assert that work is complete, passing, or fixed without fresh verification output from the current turn.

## The Iron Law

```text
NO COMPLETION CLAIMS WITHOUT FRESH VERIFICATION EVIDENCE
```

If you did not run the verification command after the latest edit, you cannot claim it passes.

## The Five-Step Verification Gate

Run this gate before any positive status claim, commit, push, PR creation, or handoff:

1. **IDENTIFY**: Determine the exact command that proves the claim.
2. **RUN**: Execute the full command fresh via `@Rmc` `exec_command` (no cached or partial runs).
3. **READ**: Inspect the complete output, exit code, and failure counts.
4. **VERIFY**: Confirm the output actually supports the claim. If not, report the real failing state with evidence.
5. **REPORT**: State the result alongside exact command, exit code, and observed counts or SHA.

## What Counts as Proof

| Claim | Required fresh evidence | Not sufficient |
|---|---|---|
| Tests pass | Full test suite output showing 0 failures and exit code 0 | Earlier run, single-file subset, "should pass" |
| Linter or validator clean | Exact command output with 0 errors and exit code 0 | Partial check or extrapolation |
| Build succeeds | Build command exit code 0 | Linter passing or clean diff |
| Bug fixed | Reproduction test fails without fix and passes with fix | Code looks right |
| Subagent completed | Direct `git diff` / `git status` and verification run on the repo | Trusting the worker's "done" text |
| Requirements met | Item-by-item check against the spec or user request | Passing unit tests alone |

## Stop Signals

Treat any of these thoughts or phrases as a hard stop to run verification first:

- "Should work now", "probably passes", "looks correct", "seems fixed"
- Celebrating ("Done!", "Perfect!", "All set!") before inspecting command output
- Skipping a re-run after a "tiny" final edit
- Relying on a subagent's summary without checking the real git diff and exit codes
