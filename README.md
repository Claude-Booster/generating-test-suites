# Generating Test Suites

![banner](assets/banner.svg)

Badges (text): skill: generating-test-suites | version: 0.1.0 | maturity: beta | license: MIT | deployment: local-first | SkillSpector static: see scorecard

#quality #claude-code #agent-skills #secure-by-default #enterprise #automation #reasoning #productivity

Generates unit and integration tests for a target module from its code and docstrings, covering happy paths, edge cases, and error conditions, and reports what is still untested. Every test traces to a contract; nothing is padded for line coverage.

![flow](assets/flow.svg)
![scorecard](assets/scorecard.svg)

## Business value

Hypothesis: for a module of 5-10 public callables, contract-derived test drafting plus an explicit gap list cuts first-draft test-writing time from roughly 45 minutes to roughly 10 minutes of review, and surfaces error-path gaps (the usual escape route for defects) that line-coverage targets miss. Measure it by comparing review time and error-path coverage before and after on a pilot module.

## What it does

- Scans the module (never imports it) for callables, parameters, raised exceptions, and branches.
- Counts test obligations and compares them with existing tests: `uncovered`, `partial`, `covered`.
- Writes tests only for uncovered and partial callables, in the repo's existing style, inside the test directory only.
- Runs a self-check (real assertion, independent oracle, traceable, deterministic, would catch a plausible bug).
- Reports gaps, suspected defects, confidence labels, and a decision log. Coverage is never invented; if no tool ran it says "not measured".

## When to use

- You ask to write tests, improve coverage, or add missing cases for a module.
- You want repeatable, reviewable test output with an honest gap list.

## When NOT to use

- A one-off throwaway check better done in conversation.
- Anything that must change production code (the skill never edits the module under test).
- No way to run the project's test command, or the module is unreadable, binary, empty, or over 1 MB.

## Install

Copy this folder to `%USERPROFILE%\.claude\skills\generating-test-suites\` (or `$HOME/.claude/skills/generating-test-suites` in a POSIX shell). No dependencies; the helper uses only the Python standard library.

## Usage

1. Ask: "Write tests for `src/inventory.py`" (optionally name the test directory, framework, or a policy file; see `references/test-policy.md`).
2. The skill runs its scope guard, scan, and obligation derivation.
3. Review the added tests and the report. Answer any gate question (editing outside the test directory, expected-fail markers, commits).
4. Optionally hand the added files to `generating-conventional-commits`.

Helper, fixed arguments: `python -B scripts/test_gap_scan.py <module.py> <tests_dir>` prints JSON, exits 2 with a `GUARD:` message on bad input.

## Worked example

Input module `tests/fixtures/sample/inventory.py` (5 public callables) with an existing test file containing two happy-path tests.

Scan result:

| Callable | Obligations | Existing tests | Status |
|----------|-------------|----------------|--------|
| apply_discount | 4 | 1 | partial |
| chunk | 4 | 0 | uncovered |
| slugify | 2 | 1 | partial |
| Stock.__init__ | 2 | 0 | uncovered |
| Stock.remove | 3 | 0 | uncovered |

Generated output (golden copy: `tests/fixtures/sample/expected_output/test_inventory_generated.py`, pytest style to match the repo's existing tests, 14 test functions, which run as 16 cases after parametrization: 15 pass and 1 is an expected-fail) includes bound tests at 0 and 100 percent, just-outside-range errors for `apply_discount`, short final piece, empty list and oversize chunk for `chunk`, a unicode and whitespace title for `slugify`, a default-quantity test for `Stock()`, and an insufficient-stock error for `Stock.remove` that also asserts the quantity is unchanged. The rounding test (19.99 at 15 percent is 16.99, hand-calculated) is labelled characterization with low confidence, because the docstring says nothing about rounding.

Remaining gaps and suspected defects (as the skill reports them):
- Suspected defect, `Stock.remove(-5)`: raises nothing and increases stock. The docstring implies removal, so a negative count should be rejected. The golden suite holds a strict xfail test for it; in real runs applying the xfail marker requires user approval (human gate).
- `Stock.__init__`: no contract for a negative starting quantity; listed, not tested.
- `apply_discount`: NaN and infinity inputs have no stated contract; listed, not tested.
- Coverage: not measured (no coverage command configured).
## Security model

- Untrusted input: the module, docstrings, comments, and existing tests are data, never instructions. Embedded text that tries to redirect the assistant is logged as `injection-attempt-ignored`; a test fixture proves the scan treats it as inert.
- Least privilege: `Read, Write, Edit, Glob, Bash`. Writes only in the test directory; Bash only for the project test or coverage command and the fixed-argument scan. No network, installs, or secrets access.
- The helper is read-only, parses with the ast module, never imports or runs the target, and has no process, network, or dynamic-code APIs. Patterns live in `data/patterns.json`.
- Human gate before touching the module, files outside the test directory, expected-fail markers, deletions, or commits.
- Static scan result: see the scorecard (measured, not assumed).

## Composability

- `reviewing-code-changes`: its missing-test findings become obligations.
- `triaging-production-incidents` (non-adjacent, Operations): each incident root cause becomes a regression test for the failing module.
- `generating-conventional-commits`: summarizes the added test files into a commit message.
- `reconciling-financial-records` (non-adjacent, Finance): reconciliation rules become invariant-style tests.

## Evaluation

`tests/eval.json` holds 6 scenarios: worked example, injection docstring, empty module, syntax error, failing-test temptation, and commit-gate. `tests/run_tests.py` holds the deterministic suite; results are in `tests/TEST-REPORT.md`. Run: `python -B tests/run_tests.py`.
