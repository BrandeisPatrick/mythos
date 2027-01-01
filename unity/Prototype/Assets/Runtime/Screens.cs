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
        bool Measure() { int w = Glass.pixelWidth, h = Glass.pixelHeight; float u = w >= h ? h / 720f : w / 720f; var s = new Vector2(w / u, h / u); if (Mathf.Abs(u - unit) < .001f && (s - size).sqrMagnitude < 1 && size.x > 0) return false; unit = u; size = s; canvas.scaleFactor = u; return true; }
        IEnumerator Home() { yield return Kit(); var u = Application.absoluteURL ?? ""; foreach (var p in Places.All) if (u.Contains("place=" + p.Name)) { yield return Cover(Of(p.Land).Deep, Of(p.Land).Accent); yield return Enter(p.Name); yield return Uncover(); yield break; } yield return Hero('F'); }
        static string HomeOf(char c) => c == 'F' ? "street" : c == 'D' ? "curtain" : c == 'X' ? "camp" : "isle";
        IEnumerator Kit()
        {
            if (kit) yield break; yield return Ui.Ready(); yield return Files.Picture("ui/map.jpg", false, t => mapPic = t, true); foreach (var p in Places.All) { var k = p.Name; yield return Files.Picture("ui/th_" + k + ".jpg", false, t => thumbs[k] = t, true); } foreach (var h in Houses) { var k = "film_" + h.Id; yield return Files.Picture("ui/" + k + ".jpg", false, t => thumbs[k] = t, true); }
            root = Ui.Fill(canvas.transform, "Root"); wipe = Ui.Fill(canvas.transform, "Wipe"); kit = true;
        }
        void Turn(string name, Action build) { live = null; if (page) Destroy(page.gameObject); page = Ui.Fill(root, name); screen = name; again = () => Turn(name, build); build(); }

        // ---- between two screens: three slanted plates run over the picture
        IEnumerator Cover(Color a, Color b) { Busy = true; foreach (Transform t in wipe) Destroy(t.gameObject); var p = new List<RectTransform>(); for (int i = 0; i < 3; i++) { var r = Ui.Box(wipe, "plate", ML, Vector2.zero, new Vector2(Wd + Hg * .6f, Hg + 4)); Ui.Sheet(r, i == 1 ? b : a, .25f).raycastTarget = true; p.Add(r); } for (float t = 0; t < 1; t += Time.deltaTime / .42f) { for (int i = 0; i < 3; i++) { float k = Ease(t * 1.5f - i * .22f); p[i].anchoredPosition = new Vector2(-(Wd + Hg * .7f) * (1 - k) - Hg * .2f, 0); } yield return null; } foreach (var r in p) r.anchoredPosition = new Vector2(-Hg * .2f, 0); }
        IEnumerator Uncover() { var p = new List<RectTransform>(); foreach (Transform t in wipe) p.Add((RectTransform)t); for (float t = 0; t < 1; t += Time.deltaTime / .42f) { for (int i = 0; i < p.Count; i++) { float k = Ease(t * 1.5f - (p.Count - 1 - i) * .22f); p[i].anchoredPosition = new Vector2((Wd + Hg * .7f) * k - Hg * .2f, 0); } yield return null; } foreach (var r in p) Destroy(r.gameObject); Busy = false; }
        static float Ease(float t) { t = Mathf.Clamp01(t); return t * t * (3 - 2 * t); }
        void Go(Func<IEnumerator> to, House h) { if (!Busy) StartCoroutine(Going(to, h)); }
        IEnumerator Going(Func<IEnumerator> to, House h) { yield return Cover(h != null ? h.Deep : H("#120c1c"), h != null ? h.Accent : H("#d9a33a")); Empty(); yield return to(); yield return null; yield return Uncover(); }
        void Empty() { Close(); if (stage) { Destroy(stage); stage = null; } if (film0) { Destroy(film0.gameObject); film0 = null; } Touch.Fade = 0; }
        public void Blink() => StartCoroutine(Blinks()); IEnumerator Blinks() { for (float t = 1; t > 0; t -= Time.deltaTime * 2.2f) { Touch.Fade = t; yield return null; } Touch.Fade = 0; }
        void Bar(House h) // the three other rooms, always in the same corner
        {
            float s = 62, x = -22; foreach (var (sign, to) in new (string, Func<IEnumerator>)[] { ("summon", Summons), ("units", () => Units(chosen, 0)), ("hero", () => Hero(chosen)), ("map", Map) }) { if (sign == screen) continue; var f = to; Ui.Round(page, sign, TR, new Vector2(x, -20), s, () => Go(f, h)); x -= s + 14; }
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
            char c = Places.Hero(place); chosen = c; var h = Of(c); Turn("load", () => LoadPage(h, place)); Plate line = page.Find("line/now").GetComponent<Plate>(); yield return Uncover(); Busy = true; yield return Open(place, t => { if (line) ((RectTransform)line.transform).sizeDelta = new Vector2(Mathf.Clamp01(t) * 320, 6); }); if (!Land) { yield return Map(); yield break; } yield return Meet(place);
            yield return Cover(h.Deep, h.Accent); Turn("world", () => WorldPage(h, place)); for (int i = 0; i < 3; i++) yield return null;
        }
        void LoadPage(House h, string place)
        {
            var bg = Ui.Fill(page, "bg"); Ui.Sheet(bg, Color.Lerp(h.Deep, Color.black, .25f)).raycastTarget = true; var p = Ui.Box(page, "pic", C0, new Vector2(0, 30), new Vector2(420, 236)); Ui.Sheet(Ui.Box(page, "edge", C0, new Vector2(8, 22), new Vector2(420, 236)), h.Accent, .18f).transform.SetSiblingIndex(1); var s = Ui.Sheet(p, Color.white, .18f); if (thumbs.TryGetValue(place, out var t)) s.Set(t); Ui.Word(Ui.Box(page, "name", C0, new Vector2(0, -128), new Vector2(600, 50)), Title(place), 34, Color.white, false, TextAnchor.MiddleCenter); var l = Ui.Box(page, "line", C0, new Vector2(0, -172), new Vector2(320, 6)); Ui.Sheet(l, new Color(1, 1, 1, .18f), 0, 3); Ui.Sheet(Ui.Box(l, "now", ML, Vector2.zero, new Vector2(0, 6)), h.Accent, 0, 3);
        }
        static string Title(string n) { foreach (var p in Places.All) if (p.Name == n) return p.Title; return n; }
        static string Next(string n) { for (int i = 0; i < Places.All.Length; i++) if (Places.All[i].Name == n) return Places.All[(i + 1) % Places.All.Length].Name; return "opera"; }
        void WorldPage(House h, string place)
        {
            shown = 4.5f; Ui.Round(page, "map", TL, new Vector2(22, -20), 62, () => Go(() => { Turn("map", () => MapPage(h.Id)); return None(); }, h)); var n = Ui.Box(page, "name", TL, new Vector2(100, -26), new Vector2(400, 50)); var g = n.gameObject.AddComponent<CanvasGroup>(); var ol = Ui.Word(n, Title(place), 32, Color.white).gameObject.AddComponent<Outline>(); ol.effectColor = new Color(h.Deep.r, h.Deep.g, h.Deep.b, .75f); ol.effectDistance = new Vector2(2, -2);
            var rr = Ui.Box(page, "ring", BL, new Vector2(54, 50), new Vector2(132, 132)); ring = Ui.Sheet(rr, new Color(1, 1, 1, .30f), 0, 132); ring.Ring = true; ring.Wide = 3; var kn = Ui.Box(rr, "knob", C0, Vector2.zero, new Vector2(54, 54)); knob = Ui.Sheet(kn, new Color(1, 1, 1, .34f), 0, 54); bool keys = !Application.isMobilePlatform && !Input.touchSupported; ring.gameObject.SetActive(!keys || film);
            string nx = Next(place); var d = Ui.Box(page, "door", BC, new Vector2(0, 54), new Vector2(330, 62)); door = d.gameObject.AddComponent<CanvasGroup>(); door.alpha = 0; door.blocksRaycasts = false; var dp = Ui.Sheet(d, new Color(.03f, .02f, .06f, .62f), .22f); Ui.Sign(Ui.Box(d, "sign", ML, new Vector2(30, 0), new Vector2(36, 36)), "door", h.Accent.grayscale < .35f ? Color.white : h.Accent); Ui.Word(Ui.Box(d, "to", ML, new Vector2(80, 1), new Vector2(200, 50)), Title(nx), 24, Color.white); Ui.Sign(Ui.Box(d, "next", MR, new Vector2(-26, 0), new Vector2(26, 26)), "next", Color.white); Ui.Tap(dp, () => Go(() => Enter(nx), Of(Places.Hero(nx))));
            var fb = rival ? Ui.Box(page, "duel", BC, new Vector2(0, 130), new Vector2(330, 70)) : null; CanvasGroup fg = null; if (fb) { fg = fb.gameObject.AddComponent<CanvasGroup>(); fg.alpha = 0; fg.blocksRaycasts = false; Ui.Sheet(Ui.Box(fb, "shade", C0, new Vector2(6, -6), fb.sizeDelta), rivalOf.Accent, .22f); var fp = Ui.Sheet(Ui.Box(fb, "plate", C0, Vector2.zero, fb.sizeDelta), rivalOf.Id == 'X' ? H("#0c0812") : rivalOf.Deep, .22f); Ui.Sign(Ui.Box(fb, "sign", ML, new Vector2(32, 0), new Vector2(42, 42)), "duel", Color.white); Ui.Word(Ui.Box(fb, "who", ML, new Vector2(88, 1), new Vector2(230, 60)), rivalOf.Hero, 29, Color.white); if (beaten.ContainsKey(place)) Ui.Sign(Ui.Box(fb, "won", MR, new Vector2(-28, 0), new Vector2(30, 30)), "win", rivalOf.Accent); Ui.Tap(fp, Challenge); }
            speedo = null; if (Walk is Ride) { var sp = Ui.Box(page, "speed", BR, new Vector2(-40, 34), new Vector2(200, 70)); speedo = Ui.Word(sp, "", 58, Color.white, false, TextAnchor.LowerRight); speedo.gameObject.AddComponent<Shadow>().effectDistance = new Vector2(2, -2); Ui.Round(page, "door", BR, new Vector2(-30, 120), 62, () => Go(() => Enter(nx), Of(Places.Hero(nx)))); }
            live = dt => { shown -= dt; if (g) g.alpha = Mathf.Clamp01(shown); KeepOff(dt); if (fg) { bool near = NearRival() < 5.5f; fg.alpha = Mathf.MoveTowards(fg.alpha, near ? 1 : 0, dt * 4); fg.blocksRaycasts = near; if (near && Input.GetKeyDown(KeyCode.Return)) Challenge(); } if (door && Walk) { door.alpha = Mathf.MoveTowards(door.alpha, Walk.AtEnd > .01f ? 1 : 0, dt * 3); door.blocksRaycasts = door.alpha > .5f; } if (speedo && Walk is Ride r) speedo.text = Mathf.RoundToInt(r.Speed * 5.2f).ToString(); };
        }
        static IEnumerator None() { yield break; }
        static readonly List<RaycastResult> under = new List<RaycastResult>();
        static bool OnSign(Vector2 p) { var e = new PointerEventData(EventSystem.current) { position = p }; under.Clear(); EventSystem.current.RaycastAll(e, under); return under.Count > 0; }
        void Steer(float dt)
        {
            var k = new Vector2(Input.GetAxisRaw("Horizontal"), Input.GetAxisRaw("Vertical")); float side = (Input.GetKey(KeyCode.E) ? 1 : 0) - (Input.GetKey(KeyCode.Q) ? 1 : 0); Walk.CamYaw += side * dt * 110; float full = 62 * unit;
            if (Input.touchCount > 0 || finger >= 0 || eyeFinger >= 0)
            {
                bool f1 = false, f2 = false; for (int i = 0; i < Input.touchCount; i++)
                {
                    var t = Input.GetTouch(i); if (t.phase == TouchPhase.Began && !OnSign(t.position)) { if (t.position.x < Screen.width * .45f && finger < 0) { finger = t.fingerId; hold0 = t.position; if (ring) ring.gameObject.SetActive(true); } else if (eyeFinger < 0) { eyeFinger = t.fingerId; eye0 = t.position; } }
                    if (t.fingerId == finger) { f1 = true; var d = t.position - hold0; if (d.magnitude > full) hold0 = t.position - d.normalized * full; k = Vector2.ClampMagnitude((t.position - hold0) / full, 1); if (ring) { ((RectTransform)ring.transform).anchoredPosition = hold0 / unit - Vector2.one * 66; ((RectTransform)knob.transform).anchoredPosition = k * 44; } }
                    else if (t.fingerId == eyeFinger) { f2 = true; Walk.CamYaw += (t.position.x - eye0.x) / unit * .28f; Walk.CamPitch = Mathf.Clamp(Walk.CamPitch + (t.position.y - eye0.y) / unit * .10f, -12, 22); eye0 = t.position; }
                }
                if (!f1) { finger = -9; if (ring) { ((RectTransform)ring.transform).anchoredPosition = new Vector2(54, 50); ((RectTransform)knob.transform).anchoredPosition = Vector2.zero; } } if (!f2) eyeFinger = -9;
            }
            else if (Input.GetMouseButtonDown(0)) { eye0 = Input.mousePosition; drag = !OnSign(eye0); }
            else if (Input.GetMouseButton(0) && drag) { Vector2 m = Input.mousePosition; Walk.CamYaw += (m.x - eye0.x) / unit * .28f; Walk.CamPitch = Mathf.Clamp(Walk.CamPitch + (m.y - eye0.y) / unit * .10f, -12, 22); eye0 = m; }
            Walk.CamYaw = Mathf.Repeat(Walk.CamYaw + 180, 360) - 180; Walk.Stick = Vector2.ClampMagnitude(k, 1); Walk.Go(dt);
        }
        bool drag;

        // ---- a small stage for heroes and units
        GameObject stage; Transform table; float turn, spin; Material ground;
        void Stage(House h, float aspectShift)
        {
            if (stage) Destroy(stage); stage = new GameObject("Stage"); table = new GameObject("Table").transform; table.SetParent(stage.transform, false); Eye.clearFlags = CameraClearFlags.SolidColor; Eye.backgroundColor = h.Deep; Touch.Mood = new Mood { Bloom = .25f, Thr = 1.25f, Vig = .18f, Sat = 1.04f, Gain = Vector3.one, Gamma = Vector3.one }; Shader.SetGlobalVector("_FarCol", Vector4.zero); Shader.SetGlobalVector("_FarRange", new Vector4(900, 1000, 0, 0)); Shader.SetGlobalVector("_SunDir", new Vector3(.3f, .8f, -.5f).normalized); RenderSettings.skybox = null;
            var g = new GameObject("Ground"); g.transform.SetParent(stage.transform, false); g.AddComponent<MeshFilter>().sharedMesh = Land.Quad; ground = new Material(Land.Sh("Backdrop")); bool dark = h.Id == 'X'; ground.SetVector("_A", (Vector4)(dark ? H("#0b0812") : h.Id == 'D' ? H("#c9b28a") : h.Id == 'F' ? H("#a9dcd2") : H("#8fc4f0")).linear); ground.SetVector("_B", (Vector4)(dark ? H("#2a2138") : h.Main).linear); var band = dark ? H("#4a2386") : h.Id == 'D' ? H("#4a2a7c") : h.Id == 'F' ? H("#1fc79c") : H("#4b93dc"); ground.SetVector("_C", new Vector4(band.linear.r, band.linear.g, band.linear.b, 1)); var dd = (dark ? H("#a678f0") : h.Id == 'F' ? H("#ffffff") : H("#d9a33a")).linear; ground.SetVector("_D", new Vector4(dd.r, dd.g, dd.b, 1)); var mr = g.AddComponent<MeshRenderer>(); mr.sharedMaterial = ground; back0 = g.transform;
        }
        Transform back0; static Material soft;
        void Look(Vector3 eye, Vector3 at, float fov, float shift)
        {
            Eye.transform.position = eye; Eye.transform.rotation = Quaternion.LookRotation(at - eye); Eye.fieldOfView = fov; Eye.ResetProjectionMatrix(); var m = Eye.projectionMatrix; m.m02 = shift; Eye.projectionMatrix = m; if (!back0) return; float d = 60, hh = 2 * d * Mathf.Tan(fov * Mathf.Deg2Rad / 2); back0.SetPositionAndRotation(Eye.transform.position + Eye.transform.forward * d - Eye.transform.right * (-shift) * hh * Eye.aspect / 2, Eye.transform.rotation); back0.localScale = new Vector3(hh * Eye.aspect * 1.02f, hh * 1.02f, 1); ground.SetFloat("_Aspect", Eye.aspect);
        }
        void Spin(float dt) { if (Input.GetMouseButtonDown(0)) { eye0 = Input.mousePosition; drag = !OnSign(eye0); } else if (Input.GetMouseButton(0) && drag) { spin = -(Input.mousePosition.x - eye0.x) / unit * .45f / Mathf.Max(dt, .004f); eye0 = Input.mousePosition; } else spin = Mathf.Lerp(spin, 0, 1 - Mathf.Exp(-dt * 4)); turn += Mathf.Clamp(spin, -900, 900) * dt; if (table) table.localRotation = Quaternion.Euler(0, turn, 0); }
        void Tabs(House h, Func<char, IEnumerator> to) { float s = Tall ? 64 : 70; for (int i = 0; i < Houses.Length; i++) { var q = Houses[i]; bool on = q == h; var c = Ui.Round(page, q.Id.ToString(), Tall ? TL : ML, Tall ? new Vector2(22 + i * (s + 12), -20) : new Vector2(24, (1.5f - i) * (s + 16)), s, () => { if (!on) Go(() => to(q.Id), q); }, on ? q.Accent : new Color(.03f, .02f, .06f, .46f), on && q.Id != 'X' ? H("#1a1024") : Color.white); } }
        Text Big(House h, string over, string name, string line)
        {
            Color ink = h.Id == 'X' ? Color.white : h.Ink; var r = Tall ? Ui.Box(page, "words", BC, new Vector2(0, 210), new Vector2(Wd - 60, 150)) : Ui.Box(page, "words", MR, new Vector2(-64, 10), new Vector2(470, 190)); var al = Tall ? TextAnchor.MiddleCenter : TextAnchor.MiddleLeft; Ui.Word(Ui.Box(r, "over", TC, Vector2.zero, new Vector2(r.sizeDelta.x, 34)), over, 24, h.Id == 'X' ? H("#b78cff") : h.Id == 'F' ? H("#0f7f6c") : h.Id == 'R' ? H("#2767ae") : H("#8a5f14"), false, al); var t = Ui.Word(Ui.Box(r, "name", TC, new Vector2(0, -34), new Vector2(r.sizeDelta.x, 76)), name, 62, ink, true, al); if (line != null) { var l = Ui.Word(Ui.Box(r, "line", TC, new Vector2(0, -114), new Vector2(r.sizeDelta.x, 34)), line, 24, ink, false, al); l.color = new Color(ink.r, ink.g, ink.b, .86f); } return t;
        }
        IEnumerator Hero(char c)
        {
            chosen = c; var h = Of(c); Texture2D far = null, near = null; yield return Files.Picture("ui/hb_" + c + ".jpg", false, t => far = t, true); yield return Files.Picture("ui/hf_" + c + ".png", false, t => near = t, true); if (stage) { Destroy(stage); stage = null; } Eye.clearFlags = CameraClearFlags.SolidColor; Eye.backgroundColor = h.Deep; Touch.Mood = new Mood { Bloom = 0, Vig = 0, Sat = 1, Gain = Vector3.one, Gamma = Vector3.one };
            float came = -.18f; Turn("hero", () =>
            {
                var mid = new Vector2(c == 'F' ? .47f : .64f, .5f); var b = Ui.Sheet(Ui.Fill(page, "land"), Color.white); b.Set(far); var bars = new RectTransform[3]; for (int i = 0; i < 3; i++) { bars[i] = Ui.Box(page, "bar", C0, Vector2.zero, new Vector2(i == 1 ? 26 : i == 2 ? 190 : 9, Hg * 1.7f)); bars[i].localRotation = Quaternion.Euler(0, 0, 14); Ui.Sheet(bars[i], new Color(h.Accent.r, h.Accent.g, h.Accent.b, i == 2 ? .20f : .85f)); }
                var mark = Ui.Box(page, "mark", C0, Vector2.zero, Vector2.one * Hg * 1.05f); Ui.Sign(mark, c.ToString(), new Color(h.Accent.r, h.Accent.g, h.Accent.b, .13f)); var fr = Ui.Fill(page, "hero"); var f = Ui.Sheet(fr, Color.white); f.Set(near);
                var w = Tall ? Ui.Box(page, "words", BC, new Vector2(0, 128), new Vector2(Wd - 40, 200)) : Ui.Box(page, "words", BL, new Vector2(132, 66), new Vector2(560, 260)); w.localRotation = Quaternion.Euler(0, 0, 5); string[] part = h.Hero.Split(new[] { ' ' }, 2); int big = h.Hero.Length > 12 && Tall ? 74 : part[1].Length > 9 ? 88 : 108;
                var p1 = Ui.Box(w, "house", BL, new Vector2(4, 148), new Vector2(part[0].Length * 20 + h.Name.Length * 17 + 20, 44)); Ui.Sheet(p1, h.Accent, .22f); Ui.Word(Ui.Box(p1, "text", ML, new Vector2(24, 1), new Vector2(300, 40)), h.Name, 27, c == 'X' ? Color.white : H("#1a1024")); float len = part[1].Length * big * .56f + 74;
                var p3 = Ui.Box(w, "shade", BL, new Vector2(12, 18), new Vector2(len, 122)); Ui.Sheet(p3, h.Accent, .2f); var p2 = Ui.Box(w, "plate", BL, new Vector2(0, 28), new Vector2(len, 122)); Ui.Sheet(p2, c == 'X' ? H("#0c0812") : h.Deep, .2f); var name = Ui.Word(Ui.Box(p2, "name", ML, new Vector2(40, 4), new Vector2(len, 120)), part[1], big, Color.white, true); var wg = w.gameObject.AddComponent<CanvasGroup>(); var w0 = w.anchoredPosition;
                var go = Ui.Box(page, "go", Tall ? BC : BR, Tall ? new Vector2(0, 22) : new Vector2(-44, 40), new Vector2(210, 74)); Ui.Sheet(Ui.Box(go, "shade", C0, new Vector2(6, -6), new Vector2(210, 74)), h.Deep, .22f); var gp = Ui.Sheet(Ui.Box(go, "plate", C0, Vector2.zero, new Vector2(210, 74)), h.Accent, .22f); var gi = c == 'X' ? Color.white : H("#1a1024"); Ui.Sign(Ui.Box(go, "sign", ML, new Vector2(34, 0), new Vector2(38, 38)), "play", gi); Ui.Word(Ui.Box(go, "word", ML, new Vector2(84, 1), new Vector2(120, 60)), "Play", 38, gi); Ui.Tap(gp, () => Go(() => Enter(HomeOf(c)), h));
                Boxes(h); Tabs(h, Hero); Bar(h); live = dt =>
                {
                    came += Mathf.Min(dt, .034f) / .62f; float k = Ease(came), q = 1 - (1 - Mathf.Clamp01(came)) * (1 - Mathf.Clamp01(came)) * (1 - Mathf.Clamp01(came)), e = Ease(came * 1.3f - .45f); var m = Input.mousePresent ? new Vector2(Mathf.Clamp01(Input.mousePosition.x / Mathf.Max(1, Screen.width)) - .5f, Mathf.Clamp01(Input.mousePosition.y / Mathf.Max(1, Screen.height)) - .5f) : Vector2.zero;
                    b.Zoom = 1.16f - .07f * q; b.At = (Tall ? new Vector2(.5f, .5f) : C0) + m * .018f + new Vector2(Mathf.Sin(Clock * .13f) * .006f, 0); b.SetVerticesDirty(); f.Zoom = 1.02f; f.At = Tall ? mid : new Vector2(.5f, c == 'D' ? .7f : .54f); f.SetVerticesDirty(); var at = new Vector2((1 - q) * Wd * .42f - m.x * 26, -m.y * 12 + Mathf.Sin(Clock * .9f) * 3 - 3); fr.offsetMin = at; fr.offsetMax = at; fr.localScale = Vector3.one * (1.01f + .03f * (1 - q)); float cx = Tall ? 0 : Wd * .12f;
                    for (int i = 0; i < 3; i++) bars[i].anchoredPosition = new Vector2(cx + (i == 0 ? -Hg * .47f : i == 1 ? -Hg * .43f : -Hg * .26f) - (1 - Ease(came * 1.2f - i * .08f)) * Wd - m.x * (8 + i * 5), 0); mark.anchoredPosition = new Vector2(cx - m.x * 10, 0); mark.localRotation = Quaternion.Euler(0, 0, Clock * 2.2f); wg.alpha = e; w.anchoredPosition = w0 + new Vector2(-90 * (1 - e), -12 * (1 - e));
                };
            }); live(film ? 2f : .01f); if (film) for (int i = 0; i < 60; i++) live(.03f);
        }

        /// <summary>The two decks a duelist can take along, in the boxes of the game.</summary>
        void Boxes(House h)
        {
            var rims = new Plate[h.Decks.Length]; var all = new RectTransform[h.Decks.Length]; void Mark() { int now = deckOf.TryGetValue(h.Id, out var i) ? i : 0; for (int k = 0; k < rims.Length; k++) { rims[k].color = k == now ? h.Accent : new Color(0, 0, 0, .45f); all[k].localScale = Vector3.one * (k == now ? 1.06f : .94f); } }
            for (int k = 0; k < h.Decks.Length; k++)
            {
                int q = k; var t = Print("boxes/" + h.Decks[k].ToLowerInvariant()); if (!t) continue; float wide = 104, tall = wide * t.height / t.width; var r = Ui.Box(page, "deck " + h.Decks[k], Tall ? BR : BR, new Vector2((Tall ? -18 : -44) - (h.Decks.Length - 1 - k) * 122, Tall ? 350 : 136), new Vector2(wide, tall)); all[k] = r;
                rims[k] = Ui.Sheet(Ui.Box(r, "rim", C0, Vector2.zero, new Vector2(wide + 10, tall + 10)), h.Accent, 0, 14); var p = Ui.Sheet(Ui.Box(r, "box", C0, Vector2.zero, new Vector2(wide, tall)), Color.white, 0, 10); p.Set(t); Ui.Tap(p, () => { deckOf[h.Id] = q; Mark(); });
            }
            Mark();
        }
        readonly Dictionary<string, Texture2D> prints = new Dictionary<string, Texture2D>();
        Texture2D Print(string key) { if (prints.TryGetValue(key, out var t)) return t; var b = Resources.Load<TextAsset>(key); if (!b) return null; t = new Texture2D(2, 2, TextureFormat.RGBA32, true) { wrapMode = TextureWrapMode.Clamp }; t.LoadImage(b.bytes, true); return prints[key] = t; }

        // ---- the units of a land, one on the table, all of them below
        readonly Dictionary<string, RenderTexture> faces = new Dictionary<string, RenderTexture>();
        IEnumerator Units(char c, int i)
        {
            chosen = c; var h = Of(c); var got = new Unit[h.Units.Length]; for (int k = 0; k < got.Length; k++) { int q = k; yield return Unit.Get(h.Units[q], x => got[q] = x); } Stage(h, 0); yield return Faces(h, got); int now = -1; GameObject here = null; float grow = 0; Text name = null;
            var foot = new GameObject("Foot"); foot.transform.SetParent(stage.transform, false); foot.AddComponent<MeshFilter>().sharedMesh = Disc(); var fm = new Material(Land.Sh("Glow")); var top = (h.Id == 'X' ? H("#3a2c52") : h.Id == 'D' ? H("#fff6e2") : h.Id == 'F' ? H("#ffffff") : H("#f4faff")).linear; fm.SetVector("_Col", new Vector4(top.r, top.g, top.b, 1)); var fs = new Material(fm); var low = Color.Lerp(h.Accent, h.Deep, h.Id == 'X' ? .7f : .25f).linear; fs.SetVector("_Col", new Vector4(low.r, low.g, low.b, 1)); foot.AddComponent<MeshRenderer>().sharedMaterials = new[] { fm, fs }; foot.transform.localScale = new Vector3(3.5f, .22f, 3.5f);
            void Put(int k) { if (k == now || got[k] == null) return; now = k; if (here) Destroy(here); here = got[k].Stand(table); var bb = got[k].Frames[0].bounds; here.transform.localScale = Vector3.one * Mathf.Min(1, Mathf.Min(3.0f / bb.max.y, 3.7f / Mathf.Max(bb.size.x, bb.size.z))); foreach (var ms in here.GetComponentsInChildren<MeshRenderer>()) foreach (var mm in ms.sharedMaterials) if (mm) mm.SetFloat("_InkK", .7f); turn = k % 3 == 0 ? 8 : 24; grow = 0; if (name) name.text = Nice(h.Units[k]); }
            Turn("units", () =>
            {
                Tabs(h, x => Units(x, 0)); name = Big(h, h.Name, Nice(h.Units[Mathf.Max(0, now)]), null); float w = Tall ? (Wd - 70) / 6 : 104; var rims = new List<Plate>(); for (int k = 0; k < got.Length; k++) { int q = k; var r = Ui.Box(page, h.Units[k], BC, new Vector2((k - 2.5f) * (w + 6) + (Tall ? 0 : 30), 24), new Vector2(w, w)); var rim = Ui.Sheet(Ui.Box(r, "rim", C0, new Vector2(4, -4), new Vector2(w, w)), h.Accent, .16f); rims.Add(rim); var p = Ui.Sheet(Ui.Box(r, "face", C0, Vector2.zero, new Vector2(w, w)), Color.white, .16f); if (faces.TryGetValue(h.Units[k], out var t)) p.Set(t); Ui.Tap(p, () => { Put(q); }); if (k % 3 == 0) Ui.Sign(Ui.Box(r, "ace", TL, new Vector2(2, 10), new Vector2(26, 26)), "summon", h.Id == 'X' ? H("#d9c2ff") : H("#ffffff")); }
                Bar(h); live = dt => { grow = Mathf.Min(1, grow + dt * 1.6f); if (here) { var u = here.GetComponent<UnitPlayer>(); if (u) u.SetDissolve(1 - grow); } Spin(dt); for (int k = 0; k < rims.Count; k++) rims[k].color = k == now ? (h.Id == 'D' ? H("#6b3bb8") : h.Accent) : new Color(0, 0, 0, .25f); Look(new Vector3(0, 2.7f, -12.5f), new Vector3(0, Tall ? .6f : 1.12f, 0), Tall ? 36 : 22.5f, Tall ? 0 : .32f); };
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
                Ui.Sheet(Ui.Fill(page, "bg"), H("#0d0914")).raycastTarget = true; int n = 4; for (int i = 0; i < n; i++)
                {
                    var h = Houses[i]; RectTransform r; if (Tall) { float q = (Hg - 110) / n; r = Ui.Box(page, h.Name, TC, new Vector2(0, -100 - i * q), new Vector2(Wd - 30, q - 12)); } else { float w = (Wd + Hg * .10f) / n; r = Ui.Box(page, h.Name, ML, new Vector2(i * w - Hg * .05f + 5, 0), new Vector2(w + Hg * .10f - 14, Hg)); }
                    var p = Ui.Sheet(r, Color.white, Tall ? 0 : .14f); if (thumbs.TryGetValue("film_" + h.Id, out var t)) p.Set(t); p.Foot = new Color(.25f, .22f, .30f, 1); var d = Ui.Box(r, "sign", BC, new Vector2(Tall ? -Wd * .36f : -Hg * .05f, Tall ? 24 : 112), new Vector2(66, 66)); Ui.Sheet(d, h.Accent, 0, 66); Ui.Sign(Ui.Box(d, "s", C0, Vector2.zero, new Vector2(44, 44)), h.Id.ToString(), h.Id == 'X' ? Color.white : H("#1a1024")); Ui.Word(Ui.Box(r, "name", BC, new Vector2(Tall ? 40 : -Hg * .055f, Tall ? 30 : 58), new Vector2(Tall ? Wd * .6f : 300, 44)), h.Call, 27, Color.white, true, Tall ? TextAnchor.MiddleLeft : TextAnchor.MiddleCenter).gameObject.AddComponent<Shadow>(); Ui.Tap(p, () => Go(() => Film(h), h), .012f).Over = on => p.color = on ? Color.white : new Color(.88f, .88f, .92f);
                }
                Bar(null);
            }); yield break;
        }
        IEnumerator Film(House h)
        {
            var g = new GameObject("Film"); film0 = g.AddComponent<VideoPlayer>(); film0.source = VideoSource.Url; var u = Application.streamingAssetsPath + "/film/" + h.Id + ".mp4"; film0.url = u; film0.renderMode = VideoRenderMode.RenderTexture; if (!screen0) screen0 = new RenderTexture(1280, 720, 0); film0.targetTexture = screen0; film0.isLooping = false; film0.audioOutputMode = VideoAudioOutputMode.None; film0.playOnAwake = false; film0.skipOnDrop = true; bool bad = false; film0.errorReceived += (v, m) => { bad = true; Debug.LogWarning("FILM " + m); }; film0.Prepare(); float t0 = Time.realtimeSinceStartup; while (!film0.isPrepared && !bad && Time.realtimeSinceStartup - t0 < 8) yield return null; if (!bad) film0.Play(); bool over = false; var vp = film0;
            Turn("film", () => { Ui.Sheet(Ui.Fill(page, "bg"), Color.black).raycastTarget = true; float w = Mathf.Min(Wd, Hg * 16 / 9f); var s = Ui.Sheet(Ui.Box(page, "film", C0, Vector2.zero, new Vector2(w, w * 9 / 16)), Color.white); s.Set(bad ? thumbs["film_" + h.Id] : screen0); Ui.Round(page, "close", TR, new Vector2(-22, -20), 62, () => Go(Summons, null)); var again_ = Ui.Round(page, "play", C0, Vector2.zero, 96, () => { vp.time = 0; vp.Play(); over = false; }); again_.gameObject.SetActive(false); live = dt => { if (vp && vp.isPrepared && !vp.isPlaying && vp.time > 1) over = true; again_.gameObject.SetActive(over); }; });
        }

        // ---- each picture of the game
        void Tick(float dt)
        {
            if (!kit) return; if (Measure() && again != null && !Busy) again(); live?.Invoke(dt); if (Walk && !film && screen == "world") Steer(dt); Watch(dt); if (!film && Input.GetKeyDown(KeyCode.Escape) && !Busy && screen == "duel") { } else if (!film && Input.GetKeyDown(KeyCode.Escape) && !Busy && screen != "map") Go(Map, null);
        }
        IEnumerator Show(string what, Dictionary<string, string> o)
        {
            yield return Kit(); Measure(); char l = o.TryGetValue("l", out var q) ? q[0] : 'D'; int i = o.TryGetValue("i", out var n) ? int.Parse(n) : 0; if (what != "world" && what != "more" && what != "duel") Empty();
            switch (what) { case "map": yield return Map(); break; case "land": Turn("map", () => MapPage(l)); break; case "load": Turn("load", () => LoadPage(Of(l), o["p"])); break; case "world": Turn("world", () => WorldPage(Of(l), Land ? Land.Name : "park")); if (o.ContainsKey("end")) door.alpha = 1; break; case "hero": yield return Hero(l); break; case "units": yield return Units(l, i); break; case "summon": yield return Summons(); break; case "film": yield return Film(Of(l)); break; case "more": break; case "duel": chosen = l; BoardOut = !o.ContainsKey("bare"); { var at = o.TryGetValue("p", out var pn) ? pn : HomeOf(l); if (!Land || Land.Name != at) yield return Open(at); else Clear(); yield return Meet(at); Walk.S = rivalS - 3.4f; Walk.T = 0; Walk.Snap(); for (int k = 0; k < 3; k++) { Walk.Go(.02f); yield return null; } Challenge(); } break; } if (o.TryGetValue("wait", out var ws)) for (float t = float.Parse(ws, System.Globalization.CultureInfo.InvariantCulture); t > 0; t -= Time.deltaTime) { Tick(Time.deltaTime); yield return null; } if (what == "duel" && o.TryGetValue("put", out var put)) { int z = 0; foreach (var slug in put.Split('+')) { var info = Mythos.Rules.Book.Monsters.Find(x => x.Slug == slug && !x.Old); int p = z / 5; var go = new GameObject(slug); go.transform.SetPositionAndRotation(Board.Spot(p, z % 5), Quaternion.Euler(0, p * 180, 0)); go.transform.localScale = Board.ModelScale(info); game.Board.Pieces.Spawn("monsters/" + slug, go.transform); z++; } for (float t = 5; t > 0; t -= Time.deltaTime) { Tick(Time.deltaTime); yield return null; } }
        }
    }
}
