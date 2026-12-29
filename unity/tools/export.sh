#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../.."
out=build/unity
node unity/tools/export-data.mjs --check
node unity/tools/golden.mjs --check
node tools/unity.mjs "out=$out"
node tools/unity.mjs check "out=$out"
node unity/tools/pack.mjs
