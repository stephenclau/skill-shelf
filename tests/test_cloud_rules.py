import json
import os
import subprocess

import pytest
from test_guardrails import ROOT

HOOK = ROOT / ".claude/hooks/cloud-rules.sh"
RULES = ROOT / ".claude/how-stephen-works.md"


def run(tmp_path, latest, remote="true"):
    if latest is not None:
        (tmp_path / "rules.md").write_text(latest)
    env = {"PATH": os.environ["PATH"], "CLAUDE_CODE_REMOTE": remote, "RULES_URL": f"file://{tmp_path}/rules.md"}
    return subprocess.run([HOOK], env=env, check=True, capture_output=True, text=True).stdout


@pytest.mark.req("REQ-010")
def test_cloud_gets_latest_rules_or_the_copy(tmp_path):
    copy = RULES.read_text(encoding="utf-8")
    assert run(tmp_path, None) == copy
    assert run(tmp_path, "<html>error page</html>") == copy
    assert run(tmp_path, "# How Stephen Works\nnew\n") == "# How Stephen Works\nnew\n"
    assert run(tmp_path, "# How Stephen Works\nnew\n", remote="") == ""


@pytest.mark.req("REQ-010")
def test_rules_fit_what_claude_reads():
    assert len(RULES.read_text(encoding="utf-8")) < 9700, "Hook output is cut at 10,000 characters. Move detail into skills."
    hooks = json.loads((ROOT / ".claude/settings.json").read_text())["hooks"]["SessionStart"]
    assert hooks[0]["hooks"][0]["args"][0].endswith("/.claude/hooks/cloud-rules.sh")
