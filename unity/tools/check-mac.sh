#!/bin/bash
# Repair Unity's ad hoc signatures after it trims libraries for Apple silicon.
set -euo pipefail
cd "$(dirname "$0")/../.."
app=${1:-unity/builds/Mac/Mythos.app}
if ! codesign --verify --deep --strict "$app" 2>/dev/null; then
  desc=$(codesign -dv "$app" 2>&1)
  [[ "$desc" == *"Signature=adhoc"* ]] || { echo "Check the existing distribution signature on $app"; exit 1; }
  for lib in "$app"/Contents/Frameworks/*.dylib "$app"/Contents/PlugIns/*.bundle; do
    codesign --verify --strict "$lib" 2>/dev/null || codesign --force --timestamp=none --sign - "$lib"
  done
  codesign --force --timestamp=none --sign - "$app"
fi
codesign --verify --deep --strict --verbose=1 "$app"
