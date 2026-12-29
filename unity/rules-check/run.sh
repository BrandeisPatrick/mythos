#!/bin/bash
# Compiles the C# rules and runs their tests without Unity. Everything it needs stays in unity/.tools.
# All tests: unity/rules-check/run.sh     Some of them: unity/rules-check/run.sh --where "class =~ Golden"
cd "$(dirname "$0")/.." || exit 1
sdk="${DOTNET:-dotnet}"
if [[ -x .tools/dotnet/dotnet ]]; then sdk=.tools/dotnet/dotnet; fi
export DOTNET_CLI_HOME="$PWD/.tools/home" NUGET_PACKAGES="$PWD/.tools/nuget" DOTNET_CLI_TELEMETRY_OPTOUT=1 DOTNET_NOLOGO=1
"$sdk" build rules-check/tests -c Release -v quiet || exit 1
exec "$sdk" rules-check/tests/bin/Release/net10.0/Mythos.Rules.Tests.dll --noresult "$@"
