# Self-check pass

Run before the first test execution. Fix or drop any test that fails a check, and log it.

## Checklist

1. Real assertion: the test can fail. Reject `assert True`, `assert x is not None` as the only check on a computed value, and calls with no assertion.
2. Independent oracle: the expected value comes from the contract or hand calculation, not from running the code and pasting output. If it can only come from running the code, label it `characterization`.
3. Traceable: it maps to an obligation with a source.
4. Not a duplicate of an existing test (compare the scan's `existing_tests`).
5. Deterministic and isolated: no order, time, network, or shared-state dependency.
6. Scope: written inside the test directory only.
7. Honest naming: the name states the condition and the expectation.
8. Mutation thought experiment: name one plausible bug (off-by-one, wrong comparison, swallowed error) this test would catch. If you cannot, the test is filler; drop it.

## After the run

- All new tests pass: confirm at least one would fail against a deliberately wrong expectation (reason through it; do not edit the module).
- A new test fails: suspect the expectation first, then the module. Never weaken an assertion just to go green.

## Anti-patterns

Snapshot of current output as truth, mocking the unit under test, asserting on private internals, tests that restate the implementation, coverage-only tests with no meaningful assertion.
