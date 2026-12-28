#!/usr/bin/env bash
# Runs when a Claude session starts. Pulls the latest merged template, so the linked
# rules, guard and skills are current. Anything printed here is read by Claude.
set -uo pipefail

main() {
  local clone target before after skill
  clone=$(cd "$(dirname "$(readlink -f "$0")")/.." && pwd)
  target=${CLAUDE_CONFIG_DIR:-$HOME/.claude}
  before=$(git -C "$clone" rev-parse HEAD)
  if ! GIT_TERMINAL_PROMPT=0 timeout 10 git -C "$clone" pull --quiet --ff-only >/dev/null 2>&1; then
    echo "Could not update Stephen's rules from GitHub. Using the last copy. Tell him if this keeps happening."
    return 0
  fi
  after=$(git -C "$clone" rev-parse HEAD)
  [[ $before != "$after" ]] || return 0
  for skill in "$clone"/global/skills/*/; do
    [[ -e $target/skills/$(basename "$skill") ]] || ln -sfn "${skill%/}" "$target/skills/$(basename "$skill")"
  done
  if ! python3 "$clone/global/settings.py" "$target"; then
    echo "Stephen's permission rules did not update. Tell him."
  fi
  if ! git -C "$clone" diff --quiet "$before" "$after" -- .claude/how-stephen-works.md; then
    echo "Stephen's global rules just changed. This version replaces any earlier one in this session:"
    echo
    cat "$clone/.claude/how-stephen-works.md"
  fi
}
main
exit 0
