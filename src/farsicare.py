#!/usr/bin/env python3
"""Find and optionally fix common Persian text consistency issues."""
from __future__ import annotations
import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path

@dataclass(frozen=True)
class Issue:
    line: int
    column: int
    message: str

def normalize(text: str) -> str:
    """Apply narrowly scoped character and whitespace fixes."""
    text = text.replace("ي", "ی").replace("ك", "ک")
    text = text.replace(" \u200c", "\u200c").replace("\u200c ", "\u200c")
    text = re.sub(r" {2,}", " ", text)
    lines = [line.rstrip() for line in text.splitlines()]
    return "\n".join(lines) + ("\n" if text.endswith("\n") else "")

def inspect_text(text: str) -> list[Issue]:
    issues: list[Issue] = []
    for number, line in enumerate(text.splitlines(), start=1):
        for column, char in enumerate(line, start=1):
            if char == "ي":
                issues.append(Issue(number, column, "Arabic ي; Persian text usually uses ی"))
            elif char == "ك":
                issues.append(Issue(number, column, "Arabic ك; Persian text usually uses ک"))
            elif char == "\u200c" and column > 1 and line[column - 2] == " ":
                issues.append(Issue(number, column - 1, "space before zero-width non-joiner"))
            elif char == "\u200c" and column < len(line) and line[column] == " ":
                issues.append(Issue(number, column + 1, "space after zero-width non-joiner"))
        if re.search(r" {2,}", line):
            issues.append(Issue(number, line.index("  ") + 1, "repeated spaces"))
        if line.endswith((" ", "\t")):
            issues.append(Issue(number, len(line.rstrip(" \t")) + 1, "trailing whitespace"))
    return issues

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fix", action="store_true", help="apply mechanical fixes")
    parser.add_argument("files", nargs="+", type=Path, help="UTF-8 text files to inspect")
    args = parser.parse_args(argv)
    found = False
    failed = False
    for path in args.files:
        try:
            original = path.read_text(encoding="utf-8")
        except (OSError, UnicodeError) as exc:
            print(f"{path}: cannot read UTF-8 text: {exc}", file=sys.stderr)
            failed = True
            continue
        issues = inspect_text(original)
        if not issues:
            print(f"{path}: no issues found")
            continue
        found = True
        for issue in issues:
            print(f"{path}:{issue.line}:{issue.column}: {issue.message}")
        if args.fix:
            try:
                path.write_text(normalize(original), encoding="utf-8", newline="")
                print(f"{path}: applied mechanical fixes")
            except OSError as exc:
                print(f"{path}: cannot write file: {exc}", file=sys.stderr)
                failed = True
    return 2 if failed else (1 if found and not args.fix else 0)

if __name__ == "__main__":
    raise SystemExit(main())
