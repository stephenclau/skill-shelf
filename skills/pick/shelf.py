#!/usr/bin/env python3
"""The skill shelf: look at cards, copy chosen skills into a project, rebuild the index.

  shelf.py index                               print the index
  shelf.py show NAME...                        print full cards
  shelf.py install --project DIR NAME=WHY...   copy skills in and record why in CLAUDE.md
  shelf.py build                               rewrite index.md and every NOTICE.md from the cards
"""
import argparse
import filecmp
import json
import os
import re
import shutil
import sys
from datetime import date
from pathlib import Path

SHELF = Path(os.environ.get("SKILL_SHELF", Path(__file__).resolve().parents[2] / "shelf"))
START, END = "<!-- skill-shelf:start -->", "<!-- skill-shelf:end -->"


def cards():
    found = {}
    for path in sorted((SHELF / "cards").glob("*.json")):
        found[path.stem] = json.loads(path.read_text(encoding="utf-8"))
    return found


def index_text(shelf):
    lines = [
        "# Skill shelf",
        "",
        "Generated from `cards/` by `shelf.py build`. Edit the cards, not this file.",
        "",
        "| Skill | Topic | What it covers | Pick it when |",
        "|---|---|---|---|",
    ]
    for card in sorted(shelf.values(), key=lambda c: (c["topic"], c["name"])):
        lines.append(f"| `{card['name']}` | {card['topic']} | {card['does']} | {card['pick_when'][0]} |")
    return "\n".join(lines) + "\n"


def notice_text(card):
    lines = [
        f"# Where {card['name']} comes from",
        "",
        "SKILL.md was rewritten from the sources below. It is not the original of any of them,",
        "and their authors have not endorsed it. Keep this file and `licenses/` with the skill.",
    ]
    for source in card["sources"]:
        base = f"https://github.com/{source['repo']}/blob/{source['commit']}/"
        lines += ["", f"## {source['repo']}", "",
                  f"{source['copyright']}. {source['license']}, full text in `{source['license_file']}`.", ""]
        lines += [f"- Merged into SKILL.md: [{path}]({base}{path})" for path in source["merged"]]
        lines += [f"- Copied to `{here}`: [{path}]({base}{path})" for here, path in source.get("copied", {}).items()]
        if "changed" in source:
            lines.append(f"- Changes to the copies: {source['changed']}")
    return "\n".join(lines) + "\n"


def same(left, right):
    """True when two folders hold the same files with the same contents."""
    def files(root):
        return {p.relative_to(root) for p in root.rglob("*") if p.is_file()}
    names = files(left)
    return names == files(right) and all(filecmp.cmp(left / n, right / n, shallow=False) for n in names)


def record(text, chosen, today):
    """Return CLAUDE.md text with the chosen skills added to the shelf section."""
    if text.count(START) != text.count(END) or text.count(START) > 1:
        raise SystemExit("FAIL CLAUDE.md has a broken skill-shelf section. Fix its start and end markers first")
    rows, before, after = {}, text.rstrip("\n"), ""
    if START in text:
        before, rest = text.split(START)
        section, after = rest.split(END)
        before = before.rstrip("\n")
        rows = dict(re.findall(r"^\| `([a-z0-9-]+)` \| (.*) \|$", section, re.M))
    for name, why in chosen.items():
        rows[name] = f"{' '.join(why.split()).replace('|', '/')} ({today})"
    block = [START, "## Skills from the shelf", "",
             "Chosen for this project with `/skill-shelf:pick`. Don't add more without asking.", "",
             "| Skill | Why it's here |", "|---|---|"]
    block += [f"| `{name}` | {why} |" for name, why in sorted(rows.items())]
    return (before + "\n\n" if before else "") + "\n".join([*block, END]) + (after or "\n")


def install(project, pairs, today):
    shelf, project = cards(), Path(project).resolve()
    if not project.is_dir():
        raise SystemExit(f"FAIL {project} is not a folder")
    chosen = {}
    for pair in pairs:
        name, _, why = pair.partition("=")
        if name not in shelf:
            raise SystemExit(f"FAIL no skill called '{name}' on the shelf")
        if not why.strip():
            raise SystemExit(f"FAIL say why this project needs {name}: {name}=\"reason\"")
        chosen[name] = why
    target = project / ".claude/skills"
    new = []
    for name in chosen:
        if not (target / name).exists():
            new.append(name)
        elif not same(SHELF / "skills" / name, target / name):
            raise SystemExit(f"FAIL {target / name} already exists and is different. Nothing was changed")
    claude = project / "CLAUDE.md"
    text = record(claude.read_text(encoding="utf-8") if claude.exists() else "", chosen, today)
    for name in new:
        shutil.copytree(SHELF / "skills" / name, target / name)
    claude.write_text(text, encoding="utf-8")
    for name in chosen:
        print(f"ok   {name} {'copied to .claude/skills' if name in new else 'was already there'}")
    print("ok   reasons recorded in CLAUDE.md")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("index")
    commands.add_parser("show").add_argument("names", nargs="+")
    commands.add_parser("build")
    adding = commands.add_parser("install")
    adding.add_argument("--project", required=True)
    adding.add_argument("skills", nargs="+", metavar="NAME=WHY")
    args = parser.parse_args()
    if args.command == "index":
        print(index_text(cards()), end="")
    elif args.command == "show":
        shelf = cards()
        for name in args.names:
            if name not in shelf:
                raise SystemExit(f"FAIL no skill called '{name}' on the shelf")
            card = {key: value for key, value in shelf[name].items() if key != "sources"}
            card["from"] = [f"{s['repo']} ({s['license']})" for s in shelf[name]["sources"]]
            print(json.dumps(card, indent=2, ensure_ascii=False))
    elif args.command == "build":
        shelf = cards()
        (SHELF / "index.md").write_text(index_text(shelf), encoding="utf-8")
        for name, card in shelf.items():
            (SHELF / "skills" / name / "NOTICE.md").write_text(notice_text(card), encoding="utf-8")
        print(f"ok   index and notices rebuilt for {len(shelf)} skills")
    else:
        install(args.project, args.skills, date.today().isoformat())


if __name__ == "__main__":
    sys.exit(main())
