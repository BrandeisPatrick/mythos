using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.IO.Compression;
using UnityEngine;

namespace Mythos.Prototype
{
    /// <summary>
    /// The rival in the street and the duel against them. The two duelists are not on the board: the ground belongs to the monsters. The duel itself is the game's own: its rules, board, decks, rival and movements.
    /// The station only lends the ground. The game's table keeps its own numbers; the land is seen by a second camera that stands
    /// where the table's camera would stand if one table unit were <see cref="K"/> metres.
    /// </summary>
    public partial class Boot
    {
        public const float K = .55f; public const int Ground = 9;
        MythosGame game; Station station; Walk rival; Vector3 courtAt; Quaternion courtTurn; float rivalS; House rivalOf; Transform rivalMark; public bool BoardOut = true;
        readonly List<GameObject> hidden = new List<GameObject>(); readonly Dictionary<string, bool> beaten = new Dictionary<string, bool>(); readonly Dictionary<char, int> deckOf = new Dictionary<char, int>();
        string DeckOf(House h) => h.Decks[deckOf.TryGetValue(h.Id, out var i) ? i : 0];
        static char Rival(string place, char me) { if (place == "street") return 'D'; if (place == "lane" || place == "camp") return 'D'; if (place == "curtain") return 'X'; if (place == "isle") return 'F'; var all = "FDXR".Replace(me.ToString(), ""); int i = Array.FindIndex(Places.All, p => p.Name == place); return all[i % 3]; }

        /// <summary>The game wakes once, out of sight.</summary>
        IEnumerator Wake()
        {
            if (!game) { MythosGame.Offered = Eight; MythosGame.Colours = (d, letters) => { var h = LandOf(d); if (h == null) return null; if (letters) return h.Id == 'D' ? Ui.Ink : Ui.White; return h.Id == 'F' ? H("#0f7f6c") : h.Id == 'D' ? H("#e0b04f") : h.Id == 'X' ? H("#5b2fa3") : H("#2f76c4"); }; var e = Mythos.Rules.Practice.Examples; e[0] = "Dragon"; e[1] = "Racer"; e[2] = "Bird"; e[3] = "Garden"; Mythos.Rules.Practice.Partner = d => d == "Racer" ? "Starship" : "Racer"; /* tried with every pair: with these two each lesson still has its summon ready */ game = new GameObject("Mythos").AddComponent<MythosGame>(); } while (!game.Loaded) yield return null; if (station == null && !away) game.Wait();
        }
        /// <summary>Where a duel stands in this land: at its station, or at the widest flat spot of the way.</summary>
        void Court()
        {
            Vector3 p; Vector3 tan; if (Land.Duel is Vector4 du) { p = new Vector3(du.x, du.y, du.z); courtTurn = Quaternion.Euler(0, -du.w * Mathf.Rad2Deg, 0); float near = 1e9f; for (float s = 0; s < Land.Length; s += .5f) { float d = (Land.At(s, out _).P - p).sqrMagnitude; if (d < near) { near = d; rivalS = s; } } courtAt = p; }
            else { float best = -99, s0 = Walk.S; for (float s = s0 + 11; s < Land.Length - 9; s += .5f) { var q = Land.At(s, out _); float flat = 0, wide = 9; for (float d = -5; d <= 5; d += .5f) { flat = Mathf.Max(flat, Mathf.Abs(Land.Point(s + d, 0, out _, out _).y - Land.Point(s, 0, out _, out _).y)); var w = Land.At(s + d, out _); wide = Mathf.Min(wide, Mathf.Min(w.L, w.R)); } float k = Mathf.Min(wide, 5) + Mathf.Min(Mathf.Min(q.L, q.R), 5) * .4f - flat * 7 - (s - s0) * .01f; if (k > best) { best = k; rivalS = s; } } p = Land.Point(rivalS, 0, out _, out tan); courtAt = p; courtTurn = Quaternion.LookRotation(tan); }
        }
        IEnumerator Meet(string place)
        {
            rival = null; if (!Land || Walk is Ride) yield break; yield return Wake(); char c = Rival(place, chosen); rivalOf = Of(c); Court();
            var r = new GameObject("Rival").AddComponent<Walk>(); r.transform.SetParent(Land.transform, false); yield return r.Begin(Land, c); if (!Land) yield break; r.S = rivalS; r.Place(courtAt, courtTurn.eulerAngles.y + 180); rival = r;
            var m = new GameObject("Mark"); m.transform.SetParent(Land.transform, false); rivalMark = m.transform; Sign3(m.transform, Ui.Pic("disc"), rivalOf.Deep, .55f, .9f); Sign3(m.transform, Ui.Pic(c.ToString()), Color.white, .36f, 1);
        }
        static void Sign3(Transform under, Texture t, Color c, float size, float a) { var g = new GameObject("Sign"); g.transform.SetParent(under, false); g.transform.localScale = Vector3.one * size; g.AddComponent<MeshFilter>().sharedMesh = Land.Quad; var r = g.AddComponent<MeshRenderer>(); var m = Ui.Shine(c, t ? t : Ui.Disc(), 1.1f, a); r.sharedMaterial = m; m.renderQueue = t ? 3120 : 3110; }
        float NearRival() => rival && Walk ? Mathf.Abs(Walk.S - rivalS) + Mathf.Abs(Walk.T) * .4f : 99;
        void KeepOff(float dt) // nobody runs through the rival
        {
            if (!rival || !Walk || station != null) return; rival.Go(dt); if (rivalMark) { rivalMark.rotation = Eye.transform.rotation; rivalMark.position = courtAt + Vector3.up * (2.35f + Mathf.Sin(Clock * 2) * .05f); } float d = Walk.S - rivalS; Walk.Meet = d > -6 && d < -.6f && Mathf.Abs(Walk.CamYaw) < 50 ? courtAt : (Vector3?)null; if (Mathf.Abs(d) < .9f && Mathf.Abs(Walk.T) < .75f) { float side = Walk.T >= 0 ? 1 : -1; Walk.T = Mathf.MoveTowards(Walk.T, side * .8f, .09f); }
        }

        // ---- the real duel, on this ground
        void Challenge() { if (!Busy && station == null && rival) { station = new Station(this); Turn("duel", () => { }); game.Play(DeckOf(Of(chosen)), DeckOf(rivalOf), station); } }
        void Watch(float dt) { if (station == null) return; station.See(dt); }
        void Clear() // the board goes, the street comes back
        {
            if (station == null) return; station.Drop(); station = null; Venue.Now = null; if (game) game.Wait(); foreach (var g in hidden) if (g) g.SetActive(true); hidden.Clear(); Eye.nearClipPlane = .08f; Eye.cullingMask = ~(1 << 5); if (Land) Land.Hush(0);
            if (rival && !InWorld) rival.Place(courtAt, courtTurn.eulerAngles.y + 180); Soil(false); if (InWorld) hero.Put(hero.P, hero.Yaw); else if (Walk) { Walk.Post = null; Walk.S = rivalS - 3.4f; Walk.T = 0; Walk.Snap(); }
        }
        IEnumerator BackToStreet() { var h = Of(chosen); var place = Land.Name; yield return Cover(h.Deep, h.Accent); Clear(); Turn("world", () => WorldPage(h, place)); yield return null; yield return Uncover(); }

        sealed class Station : Venue
        {
            readonly Boot b; Board board; Vector3 eye0; Quaternion turn0; float fov0, open, fold; readonly string place; GameObject slab, slots; Material stone; static Mesh slate; readonly List<Material> lines = new List<Material>();
            const float High = .42f; // the slate board stands this much above the ground, in table units
            readonly bool direct; Func<IEnumerator> next; bool gone; // direct: from the duel screen, without a walk
            public Station(Boot boot, bool direct_ = false) { b = boot; place = boot.SiteName; direct = direct_; }
            public override string Title => b.SiteTitle(place).ToUpperInvariant();
            public Action Done; /* a duel against a friend does not lead back to the street */ public override string Back => Done != null ? "Leave" : direct ? "Home" : "Back to the street";
            public override string Other => direct ? "Other decks" : null;
            public override void Others() => next = b.VersusPage;
            public override Transform Rival => null; // no figure: a direct attack aims at the life badge
            public override float RivalHeight => 1.85f / K;
            float Lift => Mathf.Lerp(.02f, High, Ease(fold)); Vector3 World(Vector3 table) => b.courtAt + b.courtTurn * ((table + Vector3.up * Lift) * K);
            internal override void Stand(Board table, Transform mount)
            {
                Drop(); board = table; eye0 = Eye.transform.position; turn0 = Eye.transform.rotation; fov0 = Eye.fieldOfView; open = 0;
                board.Eye.clearFlags = CameraClearFlags.Depth; board.Eye.cullingMask = ~(1 << 5 | 1 << Ground); board.Eye.depth = 1; board.Eye.enabled = false; Eye.cullingMask = 1 << Ground; b.Soil(true); foreach (var g in new[] { b.Walk ? b.Walk.gameObject : null, b.rival ? b.rival.gameObject : null, b.rivalMark ? b.rivalMark.gameObject : null }) if (g && g.activeSelf) { g.SetActive(false); b.hidden.Add(g); }
                fold = 0; Slate(mount); Slots();
                if (b.Land) foreach (Transform t in b.Land.GetComponentsInChildren<Transform>()) if (t.name.StartsWith("folk_") && t.gameObject.activeSelf) { var d = Quaternion.Inverse(b.courtTurn) * (t.position - b.courtAt) / K; if (Mathf.Abs(d.x) < 12.5f && d.z > -27 && d.z < 10.5f) { t.gameObject.SetActive(false); b.hidden.Add(t.gameObject); } }
            }
            /// <summary>The game's own slate and brass, cut in the stone of the land.</summary>
            void Slate(Transform mount)
            {
                if (!slate) { using var z = new GZipStream(new MemoryStream(Resources.Load<TextAsset>("Encounter").bytes), CompressionMode.Decompress); using var r = new BinaryReader(new BufferedStream(z)); slate = TerrainMap.ReadTile(r); slate.name = "Duel platform"; }
                stone = new Material(Resources.Load<Shader>("Encounter")); stone.SetTexture("_Inlay", Resources.Load<Texture2D>("DuelInlay")); var me = Of(b.chosen); var foe = b.rivalOf; stone.SetColor("_Home", me.Accent); stone.SetColor("_Away", foe.Accent); stone.SetFloat("_Station", 0); stone.SetFloat("_Dusk", 0); stone.SetFloat("_Unfold", 0);
                char c = b.LandHere(place); int row = c == 'F' ? 5 : c == 'D' ? 2 : c == 'X' ? 3 : 6; var q = c == 'F' ? ("#8d9a9e", "#d5e6e4", "#2fd8ac") : c == 'D' ? ("#d9ccb4", "#e9bd5e", "#8a55c8") : c == 'X' ? ("#3d3a4c", "#a49cc0", "#8a4be0") : ("#93a6bb", "#ecc763", "#59aaf2");
                stone.SetColor("_Region", H(q.Item1)); stone.SetColor("_Metal", H(q.Item2)); stone.SetColor("_Enamel", H(q.Item3)); stone.SetVector("_Cut", new Vector4(.2f, 1 - (row + .5f) / 8, b.courtAt.x, b.courtAt.z));
                slab = new GameObject("Slate and brass"); slab.transform.SetParent(mount, false); slab.AddComponent<MeshFilter>().sharedMesh = slate; slab.AddComponent<MeshRenderer>().sharedMaterial = stone; slab.SetActive(false);
            }
            /// <summary>With the board folded away only the outlines of the twenty places lie on the ground.</summary>
            void Slots()
            {
                slots = new GameObject("Places for cards"); slots.transform.SetParent(b.Root, false); slots.transform.SetPositionAndRotation(b.courtAt, b.courtTurn); bool bright = b.LandHere(place) != 'X'; // dark lines on a light floor, light ones at night
                for (int p = 0; p < 2; p++)
                {
                    var m = Ui.Shine(Color.Lerp((p == 0 ? Of(b.chosen) : b.rivalOf).Accent, bright ? Color.black : Color.white, bright ? .38f : .25f), Frame(), 1, bright ? 1 : .8f); m.renderQueue = 2470; lines.Add(m);
                    for (int z = 0; z < 5; z++) for (int r = 0; r < 2; r++) { var g = new GameObject("Place") { layer = Ground }; g.transform.SetParent(slots.transform, false); var at = Board.Spot(p, z, r == 1); float w = (r == 0 ? 1.87f : 1.69f) * K * 1.16f; g.transform.localPosition = new Vector3(at.x * K, .018f, at.z * K); g.transform.localRotation = Quaternion.Euler(90, 0, 0); g.transform.localScale = new Vector3(w, w * 1.42f, 1); g.AddComponent<MeshFilter>().sharedMesh = Land.Quad; var q = g.AddComponent<MeshRenderer>(); q.sharedMaterial = m; q.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; }
                }
            }
            static Texture2D frame; static Texture2D Frame()
            {
                if (frame) return frame; const int w = 128, h = 182; frame = new Texture2D(w, h, TextureFormat.RGBA32, true) { wrapMode = TextureWrapMode.Clamp, anisoLevel = 8 };
                for (int y = 0; y < h; y++) for (int x = 0; x < w; x++) { float ex = Mathf.Min(x + .5f, w - x - .5f), ey = Mathf.Min(y + .5f, h - y - .5f), cut = (ex + ey - 16) * .7071f, d = Mathf.Min(Mathf.Min(ex, ey), cut) - 4; float line = Mathf.Clamp01(2.6f - Mathf.Abs(d - 2.5f)), inn = d > 4 ? .10f : 0; frame.SetPixel(x, y, new Color(1, 1, 1, Mathf.Max(line, inn))); } frame.Apply(true); return frame;
            }
            public void Drop() { if (slots) UnityEngine.Object.Destroy(slots); if (stone) UnityEngine.Object.Destroy(stone); foreach (var m in lines) UnityEngine.Object.Destroy(m); lines.Clear(); slots = null; stone = null; }
            internal override void Unfold(float t) { open = Mathf.Max(open, t); board.OpenPlatform(t); }
            public void See(float dt)
            {
                if (!board || gone) return; fold = Mathf.MoveTowards(fold, b.BoardOut && open > .25f ? 1 : 0, dt * 1.7f); slab.SetActive(fold > .001f); stone.SetFloat("_Unfold", Mathf.SmoothStep(0, 1, fold)); slots.SetActive(fold < .98f); float k = Mathf.SmoothStep(0, 1, Mathf.Clamp01(open / .8f)); var e = board.Eye; var p = World(e.transform.position); var r = b.courtTurn * e.transform.rotation;
                Eye.transform.SetPositionAndRotation(Vector3.Lerp(eye0, p, k) + Vector3.up * (Mathf.Sin(k * Mathf.PI) * .6f), Quaternion.Slerp(turn0, r, k)); Eye.fieldOfView = Mathf.Lerp(fov0, e.fieldOfView, k); Eye.nearClipPlane = Mathf.Lerp(.08f, .6f, k); e.enabled = k >= .999f; if (b.Land) b.Land.Hush(k);
            }
            public override string Fold => b.BoardOut ? "Street" : "Board";
            public override void Folded() => b.BoardOut = !b.BoardOut;
            public override void Ended(int? winner) { if (winner == 0 && Done == null) b.beaten[place] = true; }
            public override void Leave() { if (Done != null) { b.Clear(); Done(); return; } if (direct) { gone = true; Online.Leave(); b.Busy = false; b.Go(next ?? b.HomePage, null); return; } b.Clear(); if (b.InWorld) { b.Turn("world", b.WorldHud); return; } var h = b.Of_(b.chosen); var at = place; b.Turn("world", () => b.WorldPage(h, at)); }
        }
        House Of_(char c) => Of(c);
    }
}
