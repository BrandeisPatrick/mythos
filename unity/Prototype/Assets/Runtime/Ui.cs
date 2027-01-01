using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

namespace Mythos.Prototype
{
    /// <summary>A plate with slanted or round sides; a picture on it fills it and is cut, never squeezed.</summary>
    [RequireComponent(typeof(CanvasRenderer))]
    public class Plate : MaskableGraphic
    {
        public Texture Tex; public float Slant, Round, Zoom = 1; public Vector2 At = new Vector2(.5f, .5f); public Color Foot = Color.clear; public bool Ring; public float Wide = 3;
        public override Texture mainTexture => Tex ? Tex : s_WhiteTexture;
        public void Set(Texture t) { Tex = t; SetAllDirty(); }
        protected override void OnPopulateMesh(VertexHelper h)
        {
            h.Clear(); var r = GetPixelAdjustedRect(); var p = new List<Vector2>(); float k = Slant * r.height;
            if (Round > 0) { float q = Mathf.Min(Round, Mathf.Min(r.width, r.height) / 2); int n = q > 30 ? 14 : 7; var c = new[] { new Vector2(r.xMax - q, r.yMax - q), new Vector2(r.xMin + q, r.yMax - q), new Vector2(r.xMin + q, r.yMin + q), new Vector2(r.xMax - q, r.yMin + q) }; for (int j = 0; j < 4; j++) for (int i = 0; i <= n; i++) { float a = (j + i / (float)n) * Mathf.PI / 2; p.Add(c[j] + new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * q); } }
            else { p.Add(new Vector2(r.xMax, r.yMax)); p.Add(new Vector2(r.xMin + k, r.yMax)); p.Add(new Vector2(r.xMin, r.yMin)); p.Add(new Vector2(r.xMax - k, r.yMin)); }
            if (Ring) { for (int i = 0; i < p.Count; i++) { var d = (r.center - p[i]).normalized * Wide; h.AddVert(p[i], color, Vector2.zero); h.AddVert(p[i] + d, color, Vector2.zero); } for (int i = 0; i < p.Count; i++) { int a = i * 2, b = (i + 1) % p.Count * 2; h.AddTriangle(a, b, a + 1); h.AddTriangle(b, b + 1, a + 1); } return; }
            float w = 1, t = 1; if (Tex) { float a = Tex.width / (float)Tex.height, b = r.width / Mathf.Max(1, r.height); if (a > b) w = b / a; else t = a / b; } w /= Zoom; t /= Zoom; float u0 = Mathf.Clamp(At.x - w / 2, 0, 1 - w), v0 = Mathf.Clamp(At.y - t / 2, 0, 1 - t); var mid = r.center; Color32 C(Vector2 q) => Foot.a <= 0 ? color : Color.Lerp(Foot * color, color, Mathf.Clamp01((q.y - r.yMin) / r.height * 1.6f)); Vector2 T(Vector2 q) => new Vector2(u0 + (q.x - r.xMin) / r.width * w, v0 + (q.y - r.yMin) / r.height * t);
            h.AddVert(mid, C(mid), T(mid)); foreach (var q in p) h.AddVert(q, C(q), T(q)); for (int i = 0; i < p.Count; i++) h.AddTriangle(0, i + 1, (i + 1) % p.Count + 1);
        }
    }

    /// <summary>Answers to the finger: grows a little, then does its work.</summary>
    public class Touchable : MonoBehaviour, IPointerClickHandler, IPointerDownHandler, IPointerUpHandler, IPointerEnterHandler, IPointerExitHandler
    {
        public Action Do; public Action<bool> Over; public float Grow = .05f; float now, want;
        public void OnPointerClick(PointerEventData e) { if (!e.dragging || (e.position - e.pressPosition).sqrMagnitude < 400) Do?.Invoke(); }
        public void OnPointerDown(PointerEventData e) => want = -1; public void OnPointerUp(PointerEventData e) => want = 0;
        public void OnPointerEnter(PointerEventData e) { want = 1; Over?.Invoke(true); }
        public void OnPointerExit(PointerEventData e) { want = 0; Over?.Invoke(false); }
        void Update() { now = Mathf.Lerp(now, want, 1 - Mathf.Exp(-Time.deltaTime * 16)); transform.localScale = Vector3.one * (1 + now * Grow); }
        void OnDisable() { now = want = 0; transform.localScale = Vector3.one; }
    }

    /// <summary>Small tools to put a screen together. Places are measured from a corner of the parent: (0,0) low left, (1,1) high right.</summary>
    public static class Ui
    {
        public static Font Loud, Fine; static readonly Dictionary<string, Texture2D> signs = new Dictionary<string, Texture2D>();
        public static RectTransform Box(Transform under, string name, Vector2 corner, Vector2 at, Vector2 size)
        {
            var g = new GameObject(name, typeof(RectTransform)) { layer = 5 }; var r = (RectTransform)g.transform; r.SetParent(under, false); r.anchorMin = r.anchorMax = r.pivot = corner; r.anchoredPosition = at; r.sizeDelta = size; return r;
        }
        public static RectTransform Fill(Transform under, string name) { var r = Box(under, name, Vector2.zero, Vector2.zero, Vector2.zero); r.anchorMax = Vector2.one; r.offsetMin = r.offsetMax = Vector2.zero; return r; }
        public static Plate Sheet(RectTransform r, Color c, float slant = 0, float round = 0) { var p = r.gameObject.AddComponent<Plate>(); p.color = c; p.Slant = slant; p.Round = round; p.raycastTarget = false; return p; }
        public static Text Word(RectTransform r, string s, int size, Color c, bool fine = false, TextAnchor a = TextAnchor.MiddleLeft)
        {
            var t = r.gameObject.AddComponent<Text>(); t.font = fine ? Fine : Loud; t.text = s; t.fontSize = size; t.color = c; t.alignment = a; t.raycastTarget = false; t.horizontalOverflow = HorizontalWrapMode.Overflow; t.verticalOverflow = VerticalWrapMode.Overflow; return t;
        }
        static Texture2D disc; public static Texture2D Disc() { if (disc) return disc; const int n = 64; disc = new Texture2D(n, n, TextureFormat.RGBA32, true); for (int y = 0; y < n; y++) for (int x = 0; x < n; x++) disc.SetPixel(x, y, new Color(1, 1, 1, Mathf.Clamp01(30 - new Vector2(x - 31.5f, y - 31.5f).magnitude))); disc.Apply(); return disc; }
        public static Material Shine(Color c, Texture t, float k, float alpha = 1)
        {
            var m = new Material(Land.Sh("Glow")); var l = c.linear; m.SetVector("_Col", new Vector4(l.r * k, l.g * k, l.b * k, alpha)); if (t) m.mainTexture = t; m.SetFloat("_Src", 1); m.SetFloat("_Dst", 10); m.SetFloat("_Z", 0); m.SetFloat("_NoAir", 1); m.renderQueue = 3100; return m;
        }
        public static Texture2D Pic(string sign) => signs.TryGetValue(sign, out var t) ? t : null;
        public static Plate Sign(RectTransform r, string sign, Color c) { var p = Sheet(r, c); p.Tex = signs.TryGetValue(sign, out var t) ? t : null; return p; }
        public static Touchable Tap(Graphic g, Action act, float grow = .05f) { g.raycastTarget = true; var t = g.gameObject.AddComponent<Touchable>(); t.Do = act; t.Grow = grow; return t; }
        /// <summary>A round button of dark glass with a sign.</summary>
        public static Touchable Round(Transform under, string sign, Vector2 corner, Vector2 at, float size, Action act, Color? glass = null, Color? ink = null)
        {
            var r = Box(under, sign, corner, at, Vector2.one * size); var c = r.pivot; r.pivot = Vector2.one / 2; r.anchoredPosition = at + (Vector2.one / 2 - c) * size; var p = Sheet(r, glass ?? new Color(.03f, .02f, .06f, .58f), 0, size); Sign(Box(r, "sign", Vector2.one / 2, Vector2.zero, Vector2.one * size * .58f), sign, ink ?? Color.white); return Tap(p, act, .09f);
        }
        public static System.Collections.IEnumerator Ready()
        {
            Loud = Resources.Load<Font>("fonts/asap-700") ?? Resources.Load<Font>("asap-700"); Fine = Resources.Load<Font>("fonts/alegreya-sc-800") ?? Resources.Load<Font>("alegreya-sc-800");
            foreach (var s in new[] { "map", "hero", "units", "summon", "close", "back", "next", "play", "door", "turn", "D", "F", "X", "R", "sword", "light", "shield", "heart", "skip", "duel", "board", "win" }) { var k = s; yield return Files.Picture("ui/i_" + k + ".png", false, t => signs[k] = t, true); }
        }
    }
}
