using System;
using System.Collections;
using System.Collections.Generic;
using System.Threading.Tasks;
using UnityEngine;
using UnityEngine.Rendering;

namespace Mythos.Prototype
{
    /// <summary>The light of one land. Between two lands the numbers run into each other.</summary>
    public struct Look
    {
        public Vector4 Low, Mid, High, Bounce, Lamp, Far, FarCol, CloudLit, CloudDark; public Vector3 Sun, Dir, Gain; public float Cloud, Bloom, Sat, Vig, Calm, Folk;
        static Vector4 V(float x, float y, float z, float w = 0) => new Vector4(x, y, z, w);
        public static Look Of(char land)
        {
            switch (land)
            {
                case 'D': return new Look { Low = V(1.02f, .80f, .56f), Mid = V(.66f, .66f, .74f, .42f), High = V(.24f, .36f, .64f), Bounce = V(.36f, .28f, .20f, .62f), Lamp = V(1, .76f, .46f, .12f), Sun = V(1.42f, 1.02f, .62f), Dir = V(-.62f, .50f, -.45f), Far = V(90, 1500, 0, .72f), FarCol = V(.86f, .70f, .56f), CloudLit = V(1.15f, .96f, .78f, .9f), CloudDark = V(.72f, .58f, .58f), Cloud = .42f, Gain = V(1.02f, 1, .99f), Bloom = .32f, Sat = 1.06f, Vig = .18f, Calm = .72f, Folk = 1 };
                case 'X': return new Look { Low = V(.155f, .105f, .225f), Mid = V(.060f, .050f, .125f, .40f), High = V(.016f, .016f, .046f), Bounce = V(.030f, .026f, .046f, 1.0f), Lamp = V(1.15f, .78f, .46f, 1), Sun = V(.135f, .135f, .255f), Dir = V(.45f, .62f, -.50f), Far = V(40, 760, .0008f, .78f), FarCol = V(.105f, .078f, .165f), CloudLit = V(.20f, .15f, .29f, .8f), CloudDark = V(.055f, .045f, .10f), Cloud = .50f, Gain = V(1.12f, 1.08f, 1.14f), Bloom = .55f, Sat = 1.05f, Vig = .30f, Calm = .75f, Folk = .74f };
                case 'R': return new Look { Low = V(.92f, .97f, 1.0f), Mid = V(.55f, .79f, .98f, .36f), High = V(.20f, .47f, .90f), Bounce = V(.40f, .46f, .54f, .70f), Lamp = V(1, .86f, .6f, 0), Sun = V(1.02f, .95f, .83f), Dir = V(.40f, .72f, .48f), Far = V(120, 1700, 0, .70f), FarCol = V(.72f, .87f, 1.0f), CloudLit = V(1.15f, 1.15f, 1.15f, .95f), CloudDark = V(.74f, .85f, .98f), Cloud = .55f, Gain = V(1, 1, 1), Bloom = .30f, Sat = 1.08f, Vig = .10f, Calm = .55f, Folk = 1 };
                // the map: clear midday, no haze; the tunnel: even light from the strips in the roof
                case 'M': return new Look { Low = V(.84f, .92f, .96f), Mid = V(.62f, .80f, .90f, .40f), High = V(.30f, .52f, .74f), Bounce = V(.42f, .42f, .44f, .78f), Lamp = V(1, .9f, .7f, .25f), Sun = V(1.18f, 1.10f, .98f), Dir = V(-.42f, .72f, -.40f), Far = V(3000, 9000, 0, 0), FarCol = V(.8f, .9f, .95f), CloudLit = V(1, 1, 1, 0), CloudDark = V(1, 1, 1), Cloud = 0, Gain = V(1, 1, 1), Bloom = .15f, Sat = 1.08f, Vig = .06f, Calm = .4f, Folk = 1 };
                case 'T': return new Look { Low = V(.40f, .42f, .46f), Mid = V(.55f, .57f, .60f, .5f), High = V(.80f, .80f, .78f), Bounce = V(.26f, .26f, .28f, .62f), Lamp = V(1, .9f, .7f, 0), Sun = V(.26f, .25f, .23f), Dir = V(.25f, .9f, -.35f), Far = V(30, 130, 0, .8f), FarCol = V(.06f, .07f, .10f), CloudLit = V(0, 0, 0, 0), CloudDark = V(0, 0, 0), Cloud = 0, Gain = V(1, 1, 1), Bloom = .35f, Sat = 1.05f, Vig = .22f, Calm = .7f, Folk = 1 };
                case 'U': { var u = Of('T'); u.Low = V(.20f, .44f, .52f); u.Mid = V(.26f, .56f, .64f, .5f); u.High = V(.62f, .82f, .86f); u.Bounce = V(.34f, .34f, .34f, .72f); u.Far = V(60, 230, 0, .85f); u.FarCol = V(.42f, .62f, .66f); u.Bloom = .62f; u.Vig = .14f; u.Sun = V(.34f, .33f, .30f); return u; } // the road tunnel, light water around it
                default: return new Look { Low = V(.90f, .98f, .95f), Mid = V(.50f, .80f, .88f, .36f), High = V(.14f, .42f, .74f), Bounce = V(.33f, .35f, .34f, .62f), Lamp = V(1, .9f, .7f, 0), Sun = V(1.09f, 0.97f, 0.81f), Dir = V(.55f, .58f, -.42f), Far = V(140, 1700, 0, .74f), FarCol = V(.64f, .86f, .90f), CloudLit = V(1.12f, 1.12f, 1.08f, .9f), CloudDark = V(.66f, .84f, .88f), Cloud = .40f, Gain = V(1, 1, 1), Bloom = .28f, Sat = 1.06f, Vig = .12f, Calm = .65f, Folk = 1 };
            }
        }
        public static Look Mix(Look a, Look b, float t)
        {
            if (t <= 0) return a; if (t >= 1) return b; Vector4 L(Vector4 x, Vector4 y) => Vector4.Lerp(x, y, t); float M(float x, float y) => Mathf.Lerp(x, y, t);
            return new Look { Low = L(a.Low, b.Low), Mid = L(a.Mid, b.Mid), High = L(a.High, b.High), Bounce = L(a.Bounce, b.Bounce), Lamp = L(a.Lamp, b.Lamp), Far = L(a.Far, b.Far), FarCol = L(a.FarCol, b.FarCol), CloudLit = L(a.CloudLit, b.CloudLit), CloudDark = L(a.CloudDark, b.CloudDark), Sun = L(a.Sun, b.Sun), Dir = Vector3.Slerp(a.Dir, b.Dir, t), Gain = L(a.Gain, b.Gain), Cloud = M(a.Cloud, b.Cloud), Bloom = M(a.Bloom, b.Bloom), Sat = M(a.Sat, b.Sat), Vig = M(a.Vig, b.Vig), Calm = M(a.Calm, b.Calm), Folk = M(a.Folk, b.Folk) };
        }
    }

    /// <summary>All painted surfaces of the world in one stack, so that a house is drawn in one go.</summary>
    public static class Tiles
    {
        const int Most = 48; static Texture2DArray paint, relief; static readonly Dictionary<string, int> at = new Dictionary<string, int>(); static int size; public static int Waiting; static readonly bool web = Application.platform == RuntimePlatform.WebGLPlayer; static bool late;
        static void Start()
        {
            size = Boot.Level == 2 && !web ? 1024 : 512; bool dx = SystemInfo.SupportsTextureFormat(TextureFormat.DXT1) && !Application.isMobilePlatform; var f = dx ? TextureFormat.DXT1 : TextureFormat.RGBA32; if (!dx) size = Mathf.Min(size, 512);
            paint = new Texture2DArray(size, size, Most, f, true, false) { wrapMode = TextureWrapMode.Repeat, anisoLevel = 6 }; relief = new Texture2DArray(size, size, Most, f, true, true) { wrapMode = TextureWrapMode.Repeat, anisoLevel = 2 }; if (!web) { paint.Apply(false, true); relief.Apply(false, true); } Shader.SetGlobalTexture("_Tiles", paint); Shader.SetGlobalTexture("_Relief", relief);
        }
        public static int Layer(string name) { if (!paint) { at.Clear(); Start(); } if (at.TryGetValue(name, out int i)) return i; i = at.Count; if (i >= Most) { Debug.LogWarning("TOO MANY SURFACES " + name); return 0; } at[name] = i; Boot.Me.StartCoroutine(Fill(name, i)); return i; }
        static IEnumerator Fill(string name, int i) { Waiting += 2; yield return One("tex/" + name + ".jpg", paint, i, false); yield return One("tex/" + name + "_rh.jpg", relief, i, true); }
        static IEnumerator One(string path, Texture2DArray to, int i, bool data)
        {
            byte[] b = null; yield return Files.Bytes(path, x => b = x); if (b != null)
            {
                var t = new Texture2D(2, 2, TextureFormat.RGB24, false, data); t.LoadImage(b, false); yield return null; var rt = RenderTexture.GetTemporary(size, size, 0, RenderTextureFormat.ARGB32, data ? RenderTextureReadWrite.Linear : RenderTextureReadWrite.Default); Graphics.Blit(t, rt); var was = RenderTexture.active; RenderTexture.active = rt; var q = new Texture2D(size, size, to.format == TextureFormat.DXT1 ? TextureFormat.RGB24 : TextureFormat.RGBA32, true, data); q.ReadPixels(new Rect(0, 0, size, size), 0, 0); q.Apply(true); RenderTexture.active = was; RenderTexture.ReleaseTemporary(rt); yield return null;
                if (to.format == TextureFormat.DXT1) q.Compress(false); if (web) { for (int m = 0; m < q.mipmapCount; m++) to.SetPixelData(q.GetPixelData<byte>(m), m, i); if (!late) { late = true; Boot.Me.StartCoroutine(Up()); } } else { q.Apply(false, true); Graphics.CopyTexture(q, 0, to, i); } UnityEngine.Object.Destroy(t); UnityEngine.Object.Destroy(q);
            }
            Waiting--;
        }
        /// <summary>A browser cannot copy a packed picture into the stack: there the stack is filled here and sent to the card as a whole, a few at a time.</summary>
        static IEnumerator Up() { yield return new WaitForSecondsRealtime(.25f); late = false; paint.Apply(false, false); yield return null; relief.Apply(false, false); }
    }

    /// <summary>One land of the open world: the parts of its kit in three grades, where they stand, and what there is only once.</summary>
    public class Area : MonoBehaviour
    {
        class Piece { public Mesh Mesh; public MaterialPropertyBlock Block; }
        class Part { public string Name; public readonly List<Piece>[] Grade = { new List<Piece>(), new List<Piece>(), new List<Piece>() }; public readonly List<Piece> Glass = new List<Piece>(); public float Size; public Vector3 Mid; public List<Matrix4x4> At = new List<Matrix4x4>(); public Vector4[] Ball; public Matrix4x4[] Was; public readonly Matrix4x4[][] Show = new Matrix4x4[5][]; public readonly int[] N = new int[5]; }
        public char Land; public bool Ready, Failed; public static int Layer; public World Of; public readonly List<(Vector3 At, Vector3 Col, float Far)> Lamps = new List<(Vector3, Vector3, float)>(); readonly List<Part> parts = new List<Part>(); readonly List<UnityEngine.Object> mine = new List<UnityEngine.Object>(); Material solid, glass, sign; public Pack File;
        static readonly VertexAttributeDescriptor[] Plain = { new VertexAttributeDescriptor(VertexAttribute.Position, VertexAttributeFormat.UNorm16, 4), new VertexAttributeDescriptor(VertexAttribute.Normal, VertexAttributeFormat.SNorm8, 4), new VertexAttributeDescriptor(VertexAttribute.Color, VertexAttributeFormat.UNorm8, 4) }, Mapped = { Plain[0], Plain[1], Plain[2], new VertexAttributeDescriptor(VertexAttribute.TexCoord0, VertexAttributeFormat.Float32, 2) };
        const MeshUpdateFlags No = MeshUpdateFlags.DontRecalculateBounds | MeshUpdateFlags.DontValidateIndices | MeshUpdateFlags.DontNotifyMeshUsers;
        Mesh Build(Pack k, List<object> q, int o, bool uv)
        {
            int nv = q[o].I(), ni = q[o + 2].I(); var m = new Mesh(); mine.Add(m); m.SetVertexBufferParams(nv, uv ? Mapped : Plain); m.SetVertexBufferData(k.Raw, k.At + q[o + 1].I(), 0, nv * (uv ? 24 : 16), 0, No); m.SetIndexBufferParams(ni, IndexFormat.UInt16); m.SetIndexBufferData(k.Raw, k.At + q[o + 3].I(), 0, ni * 2, No); m.subMeshCount = 1; m.SetSubMesh(0, new SubMeshDescriptor(0, ni), No); m.bounds = new Bounds(Vector3.one / 2, Vector3.one); m.UploadMeshData(true); return m;
        }
        static Vector3 V(List<object> q, int i) => new Vector3(q[i].F(), q[i + 1].F(), q[i + 2].F());
        public IEnumerator Load(string name, char land, Action<float> tell = null)
        {
            Land = land; byte[] b = null; yield return Files.Bytes("world/" + name + ".bytes", x => b = x, v => tell?.Invoke(v * .6f)); if (b == null) { Failed = true; yield break; } Pack k = null; yield return Pack.Opening(b, x => k = x); if (k == null) { Failed = true; yield break; } File = k; b = null; tell?.Invoke(.68f);
            var h = k.Head; var pal = h["pal"].List(); var table = new Texture2D(Mathf.Max(1, pal.Count), 4, TextureFormat.RGBAFloat, false, true) { filterMode = FilterMode.Point, wrapMode = TextureWrapMode.Clamp }; mine.Add(table);
            for (int i = 0; i < pal.Count; i++)
            {
                var r = pal[i].Map(); var c = r.Get("col").Vec(1); string kind = r.Str("kind"), tex = r.Str("tex"), n = r.Str("name") ?? ""; bool glow = kind == "glow"; float emit = glow ? r.Num("emit", 1) : 0; if (glow) c *= .6f; var s = r.Get("size"); var z = s is double ? Vector4.one * s.F() : s != null ? s.Vec() : Vector4.one * 2; int layer = tex != null && kind == "paint" ? Tiles.Layer(tex) : -1; bool leaf = n.StartsWith("leaf") || n.StartsWith("grass") || n.StartsWith("sky_") || n.StartsWith("nite_") || n.StartsWith("dry_") || n.StartsWith("cloth");
                table.SetPixel(i, 0, new Color(c.x, c.y, c.z, r.Num("rough", .8f))); table.SetPixel(i, 1, new Color(z.x, z.y, z.z == 0 ? z.x : z.z, r.Num("metal"))); table.SetPixel(i, 2, new Color(r.Num("bump"), r.Num("dirt"), layer, emit)); table.SetPixel(i, 3, new Color(leaf ? .05f : 0, 0, 0, 0));
            }
            table.Apply(false, true); solid = new Material(Mythos.Prototype.Land.Sh("World")) { enableInstancing = true }; solid.SetTexture("_Pal", table); glass = new Material(Mythos.Prototype.Land.Sh("WorldGlass")) { enableInstancing = true }; glass.SetTexture("_Pal", table); sign = new Material(Mythos.Prototype.Land.Sh("WorldSign")); mine.Add(solid); mine.Add(glass); mine.Add(sign);
            if (h["sign"].List().Count > 0) Boot.Me.StartCoroutine(Files.Picture("world/signs_" + name + ".png", false, t => { if (sign) sign.SetTexture("_MainTex", t); }, true)); int c0 = 0;
            foreach (var o in h["kit"].List())
            {
                var q = o.Map(); var p = new Part { Name = q.Str("name") }; Vector3 lo = q["lo"].Vec(), hi = q["hi"].Vec(); p.Mid = (lo + hi) / 2; p.Size = (hi - lo).magnitude; Piece One(List<object> l) { var v = new Piece { Mesh = Build(k, l, 0, false), Block = new MaterialPropertyBlock() }; v.Block.SetVector("_Lo", V(l, 4)); v.Block.SetVector("_Sz", V(l, 7)); v.Block.SetFloat("_Part", 1); if (p.Name.StartsWith("blades_")) v.Block.SetFloat("_Spin", p.Name.EndsWith("_a") ? .9f : .5f); return v; }
                var g = q["l"].List(); for (int j = 0; j < 3; j++) foreach (var l in g[j].List()) p.Grade[j].Add(One(l.List())); foreach (var l in q["g"].List()) p.Glass.Add(One(l.List())); parts.Add(p); if (++c0 % 6 == 0) yield return null;
            }
            var pl = h["place"].List(); int np = pl[0].I(), po = k.At + pl[1].I(); var mine_ = transform.localToWorldMatrix; for (int i = 0; i < np; i++) { float F(int j) => BitConverter.ToSingle(k.Raw, po + i * 24 + j * 4); parts[(int)F(0)].At.Add(mine_ * Matrix4x4.TRS(new Vector3(F(1), F(2), F(3)), Quaternion.Euler(0, -F(4) * Mathf.Rad2Deg, 0), Vector3.one * F(5))); }
            foreach (var p in parts) { p.Ball = new Vector4[p.At.Count]; for (int i = 0; i < p.Ball.Length; i++) { var m = p.At[i]; var c = m.MultiplyPoint3x4(p.Mid); p.Ball[i] = new Vector4(c.x, c.y, c.z, p.Size * .5f * m.GetColumn(0).magnitude); } for (int j = 0; j < 5; j++) p.Show[j] = new Matrix4x4[p.At.Count]; }
            if (Of) foreach (var p in parts) { bool tree = p.Name.StartsWith("tree_"), rock = p.Name.StartsWith("rock_") || p.Name.StartsWith("cliff_") || p.Name.StartsWith("mt_") && !p.Name.EndsWith("scree"), pier = p.Name.StartsWith("hw_pier"); if (tree || rock || pier) for (int i = 0; i < p.At.Count; i++) { var q = p.Ball[i]; var at = p.At[i].GetColumn(3); if (pier) Of.Block(at, 1.9f); else Of.Block(tree ? (Vector3)at : new Vector3(q.x, q.y, q.z), tree ? .55f : q.w * .62f); } }
            foreach (var o in h["lamps"].List()) { var q = o.List(); var at = mine_.MultiplyPoint3x4(new Vector3(q[0].F(), q[2].F(), q[1].F())); Lamps.Add((at, new Vector3(q[3].F(), q[4].F(), q[5].F()) * Mathf.Clamp(q[6].F() / 60, .35f, 1.5f), Mathf.Clamp(5 + Mathf.Sqrt(q[6].F()) * .55f, 6, 16))); }
            foreach (var p in parts) if (p.Name == "hw_lamp" || p.Name == "st_lamp") foreach (var m in p.At) Lamps.Add((m.MultiplyPoint3x4(p.Name == "hw_lamp" ? new Vector3(-3.2f, 7, 0) : new Vector3(-1.4f, 4.6f, 0)), new Vector3(1, .82f, .56f) * (p.Name == "hw_lamp" ? 1 : .8f), p.Name == "hw_lamp" ? 15 : 10));
            tell?.Invoke(.85f);
            void Own(List<object> q, int o, Material m, bool uv, bool shadow, int layer) { var t = new GameObject("Own") { layer = layer }; t.transform.SetParent(transform, false); t.transform.localPosition = V(q, o + 4); t.transform.localScale = V(q, o + 7); t.AddComponent<MeshFilter>().sharedMesh = Build(k, q, o, uv); var r = t.AddComponent<MeshRenderer>(); r.sharedMaterial = m; r.shadowCastingMode = shadow ? ShadowCastingMode.On : ShadowCastingMode.Off; }
            foreach (var o in h["own"].List()) { var q = o.List(); Own(q, 1, solid, false, true, q[0].I() == 1 ? 0 : 10); if (++c0 % 12 == 0) yield return null; } foreach (var o in h["glass"].List()) Own(o.List(), 0, glass, false, false, 0); foreach (var o in h["sign"].List()) Own(o.List(), 0, sign, true, false, 0);
            var leg = new Dictionary<int, Material>(); var maker = gameObject.AddComponent<Land>(); maker.enabled = false; maker.Mood = new Mood(); foreach (var o in h["leg"].List()) { var q = o.List(); int i = q[0].I(); if (!leg.TryGetValue(i, out var m)) { int left = 0; leg[i] = m = maker.Make(pal[i].Map(), Boot.Me, ref left, () => { }); } Own(q, 1, m, true, false, 0); }
            Ready = true; tell?.Invoke(1);
        }
        /// <summary>A way without an end is laid from a few pieces, each of them as often as it is needed.</summary>
        public void Lay(List<(string Name, Vector3 At, float Turn)> row)
        {
            foreach (var p in parts) p.At.Clear(); foreach (var (n, at, turn) in row) foreach (var p in parts) if (p.Name == n) p.At.Add(Matrix4x4.TRS(at, Quaternion.Euler(0, turn, 0), Vector3.one));
            foreach (var p in parts) { if (p.Ball.Length != p.At.Count) { p.Ball = new Vector4[p.At.Count]; if (p.Show[0].Length < p.At.Count) for (int j = 0; j < 5; j++) p.Show[j] = new Matrix4x4[p.At.Count + 4]; } for (int i = 0; i < p.At.Count; i++) { var c = p.At[i].MultiplyPoint3x4(p.Mid); p.Ball[i] = new Vector4(c.x, c.y, c.z, p.Size * .5f); } }
        }
        /// <summary>Everything of this part moves: a train, a tunnel that runs by.</summary>
        public void Shift(Vector3 by)
        {
            transform.position = by; foreach (var p in parts) { p.Was ??= p.At.ToArray(); for (int i = 0; i < p.Was.Length; i++) { var m = p.Was[i]; m.m03 += by.x; m.m13 += by.y; m.m23 += by.z; p.At[i] = m; var c = m.MultiplyPoint3x4(p.Mid); p.Ball[i] = new Vector4(c.x, c.y, c.z, p.Ball[i].w); } }
        }
        readonly Plane[] planes = new Plane[6];
        /// <summary>Chooses for every part how finely it is drawn from here, and draws it.</summary>
        public void Draw(Camera eye, float fine, float shadow, float all = 1)
        {
            if (!Ready) return; GeometryUtility.CalculateFrustumPlanes(eye, planes); var at = eye.transform.position; float zoom = Mathf.Tan(eye.fieldOfView * .5f * Mathf.Deg2Rad) / .435f / fine; var big = new Bounds(transform.position, Vector3.one * 4000);
            foreach (var p in parts)
            {
                float s = p.Size, a = (11 + s * 2.6f) / zoom, b = (34 + s * 11) / zoom, c = Mathf.Min(2600, s * 95 / zoom) * all; for (int j = 0; j < 5; j++) p.N[j] = 0;
                for (int i = 0; i < p.Ball.Length; i++)
                {
                    var q = p.Ball[i]; float x = q.x - at.x, y = q.y - at.y, z = q.z - at.z, d = Mathf.Sqrt(x * x + y * y + z * z) - q.w; if (d > c) continue; bool seen = true; for (int j = 0; j < 6; j++) { var w = planes[j]; if (w.normal.x * q.x + w.normal.y * q.y + w.normal.z * q.z + w.distance < -q.w) { seen = false; break; } }
                    if (!seen) { if (d < shadow) p.Show[3][p.N[3]++] = p.At[i]; continue; } int g = d < a ? 0 : d < b ? 1 : 2; p.Show[g][p.N[g]++] = p.At[i]; if (g < 2 && p.Glass.Count > 0) p.Show[4][p.N[4]++] = p.At[i];
                }
                for (int j = 0; j < 3; j++) if (p.N[j] > 0) foreach (var m in p.Grade[j]) Put(m, solid, p.Show[j], p.N[j], big, j == 2 ? ShadowCastingMode.Off : ShadowCastingMode.On, eye); if (p.N[3] > 0) foreach (var m in p.Grade[1]) Put(m, solid, p.Show[3], p.N[3], big, ShadowCastingMode.ShadowsOnly, eye); if (p.N[4] > 0) foreach (var m in p.Glass) Put(m, glass, p.Show[4], p.N[4], big, ShadowCastingMode.Off, eye);
            }
        }
        static void Put(Piece m, Material mat, Matrix4x4[] list, int n, Bounds big, ShadowCastingMode cast, Camera eye)
        {
            var r = new RenderParams(mat) { worldBounds = big, matProps = m.Block, shadowCastingMode = cast, receiveShadows = true, camera = eye, layer = Layer }; for (int i = 0; i < n; i += 500) Graphics.RenderMeshInstanced(r, m.Mesh, 0, list, Mathf.Min(500, n - i), i);
        }
        void OnDestroy() { foreach (var o in mine) if (o) Destroy(o); }
    }

    /// <summary>The whole world: four lands on one ground, their light by where you are.</summary>
    public partial class World : MonoBehaviour
    {
        public static World Me; public readonly List<Area> Areas = new List<Area>(); Light sun; Material sky; public Look Now; public float Fine = 1;
        public static World Make() { var w = new GameObject("World").AddComponent<World>(); Me = w; return w; }
        void Awake()
        {
            sun = new GameObject("Sun").AddComponent<Light>(); sun.transform.SetParent(transform, false); sun.type = LightType.Directional; sun.shadows = LightShadows.Soft; sun.color = Color.white; sun.shadowBias = .05f; sun.shadowNormalBias = .4f; sky = new Material(Land.Sh("WorldSky")); Shader.SetGlobalTexture("_NoiseTex", Land.Noise); Shader.SetGlobalTexture("_LampTex", Texture2D.blackTexture); Shader.SetGlobalFloat("_Open", 1);
            RenderSettings.skybox = sky; RenderSettings.ambientMode = AmbientMode.Flat; RenderSettings.ambientLight = Color.black; RenderSettings.fog = false; RenderSettings.defaultReflectionMode = DefaultReflectionMode.Custom; Fine = new[] { .55f, .75f, 1f }[Boot.Level]; QualitySettings.shadowDistance = new[] { 45, 60, 95 }[Boot.Level]; var d = new float[32]; d[10] = new[] { 70, 90, 150 }[Boot.Level]; Boot.Eye.layerCullDistances = d; Boot.Eye.layerCullSpherical = true;
        }
        public void Set(Look k)
        {
            Now = k; Shader.SetGlobalVector("_WA", k.Low); Shader.SetGlobalVector("_WB", k.Mid); Shader.SetGlobalVector("_WC", k.High); Shader.SetGlobalVector("_WBounce", k.Bounce); Shader.SetGlobalVector("_WLamp", k.Lamp); Shader.SetGlobalVector("_SunCol", k.Sun); Shader.SetGlobalVector("_SunDir", k.Dir.normalized); Shader.SetGlobalVector("_FarRange", k.Far); Shader.SetGlobalVector("_FarCol", new Vector4(k.FarCol.x, k.FarCol.y, k.FarCol.z, k.Far.w)); Shader.SetGlobalVector("_CloudLit", k.CloudLit); Shader.SetGlobalVector("_CloudDark", k.CloudDark); Shader.SetGlobalVector("_MoonDir", new Vector4(k.Dir.x, k.Dir.y * .6f, k.Dir.z)); Shader.SetGlobalFloat("_Calm", k.Calm); sky.SetFloat("_Cloud", k.Cloud);
            sun.transform.rotation = Quaternion.LookRotation(-k.Dir); if (Hand) { var d = k.Dir.normalized; Hand.Mood.Key = new Vector4(d.x, d.y, d.z, 1); } var m = Boot.Touch.Mood; m.Bloom = k.Bloom; m.Sat = k.Sat; m.Vig = k.Vig; m.Gain = k.Gain; m.Thr = 1.1f;
        }
        /// <summary>While a duel stands here the sun of the world lights only the world: the board has its own.</summary>
        public void Dueling(bool on) { sun.cullingMask = on ? 1 << Boot.Ground : ~0; }
        /// <summary>How much light a figure gets here: by day one amount, at night by the lamps around.</summary>
        public Vector3 Glow(Vector3 p)
        {
            var c = Vector3.one * (.3125f * Now.Folk); if (Now.Lamp.w < .3f || lamp == null) return c; int x = (int)((p.x - LBox.x) * LBox.z * LN), z = (int)((p.z - LBox.y) * LBox.w * LN); if (x < 0 || z < 0 || x >= LN || z >= LN) return c * .55f; int i = (z * LN + x) * 4; float h = Mathf.Exp(-Mathf.Max(0, p.y - (lamp[i + 3] - 20)) * .16f); return c * .55f + new Vector3(lamp[i], lamp[i + 1], lamp[i + 2]) * (.17f * h * Now.Lamp.w);
        }
        /// <summary>One part of the world at its place.</summary>
        public IEnumerator Bring(char land, System.Action<float> tell = null) { var old = Areas.Find(q => q.Land == land); if (old) { while (old && !old.Ready && !old.Failed) yield return null; if (old && old.Ready) { tell?.Invoke(1); yield break; } Leave(land); } var a = new GameObject("Area " + land).AddComponent<Area>(); a.transform.SetParent(transform, false); a.transform.SetPositionAndRotation(places[land].At, Quaternion.Euler(0, places[land].Turn, 0)); a.Of = this; Areas.Add(a); yield return a.Load(land.ToString(), land, tell); if (a && a.Ready && lit.Add(land)) Light_(a); } readonly HashSet<char> lit = new HashSet<char>();
        /// <summary>A part for a ride, kept out of sight of the world.</summary>
        public IEnumerator Extra(string name, Vector3 at, System.Action<Area> got) { var a = new GameObject("Extra " + name).AddComponent<Area>(); a.transform.SetParent(transform, false); yield return a.Load(name, 'X'); a.Shift(at); got(a); }
        /// <summary>In a browser only the land you are in is there: the next one comes while you ride to it. An app has the whole world.</summary>
        public static readonly bool OneByOne = Application.platform == RuntimePlatform.WebGLPlayer || System.Environment.GetEnvironmentVariable("AS_WEB") == "1";
        /// <summary>A browser holds one land; the others stand on the horizon as coarse shapes of a few hundred kilobytes.</summary>
        public IEnumerator Horizon()
        {
            foreach (char c in new List<char>(places.Keys)) { if (c == 'W' || afar.Exists(q => q.Land == c)) continue; var a = new GameObject("Afar " + c).AddComponent<Area>(); a.transform.SetParent(transform, false); a.transform.SetPositionAndRotation(places[c].At, Quaternion.Euler(0, places[c].Turn, 0)); a.Land = c; afar.Add(a); yield return a.Load(c + "_far", c); }
        } readonly List<Area> afar = new List<Area>();
        /// <summary>A machine that falls behind draws more coarsely for a while, and finer again when it has air.</summary>
        public void Pace(float dt)
        {
            if (dt > .25f) return; sum += dt; if (++frames < 75) return; float mean = sum / frames; sum = frames = 0; if (mean > .0235f && Coarse < 3) { Coarse++; calm = 0; trust = Mathf.Min(trust * 2, 480); } else if (mean < .0178f) { if (Coarse > 0 && (calm += 1.25f) > trust) { Coarse--; calm = 0; } } else { calm = 0; return; }
            QualitySettings.shadowDistance = new[] { 45, 60, 95 }[Boot.Level] * Less[Coarse];
        } public int Coarse; float sum, calm, trust = 8; int frames; static readonly float[] Less = { 1, .75f, .55f, .4f };
        /// <summary>The lands that belong to a place: the nearest one, and what lies right beside it.</summary>
        public List<char> Around(Vector3 p)
        {
            float Far(Vector3 a, Vector3 b) => new Vector2(a.x - b.x, a.z - b.z).magnitude; var l = new List<char>(); char n = ' '; float best = 1e9f; foreach (char c in places.Keys) if (c != 'W') { float d = Far(places[c].At, p); if (d < best) { best = d; n = c; } } foreach (char c in places.Keys) if (c != 'W' && (c == n || (OneByOne ? Far(places[c].At, places[n].At) < 300 : Far(places[c].At, p) < 420))) l.Add(c); l.Sort((a, b) => Far(places[a].At, p).CompareTo(Far(places[b].At, p))); return l;
        }
        /// <summary>A land nobody is near to: a small machine lets it go.</summary>
        public void Leave(char land) { var a = Areas.Find(q => q.Land == land); if (a) { Areas.Remove(a); Destroy(a.gameObject); } }
        public bool Has(char land) => Areas.Exists(q => q.Land == land && q.Ready); public Vector3 Place(char land) => places[land].At; public IEnumerable<char> Lands => places.Keys;
        // The light of the lamps in the lands where it is night, as a map seen from above: 0.8 m a dot.
        const int LN = 1024; static readonly Vector4 LBox = new Vector4(200, -340, 1 / 840f, 1 / 840f); Texture2D lampMap; float[] lamp;
        void Light_(Area a)
        {
            if (a.Lamps.Count == 0) return; lamp ??= new float[LN * LN * 4]; float m = 1 / LBox.z / LN; bool any = false;
            foreach (var l in a.Lamps)
            {
                float cx = (l.At.x - LBox.x) / m, cz = (l.At.z - LBox.y) / m, r = l.Far / m; if (cx < -r || cz < -r || cx > LN + r || cz > LN + r) continue; any = true; float foot = Down(l.At.x, l.At.z, l.At.y);
                for (int z = Mathf.Max(0, (int)(cz - r)); z < Mathf.Min(LN, cz + r); z++) for (int x = Mathf.Max(0, (int)(cx - r)); x < Mathf.Min(LN, cx + r); x++) { float d = Mathf.Sqrt((x + .5f - cx) * (x + .5f - cx) + (z + .5f - cz) * (z + .5f - cz)) / r; if (d >= 1) continue; float k = (1 - d) * (1 - d) / (1 + d * d * 5); int i = (z * LN + x) * 4; lamp[i] += l.Col.x * k; lamp[i + 1] += l.Col.y * k; lamp[i + 2] += l.Col.z * k; lamp[i + 3] = Mathf.Max(lamp[i + 3], foot + 20); }
            }
            if (!any) return; if (!lampMap) { lampMap = new Texture2D(LN, LN, TextureFormat.RGBAHalf, false, true) { wrapMode = TextureWrapMode.Clamp }; }
            var px = new Color[LN * LN]; for (int i = 0; i < px.Length; i++) { float c(int o) { float v = lamp[i * 4 + o]; return Mathf.Sqrt(v / (1 + v * .45f)); } px[i] = new Color(c(0), c(1), c(2), (lamp[i * 4 + 3] > 0 ? lamp[i * 4 + 3] - 20 : 0) / 128); } lampMap.SetPixels(px); lampMap.Apply(false); Shader.SetGlobalTexture("_LampTex", lampMap); Shader.SetGlobalVector("_LampBox", LBox);
        }
        public void Draw(float all = 1, float fine = 1) { if (water) { var e = Boot.Eye.transform.position; water.position = new Vector3(Mathf.Round(e.x / 16) * 16, Sea, Mathf.Round(e.z / 16) * 16); } foreach (var a in afar) { bool on = a.Ready && !Has(a.Land); if (a.Ready && a.gameObject.activeSelf != on) a.gameObject.SetActive(on); } foreach (var a in Areas) a.Draw(Boot.Eye, Fine * fine * Less[Coarse], QualitySettings.shadowDistance, all); } Transform water;
        void OnDestroy() { Shader.SetGlobalFloat("_Open", 0); if (sky) Destroy(sky); if (lampMap) Destroy(lampMap); foreach (var o in own) if (o) Destroy(o); if (Me == this) Me = null; }
    }
}
