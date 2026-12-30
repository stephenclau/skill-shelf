import json
import re
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).parents[1]
sys.path.insert(0, str(ROOT / "skills/pick"))
import shelf  # noqa: E402

CARDS = shelf.cards()
SKILLS = sorted((ROOT / "shelf/skills").iterdir())
CASES = sorted(path.parent for path in ROOT.glob("evals/*/prompt.md"))
MERGEABLE = {"MIT", "Apache-2.0", "BSD-2-Clause", "BSD-3-Clause"}
HIDDEN = re.compile("[\u200b-\u200f\u202a-\u202e\u2060-\u2064\ufeff\U000e0000-\U000e007f]")


def frontmatter(path):
    text = path.read_text(encoding="utf-8")
    return dict(re.findall(r"^([a-z_-]+): *(.+)$", text.split("---\n")[1], re.M))


def expected(case):
    names = frontmatter(case / "prompt.md")["expected_outcome"].strip('"')
    return set() if names == "none" else set(names.split(", "))


@pytest.mark.req("REQ-101")
@pytest.mark.parametrize("path", SKILLS, ids=lambda p: p.name)
def test_skill_and_card_are_complete(path):
    meta, card = frontmatter(path / "SKILL.md"), CARDS[path.name]
    assert meta["name"] == card["name"] == path.name
    assert 0 < len(meta["description"]) <= 1024
    assert len((path / "SKILL.md").read_text(encoding="utf-8").splitlines()) <= 150
    assert card["topic"] and card["does"] and card["pick_when"] and card["skip_when"]
    assert re.fullmatch(r"\d{4}-\d\d-\d\d", card["reviewed"])


@pytest.mark.req("REQ-101")
def test_every_card_has_a_skill():
    assert set(CARDS) == {path.name for path in SKILLS}


@pytest.mark.req("REQ-102")
def test_index_and_notices_match_the_cards():
    assert (ROOT / "shelf/index.md").read_text(encoding="utf-8") == shelf.index_text(CARDS), "run shelf.py build"
    for name, card in CARDS.items():
        notice = ROOT / "shelf/skills" / name / "NOTICE.md"
        assert notice.read_text(encoding="utf-8") == shelf.notice_text(card), "run shelf.py build"


@pytest.mark.req("REQ-103")
@pytest.mark.parametrize("path", SKILLS, ids=lambda p: p.name)
def test_sources_may_be_merged_and_are_credited(path):
    texts = set()
    for source in CARDS[path.name]["sources"]:
        assert source["license"] in MERGEABLE
        assert re.fullmatch(r"[0-9a-f]{40}([0-9a-f]{24})?", source["commit"])
        assert (path / source["license_file"]).stat().st_size > 500
        texts.add(source["license_file"])
        for copy in source.get("copied", {}):
            assert (path / copy).is_file()
    assert texts == {f"licenses/{p.name}" for p in (path / "licenses").iterdir()}


@pytest.mark.req("REQ-103")
@pytest.mark.parametrize("path", SKILLS, ids=lambda p: p.name)
def test_skill_is_text_only_and_links_work(path):
    assert not {"allowed-tools", "hooks"} & set(frontmatter(path / "SKILL.md"))
    for file in filter(Path.is_file, path.rglob("*")):
        assert file.suffix in {".md", ".txt"} and not file.stat().st_mode & 0o111
        text = file.read_text(encoding="utf-8")
        assert not HIDDEN.search(text)
        assert not re.search(r"curl[^\n|]*\|\s*(ba)?sh", text)
        if file.suffix == ".md":
            for link in re.findall(r"\]\((?!https?:|#|mailto:)([^)#\s]+)", text):
                assert (file.parent / link).exists(), f"{file.name} links to {link}"
    for named in re.findall(r"`(references/[^`]+)`", (path / "SKILL.md").read_text(encoding="utf-8")):
        assert (path / named).is_file()


def put(project, *pairs):
    command = [sys.executable, ROOT / "skills/pick/shelf.py", "install", "--project", project, *pairs]
    return subprocess.run(command, capture_output=True, text=True)


@pytest.mark.req("REQ-104")
def test_install_copies_only_the_choice_and_says_why(tmp_path):
    (tmp_path / "CLAUDE.md").write_text("# Mine\n\nKeep this.\n", encoding="utf-8")
    run = put(tmp_path, "terraform-aws=AWS as code | no console")
    assert run.returncode == 0, run.stderr
    assert [p.name for p in (tmp_path / ".claude/skills").iterdir()] == ["terraform-aws"]
    assert shelf.same(ROOT / "shelf/skills/terraform-aws", tmp_path / ".claude/skills/terraform-aws")
    text = (tmp_path / "CLAUDE.md").read_text(encoding="utf-8")
    assert text.startswith("# Mine\n\nKeep this.\n")
    assert "| `terraform-aws` | AWS as code / no console (" in text


@pytest.mark.req("REQ-104")
def test_second_install_adds_to_the_same_section(tmp_path):
    put(tmp_path, "kubernetes=first")
    with (tmp_path / "CLAUDE.md").open("a", encoding="utf-8") as file:
        file.write("\n## After\n")
    assert put(tmp_path, "github-actions=second", "kubernetes=changed").returncode == 0
    text = (tmp_path / "CLAUDE.md").read_text(encoding="utf-8")
    assert text.count(shelf.START) == text.count(shelf.END) == 1
    assert "second" in text and "changed" in text and "first" not in text
    assert text.endswith("\n## After\n")


@pytest.mark.req("REQ-104")
@pytest.mark.parametrize("pairs,problem", [
    (["kubernetes=ok", "nope=x"], "no skill called"),
    (["kubernetes=ok", "../cards=x"], "no skill called"),
    (["kubernetes=ok", "web-frontend"], "say why"),
    (["kubernetes=ok", "web-frontend= "], "say why"),
    (["kubernetes=ok", "observability=x"], "already exists and is different"),
])
def test_a_refused_install_changes_nothing(tmp_path, pairs, problem):
    mine = tmp_path / ".claude/skills/observability/SKILL.md"
    mine.parent.mkdir(parents=True)
    mine.write_text("mine", encoding="utf-8")
    run = put(tmp_path, *pairs)
    assert run.returncode == 1 and problem in run.stderr
    assert [p for p in tmp_path.rglob("*") if p.is_file()] == [mine]
    assert mine.read_text(encoding="utf-8") == "mine"


@pytest.mark.req("REQ-105")
def test_only_the_shelf_tools_load_by_themselves():
    assert {p.parent.name for p in (ROOT / "skills").glob("*/SKILL.md")} == {"pick", "start", "stock"}
    assert not list((ROOT / ".claude").glob("skills/*"))
    plugin = json.loads((ROOT / ".claude-plugin/plugin.json").read_text(encoding="utf-8"))
    entry, = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text(encoding="utf-8"))["plugins"]
    assert (entry["name"], entry["description"], entry["source"]) == (plugin["name"], plugin["description"], "./")


@pytest.mark.req("REQ-106")
def test_sample_plans_cover_the_shelf():
    wanted = [expected(case) for case in CASES]
    assert set().union(*wanted) == set(CARDS)
    assert wanted.count(set()) >= 3


@pytest.mark.req("REQ-106")
@pytest.mark.parametrize("case", CASES, ids=lambda p: p.name)
def test_grader_accepts_only_the_right_answer(case):
    grader = (case / "graders/right-picks.md").read_text(encoding="utf-8")
    pattern = re.compile(re.search(r"^pattern: '(.+)'$", grader, re.M).group(1), re.I)
    names = sorted(expected(case))
    good = ", ".join(names) or "none"
    ticked = ", ".join(f"`{name}`" for name in names) or "none"
    for answer in (f"**Picks:** {good}", f"**Picks:** {ticked}\n\nShall I install these?", f"> **Picks:** {good}\n"):
        assert pattern.search(answer), answer
    spare = next(name for name in CARDS if name not in names)
    for answer in (f"**Picks:** {', '.join([*names, spare])}", "**Picks:**", f"I thought about {good}"):
        assert not pattern.search(answer), answer


@pytest.mark.req("REQ-108")
def test_the_picker_looks_elsewhere_in_a_fixed_order():
    text = (ROOT / "skills/pick/SKILL.md").read_text(encoding="utf-8")
    step = text.split("\n## 3. Look elsewhere for what's missing\n")[1].split("\n## ")[0]
    places = ["**First, the Claude plugin directory.**", "**Then other public skill repos.**", "use your own judgment for that job"]
    assert sorted(places, key=step.index) == places
