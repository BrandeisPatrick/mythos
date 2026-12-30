#!/bin/bash
# bash tools/online.sh [revision] [--site staged-folder] [--all]
set -euo pipefail
cd "$(dirname "$0")/.."
ref=HEAD
site=
full=
if [[ $# -gt 0 && $1 != --* ]]; then ref=$1; shift; fi
while (($#)); do
  case $1 in
    --site) site=${2:?Specify the staged Pages directory}; shift 2 ;;
    --all) full=--all; shift ;;
    *) echo "Unexpected option $1"; exit 1 ;;
  esac
done
revision=$(git rev-parse --verify "$ref^{commit}")
[[ "$revision" == "$(git rev-parse HEAD)" ]] || { echo "Check out the release to verify its files."; exit 1; }
[[ "$revision" == "$(cat build/release/revision.txt)" ]] || { echo "Package this revision first."; exit 1; }
if [[ -z $site ]]; then
  site=$(mktemp -d build/online.XXXXXX)
  echo "Staging in $site. Reuse it with --site $site"
  bash unity/tools/package.sh --pages "$site"
fi
[[ "$revision" == "$(cat "$site/revision.txt")" ]] || { echo "Wrong staged revision."; exit 1; }
node tools/website-api.mjs "$site" ${full:+"$full"}
