# Condition-Based Waiting

Flaky tests usually guess how long an asynchronous operation will take using fixed sleeps (`sleep`, `setTimeout`, `time.sleep`). Those tests pass on idle machines and fail unpredictably under CI load or parallel execution. Wait for the actual condition you care about instead of guessing a duration.

## When to Use

- Tests contain arbitrary delays (`setTimeout`, `time.sleep`, `sleep`) waiting for async state, events, files, or network responses.
- Tests pass intermittently or time out when run in parallel.

Do not replace a delay when you are explicitly testing timed behavior (such as a debounce window, rate-limit cooldown, or periodic tick). In those cases, wait for the triggering condition first, then use the exact documented duration with a comment explaining why.

## Core Polling Pattern

Implement a small helper that polls a fresh predicate with a short interval and a hard timeout:

```python
import time

def wait_for(predicate, description, timeout_s=5.0, interval_s=0.01):
    deadline = time.monotonic() + timeout_s
    while True:
        value = predicate()
        if value:
            return value
        if time.monotonic() >= deadline:
            raise TimeoutError(f"Timed out waiting for {description} after {timeout_s}s")
        time.sleep(interval_s)
```

## Common Scenarios

| Scenario | Condition to poll |
|---|---|
| Event emitted | `next((e for e in events if e.type == "DONE"), None)` |
| State transition | `machine.state == "ready"` |
| Collection size | `len(items) >= expected_count` |
| File materialized | `path.exists() and path.stat().st_size > 0` |
| Compound state | `obj.ready and obj.value > 10` |

## Pitfalls to Avoid

- **Polling in a tight busy-loop**: Always sleep briefly (around 10-25ms) between checks to avoid pegging CPU.
- **Missing timeout**: Always enforce a finite deadline and include the condition description in the timeout error.
- **Checking cached state**: Re-read the live state or call the getter inside the loop on every iteration.
