#!/usr/bin/env bash
# Ask Claude to pick skills for each sample plan in evals/ and score the answers.
# Uses your signed-in Claude account, so it costs usage. Run it after changing a card or the picker.
#   scripts/eval.sh                     every plan, once each
#   scripts/eval.sh --runs 3            three times each, to see how steady it is
#   scripts/eval.sh --case recipes      one plan
set -euo pipefail
cd "$(dirname "$0")/.."
root=$(pwd)
runs=(--runs 1)
for arg in "$@"; do [[ $arg == --runs ]] && runs=(); done
exec claude plugin eval . --trust-plugin --ablation none --no-publish \
  --allow-tools "Read(/$root/shelf/**)" "${runs[@]}" "$@"
