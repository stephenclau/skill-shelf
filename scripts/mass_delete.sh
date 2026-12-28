#!/usr/bin/env bash
# Fail if a branch deletes more than a quarter of the files on its base (and over 5).
# Stephen can allow a real rewrite by adding the approved-rewrite label to the PR.
set -euo pipefail
base=$(git merge-base "$1" HEAD)
total=$(git ls-tree -r --name-only "$base" | wc -l)
deleted=$(git diff --diff-filter=D --find-renames --name-only "$base" HEAD | wc -l)
echo "Deletes $deleted of $total files"
if (( deleted > 5 && deleted * 4 > total )); then
  echo "Too many deletions. Explain why in the PR, then Stephen adds the approved-rewrite label."
  exit 1
fi
