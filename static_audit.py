#!/usr/bin/env python3
"""Minimal static test-quality audit for SuiteAssay prototype suites.

This is a heuristic baseline (A0 diagnostic), not a proof of test quality.
It counts assertions and trivially constant ("tautological") assertions and
flags files with no assertions. It does not detect implementation mirroring.
"""
from __future__ import annotations

import argparse
import ast
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def is_constant_truthy(node: ast.AST) -> bool:
    if isinstance(node, ast.Constant):
        return bool(node.value)
    if isinstance(node, ast.Compare) and all(
        isinstance(part, ast.Constant) for part in [node.left, *node.comparators]
    ):
        try:
            return bool(eval(compile(ast.Expression(node), "<assert>", "eval"), {"__builtins__": {}}, {}))
        except Exception:
            return False
    return False


def audit_file(path: Path) -> dict:
    tree = ast.parse(path.read_text(), filename=str(path))
    asserts = [node for node in ast.walk(tree) if isinstance(node, ast.Assert)]
    tautologies = sum(1 for node in asserts if is_constant_truthy(node.test))
    funcs = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name.startswith("test_")]
    empty_funcs = []
    for fn in funcs:
        body_asserts = [n for n in ast.walk(fn) if isinstance(n, ast.Assert)]
        if not body_asserts:
            empty_funcs.append(fn.name)
    flags = []
    if not asserts:
        flags.append("no_assertions")
    if tautologies:
        flags.append("has_tautology")
    if empty_funcs:
        flags.append("test_function_without_assert")
    return {
        "file": str(path),
        "assertions": len(asserts),
        "tautologies": tautologies,
        "test_functions": len(funcs),
        "empty_test_functions": empty_funcs,
        "flags": flags,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--tests", default="tests", help="test directory inside each task")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    files = sorted(ROOT.glob(f"tasks/*/{args.tests}/test_*.py"))
    rows = [audit_file(path) for path in files]
    total = {
        "files": len(rows),
        "assertions": sum(row["assertions"] for row in rows),
        "tautologies": sum(row["tautologies"] for row in rows),
        "flagged_files": sum(1 for row in rows if row["flags"]),
    }
    if args.json:
        print(json.dumps({"suite": args.tests, "summary": total, "files": rows}, indent=2))
        return 0
    print(f"Static audit — suite: {args.tests}")
    for row in rows:
        short = Path(row["file"]).relative_to(ROOT)
        flag_text = ", ".join(row["flags"]) if row["flags"] else "ok"
        print(f"{str(short):<62} asserts={row['assertions']:>2} tautologies={row['tautologies']}  {flag_text}")
    print("-" * 90)
    print(
        f"TOTAL files={total['files']} assertions={total['assertions']} "
        f"tautologies={total['tautologies']} flagged_files={total['flagged_files']}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
