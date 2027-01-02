using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;
using UnityEngine.Video;

namespace Mythos.Prototype
{
    /// <summary>Everything drawn on the glass: the world map, the way through a place, heroes, units and summons. Signs instead of words wherever a sign will do.</summary>
    public partial class Boot
    {
        public class House { public char Id; public string Name, Hero, Call; public Vector2 On; public Color Main, Accent, Deep, Ink; public string[] Units, Decks; }
        static Color H(string h) { ColorUtility.TryParseHtmlString(h, out var c); return c; }
        public static readonly House[] Houses =
        {
            new House { Id = 'F', Decks = new[] { "Racer", "Starship" }, Name = "Freedom", Hero = "The Racer", Call = "The speed gate", On = new Vector2(.19f, .33f), Main = H("#f4fbf9"), Accent = H("#35e0ae"), Deep = H("#0f5a5e"), Ink = H("#0d3038"), Units = new[] { "kohakura", "torquebull", "dawnkeel", "kartouche", "behemotor", "sarakappa" } },
            new House { Id = 'D', Decks = new[] { "Dragon", "Topology" }, Name = "Dominance", Hero = "The Ruler", Call = "The ring of strings", On = new Vector2(.50f, .36f), Main = H("#f3e7cd"), Accent = H("#d9a33a"), Deep = H("#3a1f63"), Ink = H("#2a1838"), Units = new[] { "ashkarion", "kindrake", "cindermaw", "torteron", "macarella", "crostaceus" } },
            new House { Id = 'X', Decks = new[] { "Bird", "Trooper" }, Name = "Resistance", Hero = "The Night Crow", Call = "Break the chains", On = new Vector2(.86f, .29f), Main = H("#17121f"), Accent = H("#8a4be0"), Deep = H("#0a0710"), Ink = H("#f0eaf8"), Units = new[] { "kondorath", "alcyrix", "rondivane", "bastigon", "skirrow", "arcwright" } },
            new House { Id = 'R', Decks = new[] { "Garden", "Magician" }, Name = "Sacred", Hero = "The Sky Priest", Call = "The door of light", On = new Vector2(.50f, .78f), Main = H("#dff0ff"), Accent = H("#e0b04a"), Deep = H("#2f78c8"), Ink = H("#123a66"), Units = new[] { "khepharon", "sylvagrand", "selkarth", "akridos", "drakhavn", "hrafnor" } },
        };
        static House Of(char c) => Array.Find(Houses, h => h.Id == c);
        static readonly Dictionary<string, string> Called = new Dictionary<string, string>();
        Canvas canvas; RectTransform root, page, wipe; float unit = 1; Vector2 size; Action again; char chosen = 'D'; Texture2D mapPic; readonly Dictionary<string, Texture2D> thumbs = new Dictionary<string, Texture2D>(); Action<float> live; string screen = ""; bool kit;
        float Wd => size.x; float Hg => size.y; bool Tall => size.y > size.x; static readonly Vector2 C0 = new Vector2(.5f, .5f), TL = new Vector2(0, 1), TR = Vector2.one, BL = Vector2.zero, BR = new Vector2(1, 0), BC = new Vector2(.5f, 0), TC = new Vector2(.5f, 1), ML = new Vector2(0, .5f), MR = new Vector2(1, .5f);

        void Screens()
        {
            var g = new GameObject("Glass canvas", typeof(Canvas), typeof(GraphicRaycaster)) { layer = 5 }; canvas = g.GetComponent<Canvas>(); canvas.renderMode = RenderMode.ScreenSpaceCamera; canvas.worldCamera = Glass; canvas.planeDistance = 10; new GameObject("Events", typeof(EventSystem), typeof(StandaloneInputModule)); Measure();
        }
        /// <summary>A screen is 720 units high; on a phone only 600, so that everything is larger for the finger.</summary>
        bool Measure() { int w = Glass.pixelWidth, h = Glass.pixelHeight; bool small = Mathf.Min(w, h) < 500 || Application.isMobilePlatform && Screen.dpi > 1 && Mathf.Min(w, h) / Screen.dpi < 3.4f; float u = w >= h ? Mathf.Min(h / (small ? 600f : 720f), w / 950f) : w / 720f; var s = new Vector2(w / u, h / u); if (Mathf.Abs(u - unit) < .001f && (s - size).sqrMagnitude < 1 && size.x > 0) return false; unit = u; size = s; canvas.scaleFactor = u; Ui.Pixel = 1 / u; Edges(); return true; }
        IEnumerator Home() { yield return Kit(); var u = Application.absoluteURL ?? ""; foreach (var p in Places.All) if (u.Contains("place=" + p.Name)) { yield return Enter(p.Name); yield return Uncover(); yield break; } yield return Lift(HomePage()); }
        static string HomeOf(char c) => c == 'F' ? "street" : c == 'D' ? "curtain" : c == 'X' ? "camp" : "isle";
        IEnumerator Kit()
        {
            if (kit) yield break; Ui.Types(); Rest(); root = Ui.Fill(canvas.transform, "Root"); wipe = Ui.Fill(canvas.transform, "Wipe"); page = Ui.Fill(root, "start"); Ui.Sheet(Ui.Fill(page, "bg"), Ui.Paper); yield return Files.Picture("ui/i_brand.png", false, t => { var g = Ui.Box(page, "sign", C0, new Vector2(0, 70), Vector2.one * 120); var p = Ui.Sheet(g, Ui.Gold); p.Set(t); }, true); Ui.Word(Ui.Box(page, "name", C0, new Vector2(0, -36), new Vector2(600, 90)), "MYTHOS", 72, Ui.Ink, Ui.Fine, TextAnchor.MiddleCenter); var tell = Ui.Line(page, C0, new Vector2(0, -110), 300, Ui.Gold);
            yield return Ui.Ready(t => tell(t * .5f)); yield return Files.Picture("ui/map.jpg", false, t => mapPic = t, true); int n = 0; foreach (var p in Places.All) { var k = p.Name; yield return Files.Picture("ui/th_" + k + ".jpg", false, t => thumbs[k] = t, true); tell(.5f + .3f * ++n / Places.All.Length); } foreach (var h in Houses) { var k = "film_" + h.Id; yield return Files.Picture("ui/" + k + ".jpg", false, t => thumbs[k] = t, true); } yield return Wake(); tell(1); Touchable.Click = () => { if (game && station == null) game.Cue("tap"); }; var mine = LandOf(Mine); deckOf[mine.Id] = Array.IndexOf(mine.Decks, Mine); kit = true;
        }
        void Turn(string name, Action build) { live = null; back = null; Keys.Forget(); if (name != "game") Return(); if (page) Destroy(page.gameObject); page = Ui.Fill(root, name); screen = name; again = () => Turn(name, build); build(); }

        // ---- between two screens: a white sheet runs over the picture, its edge in the colour of the land
        IEnumerator Cover(Color a, Color b)
        {
            Busy = true; foreach (Transform t in wipe) Destroy(t.gameObject); float lean = Hg * .25f, wide = Wd + lean * 2 + 60; var r = Ui.Box(wipe, "sheet", ML, Vector2.zero, new Vector2(wide, Hg + 4)); Ui.Sheet(Ui.Box(r, "edge", ML, new Vector2(-22, 0), new Vector2(wide + 44, Hg + 4)), b, .25f); Ui.Sheet(Ui.Fill(r, "plate"), Ui.Paper, .25f).raycastTarget = true;
            for (float t = 0; t < 1; t += Mathf.Min(Time.unscaledDeltaTime, .034f) / .34f) { r.anchoredPosition = new Vector2(-(wide + 30) * (1 - Ease(t)) - (lean + 30) * Ease(t), 0); yield return null; } r.anchoredPosition = new Vector2(-lean - 30, 0); yield return null;
        }
        IEnumerator Uncover() { RectTransform r = null; foreach (Transform t in wipe) r = (RectTransform)t; if (r) { float from = r.anchoredPosition.x; for (float t = 0; t < 1; t += Mathf.Min(Time.unscaledDeltaTime, .034f) / .34f) { r.anchoredPosition = new Vector2(Mathf.Lerp(from, Wd + 30, Ease(t)), 0); yield return null; } if (r) Destroy(r.gameObject); } Busy = false; }
        /// <summary>The first page comes out of the white.</summary>
        IEnumerator Lift(IEnumerator to) { var r = Ui.Fill(wipe, "light"); var p = Ui.Sheet(r, new Color(1, 1, 1, 0)); for (float t = 0; t < 1; t += Mathf.Min(Time.unscaledDeltaTime, .034f) / .2f) { if (!p) break; p.color = new Color(Ui.Paper.r, Ui.Paper.g, Ui.Paper.b, t); yield return null; } if (p) p.color = Ui.Paper; yield return to; for (float t = 0; t < 1; t += Mathf.Min(Time.unscaledDeltaTime, .034f) / .5f) { if (!p) yield break; p.color = new Color(Ui.Paper.r, Ui.Paper.g, Ui.Paper.b, 1 - Ease(t)); yield return null; } Destroy(r.gameObject); }
        static float Ease(float t) { t = Mathf.Clamp01(t); return t * t * (3 - 2 * t); }
        void Go(Func<IEnumerator> to, House h) { if (!Busy) StartCoroutine(Going(to, h)); }
        IEnumerator Going(Func<IEnumerator> to, House h) { yield return Cover(Ui.Paper, h != null ? h.Accent : Ui.Gold); Empty(); yield return to(); yield return null; yield return Uncover(); }
        void Empty() { Close(); if (stage) { Destroy(stage); stage = null; } if (film0) { Destroy(film0.gameObject); film0 = null; } Touch.Fade = 0; }
        public void Blink() => StartCoroutine(Blinks()); IEnumerator Blinks() { for (float t = 1; t > 0; t -= Time.deltaTime * 2.2f) { Touch.Fade = t; yield return null; } Touch.Fade = 0; }
        void Bar(House h) // the other rooms, always in the same corner
        {
            float s = 62, x = -24 - edge.z; foreach (var (sign, to) in new (string, Func<IEnumerator>)[] { ("home", HomePage), ("summon", Summons), ("units", () => Units(chosen, 0)), ("map", Map) }) { if (sign == screen) continue; var f = to; Ui.Round(page, sign, TR, new Vector2(x, -18 - edge.w), s, () => Go(f, h)); x -= s + 14; }
        }

        // ---- the world map
        IEnumerator Map() { Turn("map", () => MapPage('\0')); yield break; }
        void MapPage(char open)
        {
            Touch.Mood = new Mood { Bloom = 0, Vig = 0, Sat = 1, Gain = Vector3.one, Gamma = Vector3.one }; var hold = Ui.Fill(page, "map"); var pic = Ui.Sheet(hold, Color.white); pic.Set(mapPic); pic.raycastTarget = true; float a = mapPic.width / (float)mapPic.height; var lands = new Dictionary<char, RectTransform>(); RectTransform cards = null; char now = '\0'; float zoom = 1, want = 1; Vector2 at = C0, goal = C0; RectTransform back = null, bar = null;
            Vector2 Spot(Vector2 on) { float w = 1, h = 1, b = Wd / Hg; if (a > b) w = b / a; else h = a / b; w /= pic.Zoom; h /= pic.Zoom; float u0 = Mathf.Clamp(pic.At.x - w / 2, 0, 1 - w), v0 = Mathf.Clamp(pic.At.y - h / 2, 0, 1 - h); return new Vector2((on.x - u0) / w * Wd, (on.y - v0) / h * Hg); }
            void Pick(char c)
            {
                now = c; if (cards) Destroy(cards.gameObject); cards = null; want = c == 0 ? 1 : c == 'D' ? 1.35f : 1.75f; if (c == 0) { goal = C0; back.gameObject.SetActive(false); bar.gameObject.SetActive(true); return; }
                chosen = c; var h = Of(c); goal = h.On + new Vector2(0, c == 'R' ? 0 : -.10f); back.gameObject.SetActive(true); bar.gameObject.SetActive(false); var here = Array.FindAll(Places.All, p => p.Land == c); int n = here.Length; float w = Tall ? Mathf.Min(300, (Wd - 60) / Mathf.Min(2, n)) : Mathf.Min(272, (Wd - 80) / n), q = w * .56f; cards = Ui.Box(page, "cards", BC, Vector2.zero, new Vector2(Wd, q)); int per = Tall ? 2 : n;
                for (int i = 0; i < n; i++) { var pl = here[i]; int col = i % per, row = (n - 1) / per - i / per, rn = Mathf.Min(per, n - i / per * per); var r = Ui.Box(cards, pl.Name, BC, new Vector2((col - (rn - 1) / 2f) * (w - 6), 26 + row * (q + 16)), new Vector2(w, q)); Ui.Sheet(Ui.Box(r, "edge", C0, new Vector2(5, -5), new Vector2(w, q)), h.Accent, .18f); var s = Ui.Sheet(Ui.Box(r, "picture", C0, Vector2.zero, new Vector2(w, q)), Color.white, .18f); s.Set(thumbs.TryGetValue(pl.Name, out var t) ? t : null); var foot = Ui.Box(r, "foot", BL, Vector2.zero, new Vector2(w - q * .13f, 38)); Ui.Sheet(foot, new Color(.04f, .02f, .07f, .82f), .18f); Ui.Word(Ui.Box(r, "name", BL, new Vector2(18, 4), new Vector2(w, 30)), pl.Title, 21, Color.white); Ui.Tap(s, () => Go(() => Enter(pl.Name), h)); }
                StartCoroutine(Rise(cards));
            }
            Ui.Tap(pic, () => { if (now != 0) { Pick('\0'); return; } RectTransformUtility.ScreenPointToLocalPointInRectangle(page, Input.mousePosition, Glass, out var hit0); hit0 += size / 2; House best = null; float near = 1e9f; foreach (var q in Houses) { var v = Spot(q.On) - hit0; v.y *= 1.5f; if (v.sqrMagnitude < near) { near = v.sqrMagnitude; best = q; } } Pick(best.Id); }, 0);
            foreach (var h in Houses)
            {
                var hh = h; var r = Ui.Box(page, h.Name, BL, Vector2.zero, new Vector2(230, 74)); r.pivot = C0; var g = Ui.Box(r, "touch", C0, Vector2.zero, new Vector2(250, 92)); var hit = g.gameObject.AddComponent<Plate>(); hit.color = Color.clear; var o = Ui.Box(r, "plate", C0, new Vector2(14, 0), new Vector2(204, 50)); Ui.Sheet(o, new Color(h.Deep.r, h.Deep.g, h.Deep.b, .88f), .22f); var ln = Ui.Box(r, "line", C0, new Vector2(8, -28), new Vector2(190, 4)); Ui.Sheet(ln, h.Accent, .22f); var d = Ui.Box(r, "disc", ML, new Vector2(-4, 0), new Vector2(70, 70)); Ui.Sheet(d, h.Accent, 0, 70); Ui.Sheet(Ui.Box(d, "in", C0, Vector2.zero, new Vector2(62, 62)), h.Deep, 0, 62); Ui.Sign(Ui.Box(d, "sign", C0, Vector2.zero, new Vector2(46, 46)), h.Id.ToString(), Color.white); Ui.Word(Ui.Box(r, "name", ML, new Vector2(74, 1), new Vector2(150, 50)), h.Name, 27, Color.white, true); Ui.Tap(hit, () => { if (now == 0) Pick(hh.Id); else Pick('\0'); }, .0f).Over = on => r.localScale = Vector3.one * (on ? 1.06f : 1); lands[h.Id] = r;
            }
            var bk = Ui.Round(page, "back", TL, new Vector2(22, -20), 62, () => Pick('\0')); back = (RectTransform)bk.transform; back.gameObject.SetActive(false); var title = Ui.Box(page, "title", TL, new Vector2(30, -18), new Vector2(300, 64)); Ui.Word(title, "Mythos", 54, Color.white, true).gameObject.AddComponent<Shadow>().effectDistance = new Vector2(2, -2);
            bar = Ui.Fill(page, "bar"); var keep = page; page = bar; Bar(null); page = keep; live = dt => { zoom = Mathf.Lerp(zoom, want, 1 - Mathf.Exp(-dt * 5)); at = Vector2.Lerp(at, goal, 1 - Mathf.Exp(-dt * 5)); var m = Input.mousePresent ? new Vector2(Mathf.Clamp01(Input.mousePosition.x / Mathf.Max(1, Screen.width)) - .5f, Mathf.Clamp01(Input.mousePosition.y / Mathf.Max(1, Screen.height)) - .5f) * .02f : Vector2.zero; pic.Zoom = zoom * 1.03f; pic.At = at + m + new Vector2(Mathf.Sin(Clock * .11f), Mathf.Cos(Clock * .09f)) * .006f; pic.SetVerticesDirty(); title.gameObject.SetActive(now == 0); foreach (var kv in lands) { var v = Spot(Of(kv.Key).On); kv.Value.anchoredPosition = new Vector2(Mathf.Clamp(v.x, now == 0 ? 126 : -400, now == 0 ? Wd - 126 : Wd + 400), Mathf.Clamp(v.y, now == 0 ? 50 : -400, now == 0 ? Hg - 52 : Hg + 400)); kv.Value.gameObject.SetActive(now == 0 || now == kv.Key); } };
            if (open != 0) { Pick(open); zoom = want; at = goal; } live(.01f);
        }
        IEnumerator Rise(RectTransform r) { var c = r.gameObject.AddComponent<CanvasGroup>(); for (float t = 0; t < 1 && r; t += Time.deltaTime / .28f) { c.alpha = t; r.anchoredPosition = new Vector2(0, -50 * (1 - Ease(t))); yield return null; } if (r) { c.alpha = 1; r.anchoredPosition = Vector2.zero; } }

        // ---- in a place
        Plate ring, knob; Vector2 hold0; int finger = -9, eyeFinger = -9; Vector2 eye0; CanvasGroup door; Text speedo; float shown;
        IEnumerator Enter(string place)
        {
            char c = Places.Hero(place); chosen = c; var h = Of(c); Turn("load", () => LoadPage(h, place)); yield return Uncover(); Busy = true; yield return Open(place, t => loaded?.Invoke(t)); Remember(place); if (!Land) { yield return Map(); yield break; } yield return Meet(place);
            yield return Cover(h.Deep, h.Accent); Turn("world", () => WorldPage(h, place)); for (int i = 0; i < 3; i++) yield return null;
        }
        Action<float> loaded;
        void LoadPage(House h, string place)
        {
            Ui.Sheet(Ui.Fill(page, "bg"), Ui.Paper).raycastTarget = true; var p = Ui.Band(page, "picture", C0, new Vector2(0, 56), new Vector2(560, 300), Ui.White, h.Accent, .16f); p.Soft(36, 12, .2f); var s = Ui.Sheet(Ui.Box(p.transform, "pic", C0, Vector2.zero, new Vector2(544, 286)), Color.white, .16f); if (thumbs.TryGetValue(place, out var t)) s.Set(t);
            Ui.Word(Ui.Box(page, "name", C0, new Vector2(0, -146), new Vector2(700, 56)), Title(place).ToUpperInvariant(), 40, Ui.Ink, Ui.Caps, TextAnchor.MiddleCenter); var go = Ui.Line(page, C0, new Vector2(0, -198), 340, h.Id == 'D' ? H("#c08a24") : h.Accent); float now = 0, want = 0; loaded = v => want = v; live = dt => { now = Mathf.Lerp(now, want, 1 - Mathf.Exp(-dt * 10)); go(now); };
        }
        static string Title(string n) { foreach (var p in Places.All) if (p.Name == n) return p.Title; return n; }
        static string Next(string n) { for (int i = 0; i < Places.All.Length; i++) if (Places.All[i].Name == n) return Places.All[(i + 1) % Places.All.Length].Name; return "opera"; }
        void WorldPage(House h, string place)
        {
            shown = 4.5f; var f = Frame(); Ui.Round(f, "home", TL, new Vector2(24, -18), 62, () => Go(HomePage, null)); Ui.Round(f, "map", TL, new Vector2(100, -18), 62, () => Go(() => { Turn("map", () => MapPage(h.Id)); return None(); }, h)); var n = Ui.Pin(f, Title(place), Vector2.zero, 46, PinOf(h)); n.Find("tip").gameObject.SetActive(false); n.anchorMin = n.anchorMax = n.pivot = TL; n.anchoredPosition = new Vector2(182, -26); var g = n.gameObject.AddComponent<CanvasGroup>(); g.blocksRaycasts = false;
            var rr = Ui.Box(page, "ring", BL, new Vector2(54, 50), new Vector2(132, 132)); ring = Ui.Sheet(rr, new Color(1, 1, 1, .62f), 0, 132); ring.Ring = true; ring.Wide = 4; var kn = Ui.Box(rr, "knob", C0, Vector2.zero, new Vector2(58, 58)); knob = Ui.Sheet(kn, new Color(1, .99f, .96f, .74f), 0, 58); bool keys = !Application.isMobilePlatform && !Input.touchSupported; ring.gameObject.SetActive(!keys || film);
            string nx = Next(place); var dp = Ui.Band(f, "door", BC, new Vector2(0, 48), new Vector2(340, 66), new Color(1, .99f, .96f, .92f), Of(Places.Hero(nx)).Accent, .22f); var d = (RectTransform)dp.transform; door = d.parent.gameObject.AddComponent<CanvasGroup>(); door.alpha = 0; door.blocksRaycasts = false; Ui.Sign(Ui.Box(d, "sign", ML, new Vector2(32, 0), new Vector2(36, 36)), "door", Ui.Ink); Ui.Word(Ui.Box(d, "to", ML, new Vector2(84, 1), new Vector2(200, 50)), Title(nx), 24, Ui.Ink); Ui.Sign(Ui.Box(d, "next", MR, new Vector2(-30, 0), new Vector2(26, 26)), "next", Ui.Ink); Ui.Tap(dp, () => Go(() => Enter(nx), Of(Places.Hero(nx))), .03f);
            CanvasGroup fg = null; if (rival) { var fp = Ui.Band(f, "duel", BC, new Vector2(0, 128), new Vector2(340, 74), new Color(1, .99f, .96f, .94f), rivalOf.Accent, .22f); var fb = (RectTransform)fp.transform; fg = fb.parent.gameObject.AddComponent<CanvasGroup>(); fg.alpha = 0; fg.blocksRaycasts = false; Ui.Sign(Ui.Box(fb, "sign", ML, new Vector2(34, 0), new Vector2(42, 42)), "duel", PinOf(rivalOf)); Ui.Word(Ui.Box(fb, "who", ML, new Vector2(92, 1), new Vector2(230, 60)), rivalOf.Hero, 29, Ui.Ink); if (beaten.ContainsKey(place)) Ui.Sign(Ui.Box(fb, "won", MR, new Vector2(-30, 0), new Vector2(30, 30)), "win", Ui.Gold); Ui.Tap(fp, Challenge, .03f); }
            speedo = null; if (Walk is Ride) { var sp = Ui.Box(f, "speed", BR, new Vector2(-34, 30), new Vector2(176, 74)); Ui.Sheet(sp, new Color(1, .99f, .96f, .86f), .2f).Soft(14, 4, .2f); speedo = Ui.Word(Ui.Box(sp, "word", C0, new Vector2(0, 1), new Vector2(170, 70)), "", 50, Ui.Ink, Ui.Caps, TextAnchor.MiddleCenter); Ui.Round(f, "door", BR, new Vector2(-30, 122), 62, () => Go(() => Enter(nx), Of(Places.Hero(nx)))); }
            live = dt => { shown -= dt; if (g) g.alpha = Mathf.Clamp01(shown); KeepOff(dt); if (fg) { bool near = NearRival() < 5.5f; fg.alpha = Mathf.MoveTowards(fg.alpha, near ? 1 : 0, dt * 4); fg.blocksRaycasts = near; if (near && Input.GetKeyDown(KeyCode.Return)) Challenge(); } if (door && Walk) { door.alpha = Mathf.MoveTowards(door.alpha, Walk.AtEnd > .01f ? 1 : 0, dt * 3); door.blocksRaycasts = door.alpha > .5f; } if (speedo && Walk is Ride r) speedo.text = Mathf.RoundToInt(r.Speed * 5.2f).ToString(); };
        }
        static IEnumerator None() { yield break; }
        static readonly List<RaycastResult> under = new List<RaycastResult>();
        static bool OnSign(Vector2 p) { var e = new PointerEventData(EventSystem.current) { position = p }; under.Clear(); EventSystem.current.RaycastAll(e, under); return under.Count > 0; }
        void Steer(float dt)
        {
            var k = new Vector2(Input.GetAxisRaw("Horizontal"), Input.GetAxisRaw("Vertical")); float side = (Input.GetKey(KeyCode.E) ? 1 : 0) - (Input.GetKey(KeyCode.Q) ? 1 : 0); Walk.CamYaw += side * dt * 110; var st = Walk as Stroll; float low = st ? -14 : -12, top = st ? 62 : 22, lift = st ? .20f : .10f; if (st && side != 0) st.Turned = 0; float full = 62 * unit;
            if (Input.touchCount > 0 || finger >= 0 || eyeFinger >= 0)
            {
                bool f1 = false, f2 = false; for (int i = 0; i < Input.touchCount; i++)
                {
                    var t = Input.GetTouch(i); if (t.phase == TouchPhase.Began && !OnSign(t.position)) { if (t.position.x < Screen.width * .45f && finger < 0) { finger = t.fingerId; hold0 = t.position; if (ring) ring.gameObject.SetActive(true); } else if (eyeFinger < 0) { eyeFinger = t.fingerId; eye0 = t.position; } }
                    if (t.fingerId == finger) { f1 = true; var d = t.position - hold0; if (d.magnitude > full) hold0 = t.position - d.normalized * full; k = Vector2.ClampMagnitude((t.position - hold0) / full, 1); if (ring) { ((RectTransform)ring.transform).anchoredPosition = hold0 / unit - Vector2.one * 66; ((RectTransform)knob.transform).anchoredPosition = k * 44; } }
                    else if (t.fingerId == eyeFinger) { f2 = true; Walk.CamYaw += (t.position.x - eye0.x) / unit * .28f; Walk.CamPitch = Mathf.Clamp(Walk.CamPitch - (t.position.y - eye0.y) / unit * (st ? lift : -lift), low, top); if (st) st.Turned = 0; eye0 = t.position; }
                }
                if (!f1) { finger = -9; if (ring) { ((RectTransform)ring.transform).anchoredPosition = new Vector2(54, 50); ((RectTransform)knob.transform).anchoredPosition = Vector2.zero; } } if (!f2) eyeFinger = -9;
            }
            else if (Input.GetMouseButtonDown(0)) { eye0 = Input.mousePosition; drag = !OnSign(eye0); }
            else if (Input.GetMouseButton(0) && drag) { Vector2 m = Input.mousePosition; Walk.CamYaw += (m.x - eye0.x) / unit * .28f; Walk.CamPitch = Mathf.Clamp(Walk.CamPitch - (m.y - eye0.y) / unit * (st ? lift : -lift), low, top); if (st) st.Turned = 0; eye0 = m; }
            if (Push.HasValue) k = Push.Value; Walk.CamYaw = Mathf.Repeat(Walk.CamYaw + 180, 360) - 180; Walk.Stick = Vector2.ClampMagnitude(k, 1); Walk.Go(dt);
        }
        bool drag;

        // ---- a small stage for heroes and units
        GameObject stage; Transform table; float turn, spin; Material ground;
        void Stage(House h, float aspectShift)
        {
            if (stage) Destroy(stage); stage = new GameObject("Stage"); table = new GameObject("Table").transform; table.SetParent(stage.transform, false); Eye.clearFlags = CameraClearFlags.SolidColor; Eye.backgroundColor = h.Deep; Touch.Mood = new Mood { Bloom = .25f, Thr = 1.25f, Vig = .18f, Sat = 1.04f, Gain = Vector3.one, Gamma = Vector3.one }; Shader.SetGlobalVector("_FarCol", Vector4.zero); Shader.SetGlobalVector("_FarRange", new Vector4(900, 1000, 0, 0)); Shader.SetGlobalVector("_SunDir", new Vector3(.3f, .8f, -.5f).normalized); RenderSettings.skybox = null;
            var g = new GameObject("Ground"); g.transform.SetParent(stage.transform, false); g.AddComponent<MeshFilter>().sharedMesh = Land.Quad; ground = new Material(Land.Sh("Backdrop")); Vector4 Lin(Color c) { var q = c.linear; return new Vector4(q.r, q.g, q.b, 1); } ground.SetVector("_A", Lin(Color.Lerp(Ui.Paper, h.Main, h.Id == 'X' ? .06f : .25f) * .96f)); ground.SetVector("_B", Lin(Ui.White)); ground.SetVector("_C", Lin(h.Id == 'X' ? H("#4a2386") : h.Id == 'D' ? H("#e2b452") : h.Id == 'F' ? H("#35d6a6") : H("#5aa2e6"))); ground.SetVector("_D", Lin(h.Id == 'X' ? H("#a678f0") : h.Id == 'D' ? H("#4a2a7c") : H("#d9a33a"))); var mr = g.AddComponent<MeshRenderer>(); mr.sharedMaterial = ground; back0 = g.transform;
        }
        Transform back0; static Material soft;
        void Look(Vector3 eye, Vector3 at, float fov, float shift)
        {
            Eye.transform.position = eye; Eye.transform.rotation = Quaternion.LookRotation(at - eye); Eye.fieldOfView = fov; Eye.ResetProjectionMatrix(); var m = Eye.projectionMatrix; m.m02 = shift; Eye.projectionMatrix = m; if (!back0) return; float d = 60, hh = 2 * d * Mathf.Tan(fov * Mathf.Deg2Rad / 2); back0.SetPositionAndRotation(Eye.transform.position + Eye.transform.forward * d - Eye.transform.right * (-shift) * hh * Eye.aspect / 2, Eye.transform.rotation); back0.localScale = new Vector3(hh * Eye.aspect * 1.02f, hh * 1.02f, 1); ground.SetFloat("_Aspect", Eye.aspect);
        }
        void Spin(float dt) { if (Input.GetMouseButtonDown(0)) { eye0 = Input.mousePosition; drag = !OnSign(eye0); } else if (Input.GetMouseButton(0) && drag) { spin = -(Input.mousePosition.x - eye0.x) / unit * .45f / Mathf.Max(dt, .004f); eye0 = Input.mousePosition; } else spin = Mathf.Lerp(spin, 0, 1 - Mathf.Exp(-dt * 4)); turn += Mathf.Clamp(spin, -900, 900) * dt; if (table) table.localRotation = Quaternion.Euler(0, turn, 0); }
        void Tabs(House h, Func<char, IEnumerator> to) { float s = Tall ? 64 : 70; for (int i = 0; i < Houses.Length; i++) { var q = Houses[i]; bool on = q == h; Ui.Round(page, q.Id.ToString(), Tall ? TL : ML, Tall ? new Vector2(22 + i * (s + 12), -100) : new Vector2(24 + edge.x, (1.5f - i) * (s + 16) - 26), s, () => { if (!on) Go(() => to(q.Id), q); }, on ? Ui.Ink : Ui.Glass, on ? Color.white : PinOf(q)); } }
        Text Big(House h, string over, string name, string line)
        {
            Color ink = Ui.Ink; var r = Tall ? Ui.Box(page, "words", BC, new Vector2(0, 210), new Vector2(Wd - 60, 150)) : Ui.Box(page, "words", MR, new Vector2(-64 - edge.z, 10), new Vector2(470, 190)); var al = Tall ? TextAnchor.MiddleCenter : TextAnchor.MiddleLeft; Ui.Word(Ui.Box(r, "over", TC, Vector2.zero, new Vector2(r.sizeDelta.x, 34)), over, 24, PinOf(h), false, al); var t = Ui.Word(Ui.Box(r, "name", TC, new Vector2(0, -34), new Vector2(r.sizeDelta.x, 76)), name, 62, ink, true, al); if (line != null) { var l = Ui.Word(Ui.Box(r, "line", TC, new Vector2(0, -114), new Vector2(r.sizeDelta.x, 34)), line, 24, ink, false, al); l.color = new Color(ink.r, ink.g, ink.b, .86f); } return t;
        }
        IEnumerator Hero(char c) { yield return OriginPage(c); }

        readonly Dictionary<string, Texture2D> prints = new Dictionary<string, Texture2D>();
        Texture2D Print(string key) { if (prints.TryGetValue(key, out var t)) return t; var b = Resources.Load<TextAsset>(key); if (!b) return null; t = new Texture2D(2, 2, TextureFormat.RGBA32, true) { wrapMode = TextureWrapMode.Clamp }; t.LoadImage(b.bytes, true); return prints[key] = t; }

        // ---- the units of a land, one on the table, all of them below
        readonly Dictionary<string, RenderTexture> faces = new Dictionary<string, RenderTexture>();
        IEnumerator Units(char c, int i)
        {
            chosen = c; var h = Of(c); var got = new Unit[h.Units.Length]; for (int k = 0; k < got.Length; k++) { int q = k; yield return Unit.Get(h.Units[q], x => got[q] = x); } Stage(h, 0); yield return Faces(h, got); int now = -1; GameObject here = null; float grow = 0; Text name = null;
            var foot = new GameObject("Foot"); foot.transform.SetParent(stage.transform, false); foot.AddComponent<MeshFilter>().sharedMesh = Disc(); var fm = new Material(Land.Sh("Glow")); var top = H("#ffffff").linear; fm.SetVector("_Col", new Vector4(top.r, top.g, top.b, 1)); var fs = new Material(fm); var low = Color.Lerp(h.Accent, h.Deep, h.Id == 'X' ? .7f : .25f).linear; fs.SetVector("_Col", new Vector4(low.r, low.g, low.b, 1)); foot.AddComponent<MeshRenderer>().sharedMaterials = new[] { fm, fs }; foot.transform.localScale = new Vector3(3.5f, .22f, 3.5f);
            void Put(int k) { if (k == now || got[k] == null) return; now = k; if (here) Destroy(here); here = got[k].Stand(table); var bb = got[k].Frames[0].bounds; here.transform.localScale = Vector3.one * Mathf.Min(1, Mathf.Min(3.0f / bb.max.y, 3.7f / Mathf.Max(bb.size.x, bb.size.z))); foreach (var ms in here.GetComponentsInChildren<MeshRenderer>()) foreach (var mm in ms.sharedMaterials) if (mm) mm.SetFloat("_InkK", .7f); turn = k % 3 == 0 ? 8 : 24; grow = 0; if (name) name.text = Nice(h.Units[k]); }
            Turn("units", () =>
            {
                back = () => Go(() => OriginPage(h.Id), h); Ui.Round(page, "back", TL, new Vector2(24 + edge.x, -18 - edge.w), 62, back); Tabs(h, x => Units(x, 0)); name = Big(h, h.Name, Nice(h.Units[Mathf.Max(0, now)]), null); float w = Tall ? (Wd - 70) / 6 : 104; var rims = new List<Plate>(); for (int k = 0; k < got.Length; k++) { int q = k; var r = Ui.Box(page, h.Units[k], BC, new Vector2((k - 2.5f) * (w + 6) + (Tall ? 0 : 30), 24), new Vector2(w, w)); var rim = Ui.Sheet(Ui.Box(r, "rim", C0, Vector2.zero, new Vector2(w + 10, w + 8)), Ui.White, .16f).Soft(12, 4, .2f); rims.Add(rim); var p = Ui.Sheet(Ui.Box(r, "face", C0, Vector2.zero, new Vector2(w, w)), Color.white, .16f); if (faces.TryGetValue(h.Units[k], out var t)) p.Set(t); Ui.Tap(p, () => { Put(q); }); if (k % 3 == 0) { var ac = Ui.Box(r, "ace", TL, new Vector2(4, 12), new Vector2(32, 32)); Ui.Sheet(ac, Ui.White, 0, 32).Soft(8, 3, .24f); Ui.Sign(Ui.Box(ac, "s", C0, Vector2.zero, new Vector2(22, 22)), "summon", Ui.Gold); } }
                Bar(h); live = dt => { grow = Mathf.Min(1, grow + dt * 1.6f); if (here) { var u = here.GetComponent<UnitPlayer>(); if (u) u.SetDissolve(1 - grow); } Spin(dt); for (int k = 0; k < rims.Count; k++) rims[k].color = k == now ? Ui.Ink : Ui.White; Look(new Vector3(0, 2.7f, -12.5f), new Vector3(0, Tall ? .6f : 1.12f, 0), Tall ? 36 : 22.5f, Tall ? 0 : .32f); };
            }); Put(i); live(.01f);
        }
        static string Nice(string s) => char.ToUpper(s[0]) + s.Substring(1);
        static Mesh disc; static Mesh Disc() { if (disc) return disc; const int n = 72; var v = new List<Vector3> { Vector3.zero }; var t = new List<int>(); var side = new List<int>(); for (int i = 0; i < n; i++) { float a = i * Mathf.PI * 2 / n; v.Add(new Vector3(Mathf.Cos(a) / 2, 0, Mathf.Sin(a) / 2)); } for (int i = 0; i < n; i++) v.Add(v[i + 1] + Vector3.down); for (int i = 0; i < n; i++) { int b = (i + 1) % n; t.AddRange(new[] { 0, b + 1, i + 1 }); side.AddRange(new[] { i + 1, b + 1, b + 1 + n, i + 1, b + 1 + n, i + 1 + n }); } disc = new Mesh { vertices = v.ToArray(), subMeshCount = 2 }; disc.SetTriangles(t, 0); disc.SetTriangles(side, 1); disc.RecalculateNormals(); return disc; }
        IEnumerator Faces(House h, Unit[] got, int ace = -1)
        {
            var c = new GameObject("Painter").AddComponent<Camera>(); c.enabled = false; c.transform.position = new Vector3(0, 501.7f, -12); c.clearFlags = CameraClearFlags.SolidColor; c.backgroundColor = Color.Lerp(h.Main, h.Deep, h.Id == 'X' ? .1f : .22f); c.allowHDR = false; c.cullingMask = ~(1 << 5); c.nearClipPlane = .1f; c.farClipPlane = 40; c.gameObject.AddComponent<Finish>().Mood = new Mood { Bloom = 0, Vig = 0, Sat = 1, Gain = Vector3.one, Gamma = Vector3.one };
            for (int i = 0; i < got.Length; i++)
            {
                if (got[i] == null || faces.ContainsKey(got[i].Name)) continue; var hold = new GameObject("Model"); hold.transform.position = new Vector3(0, 500, 0); var g = got[i].Stand(hold.transform); hold.transform.rotation = Quaternion.Euler(0, 22, 0); yield return null; var u = g.GetComponent<UnitPlayer>(); if (u) u.SetDissolve(0); float big = (ace < 0 ? i % 3 == 0 : i == ace) ? 3.1f : 1.9f; c.fieldOfView = Mathf.Atan(big * .62f / 12) * 2 * Mathf.Rad2Deg; c.transform.LookAt(new Vector3(0, 500 + big * .5f, 0)); var rt = new RenderTexture(192, 192, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB) { antiAliasing = 4 }; c.targetTexture = rt; c.Render(); c.targetTexture = null; faces[got[i].Name] = rt; Destroy(hold); yield return null;
            }
            Destroy(c.gameObject);
        }

        // ---- the four summons: today as films that were made in 3D
        VideoPlayer film0; RenderTexture screen0;
        IEnumerator Summons()
        {
            Touch.Mood = new Mood { Bloom = 0, Vig = 0, Sat = 1, Gain = Vector3.one, Gamma = Vector3.one };
            Turn("summon", () =>
            {
                if (Upright()) return; Ui.Sheet(Ui.Fill(page, "bg"), Ui.Paper).raycastTarget = true; var f = Head("SUMMONS", () => OriginPage(chosen)); bool low = Hg < 660; float top = low ? 92 : 104, high = Fh - top - 34, lean = .14f * high, w = (Fw - 60 + lean * 3 - 48) / 4; for (int i = 0; i < 4; i++)
                {
                    var h = Houses[i]; var r = Ui.Box(f, h.Name, TL, new Vector2(30 + i * (w - lean + 16), -top), new Vector2(w, high)); Ui.Sheet(Ui.Fill(r, "frame"), Ui.White, .14f).Soft(24, 8, .22f); var pr = Ui.Fill(r, "film"); pr.offsetMin = new Vector2(7, 6); pr.offsetMax = new Vector2(-7, -6); var p = Ui.Sheet(pr, Color.white, .14f); if (thumbs.TryGetValue("film_" + h.Id, out var t)) p.Set(t);
                    var d = Ui.Box(r, "play", C0, Vector2.zero, new Vector2(84, 84)); Ui.Sheet(d, Ui.Glass, 0, 84).Soft(14, 4, .24f); Ui.Sign(Ui.Box(d, "s", C0, new Vector2(3, 0), new Vector2(44, 44)), "play", PinOf(h)); var nm = Ui.Pin(r, h.Call, Vector2.zero, 44, PinOf(h), h.Id.ToString()); nm.Find("tip").gameObject.SetActive(false); nm.anchorMin = nm.anchorMax = new Vector2(.5f, 0); nm.anchoredPosition = new Vector2(-lean * .42f, 26); Ui.Tap(p, () => Go(() => Film(h), h), 0).Over = on => { p.color = on ? Color.white : new Color(.86f, .87f, .91f); d.localScale = Vector3.one * (on ? 1.1f : 1); }; p.color = new Color(.86f, .87f, .91f);
                }
            }); yield break;
        }
        IEnumerator Film(House h)
        {
            var g = new GameObject("Film"); film0 = g.AddComponent<VideoPlayer>(); film0.source = VideoSource.Url; var u = Application.streamingAssetsPath + "/film/" + h.Id + ".mp4"; film0.url = u; film0.renderMode = VideoRenderMode.RenderTexture; if (!screen0) screen0 = new RenderTexture(1280, 720, 0); film0.targetTexture = screen0; film0.isLooping = false; film0.audioOutputMode = VideoAudioOutputMode.None; film0.playOnAwake = false; film0.skipOnDrop = true; bool bad = false; film0.errorReceived += (v, m) => { bad = true; Debug.LogWarning("FILM " + m); }; film0.Prepare(); float t0 = Time.realtimeSinceStartup; while (!film0.isPrepared && !bad && Time.realtimeSinceStartup - t0 < 8) yield return null; if (!bad) film0.Play(); bool over = false; var vp = film0;
            Turn("film", () => { back = () => Go(Summons, null); Ui.Sheet(Ui.Fill(page, "bg"), Color.black).raycastTarget = true; float w = Mathf.Min(Wd, Hg * 16 / 9f); var s = Ui.Sheet(Ui.Box(page, "film", C0, Vector2.zero, new Vector2(w, w * 9 / 16)), Color.white); s.Set(bad ? thumbs["film_" + h.Id] : screen0); Ui.Round(page, "close", TR, new Vector2(-24 - edge.z, -18 - edge.w), 62, () => Go(Summons, null)); var again_ = Ui.Round(page, "play", C0, Vector2.zero, 96, () => { vp.time = 0; vp.Play(); over = false; }); again_.gameObject.SetActive(false); live = dt => { if (vp && vp.isPrepared && !vp.isPlaying && vp.time > 1) over = true; again_.gameObject.SetActive(over); }; });
        }

        // ---- each picture of the game
        void Tick(float dt)
        {
            if (Measure() && again != null && !Busy) again(); if (!kit) { live?.Invoke(dt); return; } live?.Invoke(dt); Visiting(); if (world) WorldTick(dt); else if (Walk && !film && screen == "world") Steer(dt); Watch(dt); if (film || Busy || away || screen == "duel") return;
            if (Input.GetKeyDown(KeyCode.Escape)) { if (back != null) back(); else if (screen == "map") Go(HomePage, null); else if (InWorld) { if (screen == "world") { Save(); Go(HomePage, null); } } else if (screen != "home" && screen != "load") Go(Map, null); } else if (screen != "world" && screen != "map" && screen != "load" && screen != "chart" && screen != "ride") Keys.Look(page);
        }
        IEnumerator Show(string what, Dictionary<string, string> o)
        {
            yield return Kit(); Measure(); char l = o.TryGetValue("l", out var q) ? q[0] : 'D'; int i = o.TryGetValue("i", out var n) ? int.Parse(n) : 0; if (what != "world" && what != "more" && what != "duel") Empty();
            switch (what) { case "map": yield return Map(); break; case "land": Turn("map", () => MapPage(l)); break; case "load": Turn("load", () => LoadPage(Of(l), o["p"])); break; case "world": Turn("world", () => WorldPage(Of(l), Land ? Land.Name : "park")); if (o.ContainsKey("end")) door.alpha = 1; break; case "home": if (o.TryGetValue("d", out var hd)) Mine = hd; yield return HomePage(); break; case "versus": if (o.TryGetValue("d", out var vd)) Mine = vd; if (o.TryGetValue("v", out var vt)) Theirs = vt; withFriend = o.ContainsKey("friend"); joining = o.ContainsKey("join"); typed = o.TryGetValue("code", out var vc) ? vc : ""; Online.Leave(); if (withFriend && o.ContainsKey("host")) { Online.Pretend = !o.ContainsKey("off"); Online.Host(Mine); } if (o.ContainsKey("here")) { Online.Pretend = true; Online.Join("AAAAA", Mine); } yield return VersusPage(); break; case "origin": case "hero": yield return OriginPage(l); break; case "ask": yield return HomePage(); Ask("New story?", "Your story in Curtain Street ends here.", "Begin", "play", Of(l).Accent, () => { }); break; case "room": yield return Visit((Guest)Enum.Parse(typeof(Guest), o["r"])); break; case "start": { var k0 = Ui.Line(page, C0, new Vector2(0, -110), 300, Ui.Gold); k0(.6f); } break; case "units": yield return Units(l, i); break; case "summon": yield return Summons(); break; case "film": yield return Film(Of(l)); break; case "more": break; case "duel": chosen = l; BoardOut = !o.ContainsKey("bare"); { var at = o.TryGetValue("p", out var pn) ? pn : HomeOf(l); if (!Land || Land.Name != at) yield return Open(at); else Clear(); yield return Meet(at); Walk.S = rivalS - 3.4f; Walk.T = 0; Walk.Snap(); for (int k = 0; k < 3; k++) { Walk.Go(.02f); yield return null; } Challenge(); } break; } if (o.TryGetValue("wait", out var ws)) for (float t = float.Parse(ws, System.Globalization.CultureInfo.InvariantCulture); t > 0; t -= Time.deltaTime) { Tick(Time.deltaTime); yield return null; } if (what == "duel" && o.TryGetValue("put", out var put)) { int z = 0; foreach (var slug in put.Split('+')) { var info = Mythos.Rules.Book.Monsters.Find(x => x.Slug == slug && !x.Old); int p = z / 5; var go = new GameObject(slug); go.transform.SetPositionAndRotation(Board.Spot(p, z % 5), Quaternion.Euler(0, p * 180, 0)); go.transform.localScale = Board.ModelScale(info); game.Board.Pieces.Spawn("monsters/" + slug, go.transform); z++; } for (float t = 5; t > 0; t -= Time.deltaTime) { Tick(Time.deltaTime); yield return null; } }
        }
    }
}
