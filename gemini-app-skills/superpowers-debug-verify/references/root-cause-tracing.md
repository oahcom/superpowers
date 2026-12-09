# Root Cause Tracing

Bugs frequently surface deep in a call stack (a command running in the wrong directory, a file written to the wrong path, a null or empty value failing far downstream). Fixing at the crash site only hides the symptom. Trace backward through the call chain to the original trigger and fix at the source.

## When to Use

- An error occurs deep inside a helper or library call rather than at the entry point.
- A stack trace shows a multi-level call chain with invalid arguments.
- Shared state or stray files appear during test runs and the offending test is unknown.

## Five-Step Backward Trace

1. **Observe the symptom**: Record the exact error message, failing path, or corrupted state.
2. **Find the immediate cause**: Inspect the exact line that executes the failing operation.
3. **Inspect callers**: Trace who called that function and what argument values were passed.
4. **Repeat upward**: Keep moving up the call chain whenever an invalid value (such as an empty string, `None`, `undefined`, or stale path) came from a caller.
5. **Fix at the source**: Correct the original producer or initialization order, then add multi-layer validation (`references/defense-in-depth.md`) so the invalid value can never travel that far again.

## Adding Temporary Stack Instrumentation

When static reading cannot identify the caller, add temporary instrumentation immediately **before** the dangerous operation:

- Write directly to stderr (`console.error`, `sys.stderr.write`, etc.) because test runners often suppress structured loggers.
- Log the suspicious arguments, `cwd`, relevant environment variables, and a full stack trace (`new Error().stack` or `traceback.print_stack()`).
- Run the failing command via `@Rmc` `exec_command`, filter stderr for your marker, identify the exact caller file and line, and remove temporary debug prints once the root cause is fixed.

## Bisecting Test Pollution via RMC

If a stray file, directory, or mutated state appears during a test suite run and you do not know which test created it, bisect the test files directly via `@Rmc` `exec_command`:

```bash
# Example: run test files one by one and stop on the first file that creates <artifact>
find tests -name '*.py' -print0 | while IFS= read -r -d '' f; do
  rm -rf "<artifact>"
  pytest -q "$f" >/dev/null 2>&1 || true
  if [ -e "<artifact>" ]; then
    echo "POLLUTER FOUND: $f"
    break
  fi
done
```

Adapt the glob and test runner command to the target repository (for example `npm test -- "$f"` or `go test`). Always clean up temporary artifacts after isolating the offending test.
