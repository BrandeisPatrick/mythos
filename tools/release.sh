#!/bin/bash
# Publish the tested revision and its matching Unity players.
set -euo pipefail
cd "$(dirname "$0")/.."
head=$(git rev-parse HEAD)
tag=game-${head:0:12}
[[ "$(cat build/chain/result)" == "$head GREEN" && -z "$(git status --porcelain)" ]] ||
  { echo "Commit changes and run npm run check first."; exit 1; }
[[ "$(git ls-remote --exit-code origin refs/heads/main | cut -f1)" == "$head" ]] ||
  { echo "Push this tested commit to main first."; exit 1; }
cd build/release
[[ "$(cat revision.txt)" == "$head" ]] || { echo "Package these players on the tested commit."; exit 1; }
shasum -a 256 -c SHA256SUMS
if ! gh release view "$tag" >/dev/null 2>&1; then
  gh release create "$tag" --target "$head" --title "Mythos · ${head:0:12}" \
    --notes-file notes.md Mythos-*.zip SHA256SUMS
fi
gh workflow run pages.yml --ref main -f revision="$head" \
  -f player="$(shasum -a 256 Mythos-Web.zip | cut -d' ' -f1)" \
  -f windows="$(shasum -a 256 Mythos-Windows.zip | cut -d' ' -f1)"
