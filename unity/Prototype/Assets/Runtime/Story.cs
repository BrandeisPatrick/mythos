using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace Mythos.Prototype
{
    /// <summary>The story: one open world. You begin in the land you come from and go where you like, on foot, on the bike, by subway, bus or sky lift. M opens the map of the whole world.</summary>
    public partial class Boot
    {
        World world; Stroll hero; Crowd crowd; Ride2 ride2; Vector3? goal; float chartK, savedAt; bool told; Vector2 chartAt, chartTo; float chartFar = 1500, chartWant = 1500, pinch; string quarter = ""; public bool InWorld => world && hero;
        // where a story begins, in the numbers of that town; what the parts of the world are called
        static (char Area, Vector3 At, float Yaw) BirthOf(char c) => c == 'F' ? ('F', new Vector3(1.6f, .1f, 24), 0) : c == 'D' ? ('D', new Vector3(0, .1f, 110), 0) : c == 'X' ? ('X', new Vector3(0, .1f, 4), 0) : ('R', new Vector3(3.2f, .1f, 8), 0);
        static readonly (string Name, char Land, Vector2 At, float R)[] Quarters = { ("Freedom City", 'F', new Vector2(-700, 0), 250), ("The old town", 'D', new Vector2(0, -360), 125), ("The citadel", 'D', new Vector2(0, 20), 190), ("Dead city", 'X', new Vector2(430, 60), 215), ("Night camp", 'X', new Vector2(860, 0), 105), ("Crow Lane", 'X', new Vector2(735, 245), 110), ("Luna Park", 'X', new Vector2(770, -240), 110), ("The sky islands", 'R', new Vector2(0, 720), 230) };
        static (string Name, char Land) QuarterAt(World w, Vector3 p) { if (w.Road(p.x, p.z, out _, out _, out float y) && Mathf.Abs(y - p.y) < 1.5f) return ("The ring road", w.LandAt(p)); foreach (var q in Quarters) if ((new Vector2(p.x, p.z) - q.At).sqrMagnitude < q.R * q.R) return (q.Name, q.Land); char c = w.LandAt(p); return (c == 'F' ? "The bay" : c == 'D' ? "The golden hills" : c == 'X' ? "The dark fields" : "The green hills", c); }

        // ---- what is kept
        static bool StorySaved(out char origin, out string place) { var o = PlayerPrefs.GetString("story.origin", ""); place = PlayerPrefs.GetString("story.quarter", ""); origin = o.Length > 0 ? o[0] : ' '; return Of(origin) != null && PlayerPrefs.GetString("story.at", "") != ""; }
        void Remember(string place) { }
        void Save() { if (!InWorld || !told) return; var p = hero.P; PlayerPrefs.SetString("story.at", FormattableString.Invariant($"{p.x:0.0},{p.y:0.00},{p.z:0.0},{hero.Yaw:0}")); PlayerPrefs.SetString("story.quarter", QuarterAt(world, p).Name); PlayerPrefs.Save(); }

        /// <summary>A new story from this origin, with the deck in <see cref="Mine"/>.</summary>
        IEnumerator Story(char origin) { PlayerPrefs.SetString("story.origin", origin.ToString()); PlayerPrefs.DeleteKey("story.at"); yield return Tell(origin, null, 0); }
        /// <summary>The saved story goes on.</summary>
        IEnumerator StoryOn() { StorySaved(out char o, out _); var q = PlayerPrefs.GetString("story.at").Split(','); float F(int i) => float.Parse(q[i], System.Globalization.CultureInfo.InvariantCulture); yield return Tell(o, new Vector3(F(0), F(1), F(2)), F(3)); }
        bool telling;
        IEnumerator Tell(char who, Vector3? at, float yaw)
        {
            telling = true; told = false; chosen = who; var h = Of(who); Turn("load", () => LoadPage(h, HomeOf(who))); if (!film) yield return Uncover(); Busy = true; yield return Wake0(who, at, yaw, v => loaded?.Invoke(v));
            if (!film) yield return Cover(h.Deep, h.Accent); if (World.OneByOne) { var p = hero.P; float way = hero.Yaw; yield return Rides(h, p, null, false); hero.Mount(false); hero.Put(world.Open(p, 4), way); hero.Blind = false; } Turn("world", WorldHud); for (int i = 0; i < 3; i++) { WorldTick(.001f); yield return null; } told = true; StartCoroutine(Others());
        }
        /// <summary>Ground, roads and the land you stand in; the rest comes while you walk.</summary>
        IEnumerator Wake0(char who, Vector3? at, float yaw, Action<float> tell)
        {
            Close(); if (stage) { Destroy(stage); stage = null; } Eye.ResetProjectionMatrix(); Eye.clearFlags = CameraClearFlags.Skybox; Eye.fieldOfView = 48; Touch.Mood = new Mood { Vig = .12f, Bloom = .3f }; world = World.Make(); yield return world.Ground(); tell(.3f); var b = BirthOf(who); var p = at ?? world.Out(b.Area, b.At); if (!at.HasValue) yaw = world.TurnOf(b.Area) + b.Yaw; if (World.OneByOne) { tell(.6f); } else { yield return world.Bring('W'); tell(.5f); }
            var near = World.OneByOne ? new List<char>() : world.Around(p); float d = 0; foreach (char l in near) { yield return world.Bring(l); tell(.5f + .3f * ++d / near.Count); } var s = world.Open(p, 4); hero = new GameObject("Hero").AddComponent<Stroll>(); Walk = hero; yield return hero.Start_(world, who, s, yaw); tell(.8f); if (World.OneByOne) yield return Files.Bytes(hero.Bike ? "world/V.bytes" : "world/T.bytes", _ => { }); /* the way itself comes while the picture is still there, not behind a white sheet */ tell(.9f); while (Tiles.Waiting > 0) yield return null; crowd = Crowd.Make(world); world.Set(world.LookAt(hero.P)); hero.Go(.016f); chartK = 0; goal = null; quarter = ""; tell(1);
        }
        static float Flat(Vector3 a, Vector3 b) => new Vector2(a.x - b.x, a.z - b.z).magnitude;
        /// <summary>The far lands are fetched one after the other, the nearest first. A phone lets go of what lies far behind.</summary>
        IEnumerator Others()
        {
            var w = world; if (World.OneByOne) { yield return w.Horizon(); yield break; } while (w && world == w)
            {
                char best = ' '; float near = Level == 0 ? 520 : 1e9f; if (hero && !Hold) { foreach (char l in w.Lands) { if (l == 'W' || w.Areas.Exists(a => a.Land == l)) continue; float d = Flat(w.Place(l), hero.P); if (d < near) { near = d; best = l; } } if (Level == 0) foreach (char l in new List<char>(w.Lands)) if (l != 'W' && w.Has(l) && Flat(w.Place(l), hero.P) > 760) w.Leave(l); }
                if (best != ' ') yield return w.Bring(best); yield return new WaitForSecondsRealtime(best != ' ' ? .35f : 1.5f);
            }
        }

        // ---- every moment in the world
        static readonly Look Chart = Prototype.Look.Of('M');
        void WorldTick(float dt)
        {
            if (!InWorld) return; if (told && !Busy && !ride2) world.Pace(Time.unscaledDeltaTime); Lap(-1); bool duel = station != null, map = screen == "chart"; chartK = Mathf.MoveTowards(chartK, map ? 1 : 0, dt * (map ? 1.5f : 1.9f)); var at = ride2 ? ride2.At : hero.P; hero.Blind = chartK > 0 || ride2 || duel;
            if (!duel && !ride2) { if (map) { hero.Stick = Vector2.zero; hero.Go(dt); } else Steer(dt); } var look = ride2 ? ride2.Look(world) : world.LookAt(at);
            if (chartK > 0 && !ride2) { float k = Ease(chartK); hero.Blind = false; hero.Go(1e-5f); hero.Blind = true; Vector3 e0 = Eye.transform.position; var q0 = Eye.transform.rotation; float f0 = Eye.fieldOfView; chartFar = Mathf.Lerp(chartFar, chartWant, 1 - Mathf.Exp(-dt * 7)); chartAt = Vector2.Lerp(chartAt, chartTo, 1 - Mathf.Exp(-dt * 8)); float tilt = Mathf.Lerp(50, 64, Mathf.InverseLerp(300, 1900, chartFar)); var q1 = Quaternion.Euler(tilt, 0, 0); var e1 = new Vector3(chartAt.x, 0, chartAt.y) - q1 * Vector3.forward * chartFar; var p = Vector3.Lerp(e0, e1, k * k); p.y = Mathf.Lerp(e0.y, e1.y, k); Eye.transform.position = p; Eye.transform.rotation = Quaternion.Slerp(q0, q1, Mathf.Clamp01(k * 1.25f)); Eye.fieldOfView = Mathf.Lerp(f0, 40, k); look = Prototype.Look.Mix(look, Chart, Mathf.Clamp01(k * 1.4f - .2f)); }
            Eye.nearClipPlane = Mathf.Max(World.OneByOne ? .16f : .08f, chartK > 0 && !ride2 ? chartFar * .12f * chartK * chartK * chartK : 0);      // from high up the depth needs its precision for the ground
            if (ride2) ride2.Go(dt); Lap(0); world.Set(look); Shader.SetGlobalFloat("_Ride", ride2 && ride2.Train ? 1 : 0); if (!(ride2 && ride2.Under)) world.Draw(chartK > .2f ? (Level == 0 ? 2 : 5) : 1); Lap(1); if (crowd && !ride2) crowd.Go(dt, hero.P, Eye.transform.position, Eye.transform.forward, chartK > .3f || duel); Lap(2); savedAt += dt; if (savedAt > 5) { savedAt = 0; Save(); } if (goal.HasValue && Flat(goal.Value, hero.P) < 9) { goal = null; game?.Cue("tap"); }
            if (World.OneByOne && !duel && !map && !ride2 && told && !Busy) { char n = world.Around(hero.P)[0]; if (!world.Has(n) && Flat(world.Place(n), hero.P) < 400) { StartCoroutine(Through(n)); return; } }
            if (!duel && !ride2 && !siteBusy && told && (siteIn -= dt) < 0) { siteIn = .5f; StartCoroutine(Nearby()); } if (waits && waits.gameObject.activeSelf) waits.Idle(dt, hero.P);
        }
        float siteIn;
        public static House Of0(char c) => Of(c); public static void Badge(Transform m, House h) { Sign3(m, Ui.Pic("disc"), h.Deep, .55f, .9f); Sign3(m, Ui.Pic(h.Id.ToString()), Color.white, .36f, 1); }
        Vector2 OnGlass(Vector3 p, out bool front) { var s = Eye.WorldToScreenPoint(p); front = s.z > 0; return new Vector2(s.x / unit * Glass.pixelWidth / Mathf.Max(1, Eye.pixelWidth), s.y / unit * Glass.pixelHeight / Mathf.Max(1, Eye.pixelHeight)); }

        // ---- what lies on the glass while you walk
        static string SignOf(string kind) => kind == "sub" ? "sub" : kind == "bus" ? "bus" : kind == "lift" ? "lift" : kind == "map" ? "map" : kind == "bike" ? "bike" : "pin";
        static string NameOf(World.Spot s) => s.Kind == "sub" ? "Subway" : s.Kind == "bus" ? "Bus" : s.Kind == "lift" ? "Sky lift" : s.Kind == "map" ? "Map" : "Bike";
#if UNITY_WEBGL && !UNITY_EDITOR
        [System.Runtime.InteropServices.DllImport("__Internal")] static extern int MythosHasMouse(); static readonly bool Keyed = MythosHasMouse() == 1;
#else
        static bool Keyed => !Application.isMobilePlatform && !Input.touchSupported;
#endif
        void Letter(Component on, string k) { if (!Keyed) return; var r = Ui.Box(on.transform, "key", BR, new Vector2(6, -6), new Vector2(26, 26)); Ui.Sheet(r, Ui.Ink, 0, 8); Ui.Word(Ui.Box(r, "k", C0, new Vector2(0, 1), new Vector2(26, 26)), k, 17, Color.white, Ui.Loud, TextAnchor.MiddleCenter); }
        void WorldHud()
        {
            if (!InWorld) return; var h = Of(chosen); var f = Frame(); Ui.Round(f, "home", TL, new Vector2(24, -18), 62, () => { Save(); Go(HomePage, null); }); Letter(Ui.Round(f, "map", TL, new Vector2(100, -18), 62, OpenChart), "M"); float near = 0;
            var rr = Ui.Box(page, "ring", BL, new Vector2(54, 50), new Vector2(132, 132)); ring = Ui.Sheet(rr, new Color(1, 1, 1, .62f), 0, 132); ring.Ring = true; ring.Wide = 4; var kn = Ui.Box(rr, "knob", C0, Vector2.zero, new Vector2(58, 58)); knob = Ui.Sheet(kn, new Color(1, .99f, .96f, .74f), 0, 58); ring.gameObject.SetActive(!Keyed);
            // the name of the place, for a moment
            var tag = Ui.Box(f, "quarter", TC, new Vector2(0, -26), new Vector2(560, 84)); var tg = tag.gameObject.AddComponent<CanvasGroup>(); tg.alpha = 0; tg.blocksRaycasts = false; var name = Ui.Word(Ui.Box(tag, "name", TC, Vector2.zero, new Vector2(560, 56)), "", 44, Color.white, Ui.Caps, TextAnchor.MiddleCenter); var sh = name.gameObject.AddComponent<Shadow>(); sh.effectColor = new Color(.05f, .08f, .16f, .55f); sh.effectDistance = new Vector2(2, -2); var line = Ui.Sheet(Ui.Box(tag, "line", TC, new Vector2(0, -60), new Vector2(84, 6)), h.Accent, .5f); float stay = 0;
            // how to move, only in the first moments of a story
            CanvasGroup hint = null; float first = told || !Keyed ? 0 : 9; if (first > 0) { var hb = Ui.Box(f, "hint", BL, new Vector2(28, 34), new Vector2(430, 58)); hint = hb.gameObject.AddComponent<CanvasGroup>(); hint.blocksRaycasts = false; Ui.Sheet(hb, new Color(1, .99f, .96f, .92f), .14f).Soft(14, 5, .22f); float hx = 30; void Cap(string k) { var c = Ui.Box(hb, "cap", ML, new Vector2(hx, 0), new Vector2(32, 32)); Ui.Sheet(c, Ui.Ink, 0, 9); Ui.Word(Ui.Box(c, "k", C0, new Vector2(0, 1), new Vector2(32, 32)), k, 19, Color.white, Ui.Loud, TextAnchor.MiddleCenter); hx += 37; } void Say(string w, float wide) { Ui.Word(Ui.Box(hb, "w", ML, new Vector2(hx + 6, 1), new Vector2(wide, 40)), w, 23, Ui.Ink); hx += wide + 12; } Cap("W"); Cap("A"); Cap("S"); Cap("D"); Say("walk", 62); Say("drag to look", 150); }
            // bike, and the road that drives itself
            var bike = Ui.Round(f, "bike", BR, new Vector2(-30, 32), 84, () => { hero.Mount(!hero.Rides); again(); }, hero.Rides ? Ui.Ink : Ui.White, hero.Rides ? Color.white : Ui.Ink); Letter(bike, "B"); Text speed = null; if (hero.Rides) { var sp = Ui.Box(f, "speed", BR, new Vector2(-134, 42), new Vector2(150, 64)); Ui.Sheet(sp, new Color(1, .99f, .96f, .9f), .2f).Soft(14, 4, .2f); speed = Ui.Word(Ui.Box(sp, "word", C0, new Vector2(0, 1), new Vector2(150, 60)), "", 42, Ui.Ink, Ui.Caps, TextAnchor.MiddleCenter); var au = Ui.Round(f, "auto", BR, new Vector2(-36, 132), 72, () => { hero.Auto = !hero.Auto; again(); }, hero.Auto ? h.Accent : Ui.White); Letter(au, "R"); } else hero.Auto = false;
            // what can be done here
            var act = Ui.Band(f, "act", BC, new Vector2(0, 44), new Vector2(300, 74), new Color(1, .99f, .96f, .95f), h.Accent, .22f); var ab = (RectTransform)act.transform; var ag = ab.parent.gameObject.AddComponent<CanvasGroup>(); ag.alpha = 0; ag.blocksRaycasts = false; var asg = Ui.Sign(Ui.Box(ab, "sign", ML, new Vector2(38, 0), new Vector2(42, 42)), "sub", Ui.Ink); var aw = Ui.Word(Ui.Box(ab, "word", ML, new Vector2(98, 1), new Vector2(190, 60)), "", 29, Ui.Ink); World.Spot here = null; bool foe = false; void Use() { if (foe && !Busy) { Defy(); return; } if (here == null || Busy) return; if (here.Kind == "bike") { hero.Mount(!hero.Rides); again(); return; } if (here.Kind == "map") { OpenChart(); return; } from = here; OpenChart(); } Ui.Tap(act, Use, .03f); Letter(ab, "F");
            // where you want to go
            var gp = Ui.Box(f, "goal", BL, Vector2.zero, new Vector2(54, 54)); gp.pivot = C0; Ui.Sheet(gp, Ui.White, 0, 54).Soft(10, 4, .3f); Ui.Sign(Ui.Box(gp, "s", C0, Vector2.zero, new Vector2(32, 32)), "pin", Ui.Gold); var gw = Ui.Word(Ui.Box(gp, "m", C0, new Vector2(0, -42), new Vector2(140, 30)), "", 22, Color.white, Ui.Loud, TextAnchor.MiddleCenter); gw.gameObject.AddComponent<Shadow>().effectDistance = new Vector2(1.5f, -1.5f);
            live = dt =>
            {
                if (!InWorld) return; if (!Busy) { if (Input.GetKeyDown(KeyCode.M)) { OpenChart(); return; } if (Input.GetKeyDown(KeyCode.B)) { hero.Mount(!hero.Rides); again(); return; } if (hero.Rides && Input.GetKeyDown(KeyCode.R)) { hero.Auto = !hero.Auto; again(); return; } if ((here != null || foe) && (Input.GetKeyDown(KeyCode.F) || Input.GetKeyDown(KeyCode.Return))) { Use(); return; } }
                near -= dt; if (near < 0) { near = .15f; here = null; float best = 4.2f * 4.2f; foreach (var s in world.Spots) { float d = (s.At - hero.P).sqrMagnitude; if (d < best) { best = d; here = s; } } if (here != null) { aw.text = NameOf(here); asg.Set(Ui.Pic(SignOf(here.Kind))); } foe = waits && (waits.P - hero.P).sqrMagnitude < 30; if (foe) { aw.text = rivalOf.Hero; asg.Set(Ui.Pic("duel")); } var q = QuarterAt(world, hero.P); if (q.Name != quarter) { quarter = q.Name; name.text = q.Name; line.color = Of(q.Land).Accent; stay = 4; } }
                if (hint) { first -= dt; hint.alpha = Mathf.Clamp01(first); }
                stay -= dt; tg.alpha = Mathf.MoveTowards(tg.alpha, stay > 0 ? 1 : 0, dt * 2.2f); ag.alpha = Mathf.MoveTowards(ag.alpha, here != null || foe ? 1 : 0, dt * 6); ag.blocksRaycasts = here != null || foe; if (speed) speed.text = Mathf.RoundToInt(Mathf.Abs(hero.Pace) * 5.2f).ToString();
                gp.gameObject.SetActive(goal.HasValue); if (goal.HasValue) { var g = goal.Value; g.y = Mathf.Max(world.Height(g.x, g.z), world.Sea) + 3; var v = OnGlass(g, out bool front); if (!front) v = new Vector2(v.x < Wd / 2 ? Wd : 0, 110); gp.anchoredPosition = new Vector2(Mathf.Clamp(v.x - edge.x, 46, Fw - 46), Mathf.Clamp(v.y, 110, Fh - 110)); gw.text = Flat(g, hero.P) < 1000 ? Mathf.RoundToInt(Flat(g, hero.P)) + " m" : (Flat(g, hero.P) / 1000).ToString("0.0") + " km"; }
            };
        }

        // ---- duels: in every land somebody waits at the station, and the board stands on the ground of the world
        static readonly (string Id, string Name, char Area, Vector3 At, float Turn, char Who)[] Sites = { ("w_F", "City square", 'F', new Vector3(0, .15f, 154), 0, 'D'), ("w_D", "South square", 'D', new Vector3(0, 0, -33), 0, 'X'), ("w_X", "Camp gate", 'X', new Vector3(0, 0, -9), 0, 'R'), ("w_L", "Crow Lane", 'L', new Vector3(16, -.3f, 41), 0, 'D'), ("w_P", "Luna Park", 'P', new Vector3(0, -.05f, -8), 0, 'F'), ("w_R", "The sky islands", 'R', new Vector3(0, 7.45f, 117), 0, 'F') };
        int site = -1; Waits waits; bool siteBusy; public Transform Root => world ? world.transform : Land.transform; public string SiteName => world ? Sites[site].Id : Land.Name; string SiteTitle(string n) { foreach (var q in Sites) if (q.Id == n) return q.Name; return Places.Title(n); } char LandHere(string n) { foreach (var q in Sites) if (q.Id == n) return q.Area == 'L' || q.Area == 'P' ? 'X' : q.Area; return Places.Hero(n); }
        readonly Dictionary<GameObject, int> wasOn = new Dictionary<GameObject, int>();
        void Soil(bool on)
        {
            if (Land) { if (on) foreach (var t in Land.GetComponentsInChildren<Transform>(true)) t.gameObject.layer = Ground; return; } if (!world) return;
            if (on) { foreach (var t in world.GetComponentsInChildren<Transform>(true)) { wasOn[t.gameObject] = t.gameObject.layer; t.gameObject.layer = Ground; } Area.Layer = Ground; } else { foreach (var kv in wasOn) if (kv.Key) kv.Key.layer = kv.Value; wasOn.Clear(); Area.Layer = 0; } world.Dueling(on);
        }
        /// <summary>The nearest station gets its rival while you come near.</summary>
        IEnumerator Nearby()
        {
            siteBusy = true; int best = -1; float near = 75; for (int i = 0; i < Sites.Length; i++) if (world.Has(Sites[i].Area)) { float d = (world.Out(Sites[i].Area, Sites[i].At) - hero.P).magnitude; if (d < near) { near = d; best = i; } }
            if (best != site) { if (waits) Destroy(waits.gameObject); waits = null; rival = null; site = best; if (best >= 0) { var q = Sites[best]; var w = world; yield return Wake(); var at = w.Out(q.Area, q.At); at.y = w.Down(at.x, at.z, at.y + 1.5f); char c = q.Who == chosen ? q.Area == 'L' || q.Area == 'P' ? 'X' : q.Area : q.Who; if (c == chosen) c = chosen == 'D' ? 'F' : 'D'; rivalOf = Of(c); courtAt = at; courtTurn = Quaternion.Euler(0, w.TurnOf(q.Area) + q.Turn, 0); var r = new GameObject("Rival").AddComponent<Waits>(); r.transform.SetParent(w.transform, false); yield return r.Begin(w, c, at, courtTurn.eulerAngles.y + 180); if (!w || world != w) yield break; waits = r; rival = r; } }
            siteBusy = false;
        }
        void Defy() { if (Busy || station != null || !waits) return; hero.Mount(false); hero.Auto = false; waits.gameObject.SetActive(false); hidden.Add(waits.gameObject); if (hero.gameObject.activeSelf) { hero.gameObject.SetActive(false); hidden.Add(hero.gameObject); } station = new Station(this); Turn("duel", () => { }); game.Play(DeckOf(Of(chosen)), DeckOf(rivalOf), station); }

        // ---- the map: the camera goes up until the whole world lies below
        World.Spot from; // the stop you stand at, when you came to travel
        void OpenChart() { if (!InWorld || Busy) return; game?.Cue("tap"); chartTo = chartAt = new Vector2(70, 150); chartWant = 1900; chartFar = 1900; Turn("chart", ChartPage); }
        void CloseChart() { from = null; game?.Cue("tap"); Turn("world", WorldHud); }
        void ChartPage()
        {
            if (!InWorld) return; var h = Of(chosen); var hit = Ui.Sheet(Ui.Fill(page, "touch"), Color.clear); hit.raycastTarget = true; var f = Frame(); back = CloseChart; Letter(Ui.Round(f, "close", TL, new Vector2(24, -18), 62, CloseChart, Ui.White), "M"); var pins = new List<(RectTransform R, Func<Vector3> At, float Up, bool Small)>(); RectTransform plate = null; World.Spot to = null; var g0 = page.gameObject.AddComponent<CanvasGroup>(); g0.alpha = 0;
            void Choose(World.Spot s)
            {
                to = s; if (plate) Destroy(plate.gameObject); plate = null; if (s == null) return; var l = Of(s.Land); chartTo = new Vector2(s.At.x, s.At.z); chartWant = Mathf.Min(chartWant, 760); plate = Ui.Box(f, "plate", BC, new Vector2(0, 26), new Vector2(620, 104)); var p = Ui.Sheet(plate, Ui.White, .12f).Soft(24, 8, .25f); p.raycastTarget = true; Ui.Sheet(Ui.Box(plate, "edge", BL, new Vector2(8, 0), new Vector2(560, 6)), l.Accent, .5f); var c = Ui.Box(plate, "sign", ML, new Vector2(40, 2), new Vector2(64, 64)); Ui.Sheet(c, Ui.Ink, 0, 64); Ui.Sign(Ui.Box(c, "s", C0, Vector2.zero, new Vector2(40, 40)), SignOf(s.Kind), Color.white); Ui.Word(Ui.Box(plate, "land", ML, new Vector2(122, 14), new Vector2(260, 44)), l.Name, 34, Ui.Ink, Ui.Caps); Ui.Word(Ui.Box(plate, "kind", ML, new Vector2(123, -22), new Vector2(260, 30)), NameOf(s), 22, Ui.Dim); bool here = (s.At - hero.P).sqrMagnitude < 900; if (!here) { var m = Ui.Main(plate, "play", "RIDE", MR, new Vector2(-40, 4), new Vector2(200, 72), l.Accent, () => Travel(s), out _); Letter(m, "F"); } StartCoroutine(Fade(plate.gameObject.AddComponent<CanvasGroup>(), .16f));
            }
            // the four lands
            foreach (var (c, x, z, y) in new[] { ('F', -720f, 0f, 190f), ('D', 0f, 0f, 200f), ('X', 760f, 60f, 110f), ('R', 0f, 760f, 110f) }) { var l = Of(c); var r = Ui.Box(f, l.Name, BL, Vector2.zero, new Vector2(250, 60)); r.pivot = new Vector2(.5f, 0); var b = Ui.Sheet(Ui.Fill(r, "plate"), Ui.White, .16f).Soft(14, 5, .28f); var s = Ui.Box(r, "sign", ML, new Vector2(18, 0), new Vector2(44, 44)); Ui.Sheet(s, l.Id == 'X' ? H("#2b1a45") : l.Deep, 0, 44); Ui.Sign(Ui.Box(s, "s", C0, Vector2.zero, new Vector2(30, 30)), c.ToString(), Color.white); var t = Ui.Word(Ui.Box(r, "name", ML, new Vector2(74, 1), new Vector2(200, 50)), l.Name, 27, Ui.Ink, Ui.Fine); r.sizeDelta = new Vector2(74 + Ui.Long(t) + 26, 56); Ui.Sheet(Ui.Box(r, "edge", BL, new Vector2(4, 0), new Vector2(r.sizeDelta.x - 12, 5)), l.Accent, .16f); var at = new Vector3(x, y, z); Ui.Tap(b, () => { chartTo = new Vector2(at.x, at.z); chartWant = 620; }, .03f).Over = on => r.localScale = Vector3.one * (on ? 1.05f : 1); pins.Add((r, () => at, 0, false)); }
            // the stops
            foreach (var s in world.Spots) { if (s.Kind != "sub" && s.Kind != "lift") continue; var q = s; var r = Ui.Box(f, s.Kind, BL, Vector2.zero, new Vector2(46, 46)); r.pivot = C0; var b = Ui.Sheet(r, from != null ? Ui.Gold : Ui.Ink, 0, 46).Soft(8, 3, .3f); Ui.Sheet(Ui.Box(r, "in", C0, Vector2.zero, new Vector2(40, 40)), Ui.Ink, 0, 40); Ui.Sign(Ui.Box(r, "s", C0, Vector2.zero, new Vector2(27, 27)), SignOf(s.Kind), Color.white); Ui.Tap(b, () => Choose(q), .08f, 8); pins.Add((r, () => q.At, 2, true)); }
            // you, and where you want to go
            var me = Ui.Box(f, "you", BL, Vector2.zero, new Vector2(58, 58)); me.pivot = C0; Ui.Sheet(me, Ui.White, 0, 58).Soft(10, 4, .35f); var arrow = Ui.Box(me, "a", C0, Vector2.zero, new Vector2(38, 38)); Ui.Sign(arrow, "you", h.Id == 'X' ? H("#7a3fd0") : h.Id == 'F' ? H("#12a97e") : Ui.Gold); pins.Add((me, () => hero.P, 2, true)); var gp = Ui.Box(f, "goal", BL, Vector2.zero, new Vector2(56, 56)); gp.pivot = new Vector2(.5f, .1f); Ui.Sign(gp, "pin", H("#d9341f")); var t0 = Ui.Tap(hit, () => { if (plate) { Choose(null); return; } if (Flat3(Input.mousePosition, out var w0)) { if (goal.HasValue && Flat(goal.Value, w0) < 60) goal = null; else goal = w0; game?.Cue("tap"); } }, 0); t0.NoRing = t0.NoKeys = true;
            Vector2 was = Vector2.zero; bool drag0 = false; float moved = 0; bool Flat3(Vector3 m, out Vector3 w0) { var r = Eye.ScreenPointToRay(m); w0 = default; if (r.direction.y > -.02f) return false; w0 = r.GetPoint((r.origin.y - 2) / -r.direction.y); return Mathf.Abs(w0.x) < 1024 && Mathf.Abs(w0.z) < 1024; }
            if (from != null) { foreach (var s in world.Spots) if (s.Kind == from.Kind && s != from) { to = null; break; } }
            live = dt =>
            {
                if (!InWorld) return; g0.alpha = Mathf.Clamp01(chartK * 2.4f - 1.2f); if (!Busy && (Input.GetKeyDown(KeyCode.M) || from != null && false)) { CloseChart(); return; } if (!Busy && to != null && (Input.GetKeyDown(KeyCode.F) || Input.GetKeyDown(KeyCode.Return))) { if ((to.At - hero.P).sqrMagnitude > 900) { Travel(to); return; } }
                float per = chartFar * .00115f; var k = new Vector2(Input.GetAxisRaw("Horizontal"), Input.GetAxisRaw("Vertical")); chartTo += k * (dt * chartFar * .8f); chartWant = Mathf.Clamp(chartWant * (1 - Input.mouseScrollDelta.y * .06f), 260, 1950);
                if (Input.touchCount == 2) { float d = (Input.GetTouch(0).position - Input.GetTouch(1).position).magnitude; if (pinch > 0) chartWant = Mathf.Clamp(chartWant * pinch / Mathf.Max(1, d), 260, 1950); pinch = d; drag0 = false; } else { pinch = 0; if (Input.GetMouseButtonDown(0)) { was = Input.mousePosition; drag0 = true; moved = 0; } else if (Input.GetMouseButton(0) && drag0) { Vector2 m = Input.mousePosition; var d = (m - was) / unit; moved += d.magnitude; if (moved > 8) { chartTo -= new Vector2(d.x, d.y * 1.25f) * per; chartAt = chartTo; } was = m; } }
                chartTo = new Vector2(Mathf.Clamp(chartTo.x, -900, 900), Mathf.Clamp(chartTo.y, -700, 800)); foreach (var (r, at, up, small) in pins) { var v = OnGlass(at() + Vector3.up * up, out bool front); r.gameObject.SetActive(front); r.anchoredPosition = new Vector2(v.x - edge.x, v.y - edge.y); } arrow.localRotation = Quaternion.Euler(0, 0, -hero.Yaw); gp.gameObject.SetActive(goal.HasValue); if (goal.HasValue) { var v = OnGlass(goal.Value, out _); gp.anchoredPosition = new Vector2(v.x - edge.x, v.y - edge.y); }
            };
        }

        // ---- from stop to stop: you sit in the train while the other land is fetched
        void Travel(World.Spot to) { if (Busy || to == null) return; if (to.Kind == "lift" && (to.At - hero.P).sqrMagnitude > 200 * 200) from = null; StartCoroutine(Travels(to)); }
        IEnumerator Travels(World.Spot to)
        {
            var h = Of(to.Land); Busy = true; if (hero.Rides) hero.Mount(false); yield return Cover(Ui.Paper, h.Accent); bool lift = to.Kind == "lift" && world.Spots.FindAll(q => q.Kind == "lift").Count > 1 && Mathf.Abs(hero.P.x) < 60 && hero.P.z > 400; from = null; chartK = 0;
            yield return Rides(h, to.At, to, lift); hero.Put(world.Open(Before(to), 2), Facing(to)); hero.Blind = false; Turn("world", WorldHud); for (int i = 0; i < 3; i++) { WorldTick(.02f); yield return null; } Save(); yield return Uncover();
        }
        /// <summary>On the road into a land that is not there yet: the road goes through a tunnel until it is.</summary>
        IEnumerator Through(char land)
        {
            var h = Of(HouseAt(land)); Busy = true; bool rode = hero.Rides; Vector3 p = hero.P; float way = hero.Yaw; yield return Cover(Ui.Paper, h.Accent); yield return Rides(h, world.Place(land), null, false); if (!rode) hero.Mount(false); hero.Put(world.Open(p, 2), way); if (rode) hero.Run(30); hero.Blind = false; Turn("world", WorldHud); for (int i = 0; i < 3; i++) { WorldTick(.02f); yield return null; } Save(); yield return Uncover();
        }
        char HouseAt(char land) => land == 'L' || land == 'P' ? 'X' : land;
        /// <summary>The ride is the loading screen: it is as long as the next land needs, and short when everything is there.</summary>
        IEnumerator Rides(House h, Vector3 at, World.Spot to, bool lift)
        {
            skip = false; got = 0; here = false; lost = false; Turn("ride", () => RidePage(h, to != null ? NameOf(to) : "")); float t0 = Time.realtimeSinceStartup; if (to == null && hero.Bike) hero.Mount(true); yield return Ride2.Make(world, hero, to, lift, h, world.LookAt(at), r => ride2 = r); StartCoroutine(Fetch(at)); WorldTick(.016f); yield return null; yield return Uncover(); Busy = true;
            while (ride2 && !ride2.Done && !(skip && here)) { ride2.Ahead(got, here); yield return null; } while (!here) yield return null; yield return Cover(Ui.Paper, h.Accent); if (ride2) { ride2.End(); ride2 = null; } Debug.Log("RODE to " + h.Name + ", " + (Time.realtimeSinceStartup - t0).ToString("0.0") + " s");
        }
        float got; bool here, lost;
        /// <summary>Brings the land ahead while the ride goes on. In a browser the land behind is let go first. Without a line it tries again until there is one.</summary>
        IEnumerator Fetch(Vector3 at)
        {
            var want = world.Around(at); if (World.OneByOne) { foreach (char l in new List<char>(world.Lands)) if (l != 'W' && !want.Contains(l)) world.Leave(l); yield return Resources.UnloadUnusedAssets(); if (!world.Has('W')) want.Insert(0, 'W'); }
            for (int i = 0; i < want.Count; i++) for (int go = 0; !world.Has(want[i]); go++) { if (go > 0) { lost = true; yield return new WaitForSecondsRealtime(Mathf.Min(6, go * 2)); } int n = i; yield return world.Bring(want[i], v => { got = Mathf.Max(got, (n + v) / want.Count); }); if (world.Has(want[i])) lost = false; }
            while (Tiles.Waiting > 0) yield return null; got = 1; here = true;
        }
        bool skip; Vector3 Before(World.Spot s) => s.At + Quaternion.Euler(0, Facing(s), 0) * (s.Land == 'D' && s.Kind == "sub" ? new Vector3(-9, 0, 4.5f) : Vector3.forward * 3.2f); float Facing(World.Spot s) => s.Yaw;
        void RidePage(House to, string kind)
        {
            var f = Frame(); var b = Ui.Band(f, "to", BC, new Vector2(0, 40), new Vector2(380, 72), new Color(1, .99f, .96f, .94f), to.Accent, .2f); var r = (RectTransform)b.transform; var s = Ui.Box(r, "s", ML, new Vector2(36, 0), new Vector2(46, 46)); Ui.Sheet(s, to.Id == 'X' ? H("#2b1a45") : to.Deep, 0, 46); Ui.Sign(Ui.Box(s, "i", C0, Vector2.zero, new Vector2(31, 31)), to.Id.ToString(), Color.white); var name = Ui.Word(Ui.Box(r, "n", ML, new Vector2(100, 1), new Vector2(260, 60)), to.Name, 32, Ui.Ink, Ui.Fine);
            var line = Ui.Box(r, "line", BL, new Vector2(100, 11), new Vector2(230, 4)); Ui.Sheet(line, new Color(.1f, .16f, .28f, .14f), 0, 4); var full = Ui.Box(line, "full", ML, Vector2.zero, new Vector2(0, 4)); Ui.Sheet(full, to.Accent, 0, 4); Ui.Round(f, "skip", BR, new Vector2(-30, 34), 66, () => skip = true, Ui.White); var go = f.Find("skip"); float shown = 0; bool said = false, slow = false;
            live = dt => { shown = Mathf.MoveTowards(shown, got, dt * 1.6f); slow |= !here && shown < .9f; if (line.gameObject.activeSelf != slow) line.gameObject.SetActive(slow); full.sizeDelta = new Vector2(230 * shown, 4); if (go && go.gameObject.activeSelf != here) go.gameObject.SetActive(here); if (lost != said) { said = lost; name.text = lost ? "Waiting for the net" : to.Name; } if (Input.GetKeyDown(KeyCode.Return) || Input.GetKeyDown(KeyCode.Space)) skip = true; };
        }
    }

    /// <summary>Somebody who waits at a duel station and turns to whoever comes.</summary>
    public class Waits : Walk
    {
        World w; public Vector3 P; float home; Transform mark;
        public IEnumerator Begin(World world, char who, Vector3 at, float yaw) { w = world; Land = world.Hand; Who = who; yield return Dress(who); P = at; Yaw = home = yaw; body.position = at; var h = Boot.Of0(who); mark = new GameObject("Mark").transform; mark.SetParent(transform, false); Boot.Badge(mark, h); }
        public void Idle(float dt, Vector3 you) { if (!body) return; var d = you - P; float far = d.magnitude; Yaw = Mathf.LerpAngle(Yaw, far < 11 && far > .5f ? Mathf.Atan2(d.x, d.z) * Mathf.Rad2Deg : home, 1 - Mathf.Exp(-dt * 4)); body.position = P; speed = 0; Pose(dt, false, P.y, w.Glow(P)); mark.rotation = Boot.Eye.transform.rotation; mark.position = P + Vector3.up * (2.35f + Mathf.Sin(Boot.Clock * 2) * .05f); }
        public override void Go(float dt) { }
    }

    /// <summary>A ride between two stops: the subway under the world, or the gondola up to the islands.</summary>
    public class Ride2 : MonoBehaviour
    {
        World w; Stroll hero; bool lift, ready, bike; public bool Under => !lift; public bool Train => !lift && !bike; float t, e, ev, stop, ahead, z, x = 3.4f, vx, v = 24; int mouth = -1, last = -1; string crest; Look there; readonly List<string> row = new List<string>(); readonly List<(string, Vector3, float)> lay = new List<(string, Vector3, float)>(); System.Random dice = new System.Random(); Area tube, car; readonly List<(GameObject G, Figure F, Material M, float Speed)> folk = new List<(GameObject, Figure, Material, float)>(); Vector3 a, b; static readonly Vector3 Deep = new Vector3(0, -1500, 0); public float Part => lift ? e : Mathf.Min(t / 6, 1); public bool Done => lift ? ready && e > .992f : bike ? mouth >= 0 && z > mouth * 24 - 2 : stop >= 1; public void Ahead(float part, bool all) { ahead = Mathf.Max(ahead, part); ready = all; } public Vector3 At => lift ? Vector3.Lerp(a, b, e) : w.Out('D', Vector3.zero); static readonly Vector3 Below = new Vector3(0, -400, 0);
        public static IEnumerator Make(World w, Stroll hero, World.Spot to, bool lift, Boot.House h, Look there, Action<Ride2> got)
        {
            var r = new GameObject("Ride between").AddComponent<Ride2>(); r.w = w; r.hero = hero; r.lift = lift; r.bike = to == null && hero.Bike; r.there = there; r.crest = "rt_crest_" + h.Id; if (r.bike) { yield return w.Extra("V", Vector3.zero, x => r.tube = x); hero.Snap(); r.Go(.001f); while (Tiles.Waiting > 0) yield return null; got(r); yield break; } if (lift) { var lo = w.Spots.Find(s => s.Kind == "lift" && s.At.y < 20); var hi = w.Spots.Find(s => s.Kind == "lift" && s.At.y >= 20); bool up = to == hi; r.a = up ? lo.At : hi.At; r.b = up ? hi.At : lo.At; yield return w.Extra("G", r.a, x => r.car = x); }
            else { yield return w.Extra("T", Vector3.zero, x => r.tube = x); yield return w.Extra("C", Below, x => r.car = x); foreach (var (id, x, z, yaw) in new[] { ("man_D_0_idle", 1.05f, 2.6f, -90f), ("man_F_2_idle", -1.05f, -2.4f, 90f), ("man_R_0_idle", 1.0f, -4.1f, -60f), ("man_X_0_idle", -1.05f, 4.6f, 110f) }) { Figure f = null; yield return Figure.Get(id, q => f = q); if (f == null) continue; var g = new GameObject(id); g.transform.SetParent(r.transform, false); g.transform.SetPositionAndRotation(Below + new Vector3(x, .03f, z), Quaternion.Euler(0, yaw, 0)); var s = f.Stand(g.transform, Vector4.zero, out var m); r.folk.Add((g, f, m, .22f)); } }
            hero.Put(lift ? r.a : Below + new Vector3(-.25f, .03f, .3f), lift ? 0 : 25); while (Tiles.Waiting > 0) yield return null; got(r);
        }
        public Look Look(World world) { if (lift) return world.LookAt(At); if (bike) { var u = Prototype.Look.Of('U'); return mouth < 0 ? u : Prototype.Look.Mix(u, there, Mathf.SmoothStep(0, 1, (z - (mouth * 24 - 70)) / 62)); } return Prototype.Look.Of('T'); }
        /// <summary>The next piece of the way: never one of the last two again, and every third one belongs to where you go.</summary>
        string Piece(int i)
        {
            while (row.Count <= i) { int n = row.Count; var pool = bike ? new[] { "rt_sea", "rt_hall", "rt_gallery", "rt_works", "rt_plain", "rt_sea" } : new[] { "su_sea", "su_cave", "su_cross", "su_old", "sub_tunnel", "su_cave" }; string p = bike ? n < 3 ? "rt_plain" : n % 3 == 1 ? crest : null : n < 7 ? "sub_tunnel" : null; while (p == null) { p = pool[dice.Next(pool.Length)]; if (n > 1 && (row[n - 1] == p || row[n - 2] == p)) p = null; } row.Add(p); } return row[i];
        }
        void Ridden(float dt)
        {
            var c = Boot.Eye; float want = Boot.Me.Push?.x ?? Input.GetAxisRaw("Horizontal"); v = Mathf.MoveTowards(v, 46, dt * 12); vx = Mathf.Lerp(vx, (x > 6 && want > 0 || x < -6 && want < 0 ? 0 : want) * 9 + Mathf.Sin(t * .7f) * .5f, 1 - Mathf.Exp(-dt * 5)); x = Mathf.Clamp(x + vx * dt, -6.6f, 6.6f); z += v * dt;
            if (ready && t > 2.2f && mouth < 0) { mouth = Mathf.CeilToInt((z + 118) / 24); Piece(mouth); row[mouth] = "rt_mouth"; if (mouth > 3) row[mouth - 1] = crest; }
            int i0 = Mathf.FloorToInt(z / 24 + .5f); lay.Clear(); for (int i = Mathf.Max(0, i0 - 1); i < i0 + 10 && (mouth < 0 || i <= mouth); i++) { var p = Piece(i); lay.Add((p, Deep + Vector3.forward * (i * 24), (p == "rt_hall" || p == "rt_gallery" || p == "rt_works") && i % 2 == 1 ? 180 : 0)); } tube.Lay(lay);
            hero.Glide(Deep + new Vector3(x, 0, z), vx * 1.2f, vx / 7, v, dt); float far = 4.7f + (v - 24) * .03f; c.transform.position = Deep + new Vector3(x * .80f, 1.95f, z - far); c.transform.rotation = Quaternion.LookRotation(new Vector3(x * .15f, -.35f, far + 9)) * Quaternion.Euler(0, 0, -vx * .45f); c.fieldOfView = 54 + (v - 24) * .3f;
        }
        public void Go(float dt)
        {
            t += dt; if (bike) { Ridden(dt); return; } var c = Boot.Eye; float u;
            if (lift) { e = Mathf.SmoothDamp(e, ready ? 1 : .06f + .7f * ahead, ref ev, .8f, .21f, dt); u = e; var p = Rope(a.y < b.y ? e : 1 - e); car.Shift(p); var way = (b - a); way.y = 0; way.Normalize(); hero.Stand(p + Vector3.up * .28f, Mathf.Atan2(way.x, way.z) * Mathf.Rad2Deg, dt); var side = Vector3.Cross(Vector3.up, way); c.transform.position = p - way * (9.5f - u * 2) + side * (6 - u * 9) + Vector3.up * (4.2f - u * 1.5f); c.transform.rotation = Quaternion.LookRotation(p + way * 7 + Vector3.up * 1.2f - c.transform.position); c.fieldOfView = 52; return; }
            if (ready && t > 2.8f) stop += dt / 1.7f; u = 1 - Mathf.Exp(-t / 6); v = 26 * Mathf.SmoothStep(0, 1, t / 1.5f) * (1 - Mathf.SmoothStep(0, 1, stop)); run += v * dt; if (stop > 0 && last < 0) { last = Mathf.RoundToInt((run + 22) / 12); for (int i = last - 1; i <= last + 2; i++) { Piece(i + 6); row[i + 6] = "su_pass"; } }
            int i0 = Mathf.FloorToInt(run / 12); lay.Clear(); for (int i = i0 - 2; i < i0 + 8; i++) lay.Add((Piece(i + 6), Below + new Vector3(0, -.024f, i * 12 - run), 0)); tube.Lay(lay); float rock = Mathf.Sin(run * .52f) * .5f + Mathf.Sin(run * .31f); hero.Stand(Below + new Vector3(-.25f, .03f, .3f), 25, dt); foreach (var (g, f, m, s) in folk) { float q = t * s * f.Frames.Length; int i = (int)q % f.Frames.Length; var mf = g.GetComponentInChildren<MeshFilter>(); mf.sharedMesh = f.Frames[i]; m.SetFloat("_Mix", q - Mathf.Floor(q)); w.Hand.Paint(m, Vector3.one * .32f); }
            c.transform.position = Below + new Vector3(.62f + rock * .006f, 1.72f + rock * .004f, -3.9f + u * .7f); c.transform.rotation = Quaternion.LookRotation(Below + new Vector3(-.28f, 1.22f, 1.6f) - c.transform.position) * Quaternion.Euler(0, 0, rock * .25f); c.fieldOfView = 62;
        }
        static readonly Vector3[] rope = { new Vector3(-3.1f, 7.1f, 474), new Vector3(-3.1f, 32.25f, 520), new Vector3(-3.1f, 50.25f, 560), new Vector3(-3.1f, 55.4f, 589) };
        static Vector3 Rope(float e) { Vector3 P(float x) { x = Mathf.Clamp01(x) * 115; float z = 474 + x; int i = z < 520 ? 0 : z < 560 ? 1 : 2; return Vector3.Lerp(rope[i], rope[i + 1], (z - rope[i].z) / (rope[i + 1].z - rope[i].z)); } return (P(e - .05f) + P(e - .025f) + P(e) * 2 + P(e + .025f) + P(e + .05f)) / 6; }
        float run; public void End() { if (tube) Destroy(tube.gameObject); if (car) Destroy(car.gameObject); foreach (var q in folk) Destroy(q.M); Destroy(gameObject); }
        void LateUpdate() => Paint(); public void Paint() { if (tube) tube.Draw(Boot.Eye, 1, 30); if (car) car.Draw(Boot.Eye, 1, 30); }
    }
}
