using System;
using System.Collections;
using System.IO;
using UnityEngine;
using UnityEngine.UI;

namespace Mythos.Prototype
{
    /// <summary>
    /// The first screen, and what all white screens share. Left the menu, right the cover: ui/cover.jpg behind and ui/cover_figure.png in front, both of the
    /// same frame (2.4 wide to 1 high, the middle of the ring at two thirds). Without cover_figure.png the hero of your deck's land stands there.
    /// </summary>
    public partial class Boot
    {
        const string Site = "https://brandeispatrick.github.io/mythos/";
        static House LandOf(string deck) => Array.Find(Houses, h => Array.IndexOf(h.Decks, deck) >= 0);
        static string Named(string deck) => deck == "Garden" ? "Plant" : deck;
        static readonly string[] Eight = { "Dragon", "Topology", "Racer", "Starship", "Bird", "Trooper", "Garden", "Magician" };
        /// <summary>The deck you play with. The game remembers the same one.</summary>
        string Mine { get { var d = PlayerPrefs.GetString("deck", "Dragon"); return LandOf(d) != null ? d : "Dragon"; } set { PlayerPrefs.SetString("deck", value); PlayerPrefs.Save(); var h = LandOf(value); deckOf[h.Id] = Array.IndexOf(h.Decks, value); } }

        // ---- shared by the white screens
        Vector4 edge; Action back; // room for the camera notch and the home line of a phone: left, low, right, high
        void Edges()
        {
            edge = Vector4.zero; var s = Environment.GetEnvironmentVariable("SAFE"); if (!string.IsNullOrEmpty(s)) { var z = s.Split(','); edge = new Vector4(float.Parse(z[0]), float.Parse(z[1]), float.Parse(z[2]), float.Parse(z[3])) / unit; } else if (!Glass.targetTexture) { var a = Screen.safeArea; edge = new Vector4(a.xMin, a.yMin, Screen.width - a.xMax, Screen.height - a.yMax) / unit; } edge.y *= .5f;
        }
        float Fw => Wd - edge.x - edge.z; float Fh => Hg - edge.y - edge.w;
        RectTransform Frame() { var r = Ui.Fill(page, "frame"); r.offsetMin = new Vector2(edge.x, edge.y); r.offsetMax = new Vector2(-edge.z, -edge.w); return r; }
        static readonly Mood Still = new Mood { Bloom = 0, Vig = 0, Sat = 1, Gain = Vector3.one, Gamma = Vector3.one };
        void Rest() { Touch.Mood = Still; Eye.clearFlags = CameraClearFlags.SolidColor; Eye.backgroundColor = Ui.Paper; } // nothing in 3D behind a white screen
        /// <summary>A phone held upright: one sign and one line, on every white screen.</summary>
        bool Upright()
        {
            if (!Tall) return false; Ui.Sheet(Ui.Fill(page, "bg"), Ui.Paper).raycastTarget = true; Brand(page, C0, new Vector2(0, 150), 66); var r = Ui.Box(page, "turn", C0, new Vector2(0, -10), Vector2.one * 110); Ui.Sign(r, "turn", Ui.Gold); Ui.Word(Ui.Box(page, "line", C0, new Vector2(0, -120), new Vector2(600, 50)), "Turn your device", 36, Ui.Ink, Ui.Caps, TextAnchor.MiddleCenter); return true;
        }
        static RectTransform Brand(Transform under, Vector2 corner, Vector2 at, float high)
        {
            var r = Ui.Box(under, "brand", corner, at, new Vector2(high * 4.2f, high)); var t = Ui.Word(Ui.Box(r, "word", ML, new Vector2(high * 1.08f, 0), new Vector2(high * 3, high)), "MYTHOS", Mathf.RoundToInt(high * .82f), Ui.Ink, Ui.Fine); Ui.Sign(Ui.Box(r, "sign", ML, Vector2.zero, Vector2.one * high * .94f), "brand", Ui.Gold); r.sizeDelta = new Vector2(high * 1.08f + Ui.Long(t), high); return r;
        }
        /// <summary>The head of a white screen: the way back and, in the middle, its name.</summary>
        RectTransform Head(string title, Func<IEnumerator> to)
        {
            var f = Frame(); back = () => Go(to, null); Ui.Round(f, "back", TL, new Vector2(24, -18), 62, () => Go(to, null), Ui.White); if (title != null) Ui.Word(Ui.Box(f, "title", TC, new Vector2(0, -18), new Vector2(Fw - 300, 62)), title, 34, Ui.Ink, Ui.Caps, TextAnchor.MiddleCenter); return f;
        }
        /// <summary>One question on a white plate. Beside the plate means no.</summary>
        void Ask(string title, string line, string yes, string sign, Color edgeOf, Action act)
        {
            var was = back; var all = Ui.Fill(page, "ask"); var veil = Ui.Sheet(all, new Color(Ui.Ink.r, Ui.Ink.g, Ui.Ink.b, .42f)); var g = all.gameObject.AddComponent<CanvasGroup>(); g.ignoreParentGroups = true; void Shut() { back = was; foreach (var t in page.GetComponentsInChildren<Touchable>(true)) t.NoKeys = false; Keys.Forget(); if (all) Destroy(all.gameObject); } foreach (var t in page.GetComponentsInChildren<Touchable>()) t.NoKeys = true;
            Ui.Tap(veil, Shut, 0).NoKeys = true; var b = Ui.Box(all, "plate", C0, Vector2.zero, new Vector2(620, 270)); var p = Ui.Sheet(b, Ui.White, 0, 18).Soft(40, 14, .30f); p.raycastTarget = true; Ui.Sheet(Ui.Box(b, "line", TL, new Vector2(40, -36), new Vector2(54, 8)), edgeOf, .5f); Ui.Word(Ui.Box(b, "title", TL, new Vector2(40, -54), new Vector2(540, 52)), title, 36, Ui.Ink, Ui.Caps); var l = Ui.Word(Ui.Box(b, "text", TL, new Vector2(40, -108), new Vector2(540, 60)), line, 24, Ui.Dim, Ui.Read, TextAnchor.UpperLeft); l.horizontalOverflow = HorizontalWrapMode.Wrap;
            var no = Ui.Pill(b, null, "Not now", BL, new Vector2(34, 32), 66, Shut, Ui.Paper); var ok = Ui.Main(b, sign, yes, BR, new Vector2(-46, 30), new Vector2(240, 70), edgeOf, () => { Shut(); act(); }, out _); back = Shut; Keys.Forget(); Keys.Start(ok); StartCoroutine(Fade(g, .16f));
        }
        static IEnumerator Fade(CanvasGroup g, float time) { for (float t = 0; t < 1 && g; t += Time.unscaledDeltaTime / time) { g.alpha = t; yield return null; } if (g) g.alpha = 1; }
        static Vector2 Lean() => Input.mousePresent && !Application.isMobilePlatform ? new Vector2(Mathf.Clamp01(Input.mousePosition.x / Mathf.Max(1, Screen.width)) - .5f, Mathf.Clamp01(Input.mousePosition.y / Mathf.Max(1, Screen.height)) - .5f) : Vector2.zero; // where the mouse looks
        static IEnumerator Here(string path, Action<bool> done) // is there such a file? without a complaint if not
        {
            if (!Application.streamingAssetsPath.Contains("://")) { done(File.Exists(Path.Combine(Application.streamingAssetsPath, path))); yield break; }
            using var q = UnityEngine.Networking.UnityWebRequest.Head(Application.streamingAssetsPath + "/" + path); yield return q.SendWebRequest(); done(q.result == UnityEngine.Networking.UnityWebRequest.Result.Success);
        }

        // ---- the first screen
        bool? ownCover;
        IEnumerator HomePage()
        {
            yield return Wake(); Rest(); var h = LandOf(Mine); Texture2D far = null, near = null; yield return Files.Picture("ui/cover.jpg", false, t => far = t, true); if (ownCover == null) yield return Here("ui/cover_figure.png", b => ownCover = b); yield return Files.Picture(ownCover == true ? "ui/cover_figure.png" : "ui/hc_" + h.Id + ".png", false, t => near = t, true); Turn("home", () => HomeLook(h, far, near)); live?.Invoke(0);
        }
        void HomeLook(House h, Texture2D far, Texture2D near)
        {
            if (Upright()) return; var bg = Ui.Sheet(Ui.Fill(page, "cover"), Color.white); bg.Set(far); bg.raycastTarget = true; Plate fig; RectTransform fr; if (ownCover == true) { fr = Ui.Fill(page, "figure"); fig = Ui.Sheet(fr, Color.white); } else { fr = Ui.Box(page, "figure", BR, Vector2.zero, new Vector2(Hg * 1.5f, Hg)); fig = Ui.Sheet(fr, Color.white); } fig.Set(near);
            var f = Frame(); bool low = Hg < 660;
            // the name of the game on a plate that comes in from the right
            var mark = Ui.Box(page, "mark", BR, new Vector2(40, edge.y + 26), new Vector2(0, 62)); var mp = Ui.Sheet(mark, new Color(1, .99f, .96f, .94f), .2f).Soft(18, 6, .16f); var word = Brand(mark, ML, new Vector2(40, 1), 42); mark.sizeDelta = new Vector2(word.sizeDelta.x + 40 + 62 + edge.z, 62);
            // your deck
            var me = Ui.Box(f, "yours", TL, new Vector2(20, low ? -12 : -18), new Vector2(430, 92)); var mine = Ui.Sheet(me, new Color(1, .99f, .96f, 0), .2f); var crest = Ui.Sheet(Ui.Box(me, "crest", ML, new Vector2(22, 0), new Vector2(84, 84)), Color.white); crest.Set(Print("crest_" + Mine.ToLowerInvariant())); Ui.Word(Ui.Box(me, "over", TL, new Vector2(122, -3), new Vector2(200, 24)), "YOUR DECK", 17, Ui.Dim, Ui.Caps); var name = Ui.Word(Ui.Box(me, "name", TL, new Vector2(121, -25), new Vector2(300, 42)), Named(Mine), 36, Ui.Ink, Ui.Caps); Ui.Sign(Ui.Box(me, "go", TL, new Vector2(121 + Ui.Long(name) + 14, -35), new Vector2(24, 24)), "next", Ui.Dim); Ui.Word(Ui.Box(me, "land", TL, new Vector2(122, -67), new Vector2(200, 24)), h.Name, 20, Ui.Dim);
            var mt = Ui.Tap(mine, () => Go(() => Visit(Guest.Decks), h), .02f); mt.Over = on => mine.color = new Color(1, .99f, .96f, on ? .92f : 0);
            // the menu: one white band that runs to where you are
            var rows = new (string Word, string Sign, string Under, Action Do, bool Big)[] { ("DUEL", "s_duel", null, () => Go(VersusPage, null), true), ("STORY", "s_story", StorySaved(out _, out var at) ? Title(at) : null, () => Go(OriginPage, null), true), ("DECKS", "s_decks", null, () => Go(() => Visit(Guest.Decks), h), false), ("TUTORIAL", "s_learn", null, () => Go(() => Visit(Guest.Lessons), h), false) };
            float top = low ? 122 : 138, k = Mathf.Clamp((Fh - top - (low ? 26 : 96)) / 404, .8f, 1.3f), a = 114 * k, b = 88 * k, y = top; var band = Ui.Band(f, "band", TL, Vector2.zero, new Vector2(520, a), Ui.White, h.Accent); var bt = (RectTransform)band.transform.parent; var goes = Ui.Box(bt, "goes", MR, new Vector2(-52, 0), Vector2.one * 36); Ui.Sign(goes, "go", Ui.Ink); float want = 0, now = 0, tall = a, tallTo = a; bool first = true;
            for (int i = 0; i < rows.Length; i++)
            {
                var q = rows[i]; float high = q.Big ? a : b, mid = -(y + high / 2); y += high; var r = Ui.Box(f, q.Word, TL, new Vector2(0, mid + high / 2), new Vector2(430, high)); var hit = r.gameObject.AddComponent<Plate>(); hit.color = Color.clear; float s = (q.Big ? 82 : 64) * Mathf.Min(k, 1.15f); var si = Ui.Box(r, "sign", ML, new Vector2(84 - s / 2, 0), Vector2.one * s); Ui.Sheet(si, Color.white).Set(Ui.Pic(q.Sign)); bool two = q.Under != null; int big = Mathf.RoundToInt((q.Big ? 52 : 36) * Mathf.Min(k, 1.15f));
                Ui.Word(Ui.Box(r, "word", ML, new Vector2(141, two ? high * .11f : 0), new Vector2(300, high)), q.Word, big, Ui.Ink, Ui.Caps); if (two) Ui.Word(Ui.Box(r, "under", ML, new Vector2(143, -high * .25f), new Vector2(300, 30)), q.Under, 21, Ui.Dim); var t = Ui.Tap(hit, q.Do, 0); t.NoRing = true; t.Over = on => { if (on) { want = mid; tallTo = high; } si.localScale = Vector3.one * (on ? 1.08f : 1); }; if (i == 0) { want = now = mid; Keys.Start(t); }
            }
            // on the right the small things
            float x = -18; bool web = Application.platform == RuntimePlatform.WebGLPlayer || Environment.GetEnvironmentVariable("AS_WEB") == "1"; void Small(string sign, string text, float wide, Action act) { var r = Ui.Box(f, text, TR, new Vector2(x, low ? -8 : -12), new Vector2(wide, 92)); var p = Ui.Sheet(r, new Color(1, .99f, .96f, 0), 0, 16); Ui.Sheet(Ui.Box(r, "sign", TC, new Vector2(0, -8), new Vector2(54, 54)), Color.white).Set(Ui.Pic(sign)); Ui.Word(Ui.Box(r, "word", BC, new Vector2(0, 5), new Vector2(wide, 26)), text, 20, Ui.Ink, Ui.Loud, TextAnchor.MiddleCenter); Ui.Tap(p, act, .04f).Over = on => p.color = new Color(1, .99f, .96f, on ? .86f : 0); x -= wide + 8; }
            bool still = game && game.Quiet; Small(still ? "s_mute" : "s_sound", still ? "Muted" : "Sound", 96, () => { game.Quiet = !game.Quiet; game.Cue("tap"); again(); }); Small("s_cards", "Collection", 124, () => Go(() => Visit(Guest.Cards), h)); if (web) Small("s_load", "Download", 122, () => Application.OpenURL(Site));
            live = dt =>
            {
                now = Mathf.Lerp(now, want, 1 - Mathf.Exp(-dt * 18)); tall = Mathf.Lerp(tall, tallTo, 1 - Mathf.Exp(-dt * 18)); if (first) { now = want; tall = tallTo; first = false; } bt.sizeDelta = new Vector2(450 + 70 + edge.x, tall - 6); bt.anchoredPosition = new Vector2(-70 - edge.x, now + tall / 2 - 3); goes.anchoredPosition = new Vector2(-52 + Mathf.Sin(Clock * 3) * 3, 0);
                var m = Lean(); var drift = new Vector2(Mathf.Sin(Clock * .31f), Mathf.Cos(Clock * .23f)); float w = Wd / Hg / 2.4f / 1.04f; bg.Zoom = 1.04f; bg.At = new Vector2(2 / 3f - w / 6, .5f) + (drift * .0016f + m * .004f); bg.SetVerticesDirty(); if (ownCover == true) { fig.Zoom = 1.04f; fig.At = bg.At + drift * .0014f + m * .006f; fig.SetVerticesDirty(); } else { fr.localScale = Vector3.one * 1.025f; fr.anchoredPosition = new Vector2(Hg * .018f - m.x * 14 + drift.x * 3, -Hg * .016f - m.y * 8 + drift.y * 3); }
            };
        }
    }
}
