#!/usr/bin/env bash
# Cloud sessions can't see the home folder, so give them Stephen's latest rules here.
# Claude reads what this prints, up to 10,000 characters. On his machine it does nothing.
set -uo pipefail
[[ ${CLAUDE_CODE_REMOTE:-} == true ]] || exit 0
url=${RULES_URL:-https://raw.githubusercontent.com/stephenclau/claude-project-template/main/.claude/how-stephen-works.md}
if rules=$(curl -fsSL --max-time 8 "$url" 2>/dev/null) && [[ $rules == "# How Stephen Works"* ]]; then
  echo "$rules"
else
  cat "$(dirname "$0")/../how-stephen-works.md"
fi
