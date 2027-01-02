using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace Mythos.Prototype
{
    /// <summary>
    /// The duel screen: your deck left, the other one right, a place below, then Start. The second tab makes a room for a friend or enters one; the line itself
    /// is <see cref="Online"/>. A duel from here stands at once at the station of its place, without the walk.
    /// </summary>
    public partial class Boot
    {
        const string Signs = "ACDEFGHJKMNPQRTUWXY34679"; const string Any = "surprise"; // letters that nobody mixes up
        static readonly string[] Stations = { "street", "curtain", "camp", "isle" };
        string Theirs { get { var d = PlayerPrefs.GetString("versus.deck", Any); return LandOf(d) != null ? d : Any; } set { PlayerPrefs.SetString("versus.deck", value); PlayerPrefs.Save(); } }
        string Where { get { var d = PlayerPrefs.GetString("versus.place", Any); return Array.IndexOf(Stations, d) >= 0 ? d : Any; } set { PlayerPrefs.SetString("versus.place", value); PlayerPrefs.Save(); } }
        bool withFriend; string typed = ""; bool joining; Mythos.Rules.Session friendDuel; bool listens;
        readonly Dictionary<string, Texture2D> packs = new Dictionary<string, Texture2D>();
        IEnumerator Pack_(string deck) { if (packs.TryGetValue(deck, out var t) && t) yield break; yield return Files.Picture("ui/box_" + deck.ToLowerInvariant() + ".png", false, x => packs[deck] = x, true); }
        IEnumerator Packs() { foreach (var d in Eight) yield return Pack_(d); }

        IEnumerator VersusPage()
        {
            yield return Wake(); Rest(); if (!listens) { listens = true; Online.Ready += s => { withFriend = true; Friendly(s, () => Go(VersusPage, null)); }; } Texture2D far = null; yield return Files.Picture("ui/court.jpg", false, t => far = t, true); yield return Pack_(Mine); yield return Pack_(Theirs); yield return Pack_(Any); Turn("versus", () => VersusLook(far)); live?.Invoke(0); StartCoroutine(Packs());
        }
        void VersusLook(Texture2D far)
        {
            if (Upright()) return; var bg = Ui.Sheet(Ui.Fill(page, "cover"), Color.white); bg.Set(far); bg.raycastTarget = true; var wash = new Plate[2]; for (int i = 0; i < 2; i++) { var r = Ui.Box(page, "wash", i == 0 ? ML : MR, new Vector2((i == 0 ? -1 : 1) * Hg * .3f, 0), new Vector2(Wd / 2 + Hg * .3f - 7, Hg)); wash[i] = Ui.Sheet(r, Color.clear, .18f); }
            var f = Head(null, () => { Online.Leave(); joining = false; typed = ""; return HomePage(); }); bool low = Hg < 660; float top = low ? 84 : 92, foot = low ? 112 : 126, tall = Fh - top - foot - (low ? 52 : 62), high = tall * 1.17f, wide = high / 1.1f, mid = -(top + (low ? 36 : 42) + tall / 2), cx = Mathf.Min(Fw * .262f, Fw / 2 - 190); var tick = new List<Action<float>>();
            // Computer or Friend
            var tabs = Ui.Box(f, "tabs", TC, new Vector2(0, -18), new Vector2(404, 62)); Ui.Sheet(tabs, Ui.White, 0, 62).Soft(16, 5, .18f); for (int i = 0; i < 2; i++) { int q = i; bool on = withFriend == (i == 1); var r = Ui.Box(tabs, i == 0 ? "Computer" : "Friend", ML, new Vector2(5 + i * 197, 0), new Vector2(197, 52)); var p = Ui.Sheet(r, on ? Ui.Ink : new Color(1, 1, 1, 0), 0, 52); var t = Ui.Word(Ui.Box(r, "word", C0, new Vector2(20, 1), new Vector2(160, 52)), i == 0 ? "Computer" : "Friend", 25, on ? Ui.White : Ui.Ink, Ui.Loud, TextAnchor.MiddleCenter); Ui.Sign(Ui.Box(r, "sign", C0, new Vector2(-Ui.Long(t) / 2 - 4, 0), new Vector2(30, 30)), i == 0 ? "mind" : "friend", on ? Ui.White : Ui.Ink); Ui.Tap(p, () => { if (withFriend == (q == 1)) return; withFriend = q == 1; Online.Leave(); joining = false; typed = ""; again(); }, .02f, 4); }

            // two decks face to face
            void Wash() { for (int i = 0; i < 2; i++) { var h = LandOf(i == 0 ? Mine : withFriend ? Any : Theirs); var c = h == null ? Ui.Mist : h.Id == 'X' ? H("#8a7ba8") : h.Accent; wash[i].color = new Color(c.r, c.g, c.b, h == null ? .16f : .10f); } }
            Plate vs0 = null, vs1 = null; void Sides() { Wash(); if (vs0) { vs0.color = LandOf(Mine).Accent; var o = LandOf(withFriend ? Any : Theirs); vs1.color = o != null ? o.Accent : Ui.Gold; } }
            Touchable Deck(bool mine, float at)
            {
                var hold = Ui.Box(f, mine ? "your deck" : "their deck", TC, new Vector2(at, 0), new Vector2(wide, Fh - foot)); Ui.Sheet(Ui.Box(hold, "shadow", TC, new Vector2(0, mid - high * .378f), new Vector2(wide * .72f, high * .075f)), new Color(.1f, .14f, .24f, .34f)).Set(Blur()); var r = Ui.Box(hold, "box", TC, new Vector2(0, mid + high / 2), new Vector2(wide, high)); var p = Ui.Sheet(r, Color.white); p.raycastPadding = new Vector4(wide * .18f, 0, wide * .18f, 0);
                var list = new List<string>(Eight); if (!mine) list.Insert(0, Any); string Now() => mine ? Mine : Theirs; p.Set(packs.TryGetValue(Now(), out var t0) ? t0 : null);
                // over the box: whose it is and where you are in the row
                Ui.Word(Ui.Box(hold, "whose", TC, new Vector2(0, -top + (low ? 8 : 6)), new Vector2(300, 28)), mine ? "YOUR DECK" : "OPPONENT", 19, Ui.Dim, Ui.Caps, TextAnchor.MiddleCenter); var dots = Ui.Box(hold, "dots", TC, new Vector2(0, -top + (low ? 8 : 6) - 30), new Vector2(300, 8)); var all = new List<Plate>(); for (int i = 0; i < list.Count; i++) { all.Add(Ui.Sheet(Ui.Box(dots, "dot", ML, new Vector2(150 + (i - list.Count / 2f) * 26 + 2, 0), new Vector2(22, 7)), Ui.Ink, .5f)); }
                float slide = 0, fade = 1, pull = 0; void Mark() { int n = list.IndexOf(Now()); for (int i = 0; i < all.Count; i++) { var h = LandOf(list[i]); all[i].color = i == n ? (h == null ? Ui.Gold : h.Id == 'D' ? H("#c08a24") : h.Accent) : new Color(Ui.Ink.r, Ui.Ink.g, Ui.Ink.b, .16f); } }
                void Move(int by) { var n = list[(list.IndexOf(Now()) + by + list.Count) % list.Count]; if (mine) Mine = n; else Theirs = n; StartCoroutine(Show_()); IEnumerator Show_() { yield return Pack_(n); if (p && Now() == n) { p.Set(packs[n]); slide = by * 70 + pull; fade = 0; Mark(); Sides(); } } Touchable.Click?.Invoke(); }
                float aw = Mathf.Min(wide * .30f + 66, Fw / 2 - cx - 36), ay = mid - tall * .30f + 32; var bt = Ui.Round(hold, "back", TC, new Vector2(-aw, ay), 64, () => Move(-1), Ui.White); var nt = Ui.Round(hold, "next", TC, new Vector2(aw, ay), 64, () => Move(1), Ui.White); bt.NoKeys = nt.NoKeys = true; var tp = Ui.Tap(p, null, .015f); tp.Side = Move; tp.Pull = v => pull = v * .6f; Mark();
                tick.Add(dt => { slide = Mathf.Lerp(slide, 0, 1 - Mathf.Exp(-dt * 14)); fade = Mathf.MoveTowards(fade, 1, dt * 6); r.anchoredPosition = new Vector2(slide + pull, mid + high / 2); p.color = new Color(1, 1, 1, fade * (1 - Mathf.Clamp01(Mathf.Abs(pull) / 400))); }); return tp;
            }
            Deck(true, -cx);
            if (!withFriend) Deck(false, cx); else FriendSide(f, mid, Mathf.Min(Fw / 2 - 116, 540), Mathf.Min(tall + 16, 470), low, tick);
            // the slanted sign between them
            var v = Ui.Box(f, "vs", TC, new Vector2(0, mid + 74), new Vector2(146, 88)); vs0 = Ui.Sheet(Ui.Box(v, "mine", ML, new Vector2(-13, 0), new Vector2(60, 88)), Ui.Gold, .25f); vs1 = Ui.Sheet(Ui.Box(v, "theirs", MR, new Vector2(13, 0), new Vector2(60, 88)), Ui.Gold, .25f); Ui.Sheet(Ui.Box(v, "plate", C0, Vector2.zero, new Vector2(146, 88)), Ui.Ink, .25f).Soft(20, 7, .26f); Ui.Word(Ui.Box(v, "word", C0, new Vector2(0, 2), new Vector2(146, 88)), "VS", 56, Ui.White, Ui.Caps, TextAnchor.MiddleCenter); Sides();

            // the place, then Start
            float tw = Mathf.Min(150, (Fw - 48 - (withFriend ? 0 : 290)) / 5 - 8), th = tw * .54f, x0 = 26; var rims = new List<(Plate Rim, Plate Pic, string Key)>(); RectTransform pin = null; var places = new List<string>(Stations); places.Insert(0, Any);
            void Pin_() { if (pin) Destroy(pin.gameObject); int i = places.IndexOf(Where); pin = Ui.Pin(f, Where == Any ? "Surprise" : Title(Where), new Vector2(0, 0), 36, Where == Any ? Ui.Gold : PinOf(Of(Places.Hero(Where)))); pin.anchorMin = pin.anchorMax = BL; float half = pin.sizeDelta.x / 2; pin.anchoredPosition = new Vector2(Mathf.Max(x0 + half, x0 + i * (tw + 6) + tw / 2), 20 + th + 10); foreach (var q in rims) { bool on = q.Key == Where; q.Rim.color = on ? Ui.Ink : new Color(1, .99f, .96f, .95f); q.Pic.color = on ? Color.white : new Color(.86f, .87f, .90f); } }
            for (int i = 0; i < places.Count; i++) { var k = places[i]; var r = Ui.Box(f, k, BL, new Vector2(x0 + i * (tw + 6), 20), new Vector2(tw, th)); var rim = Ui.Sheet(Ui.Box(r, "rim", C0, Vector2.zero, new Vector2(tw + 10, th + 8)), Ui.White, .18f).Soft(12, 4, .2f); var p = Ui.Sheet(Ui.Box(r, "picture", C0, Vector2.zero, new Vector2(tw, th)), Color.white, .18f); if (k == Any) { p.color = H("#d5e6f2"); Ui.Sign(Ui.Box(p.transform, "ask", C0, Vector2.zero, Vector2.one * th * .62f), "ask", Ui.Ink); } else if (thumbs.TryGetValue(k, out var t)) p.Set(t); rims.Add((rim, p, k)); Ui.Tap(p, () => { Where = k; Pin_(); }, .03f); }
            Pin_(); foreach (var q in rims) if (q.Key == Any) { var pic = q.Pic; tick.Add(_ => pic.color = H("#d5e6f2")); }
            if (!withFriend) { var go = Ui.Main(f, "duel", "START", BR, new Vector2(-40, 24), new Vector2(252, 84), LandOf(Mine).Accent, () => StartDuel(null), out _); Keys.Start(go); var strip = go.transform.parent.Find("edge").GetComponent<Plate>(); tick.Add(_ => strip.color = LandOf(Mine).Accent); if (!Busy) { } }
            live = dt => { var m = Lean(); bg.Zoom = 1.03f; bg.At = C0 + m * .006f; bg.SetVerticesDirty(); foreach (var t in tick) t(dt); if (friendDuel != null && !Busy) StartDuel(friendDuel); };
        }
        static Color PinOf(House h) => h.Id == 'D' ? H("#c08a24") : h.Id == 'F' ? H("#12a47c") : h.Id == 'R' ? H("#2f78c8") : H("#7136d8");
        static Texture2D blur; static Texture2D Blur() { if (blur) return blur; const int n = 64; blur = new Texture2D(n, n, TextureFormat.RGBA32, false) { wrapMode = TextureWrapMode.Clamp }; for (int y = 0; y < n; y++) for (int x = 0; x < n; x++) { float d = new Vector2(x - 31.5f, y - 31.5f).magnitude / 32; float a = Mathf.Clamp01(1 - d); blur.SetPixel(x, y, new Color(1, 1, 1, a * a * (3 - 2 * a))); } blur.Apply(); return blur; }

        // ---- a friend: make a room or enter one
        void FriendSide(RectTransform f, float mid, float wide, float high, bool low, List<Action<float>> tick)
        {
            var hold = Ui.Box(f, "friend", TC, new Vector2(Mathf.Max(92 + wide / 2, (92 + Fw / 2 - 30) / 2), mid + high / 2), new Vector2(wide, high)); var was = Online.Now; RectTransform inside = null; bool keys = Application.isMobilePlatform || Input.touchSupported || low || Environment.GetEnvironmentVariable("AS_PHONE") == "1"; Action<float> beat = null;
            void Show()
            {
                if (inside) Destroy(inside.gameObject); inside = Ui.Fill(hold, "inside"); beat = null; Keys.Forget(); var s = Online.Now;
                if (!joining && (s == Online.State.Off || s == Online.State.Lost))
                {
                    float h = (high - 24) / 2 - (string.IsNullOrEmpty(Online.Why) ? 0 : 22); void Big(float y, string sign, string word, string line, Color edgeOf, Action act) { var p = Ui.Band(inside, word, TC, new Vector2(0, y), new Vector2(wide - 30, h), Ui.White, edgeOf, .14f); var r = (RectTransform)p.transform; float d = Mathf.Min(104, h * .56f); var c = Ui.Box(r, "disc", ML, new Vector2(54, 0), Vector2.one * d); Ui.Sheet(c, Ui.Ink, 0, d); Ui.Sign(Ui.Box(c, "sign", C0, Vector2.zero, Vector2.one * d * .54f), sign, Ui.White); Ui.Word(Ui.Box(r, "word", ML, new Vector2(54 + d + 26, 18), new Vector2(300, 50)), word, 38, Ui.Ink, Ui.Caps); Ui.Word(Ui.Box(r, "line", ML, new Vector2(54 + d + 27, -22), new Vector2(300, 30)), line, 22, Ui.Dim, Ui.Read); Ui.Tap(p, act, .025f); }
                    Big(0, "plus", "CREATE ROOM", "Get a code for your friend", LandOf(Mine).Accent, () => { Online.Host(Mine); Show(); }); Big(-h - 24, "join", "JOIN", "Type your friend's code", Ui.Gold, () => { Online.Leave(); joining = true; typed = ""; Show(); }); if (!string.IsNullOrEmpty(Online.Why)) Ui.Word(Ui.Box(inside, "why", BC, new Vector2(0, 2), new Vector2(wide, 34)), Online.Why, 22, H("#a3402e"), Ui.Loud, TextAnchor.MiddleCenter); return;
                }
                var plate = Ui.Sheet(Ui.Fill(inside, "plate"), Ui.White, 0, 20); plate.Soft(30, 10, .20f); plate.raycastTarget = true; Ui.Round(inside, "close", TR, new Vector2(-14, -14), 54, () => { Online.Leave(); joining = false; typed = ""; Show(); }, Ui.Paper); float gap = 10, tile = Mathf.Min(86, (wide - 76 - 4 * gap) / 5), tall = tile * 1.22f;
                Text Head_(string t) => Ui.Word(Ui.Box(inside, "head", TC, new Vector2(0, low ? -20 : -28), new Vector2(wide, 40)), t, 28, Ui.Ink, Ui.Caps, TextAnchor.MiddleCenter);
                (Plate Tile, Text Letter)[] Tiles(float y) { var all = new (Plate, Text)[5]; for (int i = 0; i < 5; i++) { var r = Ui.Box(inside, "tile", TC, new Vector2((i - 2) * (tile + gap), y), new Vector2(tile, tall)); var p = Ui.Sheet(r, H("#eef1f4"), 0, 12); all[i] = (p, Ui.Word(Ui.Box(r, "letter", C0, new Vector2(0, 2), new Vector2(tile, tall)), "", Mathf.RoundToInt(tile * .72f), Ui.Ink, Ui.Caps, TextAnchor.MiddleCenter)); } return all; }
                if (!joining && (s == Online.State.Waiting || s == Online.State.Calling))
                {
                    Head_(s == Online.State.Calling ? "ONE MOMENT" : "ROOM CODE"); float y = -(high * .5f - tall * .78f); var all = Tiles(y); for (int i = 0; i < 5; i++) all[i].Letter.text = i < (Online.Code ?? "").Length ? Online.Code[i].ToString() : ""; if (s == Online.State.Waiting) { Touchable pill = null; void Copy(bool done) { if (pill) Destroy(pill.gameObject); pill = Ui.Pill(inside, done ? "check" : "copy", done ? "Copied" : "Copy", TC, new Vector2(0, y - tall - 20), 58, () => { GUIUtility.systemCopyBuffer = Online.Code; Copy(true); }, done ? H("#dff3ea") : Ui.Mist); } Copy(false); }
                    var wait = Ui.Word(Ui.Box(inside, "wait", BC, new Vector2(0, low ? 26 : 34), new Vector2(wide, 34)), "", 25, Ui.Dim, Ui.Loud, TextAnchor.MiddleCenter); var line = Ui.Box(inside, "run", BC, new Vector2(0, low ? 14 : 20), new Vector2(150, 5)); Ui.Sheet(line, Ui.Mist, 0, 3); var run = Ui.Box(line, "dot", ML, Vector2.zero, new Vector2(40, 5)); Ui.Sheet(run, LandOf(Mine).Accent, 0, 3); wait.text = s == Online.State.Calling ? "Opening a room…" : "Waiting for your friend…"; beat = _ => run.anchoredPosition = new Vector2(55 + 55 * Mathf.Sin(Clock * 2.4f), 0); return;
                }
                if (s == Online.State.Joined) { Head_("YOUR FRIEND IS HERE"); var r = Ui.Box(inside, "box", C0, new Vector2(0, -18), new Vector2(high * .66f / 1.1f, high * .66f)); Ui.Sheet(r, Color.white).Set(packs[Any]); beat = _ => r.localScale = Vector3.one * (1 + .015f * Mathf.Sin(Clock * 3)); return; }
                // five boxes for the code, and letters to press
                Head_("FRIEND'S CODE"); float ky = low ? -66 : -84; if (keys) { tile = Mathf.Min(tile, 62); tall = tile * 1.1f; } else ky = -(high * .5f - tall * .78f); var box = Tiles(ky); var note = Ui.Word(Ui.Box(inside, "note", TC, new Vector2(0, ky - tall - (keys ? 1 : 78)), new Vector2(wide, 30)), "", keys ? 19 : 23, Ui.Dim, Ui.Loud, TextAnchor.MiddleCenter);
                void Draw() { for (int i = 0; i < 5; i++) { box[i].Letter.text = i < typed.Length ? typed[i].ToString() : ""; box[i].Tile.color = i == typed.Length ? H("#dbe8f3") : H("#eef1f4"); } bool bad = Online.Now == Online.State.Lost; note.text = bad ? Online.Why : Online.Now == Online.State.Calling ? "Looking for the room…" : keys ? "" : "Type or paste the code"; note.color = bad ? H("#a3402e") : Ui.Dim; }
                void Put(char c) { c = char.ToUpperInvariant(c); if (Signs.IndexOf(c) < 0 || Online.Now == Online.State.Calling) return; if (Online.Now == Online.State.Lost) { Online.Leave(); typed = ""; } if (typed.Length >= 5) return; typed += c; if (typed.Length == 5) Online.Join(typed, Mine); Draw(); }
                void Erase() { if (Online.Now == Online.State.Calling) return; if (Online.Now == Online.State.Lost) Online.Leave(); if (typed.Length > 0) typed = typed.Substring(0, typed.Length - 1); Draw(); } void Paste() { var c = GUIUtility.systemCopyBuffer ?? ""; if (Online.Now == Online.State.Calling) return; Online.Leave(); typed = ""; foreach (var q in c) if (typed.Length < 5) Put(q); Draw(); }
                if (keys)
                {
                    float kw = (wide - 44 - 7 * 6) / 8, y0 = ky - tall - 32, kh = Mathf.Min(66, (high + y0 - 14 - 3 * 6) / 4); for (int i = 0; i < 24; i++) { char c = Signs[i]; var r = Ui.Box(inside, "key " + c, TL, new Vector2(22 + i % 8 * (kw + 6), y0 - i / 8 * (kh + 6)), new Vector2(kw, kh)); var p = Ui.Sheet(r, Ui.Mist, 0, 10); Ui.Word(Ui.Box(r, "c", C0, new Vector2(0, 1), new Vector2(kw, kh)), c.ToString(), Mathf.RoundToInt(kh * .56f), Ui.Ink, Ui.Caps, TextAnchor.MiddleCenter); var t = Ui.Tap(p, () => Put(c), -.06f, 3); }
                    void Wide(int col, string sign, string word, Action act) { var r = Ui.Box(inside, word, TL, new Vector2(22 + col * 4 * (kw + 6), y0 - 3 * (kh + 6)), new Vector2(4 * kw + 18, kh)); var p = Ui.Sheet(r, Ui.Paper, 0, 10); var t = Ui.Word(Ui.Box(r, "w", C0, new Vector2(18, 1), new Vector2(kw, kh)), word, 24, Ui.Ink, Ui.Loud, TextAnchor.MiddleCenter); Ui.Sign(Ui.Box(r, "s", C0, new Vector2(-Ui.Long(t) / 2 - 6, 0), Vector2.one * 30), sign, Ui.Ink); Ui.Tap(p, act, -.03f, 3); } Wide(0, "paste", "Paste", Paste); Wide(1, "erase", "Delete", Erase);
                }
                else Ui.Pill(inside, "paste", "Paste", TC, new Vector2(0, ky - tall - 20 + 2), 54, Paste, Ui.Mist);
                Draw(); beat = _ => { if (Busy) return; bool held = Input.GetKey(KeyCode.LeftCommand) || Input.GetKey(KeyCode.RightCommand) || Input.GetKey(KeyCode.LeftControl) || Input.GetKey(KeyCode.RightControl); if (held) { if (Input.GetKeyDown(KeyCode.V)) Paste(); return; } foreach (var c in Input.inputString) { if (c == '\b') Erase(); else Put(c); } };
            }
            Show(); tick.Add(dt => { if (Online.Now != was) { was = Online.Now; Show(); } beat?.Invoke(dt); });
        }

        // ---- to the table: the land of the station comes up behind a white page, then the duel begins as it does in the street
        void StartDuel(Mythos.Rules.Session friend) { if (Busy) return; friendDuel = null; string mine = Mine, theirs = friend != null ? friend.Decks[1] : Theirs, place = Where; if (friend != null) mine = friend.Decks[0]; if (theirs == Any) { var o = new List<string>(Eight); o.Remove(mine); theirs = o[UnityEngine.Random.Range(0, o.Count)]; } if (place == Any) place = Stations[UnityEngine.Random.Range(0, Stations.Length)]; StartCoroutine(Duelling(mine, theirs, place, friend)); }
        IEnumerator Duelling(string mine, string theirs, string place, Mythos.Rules.Session friend)
        {
            var h = LandOf(mine); yield return Cover(h.Deep, h.Accent); Empty(); chosen = h.Id; rivalOf = LandOf(theirs) ?? Houses[1]; var at = Of(Places.Hero(place)); Turn("load", () => LoadPage(at, place)); yield return Uncover(); Busy = true; yield return Open(place, t => loaded?.Invoke(t)); if (!Land) { yield return VersusPage(); Busy = false; yield break; }
            yield return Wake(); Court(); if (Walk) { Walk.S = Mathf.Max(0, rivalS - 4.6f); Walk.T = 0; Walk.Snap(); foreach (var r in Walk.GetComponentsInChildren<Renderer>()) r.enabled = false; } Land.Hush(0); yield return Cover(h.Deep, h.Accent); Turn("duel", () => { }); for (int i = 0; i < 4; i++) yield return null; station = new Station(this, true); if (friend != null) game.Play(friend, station); else game.Play(mine, theirs, station); yield return Uncover();
        }
    }
}
