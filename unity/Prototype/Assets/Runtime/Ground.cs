using System;
using System.Collections;
using System.Collections.Generic;
using System.Threading.Tasks;
using UnityEngine;
using UnityEngine.Rendering;

namespace Mythos.Prototype
{
    /// <summary>Where one can walk in the towns: cells of 0.4 m with up to four floors above each other. Made by tools/world/plan.py.</summary>
    public class Floor
    {
        Pack k; int side, tc, many; float cell, half; int[] at; byte[] layers;
        public static Floor Read(Pack p)
        {
            var h = p.Head; var f = new Floor { k = p, side = h["side"].I(), tc = h["tile"].I(), cell = h["cell"].F(), half = h["half"].F() }; f.many = f.side / f.tc; f.at = new int[f.many * f.many]; f.layers = new byte[f.at.Length]; for (int i = 0; i < f.at.Length; i++) f.at[i] = -1;
            foreach (var o in h["tiles"].List()) { var q = o.List(); int i = q[1].I() * f.many + q[0].I(); f.at[i] = p.At + q[3].I(); f.layers[i] = (byte)q[2].I(); } return f;
        }
        bool Cell(float x, float z, out int tile, out int inside) { int i = Mathf.FloorToInt((x + half) / cell), j = Mathf.FloorToInt((z + half) / cell); tile = inside = -1; if (i < 0 || j < 0 || i >= side || j >= side) return false; tile = j / tc * many + i / tc; inside = j % tc * tc + i % tc; return at[tile] >= 0; }
        public bool Here(float x, float z) => Cell(x, z, out _, out _);
        /// <summary>The floors of one place; 0 entries where a wall or a thing stands.</summary>
        public int Floors(float x, float z, float[] to) { if (!Cell(x, z, out int t, out int i)) return 0; int n = 0; for (int l = 0; l < layers[t]; l++) { int o = at[t] + (l * tc * tc + i) * 2, v = k.Raw[o] | k.Raw[o + 1] << 8; if (v > 0) to[n++] = v / 200f - 20; } return n; }
        public bool Wall(float x, float z) { if (!Cell(x, z, out int t, out int i)) return false; return (k.Raw[at[t] + layers[t] * tc * tc * 2 + (i >> 3)] >> (i & 7) & 1) == 1; }
    }

    /// <summary>The ground of the world, the sea around it, its roads, and what one can stand on.</summary>
    public partial class World
    {
        public class Spot { public string Kind; public char Land; public Vector3 At; public float Yaw; }
        float[] high; byte[] whose; int side; float step, half; public float Sea; public Floor Plan; public readonly List<Spot> Spots = new List<Spot>(); public Vector3[] Ring; readonly Dictionary<int, List<int>> ringAt = new Dictionary<int, List<int>>(), stems = new Dictionary<int, List<int>>(); readonly List<Vector4> blocks = new List<Vector4>(); readonly Dictionary<char, (Vector3 At, float Turn)> places = new Dictionary<char, (Vector3, float)>(); Material ground, sea; Texture2D deep; readonly List<UnityEngine.Object> own = new List<UnityEngine.Object>(); public Land Hand;
        public const float Edge = 7.3f;
        public Vector3 Out(char land, Vector3 inside) { var p = places[land]; return p.At + Quaternion.Euler(0, p.Turn, 0) * inside; }
        public float TurnOf(char land) => places[land].Turn;
        public IEnumerator Ground()
        {
            Hand = new GameObject("Hand").AddComponent<Land>(); Hand.transform.SetParent(transform, false); Hand.enabled = false; Hand.Mood = new Mood { Key = new Vector4(.4f, .7f, -.5f, 1) };
            byte[] b = null; yield return Files.Bytes("world/ground.bytes", x => b = x); Pack k = null; yield return Pack.Opening(b, x => k = x); var h = k.Head; side = h["n"].I(); step = h["step"].F(); half = h["half"].F(); Sea = h["sea"].F(); high = new float[side * side]; for (int i = 0; i < high.Length; i++) high[i] = (k.Raw[k.At + i * 2] | k.Raw[k.At + i * 2 + 1] << 8) / 200f - 20; whose = new byte[side * side * 4]; Buffer.BlockCopy(k.Raw, k.At + (side * side * 2 + 3) / 4 * 4, whose, 0, whose.Length);
            foreach (var kv in h["areas"].Map()) { var q = kv.Value.List(); places[kv.Key[0]] = (new Vector3(q[0].F(), q[1].F(), q[2].F()), q[3].F()); } foreach (var o in h["spots"].List()) { var m = o.Map(); Spots.Add(new Spot { Kind = m.Str("k"), Land = m.Str("l")[0], At = m["p"].Vec(), Yaw = m.Num("a") }); } var rg = h["ring"].List(); Ring = new Vector3[rg.Count]; for (int i = 0; i < Ring.Length; i++) { Ring[i] = rg[i].Vec(); int c = Key(Ring[i].x, Ring[i].z); if (!ringAt.TryGetValue(c, out var l)) ringAt[c] = l = new List<int>(); l.Add(i); }
            b = null; yield return Files.Bytes("world/plan.bytes", x => b = x); if (b != null) { if (OneByOne) { Pack q = null; yield return Pack.Opening(b, x => q = x); Plan = Floor.Read(q); } else { var p = Task.Run(() => Floor.Read(Pack.Open(b))); while (!p.IsCompleted) yield return null; Plan = p.Result; } }
            deep = new Texture2D(side, side, TextureFormat.RHalf, false, true) { wrapMode = TextureWrapMode.Clamp }; own.Add(deep); var d = new ushort[side * side]; for (int i = 0; i < d.Length; i++) d[i] = Mathf.FloatToHalf(Sea - high[i]); deep.SetPixelData(d, 0); deep.Apply(false, true);
            ground = new Material(Land.Sh("WorldGround")); ground.SetFloat("_Grass", Tiles.Layer("leaf")); ground.SetFloat("_Rock", Tiles.Layer("plaster")); ground.SetFloat("_Sand", Tiles.Layer("plaster")); sea = new Material(Land.Sh("WorldSea")); sea.SetTexture("_Deep", deep); sea.SetVector("_Box", new Vector4(-half - step / 2, -half - step / 2, 1 / (2 * half + step), 1 / (2 * half + step))); own.Add(ground); own.Add(sea);
            const int C = 32; int n = (side - 1) / C; for (int cz = 0; cz < n; cz++) { for (int cx = 0; cx < n; cx++) { float top = -99; for (int z = 0; z <= C; z += 2) for (int x = 0; x <= C; x += 2) top = Mathf.Max(top, high[(cz * C + z) * side + cx * C + x]); if (top < Sea - 6) continue; var g = new GameObject("Ground"); g.transform.SetParent(transform, false); var fine = Piece(cx * C, cz * C, C, 1); var far = Piece(cx * C, cz * C, C, 4); var gr = g.AddComponent<LODGroup>(); var q = new LOD[2]; for (int j = 0; j < 2; j++) { var t = new GameObject(j == 0 ? "Near" : "Far"); t.transform.SetParent(g.transform, false); t.AddComponent<MeshFilter>().sharedMesh = j == 0 ? fine : far; var r = t.AddComponent<MeshRenderer>(); r.sharedMaterial = ground; r.shadowCastingMode = j == 0 ? ShadowCastingMode.TwoSided : ShadowCastingMode.Off; q[j] = new LOD(j == 0 ? .42f : .0001f, new Renderer[] { r }); } gr.SetLODs(q); gr.RecalculateBounds(); } if (cz % 3 == 0) yield return null; }
            var s = new GameObject("Sea"); water = s.transform; s.transform.SetParent(transform, false); s.transform.position = new Vector3(0, Sea, 0); var sm = new Mesh(); own.Add(sm); const float R = 2450; sm.vertices = new[] { new Vector3(-R, 0, -R), new Vector3(-R, 0, R), new Vector3(R, 0, R), new Vector3(R, 0, -R) }; sm.normals = new[] { Vector3.up, Vector3.up, Vector3.up, Vector3.up }; sm.triangles = new[] { 0, 1, 2, 0, 2, 3 }; s.AddComponent<MeshFilter>().sharedMesh = sm; var sr = s.AddComponent<MeshRenderer>(); sr.sharedMaterial = sea; sr.shadowCastingMode = ShadowCastingMode.Off;
        }
        Mesh Piece(int x0, int z0, int c, int every)
        {
            int m = c / every + 1; var v = new Vector3[m * m + 4 * m]; var nn = new Vector3[v.Length]; var col = new Color32[v.Length]; var t = new List<int>(c * c * 6 / every / every + 4 * m * 6); Vector3 P(int i, int j) => new Vector3(i * step - half, high[j * side + i], j * step - half); float G(int i, int j) => high[Mathf.Clamp(j, 0, side - 1) * side + Mathf.Clamp(i, 0, side - 1)];
            void Set(int o, int i, int j, float drop) { v[o] = P(i, j) + Vector3.down * drop; nn[o] = new Vector3(G(i - 1, j) - G(i + 1, j), 2 * step, G(i, j - 1) - G(i, j + 1)).normalized; int w = (j * side + i) * 4; col[o] = new Color32(whose[w], whose[w + 1], whose[w + 2], whose[w + 3]); }
            for (int j = 0; j < m; j++) for (int i = 0; i < m; i++) Set(j * m + i, x0 + i * every, z0 + j * every, 0); for (int j = 0; j < m - 1; j++) for (int i = 0; i < m - 1; i++) { int a = j * m + i; if (((i + j) & 1) == 0) { t.Add(a); t.Add(a + m); t.Add(a + m + 1); t.Add(a); t.Add(a + m + 1); t.Add(a + 1); } else { t.Add(a); t.Add(a + m); t.Add(a + 1); t.Add(a + 1); t.Add(a + m); t.Add(a + m + 1); } }
            int b = m * m; for (int e = 0; e < 4; e++) { for (int q = 0; q < m; q++) { int i = e < 2 ? q : e == 2 ? 0 : m - 1, j = e == 0 ? 0 : e == 1 ? m - 1 : q; Set(b + e * m + q, x0 + i * every, z0 + j * every, every * 1.2f); if (q < m - 1) { int i2 = e < 2 ? q + 1 : i, j2 = e < 2 ? j : q + 1; int a = j * m + i, a2 = j2 * m + i2, d = b + e * m + q; t.Add(a); t.Add(a2); t.Add(d); t.Add(a2); t.Add(d + 1); t.Add(d); t.Add(a); t.Add(d); t.Add(a2); t.Add(a2); t.Add(d); t.Add(d + 1); } } }
            var r = new Mesh(); own.Add(r); r.vertices = v; r.normals = nn; r.colors32 = col; r.SetTriangles(t, 0); r.RecalculateBounds(); r.UploadMeshData(true); return r;
        }
        static int Key(float x, float z) => Mathf.FloorToInt((x + 2048) / 32) * 4096 + Mathf.FloorToInt((z + 2048) / 32);
        /// <summary>Trees and rocks stand in the way; a walker goes round them.</summary>
        public void Block(Vector3 at, float r) { int i = blocks.Count; blocks.Add(new Vector4(at.x, at.y, at.z, r)); int c = Key(at.x, at.z); if (!stems.TryGetValue(c, out var l)) stems[c] = l = new List<int>(); l.Add(i); }
        public float Height(float x, float z)
        {
            float u = Mathf.Clamp((x + half) / step, 0, side - 1.001f), v = Mathf.Clamp((z + half) / step, 0, side - 1.001f); int i = (int)u, j = (int)v; float a = u - i, b = v - j; float h00 = high[j * side + i], h10 = high[j * side + i + 1], h01 = high[(j + 1) * side + i], h11 = high[(j + 1) * side + i + 1];
            if (((i + j) & 1) == 0) return a > b ? h00 + (h10 - h00) * a + (h11 - h10) * b : h00 + (h11 - h01) * a + (h01 - h00) * b; return a + b < 1 ? h00 + (h10 - h00) * a + (h01 - h00) * b : h11 + (h01 - h11) * (1 - a) + (h10 - h11) * (1 - b);
        }
        /// <summary>The ring road beside a place: how far along, how far to the right, how high.</summary>
        public bool Road(float x, float z, out float s, out float off, out float y, float wide = Edge)
        {
            s = off = y = 0; float best = 1e9f; int c0 = Mathf.FloorToInt((x + 2048) / 32), c1 = Mathf.FloorToInt((z + 2048) / 32); for (int a = -1; a < 2; a++) for (int b = -1; b < 2; b++) if (ringAt.TryGetValue((c0 + a) * 4096 + c1 + b, out var l)) foreach (int i in l) for (int e = -1; e < 1; e++) { var p = Ring[(i + e + Ring.Length) % Ring.Length]; var q = Ring[(i + e + 1) % Ring.Length]; float dx = q.x - p.x, dz = q.z - p.z, n = dx * dx + dz * dz, t = Mathf.Clamp01(((x - p.x) * dx + (z - p.z) * dz) / n), ox = x - p.x - dx * t, oz = z - p.z - dz * t, d = ox * ox + oz * oz; if (d < best) { best = d; float len = Mathf.Sqrt(n); off = (ox * dz - oz * dx) / len; y = Mathf.Lerp(p.y, q.y, t); s = (i + e + Ring.Length) % Ring.Length + t; } }
            return best < wide * wide;
        }
        readonly float[] found = new float[8];
        /// <summary>The floor under a foot at this place, if one step up or down leads to it.</summary>
        public bool Stand(float x, float z, float y, out float h, float up = .42f, float down = .65f)
        {
            h = y; float best = 1e9f; bool ok = false; void Try(float v, ref float hh) { float d = v - y; if (d > up || d < -down) return; d = Mathf.Abs(d); if (d < best) { best = d; hh = v; ok = true; } }
            if (Road(x, z, out _, out _, out float ry)) Try(ry, ref h); if (Plan != null && Plan.Here(x, z)) { int n = Plan.Floors(x, z, found); for (int i = 0; i < n; i++) Try(found[i], ref h); return ok; } if (ok) return true;
            float g = Height(x, z); if (g < Sea - .30f) return false; float sl = Mathf.Abs(Height(x + .7f, z) - Height(x - .7f, z)) + Mathf.Abs(Height(x, z + .7f) - Height(x, z - .7f)); if (sl > 1.9f) return false; int c0 = Mathf.FloorToInt((x + 2048) / 32), c1 = Mathf.FloorToInt((z + 2048) / 32); for (int a = -1; a < 2; a++) for (int b = -1; b < 2; b++) if (stems.TryGetValue((c0 + a) * 4096 + c1 + b, out var l)) foreach (int i in l) { var q = blocks[i]; float dx = q.x - x, dz = q.z - z; if (dx * dx + dz * dz < q.w * q.w) return false; } Try(g, ref h); return ok;
        }
        /// <summary>The highest floor at a place that lies under this height: to set somebody down.</summary>
        public float Down(float x, float z, float y) { float best = -999; if (Road(x, z, out _, out _, out float ry) && ry < y + .5f) best = ry; if (Plan != null && Plan.Here(x, z)) { int n = Plan.Floors(x, z, found); for (int i = 0; i < n; i++) if (found[i] < y + .5f) best = Mathf.Max(best, found[i]); } if (best > -900) return best; return Height(x, z); }
        /// <summary>The nearest place to stand, looked for in growing circles.</summary>
        public Vector3 Near(Vector3 p, float up = 3) { for (float r = 0; r < 24; r += .4f) for (int i = 0; i < (r == 0 ? 1 : 12); i++) { float a = i * Mathf.PI / 6 + r; float x = p.x + Mathf.Sin(a) * r, z = p.z + Mathf.Cos(a) * r; if (Stand(x, z, p.y, out float h, up, up)) return new Vector3(x, h, z); } return p; }
        /// <summary>The nearest place to stand that is no trap: one can walk on from it, and not only in a small circle.</summary>
        public Vector3 Open(Vector3 p, float up = 3)
        {
            var shut = new HashSet<long>(); Vector3? any = null;
            for (float r = 0; r < 30; r += .5f) for (int i = 0, n = r == 0 ? 1 : Mathf.Max(8, Mathf.CeilToInt(r * 5)); i < n; i++) { float a = i * 2 * Mathf.PI / n, x = Mid(p.x + Mathf.Sin(a) * r), z = Mid(p.z + Mathf.Cos(a) * r); if (!Stand(x, z, p.y, out float h, up, up)) continue; var q = new Vector3(x, h, z); any ??= q; if (!shut.Contains(Cell(q)) && Wide(q, shut)) return q; }
            return any ?? p;
        }
        static float Mid(float v) => (Mathf.Floor((v + 2048) / .4f) + .5f) * .4f - 2048; static long Cell(Vector3 p) => (long)Mathf.FloorToInt((p.x + 2048) / .4f) << 40 | (long)Mathf.FloorToInt((p.z + 2048) / .4f) << 16 | (long)Mathf.RoundToInt((p.y + 40) * 2);
        bool Wide(Vector3 from, HashSet<long> shut, int enough = 2600) // 2600 cells are about 400 square metres
        {
            var seen = new HashSet<long> { Cell(from) }; var next = new Queue<Vector3>(); next.Enqueue(from);
            while (next.Count > 0 && seen.Count < enough) { var p = next.Dequeue(); for (int i = 0; i < 4; i++) { float x = p.x + (i == 0 ? .4f : i == 1 ? -.4f : 0), z = p.z + (i == 2 ? .4f : i == 3 ? -.4f : 0); if (!Stand(x, z, p.y, out float h)) continue; var q = new Vector3(x, h, z); if (seen.Add(Cell(q))) next.Enqueue(q); } }
            if (seen.Count >= enough) return true; shut.UnionWith(seen); return false;
        }
        /// <summary>Nothing for the eye to go through: walls of the towns and the hills.</summary>
        public float Free(Vector3 from, Vector3 to) { var d = to - from; float n = d.magnitude; d /= Mathf.Max(.001f, n); int hit = 0; for (float t = .5f; t < n; t += .2f) { var p = from + d * t; bool bad = Plan != null && Plan.Wall(p.x, p.z); if (!bad && !(Plan != null && Plan.Here(p.x, p.z)) && Height(p.x, p.z) > p.y - .35f) bad = true; if (bad) { if (++hit >= 2) return Mathf.Max(.7f, t - .45f); } else hit = 0; } return n; }
        readonly float[] share = new float[4]; static readonly string Names = "FDXR";
        public char LandAt(Vector3 p) { Share(p); int b = 0; for (int i = 1; i < 4; i++) if (share[i] > share[b]) b = i; return Names[b]; }
        void Share(Vector3 p) { float u = Mathf.Clamp((p.x + half) / step, 0, side - 1.001f), v = Mathf.Clamp((p.z + half) / step, 0, side - 1.001f); int i = (int)u, j = (int)v; float a = u - i, b = v - j; for (int l = 0; l < 4; l++) { float W(int x, int z) => whose[(z * side + x) * 4 + l]; share[l] = Mathf.Lerp(Mathf.Lerp(W(i, j), W(i + 1, j), a), Mathf.Lerp(W(i, j + 1), W(i + 1, j + 1), a), b); } }
        readonly Look[] looks = { Look.Of('F'), Look.Of('D'), Look.Of('X'), Look.Of('R') };
        /// <summary>The light of a place: where two lands meet, both.</summary>
        public Look LookAt(Vector3 p) { Share(p); float sum = 0; Look l = looks[0]; bool any = false; for (int i = 0; i < 4; i++) { float w = share[i]; if (w < 2) continue; sum += w; l = any ? Look.Mix(l, looks[i], w / sum) : looks[i]; any = true; } return l; }
    }
}
