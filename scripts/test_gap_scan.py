#!/usr/bin/env python3
"""Deterministic test-obligation and coverage-gap scan for one Python module.

Usage: python -B test_gap_scan.py <module.py> <tests_dir>

Read-only. Parses the module with the ast module (never imports or runs it),
lists public callables with their parameters, raised exceptions and branches,
then counts existing test functions that mention each callable. Hint patterns
live in ../data/patterns.json. Prints JSON to stdout.
Exit codes: 0 ok, 2 guard failure (message on stderr, nothing on stdout).
"""
import ast
import json
import re
import sys
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data" / "patterns.json"


def fail(msg):
    sys.stderr.write("GUARD: " + msg + "\n")
    sys.exit(2)


def read_text(path, limit, label):
    if not path.is_file():
        fail(label + " not found or not a file")
    if path.stat().st_size > limit:
        fail(label + " exceeds size limit of " + str(limit) + " bytes")
    raw = path.read_bytes()
    if b"\x00" in raw:
        fail(label + " looks binary (NUL byte)")
    try:
        return raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        fail(label + " is not valid UTF-8")


def annotation_text(node):
    return ast.unparse(node) if node is not None else ""


def hints_for(arg, cfg):
    cases = []
    ann = annotation_text(arg.annotation)
    for rule in cfg["param_hints"]:
        if re.search(rule["match"], arg.arg):
            cases += rule["cases"]
    for rule in cfg["annotation_hints"]:
        if ann and re.search(rule["match"], ann):
            cases += rule["cases"]
    seen = []
    for c in cases:
        if c not in seen:
            seen.append(c)
    return seen


def raised_names(fn):
    names = []
    for node in ast.walk(fn):
        if isinstance(node, ast.Raise) and node.exc is not None:
            target = node.exc.func if isinstance(node.exc, ast.Call) else node.exc
            name = ast.unparse(target)
            if name not in names:
                names.append(name)
    return names


def branch_count(fn):
    kinds = (ast.If, ast.For, ast.While, ast.Try, ast.IfExp, ast.Match)
    return sum(1 for n in ast.walk(fn) if isinstance(n, kinds))


def collect_callables(tree, cfg):
    out = []

    def visit(body, prefix):
        for node in body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                if node.name.startswith(cfg["private_prefix"]) and not (
                    node.name.startswith("__") and node.name.endswith("__")
                ):
                    continue
                if node.name.startswith("__") and node.name != "__init__":
                    continue
                out.append((prefix + node.name, node))
            elif isinstance(node, ast.ClassDef) and not node.name.startswith(cfg["private_prefix"]):
                visit(node.body, prefix + node.name + ".")

    visit(tree.body, "")
    return out


def collect_tests(tests_dir, cfg):
    """Return (list of (test_name, source)), warnings."""
    tests, warnings = [], []
    if not tests_dir.is_dir():
        return tests, ["tests directory not found: no existing tests assumed"]
    total = 0
    for f in sorted(tests_dir.rglob("*.py")):
        total += f.stat().st_size
        if total > cfg["max_test_bytes_total"]:
            warnings.append("test size limit reached; later files skipped")
            break
        try:
            raw = f.read_bytes()
            if b"\x00" in raw:
                raise ValueError("binary")
            src = raw.decode("utf-8")
            tree = ast.parse(src)
        except (ValueError, SyntaxError, UnicodeDecodeError):
            warnings.append("skipped unreadable test file: " + f.name)
            continue
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith("test"):
                tests.append((f.name + "::" + node.name, ast.get_source_segment(src, node) or ""))
    return tests, warnings


def matches_callable(qual, body):
    """Class-qualified heuristic: a method needs its class name AND a '.method' call in the
    test; a constructor needs 'ClassName('. Plain functions match on the bare name."""
    if "." not in qual:
        return re.search(r"\b" + re.escape(qual) + r"\b", body) is not None
    cls, meth = qual.rsplit(".", 1)
    if meth == "__init__":
        return re.search(r"\b" + re.escape(cls) + r"\s*\(", body) is not None
    return (re.search(r"\b" + re.escape(cls) + r"\b", body) is not None
            and re.search(r"\." + re.escape(meth) + r"\b", body) is not None)


def main(argv):
    if len(argv) != 3:
        fail("usage: test_gap_scan.py <module.py> <tests_dir>")
    cfg = json.loads(DATA.read_text(encoding="utf-8"))
    module = Path(argv[1])
    src = read_text(module, cfg["max_module_bytes"], "module")
    if not src.strip():
        fail("module is empty")
    try:
        tree = ast.parse(src)
    except SyntaxError as exc:
        fail("module does not parse: " + str(exc.msg) + " (line " + str(exc.lineno) + ")")
    tests, warnings = collect_tests(Path(argv[2]), cfg)

    report = []
    for qual, fn in collect_callables(tree, cfg):
        params = [a for a in fn.args.posonlyargs + fn.args.args + fn.args.kwonlyargs if a.arg not in ("self", "cls")]
        edge = {}
        for a in params:
            h = hints_for(a, cfg)
            if h:
                edge[a.arg] = h
        raises = raised_names(fn)
        obligations = 1 + len(raises) + len(edge)
        refs = sorted(name for name, body in tests if matches_callable(qual, body))
        if not refs:
            status = "uncovered"
        elif len(refs) < obligations:
            status = "partial"
        else:
            status = "covered"
        report.append({
            "callable": qual,
            "line": fn.lineno,
            "params": [a.arg + (": " + annotation_text(a.annotation) if a.annotation else "") for a in params],
            "has_docstring": ast.get_docstring(fn) is not None,
            "raises": raises,
            "branches": branch_count(fn),
            "edge_hints": edge,
            "obligations": obligations,
            "existing_tests": refs,
            "status": status,
        })
    summary = {s: sum(1 for r in report if r["status"] == s) for s in ("uncovered", "partial", "covered")}
    print(json.dumps({"module": module.name, "callables": report, "summary": summary, "warnings": warnings},
                     indent=2, sort_keys=True))


if __name__ == "__main__":
    main(sys.argv)
