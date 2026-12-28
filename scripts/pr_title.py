#!/usr/bin/env python3
"""Check a PR title. It becomes the commit title on main, which sets the version."""
import re
import sys

TYPES = "feat|fix|docs|ci|refactor|test|chore"
PATTERN = re.compile(rf"^({TYPES})(\([a-z0-9._/-]+\))?!?: \S.*$")


def valid(title):
    return bool(PATTERN.match(title))


if __name__ == "__main__":
    title = sys.argv[1] if len(sys.argv) > 1 else ""
    if not valid(title):
        print(f"Bad PR title: {title!r}\nUse type(scope): summary. Types: {TYPES.replace('|', ', ')}")
        print("Security is a scope, for example fix(security/login): block token replay")
        sys.exit(1)
    print("PR title OK")
