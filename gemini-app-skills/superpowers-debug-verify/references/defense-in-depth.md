# Defense-in-Depth Validation

Fixing a root cause at a single point leaves the system vulnerable to future callers, refactors, or test mocks that bypass that one check. Validate at every layer data passes through so the bug becomes structurally impossible.

## The Four Validation Layers

### Layer 1: Entry Point Validation

Reject obviously invalid input at the public API or CLI boundary (empty strings, missing paths, wrong types, out-of-range values) with explicit, actionable error messages.

### Layer 2: Business Logic Validation

Verify invariants required by the domain operation itself (required identifiers, valid state transitions, non-empty target directories) even if the entry point is supposed to check them.

### Layer 3: Environment Guards

Block dangerous side effects in unsafe contexts. For example, in test environments, refuse destructive filesystem or Git operations outside a temporary directory so a misconfigured test can never mutate the live repository.

### Layer 4: Diagnostic Instrumentation

Emit structured debug context (target path, `cwd`, caller stack trace, key environment flags) right before high-risk operations so any future violation produces immediate forensic evidence.

## How to Apply After Finding a Root Cause

1. Trace the complete data flow from origin to dangerous operation.
2. List every boundary checkpoint the data crosses.
3. Add focused validation at each layer that owns a meaningful invariant.
4. Write tests that bypass Layer 1 to verify Layer 2 and Layer 3 catch invalid inputs independently.
