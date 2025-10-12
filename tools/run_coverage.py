#!/usr/bin/env python3
"""Generate a lightweight coverage report using the stdlib trace module."""

from __future__ import annotations

import argparse
import ast
import sys
import trace
from pathlib import Path
from typing import Iterable, Sequence

import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_PACKAGE = PROJECT_ROOT / "src" / "cddai"


def collect_statement_lines(source_path: Path) -> set[int]:
    """Return the set of executable statement line numbers for a Python file."""
    source = source_path.read_text()
    tree = ast.parse(source, filename=str(source_path))
    candidate_lines = {node.lineno for node in ast.walk(tree) if hasattr(node, "lineno")}
    lines = source.splitlines()

    # Filter out blank/comment-only lines that appear in the AST metadata
    executable: set[int] = set()
    for lineno in candidate_lines:
        if 1 <= lineno <= len(lines):
            stripped = lines[lineno - 1].strip()
            if stripped and not stripped.startswith("#"):
                executable.add(lineno)
    return executable


def iter_python_files(root: Path) -> Iterable[Path]:
    """Yield all Python files under root, excluding package markers."""
    for path in sorted(root.rglob("*.py")):
        if path.name == "__init__.py":
            continue
        yield path.resolve()


def build_tracer() -> trace.Trace:
    """Construct a tracer configured to ignore common virtualenv directories."""
    ignoredirs = {
        sys.prefix,
        str(PROJECT_ROOT / ".venv"),
        str(PROJECT_ROOT / "venv"),
        str(PROJECT_ROOT / "env"),
        str(PROJECT_ROOT / "ENV"),
    }
    return trace.Trace(count=True, trace=False, ignoredirs=list(ignoredirs))


def run_pytest(tracer: trace.Trace, pytest_args: Sequence[str]) -> int:
    """Execute pytest with tracing enabled and return pytest's exit code."""
    return tracer.runfunc(pytest.main, list(pytest_args))


def format_missing_lines(missing: Iterable[int]) -> str:
    """Format a sorted iterable of missing lines for display."""
    groups: list[list[int]] = []
    for line in sorted(missing):
        if not groups or line != groups[-1][-1] + 1:
            groups.append([line])
        else:
            groups[-1].append(line)

    formatted: list[str] = []
    for group in groups:
        if len(group) == 1:
            formatted.append(str(group[0]))
        else:
            formatted.append(f"{group[0]}-{group[-1]}")
    return ", ".join(formatted)


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Run pytest under the stdlib trace module and report coverage.",
    )
    parser.add_argument(
        "--package",
        default=str(DEFAULT_PACKAGE),
        help="Package directory to measure (default: %(default)s)",
    )
    parser.add_argument(
        "--threshold",
        type=float,
        default=80.0,
        help="Minimum overall coverage percentage required for success (default: %(default)s)",
    )
    parser.add_argument(
        "--pytest-args",
        nargs=argparse.REMAINDER,
        help="Arguments forwarded directly to pytest (precede with --pytest-args).",
    )

    args = parser.parse_args(argv)
    package_path = Path(args.package).resolve()
    if not package_path.exists():
        parser.error(f"Package path does not exist: {package_path}")

    target_files = list(iter_python_files(package_path))
    if not target_files:
        parser.error(f"No Python files found under {package_path}")

    tracer = build_tracer()
    pytest_args = args.pytest_args if args.pytest_args is not None else []
    exit_code = run_pytest(tracer, pytest_args)
    if exit_code != 0:
        print("pytest failed; coverage report aborted", file=sys.stderr)
        return exit_code

    results = tracer.results()
    total_executed = 0
    total_statements = 0

    print("Coverage summary (trace-based)")
    for file_path in target_files:
        statement_lines = collect_statement_lines(file_path)
        executed_lines = {
            lineno
            for (filename, lineno), count in results.counts.items()
            if Path(filename).resolve() == file_path and count > 0
        }
        executed_statements = executed_lines & statement_lines
        missing = statement_lines - executed_statements

        file_statement_count = len(statement_lines)
        file_executed_count = len(executed_statements)
        total_statements += file_statement_count
        total_executed += file_executed_count

        pct = (
            (file_executed_count / file_statement_count) * 100
            if file_statement_count
            else 100.0
        )
        rel_path = file_path.relative_to(PROJECT_ROOT)
        print(f"{rel_path}: {pct:5.1f}% ({file_executed_count}/{file_statement_count})")
        if missing:
            print(f"  Missed lines: {format_missing_lines(missing)}")

    overall_pct = (total_executed / total_statements) * 100 if total_statements else 100.0
    print(f"Overall: {overall_pct:5.1f}% ({total_executed}/{total_statements})")

    if overall_pct < args.threshold:
        print(
            f"Coverage threshold {args.threshold:.1f}% not met "
            f"(overall {overall_pct:.1f}%)",
            file=sys.stderr,
        )
        return 2

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
