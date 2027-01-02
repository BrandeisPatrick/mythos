using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace Mythos.Prototype
{
    /// <summary>Where the story begins: four lands as tall slanted panels, the chosen one wide, its hero steps out of the frame. Below the name, one of two decks, and Begin.</summary>
    public partial class Boot
    {
        // where the head of each hero is in their picture, for the narrow panel
        static Vector2 Face(char c) => c == 'D' ? new Vector2(.672f, .60f) : c == 'F' ? new Vector2(.47f, .80f) : c == 'X' ? new Vector2(.69f, .68f) : new Vector2(.60f, .68f);
        IEnumerator OriginPage() => OriginPage('\0');
        IEnumerator OriginPage(char want)
        {
            yield return Wake(); Rest(); var far = new Dictionary<char, Texture2D>(); var near = new Dictionary<char, Texture2D>(); Texture2D paper = null; yield return Files.Picture("ui/plain.jpg", false, t => paper = t, true); foreach (var h in Houses) { var k = h.Id; yield return Files.Picture("ui/hb_" + k + ".jpg", false, t => far[k] = t, true); yield return Files.Picture("ui/hc_" + k + ".png", false, t => near[k] = t, true); }
            telling = false; chosen = want != 0 ? want : StorySaved(out var o, out _) ? o : LandOf(Mine).Id; var mine = LandOf(Mine); deckOf[mine.Id] = Array.IndexOf(mine.Decks, Mine); Turn("origin", () => OriginLook(paper, far, near)); live?.Invoke(0);
        }
        void OriginLook(Texture2D paper, Dictionary<char, Texture2D> far, Dictionary<char, Texture2D> near)
        {
            if (Upright()) return; var bg = Ui.Sheet(Ui.Fill(page, "cover"), Color.white); bg.Set(paper); bg.raycastTarget = true; var f = Head("CHOOSE YOUR ORIGIN", HomePage); bool low = Hg < 660, saved = StorySaved(out var was, out var wherewas);
            float top = low ? 92 : 104, foot = low ? 142 : 166, high = Fh - top - foot, slant = .14f, lean = slant * high, x0 = 30, room = Fw - 60 + lean * 3 - 3 * 16; // the panels lie over each other by their slant
            float Wide(bool on) => on ? room * .46f : room * .18f; var now = new float[4]; var panel = new RectTransform[4]; var land = new Plate[4]; var hero = new Plate[4]; var heroBox = new RectTransform[4]; var name = new Text[4]; var mark = new RectTransform[4]; var frame = new Plate[4]; var order = new[] { 'D', 'F', 'X', 'R' }; Action words = null; Touchable first = null;
            for (int i = 0; i < 4; i++)
            {
                var h = Of(order[i]); int q = i; now[i] = Wide(h.Id == chosen); var r = panel[i] = Ui.Box(f, h.Name, TL, Vector2.zero, new Vector2(now[i], high)); frame[i] = Ui.Sheet(Ui.Fill(r, "frame"), Ui.White, slant).Soft(24, 8, .22f); land[i] = Ui.Sheet(Ui.Fill(r, h.Name + " land"), Color.white, slant); land[i].Set(far[h.Id]); var lr = (RectTransform)land[i].transform; lr.offsetMin = new Vector2(7, 6); lr.offsetMax = new Vector2(-7, -6);
                heroBox[i] = Ui.Box(r, "hero", BC, new Vector2(0, 6), new Vector2(100, high)); hero[i] = Ui.Sheet(heroBox[i], Color.white, slant); hero[i].Set(near[h.Id]); mark[i] = Ui.Box(r, "mark", BL, new Vector2(20, 20), new Vector2(54, 54)); mark[i].pivot = C0; Ui.Sheet(mark[i], Ui.White, 0, 54).Soft(10, 4, .3f); Ui.Sign(Ui.Box(mark[i], "sign", C0, Vector2.zero, new Vector2(38, 38)), h.Id.ToString(), PinOf(h));
                name[i] = Ui.Word(Ui.Box(r, "name", BL, new Vector2(84, 16), new Vector2(240, 36)), h.Name, 27, Color.white, Ui.Fine, TextAnchor.MiddleCenter); var sh = name[i].gameObject.AddComponent<Shadow>(); sh.effectColor = new Color(0, 0, 0, .55f); sh.effectDistance = new Vector2(1.5f, -1.5f); var t = Ui.Tap(land[i], () => { if (chosen == h.Id) return; chosen = h.Id; words(); }, 0); t.Over = on => { if (chosen != h.Id) land[q].color = on ? Color.white : new Color(.80f, .82f, .88f); }; if (h.Id == chosen) first = t;
            }
            RectTransform say = null; words = () =>
            {
                var h = Of(chosen); panel[Array.IndexOf(order, chosen)].SetAsLastSibling(); if (say) Destroy(say.gameObject); say = Ui.Box(f, "say", BL, Vector2.zero, new Vector2(Fw, foot)); var g = say.gameObject.AddComponent<CanvasGroup>(); StartCoroutine(Fade(g, .2f)); float tall = low ? 118 : 138, wide = tall / 1.1f; bool go = saved && was == chosen;
                var big = Ui.Word(Ui.Box(say, "land", TL, new Vector2(34, low ? -14 : -20), new Vector2(400, 62)), h.Name, low ? 54 : 60, Ui.Ink, Ui.Fine); Ui.Sheet(Ui.Box(say, "line", TL, new Vector2(36, low ? -78 : -88), new Vector2(60, 7)), h.Accent, .5f); var under = Ui.Word(Ui.Box(say, "hero", TL, new Vector2(108, low ? -66 : -76), new Vector2(330, 32)), go ? Title(wherewas) : h.Hero, 24, Ui.Dim); if (go) { Ui.Sign(Ui.Box(under.transform, "pin", ML, new Vector2(0, 0), new Vector2(26, 26)), "pin", PinOf(h)); ((RectTransform)under.transform).anchoredPosition += new Vector2(0, 0); under.text = "      " + Title(wherewas); }
                float x = Mathf.Max(430, Fw * .40f); for (int i = 0; i < 2; i++) { int q = i; var d = h.Decks[i]; bool on = (deckOf.TryGetValue(h.Id, out var w) ? w : 0) == i; var r = Ui.Box(say, d, BL, new Vector2(x + i * (wide + 22), low ? 12 : 16), new Vector2(wide + 14, tall)); var p = Ui.Sheet(r, on ? Ui.White : new Color(1, .99f, .96f, 0), 0, 14); if (on) p.Soft(16, 5, .2f); var pic = Ui.Sheet(Ui.Box(r, "box", C0, Vector2.zero, new Vector2(wide, tall) * (on ? .97f : .88f)), Color.white); StartCoroutine(Put()); IEnumerator Put() { yield return Pack_(d); if (pic) pic.Set(packs[d]); } if (on) { var c = Ui.Box(r, "check", TR, new Vector2(8, 8), new Vector2(34, 34)); Ui.Sheet(c, Ui.Ink, 0, 34); Ui.Sign(Ui.Box(c, "s", C0, Vector2.zero, new Vector2(20, 20)), "check", Color.white); } Ui.Tap(p, () => { deckOf[h.Id] = q; words(); }, .03f); }
                var at = new Vector2(-44, low ? 30 : 42); var size = new Vector2(low ? 250 : 264, 82); void New() { Mine = DeckOf(h); Go(() => Story(h.Id), h); } void Begin() { if (saved) Ask("New story?", "Your story in " + Title(wherewas) + " ends here.", "Begin", "play", h.Accent, New); else New(); }
                var main = Ui.Main(say, "play", go ? "CONTINUE" : "BEGIN", BR, at, go ? size + new Vector2(20, 0) : size, h.Accent, () => { if (go) { Mine = DeckOf(h); Go(StoryOn, h); } else Begin(); }, out _); if (go) Ui.Pill(say, "plus", "New", BR, new Vector2(at.x - size.x - 52, at.y + 10), 62, Begin, Ui.White); Keys.Start(main); foreach (var n in name) n.gameObject.SetActive(true);
            };
            // the monsters of this land and its summon
            float bx = -24; foreach (var (sign, to) in new (string, Func<IEnumerator>)[] { ("summon", () => Film(Of(chosen))), ("units", () => Units(chosen, 0)) }) { var k = to; Ui.Round(f, sign, TR, new Vector2(bx, -18), 62, () => Go(k, Of(chosen)), Ui.White); bx -= 76; }
            words(); float came = 0; live = dt =>
            {
                came = Mathf.Min(1, came + dt * 2.2f); var m = Lean(); float x = x0; for (int i = 0; i < 4; i++)
                {
                    bool on = order[i] == chosen; now[i] = Mathf.Lerp(now[i], Wide(on), 1 - Mathf.Exp(-dt * 9)); float k = Mathf.Clamp01((now[i] - room * .18f) / (room * .28f)), e = Ease(came * 1.6f - i * .16f); var r = panel[i]; r.sizeDelta = new Vector2(now[i], high); r.anchoredPosition = new Vector2(x + (1 - e) * 120, -top); x += now[i] - lean + 16; land[i].Zoom = 1.25f - .15f * k; land[i].At = new Vector2(.5f, .5f) + m * .02f; land[i].SetVerticesDirty(); if (on) land[i].color = Color.Lerp(land[i].color, Color.white, .2f); else if (land[i].color == Color.white && !Input.mousePresent) land[i].color = new Color(.8f, .82f, .88f);
                    // narrow: the face, cut by the panel. wide: the whole figure, its head above the frame
                    var face = Face(order[i]); float over = Mathf.Lerp(0, low ? 20 : 30, k); hero[i].Slant = slant; heroBox[i].sizeDelta = new Vector2(now[i] - 14, high - 12 + over); heroBox[i].anchoredPosition = new Vector2(0, 6); hero[i].Zoom = Mathf.Lerp(1.28f, 1.0f, k); hero[i].At = Vector2.Lerp(face, new Vector2(Mathf.Clamp(face.x, .5f, .62f), .5f), k) - m * .012f + new Vector2(0, Mathf.Sin(Clock * .8f + i) * .003f); hero[i].SetVerticesDirty(); hero[i].color = on ? Color.white : land[i].color; name[i].color = new Color(1, 1, 1, Mathf.Clamp01(1 - k * 2)); float cut_ = (room * .18f - lean) / 2; name[i].rectTransform.anchoredPosition = new Vector2(cut_ + 4 - 120, 18); mark[i].anchoredPosition = Vector2.Lerp(new Vector2(cut_ + 12, 84), new Vector2(54, 50), k);
                }
            }; foreach (var l in land) l.color = new Color(.80f, .82f, .88f);
        }
    }
}
