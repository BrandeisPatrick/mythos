# The game in Safari's engine, on Linux

WebKitGTK is a relative of Safari: the same engine for pages, styles and scripts, another one for graphics, sound and video. What fails here very likely fails on an iPhone. **What passes here is not proven on an iPhone.**

```
apt-get install -y --no-install-recommends webkit2gtk-driver gir1.2-webkit2-4.1 python3-gi gstreamer1.0-plugins-good gstreamer1.0-libav xvfb ffmpeg
node tools/webkit/look.mjs                       # pages, table and a whole duel, beside Chromium: pictures in build/webkit
node tools/webkit/look.mjs size=382x580 only=pages chrome=0
python3 tools/webkit/beside.py build/webkit 844x390_middle out.png      # WebKit, Chromium, the difference
node tools/home.mjs engine=webkit part=main      # the version on the Home Screen, once it is in
```

Tried with Ubuntu 24.04 and WebKitGTK 2.52.6. `PYTHON` names another Python when `python3-gi` belongs to it.

| File | What it does |
|---|---|
| `window.py` | one window without a frame, led line by line: open, run, tap or draw with the finger, size |
| `webkit.mjs` | the words for a robot. Each window has a screen of its own. `like()` speaks the way `tools/home.mjs` does |
| `look.mjs` | the robot. The match-up tile and the drawn shadows are checks for faults that were really there |
| `beside.py` | lays the pictures beside each other |

**What it cannot show:** speed, heat and memory of a phone, a real finger, the edges at the camera, the bars of Safari, Apple's own decoder for sound and video, sound after a call, full screen, sharing, a duel with a friend (this build has no WebRTC), Apple's graphics driver. All is drawn without a graphics card, so a table takes a second or more for a picture: wait for a state, never for a time. The small dark signs beside a key are the tooltips of the desktop.
