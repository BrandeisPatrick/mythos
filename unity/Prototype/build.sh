#!/bin/bash
# Builds the prototype: bash unity/Prototype/build.sh Mac|Web
cd "$(dirname "$0")"; v=$(sed -n 's/^m_EditorVersion: //p' ProjectSettings/ProjectVersion.txt); u="${UNITY:-/Applications/Unity/Hub/Editor/$v/Unity.app/Contents/MacOS/Unity}"; t=StandaloneOSX; [ "$1" = Web ] && t=WebGL; mkdir -p ../../build
# the game's resources are linked one by one; the island of the campaign (8 MB) stays out, no street shows it
g=Assets/Game/Resources; rm -rf "$g"; mkdir -p "$g"; for f in ../Mythos/Assets/Mythos/Resources/*; do n=$(basename "$f"); case "${n%.meta}" in LastShore.bytes|ShoreLight.bytes|ShoreProps.bytes|Townsfolk.bytes|Wayfarer.bytes) ;; *) ln -s "../../../../Mythos/Assets/Mythos/Resources/$n" "$g/$n";; esac; done
"$u" -batchmode -quit -job-worker-count 4 -projectPath "$PWD" -buildTarget $t -executeMethod Mythos.Prototype.Editor.Make.$1 -logFile "../../build/prototype-$1.log"; r=$?
[ "$1" = Web ] && [ $r = 0 ] && cp tools/web.html ../builds/Prototype/Web/index.html
grep -E "error CS|Shader error|PROTOTYPE BUILT|Build failed|BuildFailed" "../../build/prototype-$1.log" | sort -u | head -20; exit $r
