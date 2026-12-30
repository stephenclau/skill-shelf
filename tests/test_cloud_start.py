"""The plugin brings Stephen's rules and template into cloud sessions that have no repos."""
import json
import os
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).parents[1]
RULES = "# How Stephen Works\n\n- A rule.\n"
STARTER = "# Project: x\n\n## Skills: look them up\n\nFixed rule.\n\n## How this repo works\n\nOnly for one repo.\n"


@pytest.fixture
def start(tmp_path):
    template = tmp_path / "template"
    (template / ".claude").mkdir(parents=True)
    (template / ".claude/how-stephen-works.md").write_text(RULES)
    (template / "CLAUDE.md").write_text(STARTER)

    def run(part, source="startup", cloud="true", session="s1"):
        """Run the hook the way hooks.json tells Claude Code to."""
        hooks = json.loads((ROOT / "hooks/hooks.json").read_text())["hooks"]["SessionStart"][0]["hooks"]
        hook = next(h for h in hooks if h["args"][-1] == part)
        args = [a.replace("${CLAUDE_PLUGIN_ROOT}", str(ROOT)) for a in hook["args"]]
        env = os.environ | {"CLAUDE_CODE_REMOTE": cloud, "TEMPLATE_RAW": f"file://{template}", "CLAUDE_PLUGIN_DATA": str(tmp_path / "data")}
        stdin = json.dumps({"session_id": session, "source": source})
        return subprocess.run([hook["command"], *args], env=env, input=stdin, text=True, capture_output=True, check=True).stdout

    run.template = template
    return run


@pytest.mark.req("REQ-107")
def test_cloud_session_gets_rules_and_template(start):
    assert start("rules") == RULES
    text = start("template")
    assert "Fixed rule." in text and "Only for one repo." not in text
    assert "global/skills/new-repo/SKILL.md" in text


@pytest.mark.req("REQ-107")
@pytest.mark.parametrize("part", ["rules", "template"])
def test_repeats_only_when_needed(start, part):
    first = start(part)
    assert start(part, "resume") == ""
    assert start(part, "compact") == first
    assert start(part, "resume", session="s2") == first
    for name in (".claude/how-stephen-works.md", "CLAUDE.md"):
        path = start.template / name
        path.write_text(path.read_text().replace("rule.", "rule, changed."))
    assert "changed." in start(part, "resume")


@pytest.mark.req("REQ-107")
def test_says_so_when_github_cannot_be_reached(start):
    (start.template / ".claude/how-stephen-works.md").unlink()
    (start.template / "CLAUDE.md").unlink()
    assert "could not be loaded" in start("rules") and "could not be loaded" in start("template")


@pytest.mark.req("REQ-107")
def test_silent_on_his_machine(start):
    assert start("rules", cloud="") == start("template", cloud="") == ""


@pytest.mark.req("REQ-107")
def test_start_skill_puts_its_trigger_first():
    text = (ROOT / "skills/start/SKILL.md").read_text()
    assert "\ndescription: New repo, new project" in text
    for file in (".claude/how-stephen-works.md", "`CLAUDE.md`", "global/skills/new-repo/SKILL.md"):
        assert file in text
