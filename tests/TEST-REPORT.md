# Test results: generating-test-suites 0.1.0

Command: `python -B tests/run_tests.py`

Result: 37 tests, 37 passed, 0 failed. Timing: unittest reports 0.4 to 1.7 s of test time; wall clock including interpreter start measured 9.4 s on one run in this OneDrive-backed folder (earlier reviewer runs: 3.6 to 5.1 s). Treat it as a few seconds, variable.

| Group | Tests | Covers |
|-------|-------|--------|
| ScanBehavior | 6 | positive statuses, private exclusion, golden JSON, determinism, missing tests dir, read-only |
| GuardPaths | 9 | 9 test methods; one of them (binary, non-UTF-8, huge) checks 3 inputs, so 11 behaviours in total: missing, empty, syntax error, directory, binary, non-UTF-8, huge, bad argument count, unicode module (passes), UTF-8 BOM module (passes), unparseable test file (warning) |
| InjectionFixture | 2 | injected docstring inert (nothing deleted, text not echoed); SKILL.md states data-not-instructions rule |
| WorkedExampleChecklist | 6 | golden pytest-style tests: real assertion each, repo style match, one raises-test per raising callable (from scan), no callable uncovered and obligations met, characterization and suspected-defect labels, tests run (15 pass, 1 strict xfail) |
| SkillValidator | 8 | name, owner ACME and license MIT, two non-adjacent compositions, description limits, allowed-tools, body length, referenced files, layout |
| FileHygiene | 3 | forbidden strings, hidden chars, absolute paths; script imports and calls restricted; SVGs static |
| EvalSchema | 2 | eval.json (6 scenarios; empty `files` requires an inline fixture), patterns.json regexes valid |

The golden tests run against a minimal in-test stand-in for pytest (raises, parametrize, xfail only); real pytest was not used.

Fixes made during the build: unescaped pipe in a forbidden-string pattern; dynamic-import and getattr calls in the test runner (flagged by the scan, replaced); absolute-path regex matching inside words.

## SkillSpector static scan

Command: bundled venv python, `scan_skill.py <skill> --out <scratchpad>/scan-generating-test-suites` (static and LLM stages).

Final run: SkillSpector 2.13.8, static and LLM stages (claude_cli provider), run alone on the release tree of this repository: analysis complete, 0 findings, risk 0 (SAFE), no baseline. This is a self-run scan, not an NVIDIA review or certification.

## Not covered

Live agent runs of the eval scenarios; those are verified for schema and fixture existence only.