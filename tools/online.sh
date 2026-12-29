#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
revision=$(git rev-parse "${1:-HEAD}")
[[ "$revision" == "$(git rev-parse HEAD)" ]] || { echo "Check out the release to verify its files."; exit 1; }
node tools/site.mjs
node tools/website-api.mjs "${2:-}"
