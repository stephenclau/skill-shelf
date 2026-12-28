#!/usr/bin/env bash
# Print what this repo contains, as GitHub Actions outputs.
set -euo pipefail
files=$(git ls-files)
langs=('{"language":"actions","build":"none"}')
has() { grep -qE "$1" <<< "$files"; }
has '\.py$' && langs+=('{"language":"python","build":"none"}')
has '\.(js|jsx|ts|tsx|mjs|cjs)$' && langs+=('{"language":"javascript-typescript","build":"none"}')
has '\.rs$' && langs+=('{"language":"rust","build":"none"}')
has '\.go$' && langs+=('{"language":"go","build":"autobuild"}')
echo "languages=[$(IFS=,; echo "${langs[*]}")]"
if has '^Dockerfile$'; then echo "image=true"; else echo "image=false"; fi
