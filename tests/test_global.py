"""Tests for global/. new-repo.sh leaves this file and global/ out of new projects."""
import json
import os
import subprocess

import pytest
from test_guardrails import ROOT

NEW_REPO = ROOT / "global/skills/new-repo/new-repo.sh"


@pytest.fixture
def env(tmp_path):
    """A home folder, a copy of the template to clone, and a stand-in for GitHub."""
    template = tmp_path / "template"
    files = subprocess.run(["git", "ls-files", "-co", "--exclude-standard"], cwd=ROOT, check=True, capture_output=True, text=True)
    for name in files.stdout.splitlines():
        if (ROOT / name).exists():
            (template / name).parent.mkdir(parents=True, exist_ok=True)
            subprocess.run(["cp", "-p", ROOT / name, template / name], check=True)
    git = ["git", "-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false"]
    for args in (["init", "-q"], ["add", "-A"], ["commit", "-qm", "x"]):
        subprocess.run([*git, *args], cwd=template, check=True)
    (tmp_path / "bin").mkdir()
    gh = tmp_path / "bin/gh"
    gh.write_text(f"""#!/bin/sh
echo "$*" >> {tmp_path}/log
case "$*" in
  "auth status"*) exit 0 ;;
  "repo view me/"*) exit 1 ;;
  *isPrivate*) echo false ;;
  *nameWithOwner*) echo me/new-app ;;
  *.id*) echo 1+me@users.noreply.github.com ;;
  "api user"*) echo me ;;
  *rulesets*--input*) cat > /dev/null; [ -z "$NO_RULES" ] ;;
esac
""")
    gh.chmod(0o755)
    (tmp_path / "home").mkdir()
    return {
        "PATH": f"{tmp_path}/bin:{os.environ['PATH']}",
        "HOME": str(tmp_path / "home"),
        "TEMPLATE_URL": f"file://{template}",
        "GIT_CONFIG_NOSYSTEM": "1",
    }


@pytest.mark.req("REQ-007")
@pytest.mark.parametrize("visibility,no_rules", [("--public", ""), ("--private", "1")])
def test_creates_a_clean_project(env, tmp_path, visibility, no_rules):
    text = 'Track "BBQ" cooks & rubs'
    run = subprocess.run([NEW_REPO, "new-app", visibility, text], env=env | {"NO_RULES": no_rules}, capture_output=True, text=True)
    assert run.returncode == 0, run.stderr
    assert "DONE https://github.com/me/new-app" in run.stdout
    assert ("WARN" in run.stdout) is bool(no_rules)
    project = tmp_path / "home/projects/new-app"
    assert (project / "README.md").read_text().startswith(f"# new-app\n\n{text}\n")
    assert "CHANGE ME" not in (project / "CLAUDE.md").read_text()
    assert json.loads((project / ".release-please-manifest.json").read_text()) == {}
    for gone in ("CHANGELOG.md", "global", "tests/test_global.py"):
        assert not (project / gone).exists()
    log = subprocess.run(["git", "log", "--format=%s|%ae"], cwd=project, check=True, capture_output=True, text=True)
    assert log.stdout == "chore: start from project template|1+me@users.noreply.github.com\n"
    calls = (tmp_path / "log").read_text()
    assert f"repo create me/new-app {visibility} --description {text} --source . --push" in calls
    checks = subprocess.run([project / "scripts/check.sh"], env=os.environ | {"PYTEST_ADDOPTS": ""}, capture_output=True, text=True)
    assert checks.returncode == 0, checks.stdout


@pytest.mark.req("REQ-007")
@pytest.mark.parametrize("args", [["Bad Name", "--public", "x"], ["../up", "--public", "x"], ["ok", "", "x"], ["ok", "--public", ""]])
def test_rejects_bad_input_before_touching_github(env, tmp_path, args):
    assert subprocess.run([NEW_REPO, *args], env=env, capture_output=True).returncode == 1
    assert not (tmp_path / "log").exists()


@pytest.mark.req("REQ-007")
def test_never_overwrites_a_folder(env, tmp_path):
    keep = tmp_path / "home/projects/new-app/keep.txt"
    keep.parent.mkdir(parents=True)
    keep.write_text("mine")
    assert subprocess.run([NEW_REPO, "new-app", "--public", "x"], env=env, capture_output=True).returncode == 1
    assert keep.read_text() == "mine"


def install(env):
    subprocess.run([ROOT / "global/install.sh"], env=env, check=True, capture_output=True)


@pytest.mark.req("REQ-008")
def test_install_merges_and_repeats_safely(env, tmp_path):
    claude = tmp_path / "home/.claude"
    (claude / "skills/new-repo").mkdir(parents=True)
    (claude / "skills/new-repo/SKILL.md").write_text("old skill")
    (claude / "settings.json").write_text('{"model": "opus", "permissions": {"allow": ["Bash(mine *)", "WebFetch"]}}')
    (claude / "CLAUDE.md").write_text("old rules")
    install(env)
    first = (claude / "settings.json").read_text()
    install(env)
    assert (claude / "settings.json").read_text() == first
    assert (claude / "backup/CLAUDE.md").read_text() == "old rules"
    assert (claude / "backup/new-repo/SKILL.md").read_text() == "old skill"
    assert not (claude / "skills/new-repo.backup").exists()
    settings = json.loads(first)
    assert settings["model"] == "opus" and "Bash(mine *)" in settings["permissions"]["allow"]
    assert "Bash(rm -r *)" in settings["permissions"]["deny"]
    hook = settings["hooks"]["PreToolUse"][0]["hooks"][0]
    blocked = subprocess.run([hook["command"], *hook["args"]], input='{"tool_input":{"command":"rm -rf ."}}', text=True, capture_output=True)
    assert blocked.returncode == 2
    assert os.access(claude / "skills/new-repo/new-repo.sh", os.X_OK)
    assert (claude / "CLAUDE.md").read_text() == (ROOT / ".claude/how-stephen-works.md").read_text()


@pytest.mark.req("REQ-011")
def test_merged_changes_arrive_at_the_next_session(env, tmp_path):
    install(env)
    claude, template = tmp_path / "home/.claude", tmp_path / "template"
    settings = json.loads((claude / "settings.json").read_text())
    settings["permissions"]["allow"].append("Bash(mine *)")
    (claude / "settings.json").write_text(json.dumps(settings))
    hook = settings["hooks"]["SessionStart"][0]["hooks"][0]

    def session():
        run = subprocess.run([hook["command"], *hook["args"]], env=env, input="{}", text=True, capture_output=True)
        assert run.returncode == 0
        return run.stdout

    assert session() == ""
    rules = template / ".claude/how-stephen-works.md"
    rules.write_text(rules.read_text() + "\n- A brand new rule.\n")
    permissions = json.loads((template / ".claude/settings.json").read_text())
    permissions["permissions"]["allow"].remove("Bash(cargo *)")
    permissions["permissions"]["deny"].append("Bash(new *)")
    (template / ".claude/settings.json").write_text(json.dumps(permissions))
    (template / "global/skills/later").mkdir()
    (template / "global/skills/later/SKILL.md").write_text("x")
    git = ["git", "-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false"]
    for args in (["add", "-A"], ["commit", "-qm", "y"]):
        subprocess.run([*git, *args], cwd=template, check=True)
    assert "A brand new rule." in session()
    assert "A brand new rule." in (claude / "CLAUDE.md").read_text()
    assert (claude / "skills/later/SKILL.md").exists()
    after = json.loads((claude / "settings.json").read_text())["permissions"]
    assert "Bash(cargo *)" not in after["allow"] and "Bash(mine *)" in after["allow"]
    assert "Bash(new *)" in after["deny"]

    template.rename(tmp_path / "gone")
    assert "Using the last copy" in session()
    assert "A brand new rule." in (claude / "CLAUDE.md").read_text()
