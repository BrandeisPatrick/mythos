#!/bin/bash
# Builds the prototype: bash unity/Prototype/build.sh Mac|Web
cd "$(dirname "$0")"; v=$(sed -n 's/^m_EditorVersion: //p' ProjectSettings/ProjectVersion.txt); u="${UNITY:-/Applications/Unity/Hub/Editor/$v/Unity.app/Contents/MacOS/Unity}"; t=StandaloneOSX; [ "$1" = Web ] && t=WebGL; mkdir -p ../../build
python3 tools/links.py || exit 1
"$u" -batchmode -quit -job-worker-count 4 -projectPath "$PWD" -buildTarget $t -executeMethod Mythos.Prototype.Editor.Make.$1 -logFile "../../build/prototype-$1.log"; r=$?
[ "$1" = Web ] && [ $r = 0 ] && { cp tools/web.html ../builds/Prototype/Web/index.html; cp ../../game/sound.js ../builds/Prototype/Web/; mkdir -p ../builds/Prototype/Web/assets; cp -R ../../assets/sound ../builds/Prototype/Web/assets/; }
grep -E "error CS|Shader error|PROTOTYPE BUILT|Build failed|BuildFailed" "../../build/prototype-$1.log" | sort -u | head -20; exit $r
