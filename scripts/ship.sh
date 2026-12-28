#!/usr/bin/env bash
# Usage: ship.sh image.tar 1.4.2 registry/name [registry/name ...]
# Push one saved image everywhere, without rebuilding, and prove every copy is identical.
set -euo pipefail
archive=$1 version=$2
shift 2
source="docker://$1:$version"
skopeo copy --quiet "docker-archive:$archive" "$source"
digest=$(skopeo inspect --format '{{.Digest}}' "$source")
echo "Shipped version $version, digest \`$digest\`"
for target in "$@"; do
  for tag in "$version" "${version%.*}" latest; do
    skopeo copy --quiet --preserve-digests "$source" "docker://$target:$tag"
    [[ $(skopeo inspect --format '{{.Digest}}' "docker://$target:$tag") == "$digest" ]]
    echo "- $target:$tag"
  done
done
