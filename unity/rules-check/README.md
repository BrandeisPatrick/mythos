# Test the C# code without Unity

Run `npm run unity:test` with .NET 10 on PATH, or put the SDK in `unity/.tools/dotnet`. The first run downloads NUnit and the .NET Standard 2.1 reference pack. The runner compiles the same sources as Unity. Use `bash unity/rules-check/run.sh --where "class =~ Golden"` to check only the reference replays.

Run the Unity player as well to verify graphics, import settings and platform-specific behavior.
