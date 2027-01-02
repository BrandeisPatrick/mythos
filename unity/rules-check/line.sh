#!/bin/bash
# Two players over the local relay, without Unity: unity/rules-check/line.sh   (about two minutes: one test waits for a whole minute of silence)
cd "$(dirname "$0")/.." || exit 1
sdk="${DOTNET:-dotnet}"
if [[ -x .tools/dotnet/dotnet ]]; then sdk=.tools/dotnet/dotnet; fi
export DOTNET_CLI_HOME="$PWD/.tools/home" NUGET_PACKAGES="$PWD/.tools/nuget" DOTNET_CLI_TELEMETRY_OPTOUT=1 DOTNET_NOLOGO=1
"$sdk" build rules-check/line -c Release -v quiet || exit 1
port="${PORT:-8797}"
node ../server/room/local.mjs --port "$port" --test & relay=$!
trap 'kill $relay' EXIT
sleep 1
"$sdk" rules-check/line/bin/Release/net10.0/Line.dll "$port" "$@"
