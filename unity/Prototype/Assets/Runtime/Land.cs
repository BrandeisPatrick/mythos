using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

namespace Mythos.Prototype
{
    /// <summary>How a land is lit and finished. What the scene file does not say is said here.</summary>
    public class Mood
    {
        public float Start = 2.2f; public Vector3 Fill = Vector3.zero; public Vector4 Key = new Vector4(.35f, .75f, -.55f, 0); public Vector3 Tint = Vector3.one; public float Bloom = .5f, Thr = 1.1f, Sat = 1.08f, Vig = .35f, Env = 1, Sun = 1, Halo = 1, Light = 1, People = 1; public Vector4 Rim = new Vector4(0, 0, 0, .62f); public Vector2 Calm = new Vector2(1, 1.04f); public Vector3 Gain = new Vector3(1.08f, 1.06f, 1.08f), Gamma = Vector3.one; public Vector4 Far = new Vector4(40, 400, 0, .6f); public Vector3 FarCol = new Vector3(.1f, .1f, .13f); public char Folk = 'X'; public float Floor = .5f; public Vector3 Axis = Vector3.up; public float Bright = 1, Lift = 2;
    }

    /// <summary>A place to walk through: meshes, people, the path with its free width and the light along it.</summary>
    public class Land : MonoBehaviour
    {
        /// <summary>A part that turns on its axle, flies along a line or runs on the rail.</summary>
        class Mover { public Transform T; public Quaternion Q; public Vector3 P, Vel; public float Rate, Span, S0, V; public bool Rail; public readonly List<MeshRenderer> Skins = new List<MeshRenderer>(); }
        readonly List<Mover> movers = new List<Mover>(); MaterialPropertyBlock block; public List<Vector3> Rail; public float[] Ride; public Vector4? Duel; bool ready;
        public struct Spot { public Vector3 P, Side; public float L, R; public float[] H; public Vector3 Light; }
        public List<Spot> Path = new List<Spot>(); public float Step = .5f, Length; public Mood Mood; public readonly List<Material> Skins = new List<Material>(); Light sun; Cubemap dummy; RenderTexture env; public string Name; Material sky; readonly List<UnityEngine.Object> mine = new List<UnityEngine.Object>();
        static Mesh quad; static Texture2D soft, noise;
        public static Vector3 U(Vector4 b) => new Vector3(b.x, b.z, b.y);
        public static Mesh Quad { get { if (!quad) { quad = new Mesh { vertices = new[] { new Vector3(-.5f, -.5f), new Vector3(.5f, -.5f), new Vector3(.5f, .5f), new Vector3(-.5f, .5f) }, uv = new[] { Vector2.zero, Vector2.right, Vector2.one, Vector2.up }, triangles = new[] { 0, 2, 1, 0, 3, 2 } }; quad.RecalculateNormals(); } return quad; } }
        public static Texture2D Soft { get { if (!soft) { const int n = 128; soft = new Texture2D(n, n, TextureFormat.RGBA32, true, true) { wrapMode = TextureWrapMode.Clamp }; for (int y = 0; y < n; y++) for (int x = 0; x < n; x++) { float r = new Vector2(x + .5f - n / 2, y + .5f - n / 2).magnitude / (n / 2), a = Mathf.Clamp01(1 - r); a = a * a * (.35f + .65f * a * a); soft.SetPixel(x, y, new Color(1, 1, 1, a)); } soft.Apply(true, true); } return soft; } }
        public static Texture2D Noise { get { if (!noise) { const int n = 256; noise = new Texture2D(n, n, TextureFormat.RGBA32, true, true); for (int y = 0; y < n; y++) for (int x = 0; x < n; x++) { float v = 0, a = .5f, f = 4; for (int o = 0; o < 5; o++) { v += a * Tile(x / (float)n, y / (float)n, f, o); a *= .55f; f *= 2; } noise.SetPixel(x, y, Color.white * (v / 1.02f)); } noise.Apply(true, true); } return noise; } }
        static float Tile(float x, float y, float f, int o) { float P(float a, float b) => Mathf.PerlinNoise(a * f + o * 17.3f, b * f + o * 9.1f); return Mathf.Lerp(Mathf.Lerp(P(x, y), P(x - 1 + 40, y), x), Mathf.Lerp(P(x, y - 1 + 40), P(x - 1 + 40, y - 1 + 40), x), y); }
        public static Shader Sh(string n) => Resources.Load<Shader>(n);

        public static IEnumerator Load(string name, Mood mood, Action<Land> done, Action<float> tell = null)
        {
            byte[] b = null; var get = Files.Bytes("land/" + name + ".bytes", x => b = x); while (get.MoveNext()) { tell?.Invoke(Files.Progress * .7f); yield return get.Current; }
            if (b == null) { done(null); yield break; }
            var k = Pack.Open(b); b = null; var g = new GameObject("Land " + name); var land = g.AddComponent<Land>(); land.Mood = mood; land.Name = name; yield return null;
            var h = k.Head; var mats = new List<Material>(); var host = Boot.Me; int left = 0;
            foreach (var o in h["mats"].List()) mats.Add(land.Make(o.Map(), host, ref left, () => left--));
            if (h.Get("rail") is List<object> rl) { land.Rail = new List<Vector3>(); for (int i = 0; i + 2 < rl.Count; i += 3) land.Rail.Add(new Vector3(rl[i].F(), rl[i + 2].F(), rl[i + 1].F())); }
            if (h.Get("duel") is List<object> du) land.Duel = new Vector4(du[0].F(), du[2].F(), du[1].F(), du[3].F());
            if (h.Get("ride") is List<object> rd) { land.Ride = new float[rd.Count]; for (int i = 0; i < rd.Count; i++) land.Ride[i] = rd[i].F(); }
            if (h.Get("move") is List<object> ml) foreach (var o in ml)
            {
                var d = o.Map(); var q = d["q"].Vec(1); var v = new Mover { P = U(d["p"].Vec()), Q = new Quaternion(-q.x, -q.z, -q.y, q.w), Rate = d.Num("rate"), Vel = U(d.Get("vel").Vec()), Span = d.Num("span") }; if (d.Get("rail") is List<object> r2 && r2.Count > 1) { v.Rail = true; v.S0 = r2[0].F(); v.V = r2[1].F(); }
                v.T = new GameObject("Mover").transform; v.T.SetParent(g.transform, false); v.T.localPosition = v.P; v.T.localRotation = v.Q; land.movers.Add(v);
            }
            int c = 0; var list = h["mesh"].List(); var kinds = h["mats"].List();
            foreach (var o in list)
            {
                var q = o.List(); var info = kinds[q[0].I()].Map(); var t = new GameObject(info.Str("name")); var mover = q.Count > 12 && q[12].I() >= 0 ? land.movers[q[12].I()] : null; t.transform.SetParent(mover != null ? mover.T : g.transform, false); int nv = q[1].I(), ni = q[3].I(); bool uv = q[5].I() == 1;
                var m = new Mesh(); land.mine.Add(m); var at = uv ? new[] { new VertexAttributeDescriptor(VertexAttribute.Position, VertexAttributeFormat.UNorm16, 4), new VertexAttributeDescriptor(VertexAttribute.Normal, VertexAttributeFormat.SNorm8, 4), new VertexAttributeDescriptor(VertexAttribute.Color, VertexAttributeFormat.UNorm8, 4), new VertexAttributeDescriptor(VertexAttribute.TexCoord0, VertexAttributeFormat.Float32, 2) } : new[] { new VertexAttributeDescriptor(VertexAttribute.Position, VertexAttributeFormat.UNorm16, 4), new VertexAttributeDescriptor(VertexAttribute.Normal, VertexAttributeFormat.SNorm8, 4), new VertexAttributeDescriptor(VertexAttribute.Color, VertexAttributeFormat.UNorm8, 4) };
                const MeshUpdateFlags no = MeshUpdateFlags.DontRecalculateBounds | MeshUpdateFlags.DontValidateIndices | MeshUpdateFlags.DontNotifyMeshUsers;
                m.SetVertexBufferParams(nv, at); m.SetVertexBufferData(k.Raw, k.At + q[2].I(), 0, nv * (uv ? 24 : 16), 0, no); m.SetIndexBufferParams(ni, IndexFormat.UInt16); m.SetIndexBufferData(k.Raw, k.At + q[4].I(), 0, ni * 2, no); m.subMeshCount = 1; m.SetSubMesh(0, new SubMeshDescriptor(0, ni), no); m.bounds = new Bounds(Vector3.one / 2, Vector3.one); m.UploadMeshData(true);
                t.transform.localPosition = new Vector3(q[6].F(), q[7].F(), q[8].F()); t.transform.localScale = new Vector3(q[9].F(), q[10].F(), q[11].F()); t.AddComponent<MeshFilter>().sharedMesh = m; var r = t.AddComponent<MeshRenderer>(); r.sharedMaterial = mats[q[0].I()]; var kind = info.Str("kind"); r.shadowCastingMode = kind == "paint" || kind == "leaf" || kind == "cel" || kind == "gloss" ? ShadowCastingMode.On : ShadowCastingMode.Off; r.receiveShadows = true; if (mover != null) mover.Skins.Add(r);
                if (++c % 40 == 0) { tell?.Invoke(.7f + .15f * c / list.Count); yield return null; }
            }
            land.Step = h["step"].F();
            foreach (var o in h["path"].List()) { var q = o.List(); var s = new Spot { P = new Vector3(q[0].F(), q[2].F(), q[1].F()), Side = new Vector3(q[3].F(), 0, q[4].F()), L = q[5].F(), R = q[6].F(), H = new float[9], Light = new Vector3(q[16].F(), q[17].F(), q[18].F()) }; for (int i = 0; i < 9; i++) s.H[i] = q[7 + i].F(); land.Path.Add(s); }
            land.Length = (land.Path.Count - 1) * land.Step; land.Light(h); land.Halos(h);
            foreach (var o in h["people"].List())
            {
                var q = o.Map(); string col = q.Str("c"), lib = q.Str("lib"); if (col == null || !col.StartsWith("folk_")) continue; char f = lib != null && lib.StartsWith("folk_") ? lib[5] : mood.Folk; Figure fig = null; yield return Figure.Get("folk_" + f + "_" + col.Substring(5, 2), x => fig = x); if (fig == null) continue;
                var w = fig.Stand(g.transform, new Vector4(.012f, UnityEngine.Random.Range(1.2f, 1.9f), UnityEngine.Random.value * 6, 0), out var skin); w.transform.localPosition = U(q["p"].Vec()); w.transform.localRotation = Quaternion.Euler(0, -q["a"].F() * Mathf.Rad2Deg, 0); w.transform.localScale = Vector3.one * q["s"].F(); land.Paint(skin, q["l"].Vec()); land.Skins.Add(skin); land.Blob(w.transform, .55f);
            }
            int n0 = left; while (left > 0) { tell?.Invoke(.85f + .15f * (1 - left / (float)Mathf.Max(1, n0))); yield return null; }
            k = null; land.Move(); land.Mirror(); land.ready = true; tell?.Invoke(1); done(land);
        }

        public Material Make(Dictionary<string, object> r, MonoBehaviour host, ref int left, Action got)
        {
            string kind = r.Str("kind"), tex = r.Str("tex"); Material m;
            void Pic(string slot, string path, bool data, bool clamp) { host.StartCoroutine(Files.Picture(path, data, t => { if (m) m.SetTexture(slot, t); got(); }, clamp)); }
            if (kind == "art" || kind == "leaf" || kind == "beam")
            {
                bool soft = kind == "beam" || tex.StartsWith("c_cloud") || r.Is("soft"); m = new Material(Sh("Picture")); m.SetVector("_Col", r.Get("col").Vec(1)); m.SetFloat("_Emit", r.Num("emit")); m.SetFloat("_Lit", r.Is("lit") ? 1 : 0); m.SetFloat("_Leaf", kind == "leaf" ? 1 : 0); var fl = r.Get("flow") as List<object>; if (fl != null && fl.Count > 0) { var v = fl[0].Vec(); m.SetVector("_Flow", new Vector4(-v.x, -v.y, 0, 0)); }
                if (soft) { m.SetFloat("_Z", 0); m.SetFloat("_Src", (float)(kind == "beam" ? BlendMode.SrcAlpha : BlendMode.SrcAlpha)); m.SetFloat("_Dst", (float)(kind == "beam" ? BlendMode.One : BlendMode.OneMinusSrcAlpha)); m.renderQueue = 2900; m.SetFloat("_NoAir", tex.StartsWith("c_cloud") ? 1 : 0); m.SetFloat("_Lit", 0); if (m.GetFloat("_Emit") <= 0) m.SetFloat("_Emit", 1); }
                left++; Pic("_MainTex", "art/" + tex + ".png", false, fl == null || fl.Count == 0);
            }
            else if (kind == "glass" || kind == "veil") { m = new Material(Sh("Glass")); m.SetVector("_Col", r.Get("col").Vec(1)); float a = r.Num("a", .5f); m.SetFloat("_In", kind == "veil" ? a * .8f : a < .45f ? .10f : .05f); m.SetFloat("_Rim", kind == "veil" ? a : .66f); m.SetFloat("_Flow", kind == "veil" ? 1 : 0); m.renderQueue = kind == "veil" ? 2860 : 2850; }
            else if (kind == "city") { m = new Material(Sh("City")); m.SetFloat("_Sort", r.Num("sort")); m.SetVector("_Col", r.Get("col").Vec(1)); m.SetVector("_Col2", r.Get("col2").Vec(1)); m.SetVector("_Col3", r.Get("col3").Vec(1)); m.SetVector("_Cell", r.Get("cell").Vec()); m.SetFloat("_Rad", r.Num("rad", 1)); m.SetFloat("_On", r.Num("on")); m.SetFloat("_Seed", r.Num("seed")); if (tex != null) { left++; Pic("_MainTex", "art/" + tex + ".png", false, false); } }
            else if (kind == "glow") { m = new Material(Sh("Glow")); m.SetVector("_Col", (Vector4)((Vector3)r.Get("col").Vec() * r.Num("emit", 1)) + new Vector4(0, 0, 0, 1)); }
            else if (kind == "water") { m = new Material(Sh("Water")); m.SetVector("_Base", r.Get("base").Vec(1)); m.SetVector("_Shine", r.Get("shine").Vec(1)); m.SetFloat("_Size", r.Num("size", 6)); m.SetFloat("_Rough", r.Num("rough", .1f)); left++; Pic("_MainTex", "art/" + tex + ".png", true, false); }
            else
            {
                m = new Material(Sh("Place")); var c = r.Get("col").Vec(1); m.SetVector("_Col", c); m.SetFloat("_Rough", r.Num("rough", .8f)); m.SetFloat("_Metal", r.Num("metal")); m.SetFloat("_Bump", r.Num("bump")); m.SetFloat("_Dirt", r.Num("dirt")); var s = r.Get("size"); m.SetVector("_Size", s is double ? Vector4.one * s.F() : s != null ? s.Vec() : Vector4.one * 2);
                if (tex != null) { left += 2; Pic("_MainTex", "tex/" + tex + ".jpg", false, false); Pic("_RH", "tex/" + tex + "_rh.jpg", true, false); }
                else { m.SetTexture("_RH", Texture2D.whiteTexture); m.SetFloat("_Dirt", 0); }
            }
            m.name = r.Str("name"); mine.Add(m); return m;
        }

        Vector3 SunCol;
        /// <summary>0: the place in its own light. 1: a duel, the hard sun softens to an even light so that no floor shines brighter than the monsters.</summary>
        public void Hush(float k)
        {
            float sun = Mathf.Lerp(1, Mood.Calm.x, k); float g = (SunCol.x + SunCol.y + SunCol.z) / 3; Shader.SetGlobalVector("_SunCol", Vector3.Lerp(SunCol, Vector3.one * g, .55f * k) * sun); Shader.SetGlobalFloat("_BakedK", Mood.Bright * Mathf.Lerp(1, Mood.Calm.y, k));
        }
        void Light(Dictionary<string, object> h)
        {
            var s = h["sun"].Map(); var d = U(s["d"].Vec()); float k = s["k"].F() / Mathf.PI * Mood.Sun; var c = (Vector3)s["col"].Vec() * k; sun = new GameObject("Sun").AddComponent<Light>(); sun.transform.SetParent(transform, false); sun.type = LightType.Directional; sun.transform.rotation = Quaternion.LookRotation(d); sun.intensity = k > .001f ? 1 : 0; sun.color = Color.white; sun.shadows = k > .001f ? LightShadows.Soft : LightShadows.None; sun.shadowStrength = 1; sun.shadowBias = .04f; sun.shadowNormalBias = .35f;
            Shader.SetGlobalFloat("_BakedK", Mood.Bright); Shader.SetGlobalFloat("_BakedE", Mood.Lift); Shader.SetGlobalVector("_FillCol", Mood.Fill); Shader.SetGlobalVector("_RimCol", Mood.Rim); SunCol = c; Hush(0); Shader.SetGlobalVector("_SunDir", -d); if (k > .3f && Mood.Key.w > 0) { Vector3 key = (-d + Vector3.up * .25f).normalized; Mood.Key = new Vector4(key.x, key.y, key.z, 1); }
            var far = h.Get("far") as List<object>; var air = h.Get("air") as List<object>; if (far != null) { Mood.Far = new Vector4(far[0].F(), far[1].F(), 0, far[3].F()); Mood.FarCol = new Vector3(far[4].F(), far[5].F(), far[6].F()) * far[7].F(); }
            Shader.SetGlobalVector("_FarRange", Mood.Far); Shader.SetGlobalVector("_FarCol", new Vector4(Mood.FarCol.x, Mood.FarCol.y, Mood.FarCol.z, Mood.Far.w)); Shader.SetGlobalTexture("_NoiseTex", Noise);
            var q = h["sky"].Map(); sky = new Material(Sh("Sky")); mine.Add(sky);
            if (q.Str("img") != null) { sky.SetFloat("_Pic", 1); sky.SetFloat("_Turn", q.Num("turn")); sky.SetFloat("_K", q.Num("k", 1)); Boot.Me.StartCoroutine(Files.Picture("art/" + q.Str("img") + ".jpg", false, t => { if (sky) { sky.SetTexture("_MainTex", t); Mirror(); } })); }
            else if (q.Get("stops") is List<object> st)
            {
                Vector4 S(int i) { var l = st[Mathf.Min(i, st.Count - 1)].List(); return new Vector4(l[1].F(), l[2].F(), l[3].F(), l[0].F()); } var a = S(0); var z = S(st.Count - 1); var m = st.Count > 2 ? S(1) : (a + z) / 2; if (st.Count < 3) m.w = .5f; sky.SetVector("_A", a); sky.SetVector("_B", m); sky.SetVector("_C", z);
            }
            RenderSettings.skybox = sky; RenderSettings.ambientMode = AmbientMode.Flat; RenderSettings.ambientLight = Color.black; RenderSettings.fog = false; RenderSettings.defaultReflectionMode = DefaultReflectionMode.Custom;
        }
        void Halos(Dictionary<string, object> h)
        {
            if (Mood.Halo <= 0) return; var m = new Dictionary<int, Material>();
            foreach (var o in h["lamps"].List())
            {
                var q = o.List(); float e = q[6].F(); if (q[7] as string == "AREA" || e < 8) continue; var c = new Vector3(q[3].F(), q[4].F(), q[5].F()); int key = Mathf.RoundToInt(c.x * 9) * 100 + Mathf.RoundToInt(c.y * 9) * 10 + Mathf.RoundToInt(c.z * 9);
                if (!m.TryGetValue(key, out var mat)) { mat = new Material(Sh("Glow")); mat.SetTexture("_MainTex", Soft); var v = c * .22f * Mood.Halo; mat.SetVector("_Col", new Vector4(v.x, v.y, v.z, 1)); mat.SetFloat("_Src", (float)BlendMode.One); mat.SetFloat("_Dst", (float)BlendMode.One); mat.SetFloat("_Z", 0); mat.SetFloat("_NoAir", 1); mat.renderQueue = 2950; m[key] = mat; mine.Add(mat); }
                var g = new GameObject("Halo"); g.transform.SetParent(transform, false); g.transform.localPosition = new Vector3(q[0].F(), q[2].F(), q[1].F()); g.transform.localScale = Vector3.one * Mathf.Clamp(Mathf.Pow(e, .33f) * .55f, .8f, 7); g.AddComponent<MeshFilter>().sharedMesh = Quad; var r = g.AddComponent<MeshRenderer>(); r.sharedMaterial = mat; r.shadowCastingMode = ShadowCastingMode.Off; g.AddComponent<Facing>();
            }
        }
        public void Paint(Material skin, Vector3 light)
        {
            light *= Mood.Light; float l = Mathf.Max(.0005f, light.x * .3f + light.y * .6f + light.z * .1f), b = Mathf.Clamp(Mathf.Pow(l * 3.2f, .38f) * Mood.People, Mood.Floor, 1.04f); var c = Vector3.Lerp(Vector3.one, light / l, .30f); c = Vector3.Scale(new Vector3(Mathf.Clamp(c.x, .7f, 1.3f), Mathf.Clamp(c.y, .75f, 1.2f), Mathf.Clamp(c.z, .7f, 1.35f)), Mood.Tint) * b; skin.SetVector("_Tint", new Vector4(c.x, c.y, c.z, 1)); skin.SetVector("_Key", Mood.Key);
        }
        static Material blob; public GameObject Blob(Transform under, float r)
        {
            if (!blob) { blob = new Material(Sh("Glow")); blob.SetTexture("_MainTex", Soft); blob.SetVector("_Col", new Vector4(0, 0, 0, .9f)); blob.SetFloat("_Src", (float)BlendMode.Zero); blob.SetFloat("_Dst", (float)BlendMode.OneMinusSrcAlpha); blob.SetFloat("_Z", 0); blob.SetFloat("_NoAir", 1); blob.renderQueue = 2460; }
            var g = new GameObject("Blob"); g.transform.SetParent(under, false); g.transform.localPosition = new Vector3(0, .025f, 0); g.transform.localRotation = Quaternion.Euler(90, 0, 0); g.transform.localScale = Vector3.one * r * 2.6f; g.AddComponent<MeshFilter>().sharedMesh = Quad; var m = g.AddComponent<MeshRenderer>(); m.sharedMaterial = blob; m.shadowCastingMode = ShadowCastingMode.Off; return g;
        }
        /// <summary>What shines mirrors the land, seen once from the middle of the path.</summary>
        public void Mirror()
        {
            if (!env) { env = new RenderTexture(256, 256, 24, RenderTextureFormat.DefaultHDR) { dimension = TextureDimension.Cube, useMipMap = true, autoGenerateMips = false }; mine.Add(env); }
            Shader.SetGlobalFloat("_EnvK", 0); var c = new GameObject("Mirror").AddComponent<Camera>(); c.enabled = false; c.allowHDR = true; c.nearClipPlane = .3f; c.farClipPlane = 900; c.transform.position = Path[Path.Count / 2].P + Vector3.up * 1.8f; c.RenderToCubemap(env); env.GenerateMips(); Destroy(c.gameObject); Shader.SetGlobalTexture("_EnvCube", env); Shader.SetGlobalFloat("_EnvK", Mood.Env);
        }

        // ---- the path
        public Spot At(float s, out Vector3 tangent)
        {
            float x = Mathf.Clamp(s / Step, 0, Path.Count - 1.001f); int i = (int)x; float t = x - i; var a = Path[i]; var b = Path[i + 1]; var r = new Spot { P = Vector3.Lerp(a.P, b.P, t), Side = Vector3.Lerp(a.Side, b.Side, t).normalized, L = Mathf.Min(a.L, b.L), R = Mathf.Min(a.R, b.R), H = new float[9], Light = Vector3.Lerp(a.Light, b.Light, t) }; for (int k = 0; k < 9; k++) r.H[k] = Mathf.Lerp(a.H[k], b.H[k], t); tangent = new Vector3(-r.Side.z, 0, r.Side.x); return r;
        }
        public Vector3 Point(float s, float t, out Spot q, out Vector3 tangent)
        {
            q = At(s, out tangent); var p = q.P + q.Side * t; float k = t < 0 ? 4 + 4 * t / Mathf.Max(.01f, q.L) : 4 + 4 * t / Mathf.Max(.01f, q.R); k = Mathf.Clamp(k, 0, 7.999f); int i = (int)k; p.y = Mathf.Lerp(q.H[i], q.H[i + 1], k - i); return p;
        }
        void Update() { if (ready) Move(); }
        void Move()
        {
            float t = Boot.Clock; block ??= new MaterialPropertyBlock();
            foreach (var m in movers)
            {
                if (m.Rail) { float len = (Rail.Count - 1) * 6f, s = Mathf.Repeat(m.S0 + m.V * t, len); int i = Mathf.Min((int)(s / 6), Rail.Count - 2); var a = Rail[i]; var b = Rail[i + 1]; var d = (b - a).normalized; m.T.localPosition = Vector3.Lerp(a, b, s / 6 - i); m.T.localRotation = Quaternion.LookRotation(Vector3.up, d); continue; }
                if (m.Span > 0) { m.T.localPosition = m.P + m.Vel * (Mathf.Repeat(t, m.Span) - m.Span * .33f); continue; }
                if (m.Rate == 0 && t > 1) continue; m.T.localRotation = m.Q * Quaternion.AngleAxis(-360 * m.Rate * t, Mood.Axis); block.SetFloat("_Moves", 1); block.SetMatrix("_Rest", m.T.worldToLocalMatrix); foreach (var r in m.Skins) r.SetPropertyBlock(block);
            }
        }
        void OnDestroy() { foreach (var o in mine) if (o) Destroy(o); foreach (var o in Skins) if (o) Destroy(o); }
    }

    /// <summary>Always turned to the camera.</summary>
    public class Facing : MonoBehaviour { void LateUpdate() { var c = Boot.Eye; if (c) transform.rotation = c.transform.rotation; } }
}
