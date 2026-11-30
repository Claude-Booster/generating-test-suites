# Output template

The closing message the skill gives the user (a template for the skill's output, not a stored file).

```
Test suite run: <module>
Tools used: Read, Glob, Bash (test command, gap scan), Write (<files>)
Human gates: <asked / answer, or none needed>

Summary
| Callable | Before | Tests added | After | Confidence |
|----------|--------|-------------|-------|------------|

Run result: <n passed, n failed>. Coverage: <measured value from the project tool, or "not measured">.

Remaining gaps
- <callable>: <what is untested and why (needs approval, no contract, needs real I/O)>

Suspected defects
- <callable>: <failing test name, expected vs actual, contract cited>

Decision log
- <decision>: <reason> (source: docstring | signature | raise | branch | heuristic | review)
```

## Confidence labels

- high: expected value derived from an explicit docstring or documented contract.
- medium: derived from signature or heuristic hints.
- low: characterization of current behavior with no contract.

## Rules

Never state coverage you did not measure. Never claim a callable is covered on the scan heuristic alone; say "referenced by N tests".
