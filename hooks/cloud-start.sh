#!/usr/bin/env bash
# Usage: cloud-start.sh rules|template, with the hook's JSON on stdin.
# A new Claude project starts with no repos, but Stephen's account plugins still load in it.
# So this plugin brings in the latest rules and template from GitHub. Claude reads what this
# prints. Each part has its own hook, because the limit is 10,000 characters for each one.
# On a machine it does nothing: the template's install handles that.
set -uo pipefail
[[ ${CLAUDE_CODE_REMOTE:-} == true ]] || exit 0
part=${1:-}
raw=${TEMPLATE_RAW:-https://raw.githubusercontent.com/stephenclau/claude-project-template/main}
input=$(cat)

fetch() { curl -fsSL --max-time 8 "$raw/$1" 2>/dev/null; }

case $part in
  rules)
    text=$(fetch .claude/how-stephen-works.md)
    [[ $text == "# How Stephen Works"* ]] || text="Stephen's global rules could not be loaded from $raw/.claude/how-stephen-works.md. Try to read that file before you start, and tell him if you can't."
    ;;
  template)
    rule=$(fetch CLAUDE.md | awk '/^## /{on = /^## Skills:/} on')
    [[ -n $rule ]] || rule="The fixed skill rule could not be loaded. Read the Skills section of $raw/CLAUDE.md before you choose any skill."
    text="# Stephen's project template

This applies in every project, even when neither claude-project-template nor skill-shelf is one of its repos. Don't ask Stephen to add them to the project.

When Stephen asks for a new repo, or agreed work needs one, read $raw/global/skills/new-repo/SKILL.md and follow its cloud steps.

$rule"
    ;;
  *) echo "Usage: cloud-start.sh rules|template" >&2; exit 1 ;;
esac

# A thread resumes many times. Say it again only if it changed or the context was cleared.
IFS=$'\t' read -r session source < <(jq -r '[.session_id // "none", .source // "startup"] | @tsv' <<<"$input" 2>/dev/null)
seen=${CLAUDE_PLUGIN_DATA:-${TMPDIR:-/tmp}}/cloud-start-${session//[^A-Za-z0-9-]/}-$part
now=$(cksum <<<"$text")
[[ $source == resume && $(cat "$seen" 2>/dev/null) == "$now" ]] && exit 0
mkdir -p "$(dirname "$seen")" && echo "$now" > "$seen"
echo "$text"
