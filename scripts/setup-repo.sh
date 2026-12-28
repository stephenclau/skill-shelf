#!/usr/bin/env bash
# Run once per new repo, by Stephen, after the first push. Needs gh signed in as an admin.
# Safe to run again.
set -euo pipefail
repo=$(gh repo view --json nameWithOwner --jq .nameWithOwner)
echo "Setting up $repo"

# Squash only, with the PR title as the commit title. That title sets the version.
gh api -X PATCH "repos/$repo" \
  -F allow_squash_merge=true -F allow_merge_commit=false -F allow_rebase_merge=false \
  -f squash_merge_commit_title=PR_TITLE -f squash_merge_commit_message=PR_BODY \
  -F delete_branch_on_merge=true >/dev/null
echo "ok   squash merges use the PR title"

# Read-only by default. release-please also needs permission to open PRs.
gh api -X PUT "repos/$repo/actions/permissions/workflow" \
  -f default_workflow_permissions=read -F can_approve_pull_request_reviews=true >/dev/null
echo "ok   workflow permissions"

gh api -X PUT "repos/$repo/vulnerability-alerts" >/dev/null && echo "ok   Dependabot alerts" \
  || echo "WARN Dependabot alerts not enabled"

private=$(gh repo view --json isPrivate --jq .isPrivate)
default_rules=$(cat .github/rulesets/default-branch.json)
if [[ $private == false ]]; then
  # Public repos get free CodeQL, so block merges on serious findings too.
  default_rules=$(jq '.rules += [{type: "code_scanning", parameters: {code_scanning_tools: [
    {tool: "CodeQL", security_alerts_threshold: "high_or_higher", alerts_threshold: "errors"}]}}]' <<< "$default_rules")
  # Pages: POST creates the site, PUT updates one that already exists.
  if gh api -X POST "repos/$repo/pages" -f build_type=workflow >/dev/null 2>&1 \
    || gh api -X PUT "repos/$repo/pages" -f build_type=workflow >/dev/null; then
    echo "ok   GitHub Pages, built by the pipeline"
  else
    echo "WARN GitHub Pages not enabled"
  fi
else
  echo "skip GitHub Pages and CodeQL: private repo"
fi

# Create the ruleset, or update the one with the same name.
protect() {
  local label=$1 rules=$2 name id method=POST path="repos/$repo/rulesets"
  name=$(jq -r .name <<< "$rules")
  id=$(gh api "$path" --jq ".[] | select(.name==\"$name\") | .id" 2>/dev/null) || id=""
  if [[ "$id" =~ ^[0-9]+$ ]]; then method=PUT path="$path/$id"; fi
  if gh api -X "$method" "$path" --input - <<< "$rules" >/dev/null; then
    echo "ok   $label"
  else
    echo "FAIL $label: NOT protected."
    echo "     Private repos need a paid GitHub plan for this. Upgrade or make the repo public."
    exit 1
  fi
}
protect "default branch: no deletion, no force push, PRs and checks only" "$default_rules"
protect "work branches: no force push" "$(cat .github/rulesets/work-branches.json)"
protect "release tags: no deletion, no changes" "$(cat .github/rulesets/release-tags.json)"
