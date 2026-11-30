# Test style and frameworks

## Detect before writing

Read 2-3 existing test files and note: framework (pytest, unittest, jest, JUnit...), file naming (`test_x.py`, `x.test.ts`), fixture style, import path handling, assertion idiom, parametrization idiom. Match them exactly. Default when nothing exists: pytest, plain `assert`, `tests/test_<module>.py`.

## Structure

- One test, one behavior. Name: `test_<callable>_<condition>_<expected>`.
- Arrange / act / assert, separated by blank lines.
- Parametrize repeated shapes (`pytest.mark.parametrize` or equivalent) with readable ids.
- Group per callable, happy path first, then edges, then errors.

## Unit vs integration

- Unit: pure logic, no I/O. Default.
- Integration: only when units collaborate or the module does declared I/O. Use temp directories and in-memory fakes. Never call real network, real credentials, or shared state. Mark them with the repo's integration marker if one exists.

## Determinism

No sleeps, no wall clock (inject or freeze time), no random without a fixed seed, no order dependence, no writes outside the temp directory.

## Property-style tests

Use when an invariant is clearer than examples (sum preserved, round trip, idempotence). Use the framework's property library only if already a dependency; otherwise loop over a small fixed table. Do not add packages.

## Non-Python targets

Same workflow without the helper: list callables, errors, and branches by reading; label the table `manual-scan`.
