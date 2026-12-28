import json
import os
import subprocess
import sys
from pathlib import Path

import guard
import pr_title
import pytest
import traceability

HOOK = Path(guard.__file__)
ROOT = HOOK.parents[2]


@pytest.mark.req("REQ-001")
@pytest.mark.parametrize("command", [
    "rm -rf .", "rm -r src", "rm -fR src", "rm --recursive src", "/bin/rm -rf src", "rm *",
    "sudo rm -rf /", "cd app && rm -rf .", "ls; rm -r src", "ls | xargs rm -rf", "FOO=1 rm -rf src",
    "bash -c 'rm -rf src'", "(rm -rf src)", "true\nrm -rf src", "find . -delete",
    "find . -name '*.py' -exec rm {} ;", "git clean -fdx", "git -C . clean -fd", "git rm -r .",
    "git push --force", "git push -f origin main", "git push origin +main", "git push origin :main",
    "git push --force-with-lease", "git push origin --delete main", "gh repo delete me/x",
    "terraform destroy", "terraform apply -destroy", "python3 -c 'import shutil; shutil.rmtree(\".\")'",
])
def test_blocks_destructive(command):
    assert guard.check(command)


@pytest.mark.req("REQ-001")
@pytest.mark.parametrize("command", [
    "git status", "git push -u origin fix-login", "git commit -m 'remove rm -rf from docs'",
    "rm notes.txt", "pytest -q", "git clean -n", "find . -name '*.py'", "grep -r foo src",
    "terraform plan", "echo 'git push --force'", "git push origin feat-refactor",
])
def test_allows_normal_work(command):
    assert guard.check(command) is None


@pytest.mark.req("REQ-001")
@pytest.mark.parametrize("stdin,code", [
    (json.dumps({"tool_input": {"command": "rm -rf ."}}), 2),
    (json.dumps({"tool_input": {"command": "ls"}}), 0),
    ("not json", 2),
])
def test_hook_exit_code(stdin, code):
    assert subprocess.run([sys.executable, HOOK], input=stdin, text=True, capture_output=True).returncode == code


@pytest.mark.req("REQ-002")
@pytest.mark.parametrize("title,ok", [
    ("feat: add search", True), ("fix(security/login): block token replay", True),
    ("feat(security/auth)!: require MFA", True), ("ci(security): add scanner", True),
    ("chore(main): release 1.2.0", True), ("chore(deps): bump pytest from 9.1 to 9.2", True),
    ("sec: patch login", False), ("Update readme", False), ("feat:", False), ("", False),
])
def test_pr_titles(title, ok):
    assert pr_title.valid(title) is ok


@pytest.mark.req("REQ-003")
@pytest.mark.parametrize("cases,ok", [
    ('<testcase name="test_REQ_101_a"/>', True),
    ('<testcase name="a"><properties><property name="req" value="REQ-101"/></properties></testcase>', True),
    ("", False),
    ('<testcase name="test_REQ_101_a"><failure/></testcase>', False),
    ('<testcase name="test_REQ_101_a"><skipped/></testcase>', False),
    ('<testcase name="test_REQ_101_a"/><testcase name="untagged"/>', False),
    ('<testcase name="test_REQ_101_a"/><testcase name="test_REQ_999_b"/>', False),
])
def test_traceability(tmp_path, cases, ok):
    (tmp_path / "docs").mkdir()
    (tmp_path / "reports").mkdir()
    (tmp_path / "docs/requirements.md").write_text("| REQ-101 | Users can log in |\n")
    (tmp_path / "reports/r.xml").write_text(f"<testsuite>{cases}</testsuite>")
    assert (traceability.build(tmp_path)[1] == []) is ok


@pytest.mark.req("REQ-004")
def test_workflow_numbering():
    files = sorted((ROOT / ".github/workflows").iterdir())
    for number, file in enumerate(files):
        assert file.name.startswith(f"{number:02d}-")
        assert f'\nname: "{number:02d}. ' in "\n" + file.read_text(encoding="utf-8")


@pytest.mark.req("REQ-005")
@pytest.mark.parametrize("files,languages,image", [
    ([], ["actions"], "false"),
    (["a.py", "Dockerfile"], ["actions", "python"], "true"),
    (["src/a.rs", "b.go", "c.ts", "sub/Dockerfile"], ["actions", "javascript-typescript", "rust", "go"], "false"),
])
def test_detect(tmp_path, files, languages, image):
    subprocess.run(["git", "init", "-q", tmp_path], check=True)
    for name in files:
        (tmp_path / name).parent.mkdir(exist_ok=True)
        (tmp_path / name).touch()
    subprocess.run(["git", "add", "-A"], cwd=tmp_path, check=True)
    run = subprocess.run([ROOT / "scripts/detect.sh"], cwd=tmp_path, check=True, capture_output=True, text=True)
    output = dict(line.split("=", 1) for line in run.stdout.splitlines())
    assert [entry["language"] for entry in json.loads(output["languages"])] == languages
    assert output["image"] == image


def ruleset(name):
    data = json.loads((ROOT / f".github/rulesets/{name}.json").read_text(encoding="utf-8"))
    return data, {rule["type"] for rule in data["rules"]}


@pytest.mark.req("REQ-006")
def test_rulesets_block_history_loss():
    default, rules = ruleset("default-branch")
    assert default["conditions"]["ref_name"]["include"] == ["~DEFAULT_BRANCH"]
    assert {"deletion", "non_fast_forward", "pull_request", "required_status_checks"} <= rules
    work, rules = ruleset("work-branches")
    assert work["conditions"]["ref_name"]["include"] == ["~ALL"]
    assert "non_fast_forward" in rules
    tags, rules = ruleset("release-tags")
    assert tags["target"] == "tag"
    assert {"deletion", "update"} <= rules
    for data in (default, work, tags):
        assert data["enforcement"] == "active"
        assert not data.get("bypass_actors")


@pytest.mark.req("REQ-006")
@pytest.mark.parametrize("existing,call", [("", "-X POST repos/me/app/rulesets "), ("42", "-X PUT repos/me/app/rulesets/42 ")])
def test_setup_applies_every_ruleset(tmp_path, existing, call):
    log = tmp_path / "log"
    gh = tmp_path / "gh"
    gh.write_text(f"""#!/bin/sh
case "$*" in
  *nameWithOwner*) echo me/app ;;
  *isPrivate*) echo false ;;
  *select*) echo "{existing}" ;;
  *--input*) echo "$* $(jq -c '[.name, .rules[].type]')" >> {log} ;;
esac
""")
    gh.chmod(0o755)
    env = {"PATH": f"{tmp_path}:{os.environ['PATH']}"}
    subprocess.run([ROOT / "scripts/setup-repo.sh"], cwd=ROOT, env=env, check=True, capture_output=True)
    lines = log.read_text().splitlines()
    assert len(lines) == 3 and all(call in line for line in lines)
    assert "protect-default" in lines[0] and "code_scanning" in lines[0]
    assert "protect-work-branches" in lines[1] and "protect-release-tags" in lines[2]


@pytest.mark.req("REQ-009")
def test_release_pr_checks_start_themselves():
    text = {name: (ROOT / f".github/workflows/{name}.yml").read_text(encoding="utf-8") for name in ("00-pipeline", "01-pr-rules", "08-release")}
    for name in ("00-pipeline", "01-pr-rules"):
        assert "\n  workflow_dispatch:" in text[name]
        assert f"{name}.yml/dispatches" in text["08-release"]
    for name, check in (("00-pipeline", "gate"), ("01-pr-rules", "pr-rules")):
        report = text[name].split("\n  report:\n")[1].split("\n\n")[0]
        assert f"context={check} " in report and f"needs.{check}.result == 'success'" in report
        assert "startsWith(github.ref_name, 'release-please--')" in report
    assert "      actions: write\n" in text["00-pipeline"] and "      actions: write\n" in text["08-release"]
    assert "TOKEN: ${{ secrets" not in text["08-release"]
    assert json.loads((ROOT / "release-please-config.json").read_text())["always-update"] is True
