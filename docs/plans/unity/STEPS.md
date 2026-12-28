# Unity on the Mac: your steps · 28 December 2026

Only you can do these: they install programs, open an account or accept terms. The session on your Mac does the rest. Times assume a line of 100 Mbit/s.

## Now

| | Do this | You will see | Size and time |
|---|---|---|---|
| 1 | Apple menu > About This Mac: note the macOS version. macOS 14 or newer is enough to begin. For the iPhone later you need **macOS 26.6 or newer**: if yours is older, update it now under System Settings > General > Software Update. Keep 60 GB free | the version number | 1 minute, an update up to an hour |
| 2 | Open [unity.com/download](https://unity.com/download). Create a Unity account or sign in when the page asks. Read the terms and decide whether you accept them | your account | 5 minutes |
| 3 | Download **Unity Hub** for Apple silicon, install and open it, sign in | a small Unity window with your initials | 40 MB, 3 minutes |
| 4 | Signing in normally gives you the free **Personal** licence. If not: Settings > Licenses > Add license > Personal | "Personal" under Licenses | 1 minute |
| 5 | Installs > Install Editor > **6000.7.1f1**, for Apple silicon | a list of extras to tick | – |
| 6 | Tick **iOS Build Support** and **Mac Build Support (IL2CPP)**. Leave the rest empty. Install | a progress bar, then the version in the list | 6.8 GB to load, 16 GB on disk, 10 minutes to load and some more to install |
| 7 | Open Terminal and type `unity --version`. The Hub normally brings this tool along. If the answer is "command not found", paste `curl -fsSL https://unity.com/install.sh \| UNITY_CLI_SKIP_SETUP=1 bash` and open a new window. That is [Unity's own installer](https://docs.unity.com/en-us/unity-cli/unity-cli); the part in capitals only keeps it from changing the settings of AI tools. Then type `unity auth login` | a version number, then the browser opens for sign-in | 3 minutes |
| 8 | Tell the session on your Mac: "Unity is ready" | it checks the installation and starts | – |

## Before the first test on an iPhone, and for the final Mac app

| | Do this | You will see | Size and time |
|---|---|---|---|
| 9 | Install **Xcode** from the App Store (27.3 in December 2026, needs macOS 26.6), open it once, read and accept its terms | Xcode asks which platforms you want: tick iOS | 3.2 GB for Xcode, more for iOS, 20–40 minutes |
| 10 | Xcode > Settings > Accounts: add your Apple ID | your name in the list | 2 minutes |
| 11 | Connect the iPhone by cable and tap Trust. Turn on Developer Mode when the phone asks | the phone's name in Xcode | 5 minutes and one restart of the phone |

## What you decide

- **Unity's terms.** The free licence is allowed up to $200,000 in twelve months. If you work alone and for yourself, only money made with Unity counts. If you work for a client, the client's money counts. Above that, a paid licence costs from $2,310 a year.
- **An agent using Unity.** The terms allow it through the command line tool from step 7. You are responsible for what it does with your account. Do not give anyone your password. You sign in yourself.
- **Apple.** Trying the game on your own iPhone needs only your Apple ID. The app then has to be installed again after about a week. The paid membership ($99 a year) is needed only for testers and the store. Not now.
- **If the Hub no longer offers 6000.7.1f1:** take the newest version that begins with 6000.7 and is marked LTS, and tell the session the number.

*Checked on the pages of Unity and Apple on 28 December 2026: version, sizes, the command, the terms, which macOS is needed. Not checked: the exact words in the windows, because nothing was installed here.*
