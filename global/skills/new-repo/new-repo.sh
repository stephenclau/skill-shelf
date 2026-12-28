#!/usr/bin/env bash
# Usage: new-repo.sh NAME --public|--private "One-line description"
# Create a repo from the template, reset what belongs to the template, push, and protect it.
set -euo pipefail

name=${1:-} visibility=${2:-} description=${3:-}
template=${TEMPLATE_URL:-https://github.com/stephenclau/claude-project-template}
base=${PROJECTS_DIR:-$HOME/projects}

fail() { echo "FAIL $*" >&2; exit 1; }
[[ $name =~ ^[a-z0-9][a-z0-9-]{0,62}$ ]] || fail "name must be lowercase letters, numbers and hyphens: '$name'"
[[ $visibility == --public || $visibility == --private ]] || fail "say --public or --private"
[[ -n $description && $description != *$'\n'* ]] || fail "add a one-line description"
for tool in git gh jq python3; do command -v "$tool" >/dev/null || fail "$tool is not installed"; done
gh auth status >/dev/null 2>&1 || fail "GitHub is not signed in. Run: gh auth login"

dest="$base/$name"
[[ ! -e $dest ]] || fail "$dest already exists"
owner=$(gh api user --jq .login)
if gh repo view "$owner/$name" >/dev/null 2>&1; then fail "$owner/$name already exists on GitHub"; fi

mkdir -p "$base"
git clone --quiet --depth 1 "$template" "$dest"
cd "$dest"
rm -rf .git global tests/test_global.py CHANGELOG.md
echo '{}' > .release-please-manifest.json
sed -i -E '/^\| REQ-(007|008|011) \|/d' docs/requirements.md
mv README.md docs/pipeline.md
NAME=$name DESCRIPTION=$description python3 - <<'PY'
import os
from datetime import date
from pathlib import Path

name, description = os.environ["NAME"], os.environ["DESCRIPTION"]
Path("README.md").write_text(
    f"# {name}\n\n{description}\n\nHow the pipeline, scans and releases work: [docs/pipeline.md](docs/pipeline.md)\n",
    encoding="utf-8",
)
for file, old, new in [
    ("CLAUDE.md", "CHANGE ME", name),
    ("CLAUDE.md", "what exists when this is done, and who it is for", f"not agreed yet. First description: {description}"),
    ("STATUS.md", "YYYY-MM-DD", date.today().isoformat()),
]:
    path = Path(file)
    text = path.read_text(encoding="utf-8")
    if old not in text:
        raise SystemExit(f"FAIL {file} no longer contains '{old}'")
    path.write_text(text.replace(old, new), encoding="utf-8")
PY
echo "ok   files ready in $dest"

git init --quiet --initial-branch=main
git config user.name >/dev/null || git config user.name "$(gh api user --jq '.name // .login')"
git config user.email >/dev/null \
  || git config user.email "$(gh api user --jq '"\(.id)+\(.login)@users.noreply.github.com"')"
git add --all
git commit --quiet -m "chore: start from project template" \
  -m "Begin with Stephen's rules, tests, scans and release setup already wired."
gh repo create "$owner/$name" "$visibility" --description "$description" --source . --push >/dev/null
echo "ok   repo created and pushed"

if ! scripts/setup-repo.sh; then
  echo "WARN the repo works, but some GitHub settings above were not applied"
fi
echo "DONE https://github.com/$owner/$name"
echo "     $dest"
