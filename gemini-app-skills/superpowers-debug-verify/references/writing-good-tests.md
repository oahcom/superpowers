# Writing Good Tests

Load this guide when writing new tests, updating existing tests, introducing mocks, or reviewing test quality.

## Two Governing Principles

1. **Every test names the break it catches.**
2. **Every test exercises the real thing.**

## Principle 1: Name the Break

Before writing assertions, state the exact production bug that should make the test fail. A valuable test catches a wrong branch, missing side effect, wrong argument, boundary error, or broken contract.

- **Derive expectations independently**: Use hand-checked literals and explicit fixtures (table-driven tests with literal expected outputs are ideal). Never compute expected values by calling the code under test or its helpers.
- **Avoid change detectors**: Do not assert private internal structures, arbitrary constants, or exact prose wording when only an intentional design change could fail the test. Assert the observable behavior that depends on the decision.
- **Test behavior, not source text**: Run scripts and programs against controlled inputs and assert outputs, side effects, and exit codes rather than grepping source files for literal lines.
- **Test your boundary, not the framework**: Verify the routes, queries, payloads, and contracts your code emits, not upstream library mechanics.

## Principle 2: Exercise the Real Thing

- **Never assert on mock existence**: An assertion that passes only because a mock is wired says nothing about real behavior. Unmock the component or assert on real observable outcomes.
- **Mock at the lowest slow/external boundary**: Understand every side effect of a dependency before mocking it. Keep the state mutations your test depends on real, and mock only the slow or external transport underneath.
- **Make test doubles strict and complete**: Verify arguments, call counts, and ordering when they are part of the contract, and mirror the full real response schema (omitted fields cause passing unit tests and broken integrations).
- **Keep test-only helpers out of production classes**: Never add test-only `destroy()` or reset methods onto production classes; place cleanup in test utilities.
- **Switch to integration tests when mocks balloon**: If mock setup exceeds half the test or breaks whenever internals shift, test the real components together.

## The Mutation Check

Before finishing a test file, mentally mutate the production code and verify at least one test fails for each realistic defect:

- Wrong constant, operator, or argument
- Wrong branch condition or early return
- Missing state update or side effect
- Empty, zero, `None`, unauthorized, or malformed input

If a realistic mutation slips past every test, add the missing behavioral assertion or remove the tautological test.
