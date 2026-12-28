#!/usr/bin/env bash
# Install Stephen's global setup for Claude Code on this machine. Run once. Safe to repeat.
# Links his rules, the delete guard and the skills to one clone of the template, which
# updates itself from GitHub at the start of every session.
set -euo pipefail
target=${CLAUDE_CONFIG_DIR:-$HOME/.claude}
clone=$HOME/.local/share/claude-project-template
template=${TEMPLATE_URL:-https://github.com/stephenclau/claude-project-template}

missing=()
for tool in git gh jq python3; do command -v "$tool" >/dev/null || missing+=("$tool"); done
python3 -c 'import ensurepip' 2>/dev/null || missing+=(python3-venv)
if ((${#missing[@]})); then
  echo "Install these first: sudo apt install -y ${missing[*]}"
  exit 1
fi
if ! gh auth status >/dev/null 2>&1; then
  echo "Sign in to GitHub first: gh auth login --hostname github.com --git-protocol https --web"
  exit 1
fi

if [[ -d $clone/.git ]]; then
  git -C "$clone" pull --quiet --ff-only
else
  mkdir -p "$(dirname "$clone")"
  git clone --quiet "$template" "$clone"
fi

# Replace a file or folder with a link, keeping the first original as a backup.
link() {
  local source=$1 path=$2 backup
  backup=$target/backup/$(basename "$path")
  if [[ -e $path && ! -L $path ]]; then
    mkdir -p "$target/backup"
    if [[ -e $backup ]]; then backup=$backup.$(date +%s); fi
    mv "$path" "$backup"
  fi
  ln -sfn "$source" "$path"
}
mkdir -p "$target/hooks" "$target/skills" "$HOME/projects"
link "$clone/.claude/how-stephen-works.md" "$target/CLAUDE.md"
link "$clone/.claude/hooks/guard.py" "$target/hooks/guard.py"
for skill in "$clone"/global/skills/*/; do
  link "${skill%/}" "$target/skills/$(basename "$skill")"
done
if [[ -f $target/settings.json && ! -e $target/backup/settings.json ]]; then
  mkdir -p "$target/backup"
  cp "$target/settings.json" "$target/backup/settings.json"
fi
python3 "$clone/global/settings.py" "$target"

echo "ok   rules, delete guard and skills are linked to the template"
echo "ok   they update from GitHub whenever a Claude session starts"
echo "ok   new projects go in $HOME/projects"
echo "Start a new Claude session in that folder and say: spin up a new repo for ..."
