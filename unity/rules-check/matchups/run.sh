#!/bin/bash
# Run from the repository root so result paths remain stable.
set -euo pipefail
cd "$(dirname "$0")/../../.."
sdk="${DOTNET:-dotnet}"
if [[ -x unity/.tools/dotnet/dotnet ]]; then sdk=unity/.tools/dotnet/dotnet; fi
export DOTNET_CLI_HOME="$PWD/unity/.tools/home" NUGET_PACKAGES="$PWD/unity/.tools/nuget"
export DOTNET_NOLOGO=1 DOTNET_CLI_TELEMETRY_OPTOUT=1 DOTNET_PROCESSOR_COUNT=1
"$sdk" build unity/rules-check/matchups -c Release --disable-build-servers -m:1 -p:UseSharedCompilation=false -v:q >&2
exec "$sdk" unity/rules-check/matchups/bin/Release/net10.0/Mythos.Matchups.dll "$@"
