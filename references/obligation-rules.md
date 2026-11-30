# Obligation rules

An obligation is one concrete test the contract demands. The scan counts them; you write them.

## Count (used for the covered/partial/uncovered heuristic)

obligations = 1 (happy path) + number of distinct raised exception types + number of parameters that have at least one edge hint.

Status: no referencing test is `uncovered`; fewer referencing tests than obligations is `partial`; otherwise `covered`. This is a heuristic on mentions, not proof. Say so in the report.

## Sources, in order of trust

1. `docstring`: stated behavior, ranges, "raises X when Y". Highest confidence.
2. `signature`: types, defaults, Optional. Gives edge cases (None, default value).
3. `raise`: each raise statement is an error-condition test; assert exception type and a stable message fragment.
4. `branch`: every `if/for/while/try` arm needs an input reaching it. Name the input that flips the branch.
5. `heuristic`: hints from `data/patterns.json` (empty string, zero, negative, unicode...). Label medium confidence.
6. `review`: findings from reviewing-code-changes.

## Edge-case selection

Do not write every hint. Pick the 1-3 that the code could plausibly get wrong, using the branch structure. A hint with no branch or operation sensitive to it (for example "unicode" in a function that only returns its argument) can be dropped; record `dropped: not sensitive` in the decision log.

## Boundary rule

For a stated range (0-100), test both bounds, just inside, and just outside. Expected values at bounds come from the contract, not from running the code.

## Error conditions

One test per distinct error path. Use `pytest.raises(Type, match=...)` or the framework equivalent. Also assert state is unchanged after a failed call when the callable mutates state.

## Matching existing tests to callables

The scan matches by class-qualified name: a plain function matches its bare name in a test body; a method needs the class name plus a dot-call of the method; a constructor needs the class name followed by an opening parenthesis. A parametrized test counts once. This is still a mention heuristic: a test that names a callable without asserting on it counts, and a test that reaches a method through an unrelated variable name can be missed. Treat statuses as a starting point and read the tests.
