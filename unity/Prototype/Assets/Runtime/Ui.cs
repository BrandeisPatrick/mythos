using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

namespace Mythos.Prototype
{
    /// <summary>
    /// A plate with slanted or round sides; a picture on it fills it and is cut, never squeezed. Its edge fades over one pixel, because the glass has no
    /// smoothing of its own. With <see cref="Soft"/> it throws a soft shadow: that is drawn only round the plate, so that see-through plates stay clear.
    /// </summary>
    [RequireComponent(typeof(CanvasRenderer))]
    public class Plate : MaskableGraphic
    {
        public Texture Tex; public float Slant, Round, Zoom = 1; public Vector2 At = new Vector2(.5f, .5f); public Color Foot = Color.clear; public bool Ring; public float Wide = 3;
        public float Soft, Drop = 5; public Color Shade = new Color(.10f, .16f, .28f, .20f); readonly List<Vector2> p = new List<Vector2>(), g = new List<Vector2>(), m = new List<Vector2>();
        public override Texture mainTexture => Tex ? Tex : s_WhiteTexture;
        public void Set(Texture t) { Tex = t; SetAllDirty(); }
        void Edge(Rect r) // the corners, against the clock, and the way out at each of them
        {
            p.Clear(); m.Clear(); float k = Slant * r.height;
            if (Round > 0) { float q = Mathf.Min(Round, Mathf.Min(r.width, r.height) / 2); int n = q > 30 ? 16 : q > 12 ? 9 : 5; for (int j = 0; j < 4; j++) { var c = new Vector2(j == 0 || j == 3 ? r.xMax - q : r.xMin + q, j < 2 ? r.yMax - q : r.yMin + q); for (int i = 0; i <= n; i++) { float a = (j + i / (float)n) * Mathf.PI / 2; var d = new Vector2(Mathf.Cos(a), Mathf.Sin(a)); p.Add(c + d * q); m.Add(d); } } return; }
            p.Add(new Vector2(r.xMax, r.yMax)); p.Add(new Vector2(r.xMin + k, r.yMax)); p.Add(new Vector2(r.xMin, r.yMin)); p.Add(new Vector2(r.xMax - k, r.yMin));
            for (int i = 0; i < 4; i++) { Vector2 a = (p[i] - p[(i + 3) % 4]).normalized, b = (p[(i + 1) % 4] - p[i]).normalized; var na = new Vector2(a.y, -a.x); var nb = new Vector2(b.y, -b.x); m.Add((na + nb) / Mathf.Max(.25f, 1 + Vector2.Dot(na, nb))); }
        }
        protected override void OnPopulateMesh(VertexHelper h)
        {
            h.Clear(); var r = GetPixelAdjustedRect(); if (r.width <= .01f || r.height <= .01f) return; Edge(r); int n = p.Count; float f = .5f * Ui.Pixel;
            void Loop(float off, Vector2 move, Color c, Func<Vector2, Vector2> uv = null) { for (int i = 0; i < n; i++) { var q = p[i] + (off > 2 ? Vector2.ClampMagnitude(m[i], 1) : m[i]) * off + move; h.AddVert(q, c, uv == null ? Vector2.zero : uv(q)); } }
            void Sew(int a, int b) { for (int i = 0; i < n; i++) { int j = (i + 1) % n; h.AddTriangle(a + i, b + i, b + j); h.AddTriangle(a + i, b + j, a + j); } }
            Color Thin(Color c, float k) { c.a *= k; return c; }
            if (Soft > 0 && !Tex) { var s = Shade; s.a *= color.a; int a = h.currentVertCount; Loop(-f, Vector2.zero, s); Loop(Soft * .22f, new Vector2(0, -Drop * .5f), Thin(s, .55f)); Loop(Soft * .55f, new Vector2(0, -Drop * .85f), Thin(s, .18f)); Loop(Soft, new Vector2(0, -Drop), Thin(s, 0)); Sew(a, a + n); Sew(a + n, a + 2 * n); Sew(a + 2 * n, a + 3 * n); }
            int o = h.currentVertCount;
            if (Ring) { Loop(f, Vector2.zero, Thin(color, 0)); Loop(-f, Vector2.zero, color); Loop(f - Wide, Vector2.zero, color); Loop(-f - Wide, Vector2.zero, Thin(color, 0)); for (int i = 0; i < 3; i++) Sew(o + (i + 1) * n, o + i * n); return; }
            float w = 1, t = 1; if (Tex) { float a = Tex.width / (float)Tex.height, b = r.width / Mathf.Max(1, r.height); if (a > b) w = b / a; else t = a / b; } w /= Zoom; t /= Zoom; float u0 = Mathf.Clamp(At.x - w / 2, 0, 1 - w), v0 = Mathf.Clamp(At.y - t / 2, 0, 1 - t); var mid = r.center; Color C(Vector2 q) => Foot.a <= 0 ? color : Color.Lerp(Foot * color, color, Mathf.Clamp01((q.y - r.yMin) / r.height * 1.6f)); Vector2 T(Vector2 q) => new Vector2(Mathf.Clamp01(u0 + (q.x - r.xMin) / r.width * w), Mathf.Clamp01(v0 + (q.y - r.yMin) / r.height * t));
            h.AddVert(mid, C(mid), T(mid)); int b0 = h.currentVertCount; for (int i = 0; i < n; i++) { var q = p[i] - m[i] * f; h.AddVert(q, C(q), T(q)); } for (int i = 0; i < n; i++) { var q = p[i] + m[i] * f; h.AddVert(q, Thin(C(q), 0), T(q)); } for (int i = 0; i < n; i++) h.AddTriangle(o, b0 + i, b0 + (i + 1) % n); Sew(b0, b0 + n);
        }
    }

    /// <summary>Answers to the finger: grows a little, then does its work. The keys walk over the same parts (see <see cref="Keys"/>).</summary>
    public class Touchable : MonoBehaviour, IPointerClickHandler, IPointerDownHandler, IPointerUpHandler, IPointerEnterHandler, IPointerExitHandler, IDragHandler, IEndDragHandler
    {
        public Action Do; public Action<bool> Over; public Action<int> Side; public Action<float> Pull; public float Grow = .05f; public bool NoKeys, NoRing; float now, want; public static Action Click;
        public void OnPointerClick(PointerEventData e) { if (!e.dragging || (e.position - e.pressPosition).sqrMagnitude < 400) Press(); }
        public void Press() { if (Do == null) return; Click?.Invoke(); Do(); }
        public void OnPointerDown(PointerEventData e) => want = -1; public void OnPointerUp(PointerEventData e) => want = 0;
        public void OnPointerEnter(PointerEventData e) { Hot(true); }
        public void OnPointerExit(PointerEventData e) { Hot(false); }
        public void Hot(bool on) { want = on ? 1 : 0; Over?.Invoke(on); }
        public void OnDrag(PointerEventData e) { Pull?.Invoke((e.position.x - e.pressPosition.x) * Ui.Pixel); }
        public void OnEndDrag(PointerEventData e) { float x = (e.position.x - e.pressPosition.x) * Ui.Pixel; Pull?.Invoke(0); if (Side != null && Mathf.Abs(x) > 50) Side(x < 0 ? 1 : -1); }
        void Update() { now = Mathf.Lerp(now, want, 1 - Mathf.Exp(-Time.unscaledDeltaTime * 16)); transform.localScale = Vector3.one * (1 + now * Grow); }
        void OnDisable() { now = want = 0; transform.localScale = Vector3.one; }
    }

    /// <summary>The arrow keys go from part to part, Enter presses. A ring shows where they are; the mouse takes it away again.</summary>
    public static class Keys
    {
        static Touchable at; static RectTransform ring; static Vector3 mouse; public static bool Shown => ring;
        public static void Forget() { at = null; if (ring) UnityEngine.Object.Destroy(ring.gameObject); ring = null; }
        public static void Start(Touchable t) { at = t; }
        public static void Look(RectTransform page, bool enter = true)
        {
            if (!page) return; if ((Input.mousePosition - mouse).sqrMagnitude > 9 || Input.GetMouseButtonDown(0)) { mouse = Input.mousePosition; if (ring) { if (at) at.Hot(false); UnityEngine.Object.Destroy(ring.gameObject); ring = null; } }
            var d = new Vector2((Input.GetKeyDown(KeyCode.RightArrow) ? 1 : 0) - (Input.GetKeyDown(KeyCode.LeftArrow) ? 1 : 0), (Input.GetKeyDown(KeyCode.UpArrow) ? 1 : 0) - (Input.GetKeyDown(KeyCode.DownArrow) ? 1 : 0));
            if (enter && at && at.isActiveAndEnabled && (Input.GetKeyDown(KeyCode.Return) || Input.GetKeyDown(KeyCode.KeypadEnter))) { at.Press(); return; } if (d != Vector2.zero) Go(page, d);
        }
        public static void Enter() { if (at && at.isActiveAndEnabled) at.Press(); }
        public static void Go(RectTransform page, Vector2 d)
        {
            d.y = d.x != 0 ? 0 : d.y;
            if (at && at.Side != null && d.x != 0) { at.Side(d.x > 0 ? 1 : -1); Show(); return; } if (at && !ring) { Show(); if (at.Side == null && !at.NoRing) return; }
            Vector2 Mid(Touchable t) { var r = (RectTransform)t.transform; return page.InverseTransformPoint(r.TransformPoint(r.rect.center)); }
            var from = at ? Mid(at) : new Vector2(-9999, 9999); Touchable best = null; float near = 1e9f; foreach (var t in page.GetComponentsInChildren<Touchable>()) { if (t == at || t.NoKeys || t.Do == null && t.Side == null) continue; var g = t.GetComponentInParent<CanvasGroup>(); if (g && (!g.blocksRaycasts || g.alpha < .5f)) continue; var v = Mid(t) - from; float ahead = Vector2.Dot(v, d), aside = Mathf.Abs(d.x != 0 ? v.y : v.x); if (at && ahead < 8) continue; float k = ahead + aside * 2.2f; if (k < near) { near = k; best = t; } }
            if (!best) return; if (at) at.Hot(false); at = best; Show();
        }
        static void Show()
        {
            at.Hot(true); if (ring) UnityEngine.Object.Destroy(ring.gameObject); ring = Ui.Fill(at.transform, "keys"); if (at.NoRing) return; ring.offsetMin = -Vector2.one * 7; ring.offsetMax = Vector2.one * 7; var g = at.GetComponent<Graphic>(); var s = ring.gameObject.AddComponent<Plate>(); var q = g as Plate; s.Slant = q ? q.Slant : 0; s.Round = q ? (q.Round > 0 ? q.Round + 7 : 0) : 8; s.Ring = true; s.Wide = 3; s.color = Ui.Gold; s.raycastTarget = false;
        }
    }

    /// <summary>
    /// Small tools to put a screen together. Places are measured from a corner of the parent: (0,0) low left, (1,1) high right.
    /// The white style: ivory plates with a soft shadow, dark navy ink, one slanted edge in the colour of the land.
    /// </summary>
    public static class Ui
    {
        public static readonly Color White = new Color32(255, 252, 244, 255), Ink = new Color32(30, 47, 74, 255), Dim = new Color32(62, 86, 116, 255), Gold = new Color32(185, 126, 46, 255), Paper = new Color32(243, 241, 234, 255), Mist = new Color32(221, 226, 232, 255), Glass = new Color(1, .99f, .96f, .88f);
        public static Font Loud, Fine, Caps, Read; public static float Pixel = 1; static readonly Dictionary<string, Texture2D> signs = new Dictionary<string, Texture2D>(); static readonly Vector2 C0 = new Vector2(.5f, .5f), ML = new Vector2(0, .5f), MR = new Vector2(1, .5f);
        public static RectTransform Box(Transform under, string name, Vector2 corner, Vector2 at, Vector2 size)
        {
            var g = new GameObject(name, typeof(RectTransform)) { layer = 5 }; var r = (RectTransform)g.transform; r.SetParent(under, false); r.anchorMin = r.anchorMax = r.pivot = corner; r.anchoredPosition = at; r.sizeDelta = size; return r;
        }
        public static RectTransform Fill(Transform under, string name) { var r = Box(under, name, Vector2.zero, Vector2.zero, Vector2.zero); r.anchorMax = Vector2.one; r.offsetMin = r.offsetMax = Vector2.zero; return r; }
        public static Plate Sheet(RectTransform r, Color c, float slant = 0, float round = 0) { var p = r.gameObject.AddComponent<Plate>(); p.color = c; p.Slant = slant; p.Round = round; p.raycastTarget = false; return p; }
        public static Plate Soft(this Plate p, float soft = 22, float drop = 7, float dark = .20f) { p.Soft = soft; p.Drop = drop; p.Shade.a = dark; return p; }
        public static Text Word(RectTransform r, string s, int size, Color c, bool fine = false, TextAnchor a = TextAnchor.MiddleLeft) => Word(r, s, size, c, fine ? Fine : Loud, a);
        public static Text Word(RectTransform r, string s, int size, Color c, Font f, TextAnchor a = TextAnchor.MiddleLeft)
        {
            var t = r.gameObject.AddComponent<Text>(); t.font = f; t.text = s; t.fontSize = size; t.color = c; t.alignment = a; t.raycastTarget = false; t.horizontalOverflow = HorizontalWrapMode.Overflow; t.verticalOverflow = VerticalWrapMode.Overflow; return t;
        }
        public static float Long(Text t) => t.preferredWidth;
        static Texture2D disc; public static Texture2D Disc() { if (disc) return disc; const int n = 64; disc = new Texture2D(n, n, TextureFormat.RGBA32, true); for (int y = 0; y < n; y++) for (int x = 0; x < n; x++) disc.SetPixel(x, y, new Color(1, 1, 1, Mathf.Clamp01(30 - new Vector2(x - 31.5f, y - 31.5f).magnitude))); disc.Apply(); return disc; }
        public static Material Shine(Color c, Texture t, float k, float alpha = 1)
        {
            var m = new Material(Land.Sh("Glow")); var l = c.linear; m.SetVector("_Col", new Vector4(l.r * k, l.g * k, l.b * k, alpha)); if (t) m.mainTexture = t; m.SetFloat("_Src", 1); m.SetFloat("_Dst", 10); m.SetFloat("_Z", 0); m.SetFloat("_NoAir", 1); m.renderQueue = 3100; return m;
        }
        public static Texture2D Pic(string sign) => signs.TryGetValue(sign, out var t) ? t : null;
        public static Plate Sign(RectTransform r, string sign, Color c) { var p = Sheet(r, c); p.Tex = signs.TryGetValue(sign, out var t) ? t : null; return p; }
        public static Touchable Tap(Graphic g, Action act, float grow = .05f, float pad = 0) { g.raycastTarget = true; if (pad > 0) g.raycastPadding = Vector4.one * -pad; var t = g.gameObject.AddComponent<Touchable>(); t.Do = act; t.Grow = grow; return t; }

        /// <summary>A round white button with an ink sign.</summary>
        public static Touchable Round(Transform under, string sign, Vector2 corner, Vector2 at, float size, Action act, Color? glass = null, Color? ink = null)
        {
            var r = Box(under, sign, corner, at, Vector2.one * size); var c = r.pivot; r.pivot = Vector2.one / 2; r.anchoredPosition = at + (Vector2.one / 2 - c) * size; var p = Sheet(r, glass ?? Glass, 0, size).Soft(14, 4, .24f); Sign(Box(r, "sign", Vector2.one / 2, Vector2.zero, Vector2.one * size * .56f), sign, ink ?? Ink); return Tap(p, act, .09f, 10);
        }
        /// <summary>A white pill: a sign, a word, or both. It is as long as its words.</summary>
        public static Touchable Pill(Transform under, string sign, string word, Vector2 corner, Vector2 at, float high, Action act, Color? plate = null, Color? ink = null)
        {
            var r = Box(under, "pill " + (word ?? sign), corner, at, new Vector2(high, high)); float x = high * (sign != null ? .30f : .42f); if (sign != null) { Sign(Box(r, "sign", ML, new Vector2(x, 0), Vector2.one * high * .5f), sign, ink ?? Ink); x += high * .5f + 10; } if (!string.IsNullOrEmpty(word)) { var t = Word(Box(r, "word", ML, new Vector2(x, 1), new Vector2(10, high)), word, Mathf.RoundToInt(high * .42f), ink ?? Ink, Loud); x += Long(t); }
            r.sizeDelta = new Vector2(x + high * (word != null ? .42f : .30f), high); var p = Sheet(r, plate ?? Glass, 0, high).Soft(14, 4, .20f); return Tap(p, act, .05f, 8);
        }
        /// <summary>A white plate with slanted ends and, on the right, an edge in a colour.</summary>
        public static Plate Band(Transform under, string name, Vector2 corner, Vector2 at, Vector2 size, Color plate, Color edge, float slant = .2f)
        {
            var r = Box(under, name, corner, at, size); var er = Box(r, "edge", MR, new Vector2(13, 0), new Vector2(slant * size.y + 26, 0)); er.anchorMin = new Vector2(1, 0); er.anchorMax = Vector2.one; er.sizeDelta = new Vector2(slant * size.y + 26, 0); var e = Sheet(er, edge, slant); var p = Sheet(Fill(r, "plate"), plate, slant).Soft(20, 6, .16f); e.transform.SetAsFirstSibling(); return p;
        }
        /// <summary>The one big button of a page: ink, white words, a slanted edge in the colour of the land.</summary>
        public static Touchable Main(Transform under, string sign, string word, Vector2 corner, Vector2 at, Vector2 size, Color edge, Action act, out Text text)
        {
            var p = Band(under, word, corner, at, size, Ink, edge); var r = (RectTransform)p.transform; int big = Mathf.RoundToInt(size.y * .44f); var t = text = Word(Box(r, "word", C0, new Vector2(sign != null ? size.y * .26f : 0, 1), new Vector2(size.x, size.y)), word, big, White, Caps, TextAnchor.MiddleCenter); float half = Long(t) / 2; if (sign != null) Sign(Box(r, "sign", C0, new Vector2(-half - size.y * .18f, 0), Vector2.one * size.y * .46f), sign, White);
            var hot = Tap(p, act, .03f, 8); return hot;
        }
        /// <summary>A white label with a pin, for maps and places. Its point is the lower middle.</summary>
        public static RectTransform Pin(Transform under, string word, Vector2 at, float high, Color edge, string sign = "pin")
        {
            var r = Box(under, "pin " + word, new Vector2(.5f, 0), at, new Vector2(high, high)); float x = high * .26f; var tip = Box(r, "tip", new Vector2(.5f, 0), new Vector2(0, -high * .12f), Vector2.one * high * .34f); tip.localRotation = Quaternion.Euler(0, 0, 45); Sheet(tip, White); var p = Fill(r, "plate"); Sheet(p, White, 0, high * .22f).Soft(14, 5, .24f); Sign(Box(p, "sign", ML, new Vector2(x, 0), Vector2.one * high * .56f), sign, edge); x += high * .56f + 8; var t = Word(Box(p, "word", ML, new Vector2(x, 1), new Vector2(10, high)), word, Mathf.RoundToInt(high * .46f), Ink, Loud); r.sizeDelta = new Vector2(x + Long(t) + high * .36f, high); return r;
        }
        /// <summary>A thin line that fills itself. Give it 0 to 1.</summary>
        public static Action<float> Line(Transform under, Vector2 corner, Vector2 at, float wide, Color c)
        {
            var l = Box(under, "line", corner, at, new Vector2(wide, 6)); Sheet(l, new Color(Ink.r, Ink.g, Ink.b, .14f), 0, 3); var n = Box(l, "now", ML, Vector2.zero, new Vector2(0, 6)); Sheet(n, c, 0, 3); return t => { if (n) n.sizeDelta = new Vector2(Mathf.Clamp01(t) * wide, 6); };
        }
        public static void Types()
        {
            Font F(string n) => Resources.Load<Font>("fonts/" + n) ?? Resources.Load<Font>(n); Loud = F("asap-700"); Read = F("asap-500"); Fine = F("alegreya-sc-800"); Caps = F("Oxanium-800");
        }
        public static System.Collections.IEnumerator Ready(Action<float> tell = null)
        {
            Types(); var all = new[] { "map", "hero", "units", "summon", "close", "back", "next", "play", "door", "turn", "D", "F", "X", "R", "sword", "light", "shield", "heart", "skip", "duel", "board", "win", "home", "decks", "cards", "sound", "mute", "load", "mind", "friend", "plus", "join", "copy", "paste", "pin", "check", "ask", "again", "edit", "erase", "target", "story", "go", "brand", "sub", "bus", "bike", "lift", "auto", "you", "s_duel", "s_decks", "s_story", "s_learn", "s_load", "s_cards", "s_sound", "s_mute", "s_mask" };
            for (int i = 0; i < all.Length; i++) { var k = all[i]; yield return Files.Picture("ui/" + (k.StartsWith("s_") ? k : "i_" + k) + ".png", false, t => signs[k] = t, true); tell?.Invoke((i + 1f) / all.Length); }
        }
    }
}
