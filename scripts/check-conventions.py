#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Mateusz Kłysz
"""The countable rules of docs/CODING_CONVENTIONS.md on a change: the lines it adds, the scripts it
touches, its commit messages, and the pull request's title and description.

    check-conventions.py [--base REV] [--title TEXT] [--body-file FILE]
    check-conventions.py --all

--base defaults to the merge base with origin/main. --all reads every line of our own code, as
if all of it were new. Exits 1 and lists the problems when there are
any; advisories are listed but do not fail. The workflow .github/workflows/conventions.yml runs it
on every pull request and push.
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import conventions  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
# The files that state the rules, so name what they forbid.
RULE_FILES = {"scripts/conventions.py", "scripts/check-conventions.py", "scripts/test_conventions.py",
              "docs/CODING_CONVENTIONS.md"}


def git(*args: str) -> str:
    """Runs git in the repository and returns what it prints."""
    return subprocess.run(["git", *args], cwd=ROOT, check=True, stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE, text=True, errors="replace").stdout


def changes(base: str) -> tuple[dict[str, list[tuple[int, int]]], dict[str, dict[int, str]], set[str]]:
    """The change from BASE to the working tree (so it can run before a commit): each file's blocks
    of added lines (first line, count), the added lines by number, and the files it adds. A new
    file counts once git knows it (git add, or git add -N)."""
    hunks: dict[str, list[tuple[int, int]]] = {}
    added: dict[str, dict[int, str]] = {}
    path, line = "", 0
    for row in git("diff", "--unified=0", "--no-color", "--no-ext-diff", "--no-renames", base).splitlines():
        if row.startswith("+++ "):
            path = row[6:] if row.startswith("+++ b/") else ""
        elif row.startswith("@@") and path:
            new = row.split("+", 1)[1].split(" ", 1)[0].split(",")
            line = int(new[0])
            hunks.setdefault(path, []).append((line, int(new[1]) if len(new) > 1 else 1))
        elif row.startswith("+") and path:
            added.setdefault(path, {})[line] = row[1:]
            line += 1
    created = set(git("diff", "--name-only", "--diff-filter=A", "--no-renames", base).split())
    return hunks, added, created


def everything() -> tuple[dict[str, list[tuple[int, int]]], dict[str, dict[int, str]], set[str]]:
    """Our own code as one change that adds all of it (for --all): the same shape as changes()."""
    hunks, added = {}, {}
    for path in git("ls-files").split("\n"):
        if not path or not conventions.is_read(path) or not (ROOT / path).is_file():
            continue
        lines = (ROOT / path).read_text(encoding="utf-8", errors="replace").split("\n")
        if not path.startswith(conventions.OWN_ROOTS) and not any(conventions.MARKER in line for line in lines[:5]):
            continue
        added[path] = {n: line for n, line in enumerate(lines, 1) if n < len(lines) or line}
        hunks[path] = [(1, len(added[path]))]
    return hunks, added, set(added)


def main(argv: list[str] | None = None) -> int:
    """Checks the change and prints what breaks the rules; 1 when something does."""
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--base", help="compare with this revision (default: merge base with origin/main)")
    ap.add_argument("--title", help="a pull request title")
    ap.add_argument("--body-file", type=Path, help="a pull request description")
    ap.add_argument("--all", action="store_true", help="every line of our own code")
    args = ap.parse_args(argv)

    problems: list[str] = []
    notes: list[str] = []
    base = "" if args.all else args.base or git("merge-base", "origin/main", "HEAD").strip()
    hunks, added, created = everything() if args.all else changes(base)
    for path in sorted(added):
        if not conventions.is_read(path) or not (ROOT / path).is_file():
            continue
        text = (ROOT / path).read_text(encoding="utf-8", errors="replace")
        lines = text.split("\n")
        strings = conventions.string_lines(lines) if not path.endswith(".py") else set()
        # The rule files name what the line rules forbid, so only the other rules read them.
        for number, line in sorted(added[path].items()) if path not in RULE_FILES else []:
            problems += [f"{path}:{number}: {p}" for p in conventions.line_problems(path, line, number in strings)]
            notes += [f"{path}:{number}: {p}" for p in conventions.advisories(path, line)]
        problems += conventions.marker_problems(path, lines, hunks.get(path, []))
        problems += conventions.comment_problems(path, lines, set(added[path]))
        if path.endswith(".gd"):
            problems += conventions.gd_problems(path, lines, set(added[path]))
        elif path.endswith(".py") or path in ("SConstruct",) or path.endswith("SCsub"):
            problems += conventions.py_problems(path, text, set(added[path]), path in created)
            problems += conventions.docstring_problems(path, text, set(added[path]))
    for sha in git("rev-list", "--reverse", f"{base}..HEAD").split() if base else []:
        message = git("log", "-1", "--format=%B", sha)
        problems += [f"commit {sha[:10]}: {p}" for p in conventions.message_problems(message)]
    if args.title is not None:
        problems += [f"pull request title: {p}" for p in conventions.message_problems(args.title)]
    if args.body_file:
        body = args.body_file.read_text(errors="replace")
        problems += [f"pull request description: {p}" for p in conventions.message_problems(body)]

    for note in notes:
        print(f"advisory: {note}")
    for problem in problems:
        print(problem)
    if problems:
        print(f"\n{len(problems)} problems (docs/CODING_CONVENTIONS.md)", file=sys.stderr)
        return 1
    print(f"conventions: 0 problems, {len(notes)} advisories (docs/CODING_CONVENTIONS.md)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
