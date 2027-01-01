#!/bin/bash
# Pictures from the Mac player without a window: shots.sh "park:s=20,yaw=10;gate:film=120" out_dir      SIZE=812x375 for a phone
"$(cd "$(dirname "$0")/../builds/Prototype/Mac" && pwd)/Mythos Prototype.app/Contents/MacOS/Mythos Prototype" -batchmode -logFile "$2.log" -shots "$1" "$2" > /dev/null 2>&1; grep -E "Exception|Error|MISSING|OPEN|DONE|FILM|  at " "$2.log" | grep -viE "^Shader|memorysetup|UnityMemory" | head -${LINES_:-16}
