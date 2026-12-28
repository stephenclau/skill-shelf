import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).parents[1]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / ".claude/hooks")]


@pytest.fixture(autouse=True)
def _record_requirement(request, record_property):
    for marker in request.node.iter_markers("req"):
        for req in marker.args:
            record_property("req", req)
