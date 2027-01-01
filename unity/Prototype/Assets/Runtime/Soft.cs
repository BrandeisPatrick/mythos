using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

namespace Mythos.Prototype
{
    /// <summary>Capes, coat tails, scarves and hair. Each is a grid of points that hangs from the body, lags behind it, flutters in the air and lies on legs and back.
    /// The figure itself is drawn from frames; only the first row of a grid is tied to it.</summary>
    public class Soft
    {
        class Part
        {
            public string Kind; public int Nu, Nv, Rows, Cols; public float Off, Drag, Sail, Bend, Side, Hold, Swirl = .30f; public Vector3[] Rest, Tie, TieFrom, TieTo; public int[] Mat; public float[] Rad; public int Rim, Line;
            public Vector3[] X, Was, N, Home; public float[] Lu, Lv, La, Lb, Bu, Bv, Reach; public Vector3[] Fold, S, G, M; public int First; public List<(int At, int Side, int Edge)> Skin = new List<(int, int, int)>(); public List<(int Col, int Mat, float[] R, int Sides, int First)> Tubes = new List<(int, int, float[], int, int)>();
        }
        struct Bone { public Vector3 A, B; public float R; }
        class Pose { public Vector3[][] Root; public Bone[] Body; }
        readonly List<Part> parts = new List<Part>(); Pose[] run, stand; Bone[] bones, from, to; Mesh mesh; GameObject thing; Vector3[] vert, norm, hull; public Material Skin; float clock, mix, last; Vector3 at; bool ready; Vector3 side = Vector3.right;
        static readonly Dictionary<string, Pack> packs = new Dictionary<string, Pack>();

        public static IEnumerator Get(char who, Transform under, Action<Soft> done)
        {
            string name = "soft_" + who; if (!packs.TryGetValue(name, out var k)) { byte[] b = null; yield return Files.Bytes("fig/" + name + ".bytes", x => b = x); if (b == null) { done(null); yield break; } packs[name] = k = Pack.Open(b); }
            done(new Soft(k.Head, under));
        }
        static Vector3[] Points(List<object> l) { var v = new Vector3[l.Count / 3]; for (int i = 0; i < v.Length; i++) v[i] = new Vector3(l[i * 3].F(), l[i * 3 + 1].F(), l[i * 3 + 2].F()); return v; }
        static Vector3 Row(Vector3[] r, int cols, int c, int nv) { float f = nv < 2 ? 0 : c * (cols - 1f) / (nv - 1); int i = Mathf.Min((int)f, cols - 2); if (cols < 2) return r[0]; return Vector3.Lerp(r[i], r[i + 1], f - i); }

        Soft(Dictionary<string, object> h, Transform under)
        {
            foreach (var o in h["parts"].List())
            {
                var d = o.Map(); var p = new Part { Kind = d.Str("kind"), Nu = d["nu"].I(), Nv = d["nv"].I(), Rows = d["rows"].I(), Cols = d["cols"].I(), Off = d["off"].F(), Rest = Points(d["rest"].List()), Mat = d["mat"].List().ConvertAll(x => x.I()).ToArray(), Rad = d["rad"].List().ConvertAll(x => x.F()).ToArray(), Rim = d["rim"].I(), Line = d["line"].I() };
                switch (p.Kind) // air along it, air against it, how hard it folds, how close neighbours stay, how much the root keeps its set
                {
                    case "cape": p.Drag = 1.15f; p.Sail = 4.2f; p.Bend = .10f; p.Side = .8f; p.Hold = 10; break;
                    case "skirt": p.Drag = .90f; p.Sail = 1.5f; p.Bend = .10f; p.Side = .8f; p.Hold = 16; break;
                    case "tail": p.Drag = 1.0f; p.Sail = 1.8f; p.Bend = .10f; p.Side = .8f; p.Hold = 14; break;
                    case "band": p.Drag = 2.0f; p.Sail = 5.5f; p.Bend = .02f; p.Side = 1; p.Hold = 9; p.Swirl = .62f; Taper(p); break;
                    default: p.Drag = 1.7f; p.Sail = 0; p.Bend = .20f; p.Side = .22f; p.Hold = 22; break;
                }
                Prepare(p); parts.Add(p);
            }
            Pose[] Read(string k) { var l = h[k].List(); var a = new Pose[l.Count]; for (int i = 0; i < a.Length; i++) { var d = l[i].Map(); a[i] = new Pose { Root = d["root"].List().ConvertAll(x => Points(x.List())).ToArray(), Body = d["cap"].List().ConvertAll(x => { var q = x.List(); return new Bone { A = new Vector3(q[0].F(), q[1].F(), q[2].F()), B = new Vector3(q[3].F(), q[4].F(), q[5].F()), R = q[6].F() }; }).ToArray() }; } return a; }
            run = Read("run"); stand = Read("stand"); bones = new Bone[run[0].Body.Length]; from = new Bone[bones.Length]; to = new Bone[bones.Length]; Weave(h["pal"].List(), h["ink"].Vec(1), h["parts"].List(), under);
        }
        static void Taper(Part p) // the free end runs out narrow
        {
            int w = p.Cols; for (int i = 0; i < p.Rows; i++) { float f = i / (p.Rows - 1f), k = Mathf.Lerp(1, .30f, Mathf.Clamp01((f - .62f) / .38f)); var m = p.Rest[i * w + w / 2]; for (int c = 0; c < w; c++) p.Rest[i * w + c] = m + (p.Rest[i * w + c] - m) * k; }
        }
        void Prepare(Part p)
        {
            int n = p.Nu * p.Nv; p.X = new Vector3[n]; p.Was = new Vector3[n]; p.N = new Vector3[n]; p.Home = new Vector3[n]; p.Tie = new Vector3[p.Nv]; p.TieFrom = new Vector3[p.Nv]; p.TieTo = new Vector3[p.Nv];
            for (int i = 0; i < p.Nu; i++)
            {
                float f = i * (p.Rows - 1f) / (p.Nu - 1); int a = Mathf.Min((int)f, p.Rows - 2); var r = new Vector3[p.Cols]; for (int c = 0; c < p.Cols; c++) r[c] = Vector3.Lerp(p.Rest[a * p.Cols + c], p.Rest[(a + 1) * p.Cols + c], f - a);
                for (int c = 0; c < p.Nv; c++) p.Home[i * p.Nv + c] = Row(r, p.Cols, c, p.Nv);
            }
            float L(int a, int b) => a < n && b < n ? (p.Home[a] - p.Home[b]).magnitude : 0; int w = p.Nv;
            p.Lu = new float[n]; p.Lv = new float[n]; p.La = new float[n]; p.Lb = new float[n]; p.Bu = new float[n]; p.Bv = new float[n]; p.Reach = new float[n];
            for (int i = 0; i < p.Nu; i++) for (int c = 0; c < w; c++)
            {
                int q = i * w + c; if (i < p.Nu - 1) p.Lu[q] = L(q, q + w); if (c < w - 1) p.Lv[q] = L(q, q + 1); if (i < p.Nu - 1 && c < w - 1) { p.La[q] = L(q, q + w + 1); p.Lb[q] = L(q + 1, q + w); } if (i < p.Nu - 2) p.Bu[q] = L(q, q + 2 * w); if (c < w - 2) p.Bv[q] = L(q, q + 2); if (i > 0) p.Reach[q] = p.Reach[q - w] + L(q - w, q);
            }
            int m = p.Rows * p.Cols; p.S = new Vector3[m]; p.G = new Vector3[m]; p.M = new Vector3[m]; p.Fold = new Vector3[m]; Array.Copy(p.Home, p.X, n); Smooth(p); // the folds the sculpted cloth has beyond the smooth grid
            for (int i = 0; i < p.Rows; i++) for (int c = 0; c < p.Cols; c++) { int q = i * p.Cols + c; Frame(p, p.S, i, c, out var t, out var s, out var u); var d = p.Rest[q] - p.S[q]; p.Fold[q] = p.Kind == "hair" ? Vector3.zero : new Vector3(Vector3.Dot(d, t), Vector3.Dot(d, s), Vector3.Dot(d, u)); }
        }
        static Vector3 Curve(Vector3 a, Vector3 b, Vector3 c, Vector3 d, float t) { float t2 = t * t, t3 = t2 * t; return .5f * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t2 + (3 * b - a - 3 * c + d) * t3); }
        Vector3[] row = new Vector3[32];
        void Smooth(Part p)
        {
            int w = p.Nv, n = p.Nu;
            for (int i = 0; i < p.Rows; i++)
            {
                float f = i * (n - 1f) / (p.Rows - 1); int a = Mathf.Min((int)f, n - 2); float t = f - a;
                for (int c = 0; c < w; c++) { var b = p.X[a * w + c]; var d = p.X[(a + 1) * w + c]; var z = a > 0 ? p.X[(a - 1) * w + c] : 2 * b - d; var e = a < n - 2 ? p.X[(a + 2) * w + c] : 2 * d - b; row[c] = Curve(z, b, d, e, t); }
                if (w == p.Cols) { for (int c = 0; c < w; c++) p.S[i * w + c] = row[c]; continue; }
                for (int c = 0; c < p.Cols; c++) { float g = c * (w - 1f) / (p.Cols - 1); int k = Mathf.Min((int)g, w - 2); var b = row[k]; var d = row[k + 1]; p.S[i * p.Cols + c] = Curve(k > 0 ? row[k - 1] : 2 * b - d, b, d, k < w - 2 ? row[k + 2] : 2 * d - b, g - k); }
            }
        }
        static void Frame(Part p, Vector3[] s, int i, int c, out Vector3 along, out Vector3 across, out Vector3 up)
        {
            int w = p.Cols; along = s[Mathf.Min(i + 1, p.Rows - 1) * w + c] - s[Mathf.Max(i - 1, 0) * w + c]; across = s[i * w + Mathf.Min(c + 1, w - 1)] - s[i * w + Mathf.Max(c - 1, 0)]; up = Vector3.Cross(across, along); float l = up.magnitude; up = l > 1e-9f ? up / l : Vector3.back; l = across.magnitude; across = l > 1e-9f ? across / l : Vector3.right; along = Vector3.Cross(up, across);
        }

        // ---- the cloth as a mesh: two sides with a turned edge, seams and locks as thin tubes
        void Weave(List<object> pal, Vector4 ink, List<object> heads, Transform under)
        {
            var tri = new List<int>(); var col = new List<Color32>(); int n = 0;
            for (int z = 0; z < parts.Count; z++)
            {
                var p = parts[z]; byte g = (byte)Mathf.Clamp(Mathf.RoundToInt(heads[z].Map()["ink"].F() / .03f * 255), 0, 255); p.First = n;
                if (p.Kind == "hair") { for (int c = 0; c < p.Cols; c++) Tube(c, p.Mat[c], p.Rad, 8, g); continue; }
                var seen = new Dictionary<(int, int, int), int>(); int w = p.Cols;
                int V(int i, int c, int s, int m) { if (seen.TryGetValue((i * w + c, s, m), out var q)) return q; seen[(i * w + c, s, m)] = n; p.Skin.Add((i * w + c, s, c == 0 ? -1 : c == w - 1 ? 1 : 0)); col.Add(new Color32((byte)m, g, 0, 255)); return n++; }
                void Quad(int a, int b, int c, int d) { tri.Add(a); tri.Add(b); tri.Add(c); tri.Add(a); tri.Add(c); tri.Add(d); }
                for (int i = 0; i < p.Rows - 1; i++)
                {
                    for (int c = 0; c < w - 1; c++) { int m = p.Mat[i * (w - 1) + c]; Quad(V(i, c, 1, m), V(i, c + 1, 1, m), V(i + 1, c + 1, 1, m), V(i + 1, c, 1, m)); Quad(V(i, c, -1, m), V(i + 1, c, -1, m), V(i + 1, c + 1, -1, m), V(i, c + 1, -1, m)); }
                    int a = p.Mat[i * (w - 1)], b = p.Mat[i * (w - 1) + w - 2]; Quad(V(i, 0, 1, a), V(i + 1, 0, 1, a), V(i + 1, 0, -1, a), V(i, 0, -1, a)); Quad(V(i, w - 1, 1, b), V(i, w - 1, -1, b), V(i + 1, w - 1, -1, b), V(i + 1, w - 1, 1, b));
                }
                for (int c = 0; c < w - 1; c++) { int m = p.Mat[(p.Rows - 2) * (w - 1) + c], e = p.Rows - 1; Quad(V(e, c, 1, m), V(e, c + 1, 1, m), V(e, c + 1, -1, m), V(e, c, -1, m)); }
                if (p.Rim >= 0) { var r = new float[p.Rows]; for (int i = 0; i < r.Length; i++) r[i] = .0062f; Tube(p.Kind == "tail" ? w - 1 : 0, p.Rim, r, 6, 8); }
                if (p.Line >= 0) { var r = new float[p.Rows]; for (int i = 0; i < r.Length; i++) r[i] = .0085f * (1 - .6f * i / (r.Length - 1)); Tube(w / 2, p.Line, r, 6, 4); }

                void Tube(int c, int m, float[] r, int k, byte line) { p.Tubes.Add((c, m, r, k, n)); for (int i = 0; i < p.Rows; i++) for (int j = 0; j < k; j++) { col.Add(new Color32((byte)m, line, 0, 255)); if (i < p.Rows - 1) { int a = n + i * k + j, b = n + i * k + (j + 1) % k; tri.Add(a); tri.Add(b + k); tri.Add(b); tri.Add(a); tri.Add(a + k); tri.Add(b + k); } } n += p.Rows * k; }
            }
            vert = new Vector3[n]; norm = new Vector3[n]; hull = new Vector3[n]; mesh = new Mesh { name = "Soft", indexFormat = IndexFormat.UInt16 }; mesh.MarkDynamic(); mesh.SetVertices(vert); mesh.SetNormals(norm); mesh.SetColors(col); mesh.SetUVs(0, hull); mesh.SetTriangles(tri, 0, false);
            Skin = Figure.Skin(Figure.Paints(pal, null), pal.Count, ink, Vector4.zero); thing = new GameObject("Cloth and hair"); thing.transform.SetParent(under, false); thing.AddComponent<MeshFilter>().sharedMesh = mesh; thing.AddComponent<MeshRenderer>().sharedMaterial = Skin;
        }
        public void Drop() { if (thing) UnityEngine.Object.Destroy(thing); if (mesh) UnityEngine.Object.Destroy(mesh); if (Skin) { UnityEngine.Object.Destroy(Skin.GetTexture("_Pal")); UnityEngine.Object.Destroy(Skin); } }
        public void Show(bool on) { if (thing) thing.SetActive(on); }

        // ---- the movement
        public void Go(float dt, Transform body, bool running, float step, float between, float floor)
        {
            if (dt <= 0) return; dt = Mathf.Min(dt, .08f); clock += dt; mix = ready ? Mathf.MoveTowards(mix, running ? 1 : 0, dt * 7) : running ? 1 : 0; var mat = body.localToWorldMatrix; side = mat.MultiplyVector(Vector3.right).normalized; bool jump = !ready || (body.position - at).sqrMagnitude > 2.2f; var go = jump ? Vector3.zero : (body.position - at) / dt; at = body.position;
            int ri = (int)step % run.Length, si = (int)step % stand.Length; if (running) last = step; else ri = (int)last % run.Length; float rm = running ? between : 0, sm = running ? 0 : between; Pose r0 = run[ri], r1 = run[(ri + 1) % run.Length], s0 = stand[si], s1 = stand[(si + 1) % stand.Length];
            for (int z = 0; z < parts.Count; z++) { var p = parts[z]; for (int c = 0; c < p.Nv; c++) { var a = Vector3.Lerp(Row(r0.Root[z], p.Cols, c, p.Nv), Row(r1.Root[z], p.Cols, c, p.Nv), rm); var b = Vector3.Lerp(Row(s0.Root[z], p.Cols, c, p.Nv), Row(s1.Root[z], p.Cols, c, p.Nv), sm); p.TieFrom[c] = p.TieTo[c]; p.TieTo[c] = mat.MultiplyPoint3x4(Vector3.Lerp(b, a, mix)); } }
            for (int b = 0; b < bones.Length; b++) { Bone x0 = r0.Body[b], x1 = r1.Body[b], y0 = s0.Body[b], y1 = s1.Body[b]; from[b] = to[b]; to[b] = new Bone { A = mat.MultiplyPoint3x4(Vector3.Lerp(Vector3.Lerp(y0.A, y1.A, sm), Vector3.Lerp(x0.A, x1.A, rm), mix)), B = mat.MultiplyPoint3x4(Vector3.Lerp(Vector3.Lerp(y0.B, y1.B, sm), Vector3.Lerp(x0.B, x1.B, rm), mix)), R = x0.R }; }
            if (jump) { ready = true; Array.Copy(to, from, to.Length); foreach (var p in parts) { Array.Copy(p.TieTo, p.TieFrom, p.Nv); for (int i = 0; i < p.Nu; i++) for (int c = 0; c < p.Nv; c++) { int q = i * p.Nv + c; p.X[q] = p.Was[q] = p.TieTo[c] + mat.MultiplyVector(p.Home[q] - p.Home[c]); } } for (int i = 0; i < 50; i++) Step(.01f, 1, mat, floor, Vector3.zero); }
            int n = Mathf.Clamp(Mathf.CeilToInt(dt / .0095f), 1, 8); for (int i = 0; i < n; i++) Step(dt / n, (i + 1f) / n, mat, floor, go); Draw(body.position);
        }
        void Step(float h, float k, Matrix4x4 mat, float floor, Vector3 go)
        {
            for (int b = 0; b < bones.Length; b++) bones[b] = new Bone { A = Vector3.Lerp(from[b].A, to[b].A, k), B = Vector3.Lerp(from[b].B, to[b].B, k), R = to[b].R };
            float t = clock + k * .016f, gust = .55f + .45f * Mathf.Sin(t * .7f) * Mathf.Sin(t * .31f + 1); var breeze = new Vector3(.8f * gust, .05f, .45f * gust); float keep = Mathf.Pow(.35f, h);
            foreach (var p in parts)
            {
                int w = p.Nv, n = p.X.Length; for (int c = 0; c < w; c++) p.Tie[c] = Vector3.Lerp(p.TieFrom[c], p.TieTo[c], k);
                if (p.Sail > 0) for (int i = 1; i < p.Nu; i++) for (int c = 0; c < w; c++) { int q = i * w + c; var u = p.X[Mathf.Min(i + 1, p.Nu - 1) * w + c] - p.X[q - w]; var v = p.X[i * w + Mathf.Min(c + 1, w - 1)] - p.X[i * w + Mathf.Max(c - 1, 0)]; var x = Vector3.Cross(v, u); float l = x.magnitude; p.N[q] = l > 1e-9f ? x / l : Vector3.zero; }
                for (int q = w; q < n; q++)
                {
                    int i = q / w, c = q - i * w; float f = i / (p.Nu - 1f); var x = p.X[q]; var v = (x - p.Was[q]) / h; float flow = (breeze - v).magnitude; // the air swirls more where it passes faster
                    float run = 9 * f - (5 + flow) * t; var air = breeze + new Vector3(Mathf.Sin(run + 2.1f * x.y + c * .5f), .7f * Mathf.Sin(run * 1.3f + 1.7f + c * .8f), Mathf.Sin(run * .8f + 4 + 3.1f * x.y + c * .6f)) * (flow * p.Swirl * f) - v;
                    var a = new Vector3(0, -9.6f, 0) + air * p.Drag + p.N[q] * (Vector3.Dot(p.N[q], air) * p.Sail); var to = x + (x - p.Was[q]) * keep + a * (h * h); p.Was[q] = x;
                    float set = p.Hold * (1 - f) * (1 - f) * (1 - f); if (set > .05f) to = Vector3.Lerp(to, p.Tie[c] + mat.MultiplyVector(p.Home[q] - p.Home[c]), 1 - Mathf.Exp(-set * h)); p.X[q] = to;
                }
                for (int c = 0; c < w; c++) { p.X[c] = p.Tie[c]; p.Was[c] = p.Tie[c]; }
                for (int it = 0; it < 4; it++)
                {
                    for (int q = 0; q < n - w; q++) Pull(p, q, q + w, p.Lu[q], 1, w);
                    for (int i = 1; i < p.Nu; i++) for (int c = 0; c < w - 1; c++) Pull(p, i * w + c, i * w + c + 1, p.Lv[i * w + c], p.Side, w);
                    if (p.Sail > 0) for (int i = 0; i < p.Nu - 1; i++) for (int c = 0; c < w - 1; c++) { int q = i * w + c; Pull(p, q, q + w + 1, p.La[q], .35f, w); Pull(p, q + 1, q + w, p.Lb[q], .35f, w); }
                    for (int q = 0; q < n - 2 * w; q++) Pull(p, q, q + 2 * w, p.Bu[q], p.Bend, w);
                    if (w > 2) for (int i = 1; i < p.Nu; i++) for (int c = 0; c < w - 2; c++) Pull(p, i * w + c, i * w + c + 2, p.Bv[i * w + c], p.Bend * 1.5f, w);
                }
                for (int q = w; q < n; q++)
                {
                    var x = p.X[q]; var tie = p.Tie[q % w]; var d = x - tie; float l = d.magnitude, m = p.Reach[q] * 1.015f; if (l > m) x = tie + d * (m / l); float thick = p.Off * Mathf.Min(1, q / w * .5f);
                    for (int b = 0; b < bones.Length; b++)
                    {
                        var e = bones[b].B - bones[b].A; var y = x - bones[b].A; float s = Mathf.Clamp01(Vector3.Dot(y, e) / Mathf.Max(1e-6f, e.sqrMagnitude)); y -= e * s; float r = bones[b].R + thick, l2 = y.sqrMagnitude; if (l2 >= r * r || l2 < 1e-8f) continue;
                        l = Mathf.Sqrt(l2); var hit = y * ((r - l) / l); x += hit; p.Was[q] += hit * .6f; // it slides on, and does not spring off
                    }
                    if (x.y < floor + .02f) { x.y = floor + .02f; p.Was[q] = Vector3.Lerp(p.Was[q], x, .4f); } p.X[q] = x;
                }
            }
        }
        static void Pull(Part p, int a, int b, float rest, float k, int w)
        {
            var d = p.X[b] - p.X[a]; float l = d.magnitude; if (l < 1e-7f) return; bool tied = a < w; d *= (l - rest) / l * k; if (tied) p.X[b] -= d; else { p.X[a] += d * .5f; p.X[b] -= d * .5f; }
        }
        void Draw(Vector3 zero)
        {
            thing.transform.position = zero; thing.transform.rotation = Quaternion.identity; var lo = Vector3.one * 1e9f; var hi = -lo;
            foreach (var p in parts)
            {
                Smooth(p); int w = p.Cols, m = p.S.Length;
                if (p.Kind != "hair")
                {
                    for (int i = 0; i < p.Rows; i++) for (int c = 0; c < w; c++) { int q = i * w + c; Frame(p, p.S, i, c, out var a, out var s, out var u); var f = p.Fold[q]; p.G[q] = p.S[q] + a * f.x + s * f.y + u * f.z - zero; }
                    for (int i = 0; i < p.Rows; i++) for (int c = 0; c < w; c++) { int q = i * w + c; Frame(p, p.G, i, c, out _, out _, out var u); p.M[q] = u; lo = Vector3.Min(lo, p.G[q]); hi = Vector3.Max(hi, p.G[q]); }
                    for (int j = 0; j < p.Skin.Count; j++) { var (q, s, e) = p.Skin[j]; var u = p.M[q] * s; int c = q % w; vert[p.First + j] = p.G[q] + u * .004f; norm[p.First + j] = u; var o = u; if (e != 0) o += (p.G[q] - p.G[q - e]).normalized; if (q >= m - w) o += (p.G[q] - p.G[q - w]).normalized; hull[p.First + j] = o.normalized; }
                }
                else for (int q = 0; q < m; q++) { p.G[q] = p.S[q] - zero; lo = Vector3.Min(lo, p.G[q]); hi = Vector3.Max(hi, p.G[q]); }
                foreach (var (c, _, r, k, first) in p.Tubes) for (int i = 0; i < p.Rows; i++)
                {
                    var g = p.G[i * w + c]; var a = (p.G[Mathf.Min(i + 1, p.Rows - 1) * w + c] - p.G[Mathf.Max(i - 1, 0) * w + c]).normalized; var s = side - a * Vector3.Dot(side, a); s.Normalize(); var u = Vector3.Cross(s, a); if (p.Kind != "hair" && c > 0 && c < w - 1) g += p.M[i * w + c] * .003f;
                    for (int j = 0; j < k; j++) { float y = j * Mathf.PI * 2 / k; var o = s * Mathf.Cos(y) + u * Mathf.Sin(y); int q = first + i * k + j; vert[q] = g + o * r[i]; norm[q] = hull[q] = o; }
                }
            }
            mesh.SetVertices(vert); mesh.SetNormals(norm); mesh.SetUVs(0, hull); mesh.bounds = new Bounds((lo + hi) / 2, hi - lo + Vector3.one * .2f);
        }
    }
}
