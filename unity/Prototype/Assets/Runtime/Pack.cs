using System;
using System.Collections;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.IO.Compression;
using System.Text;
using UnityEngine;
using UnityEngine.Networking;
using UnityEngine.Rendering;

namespace Mythos.Prototype
{
    /// <summary>A small reader for the lists the exporters write.</summary>
    public static class Json
    {
        public static object Read(string s) { int i = 0; return Value(s, ref i); }
        static void Skip(string s, ref int i) { while (i < s.Length && (s[i] <= ' ' || s[i] == ',' || s[i] == ':')) i++; }
        static object Value(string s, ref int i)
        {
            Skip(s, ref i); char c = s[i];
            if (c == '{') { i++; var d = new Dictionary<string, object>(); for (;;) { Skip(s, ref i); if (s[i] == '}') { i++; return d; } var k = (string)Value(s, ref i); d[k] = Value(s, ref i); } }
            if (c == '[') { i++; var l = new List<object>(); for (;;) { Skip(s, ref i); if (s[i] == ']') { i++; return l; } l.Add(Value(s, ref i)); } }
            if (c == '"') { var b = new StringBuilder(); for (i++; s[i] != '"'; i++) { if (s[i] == '\\') { i++; if (s[i] == 'u') { b.Append((char)Convert.ToInt32(s.Substring(i + 1, 4), 16)); i += 4; } else b.Append(s[i] == 'n' ? '\n' : s[i]); } else b.Append(s[i]); } i++; return b.ToString(); }
            if (c == 't') { i += 4; return true; } if (c == 'f') { i += 5; return false; } if (c == 'n') { i += 4; return null; }
            int a = i; while (i < s.Length && "+-.eE0123456789".IndexOf(s[i]) >= 0) i++;
            return double.Parse(s.Substring(a, i - a), CultureInfo.InvariantCulture);
        }
        public static Dictionary<string, object> Map(this object o) => (Dictionary<string, object>)o;
        public static List<object> List(this object o) => (List<object>)o;
        public static float F(this object o) => Convert.ToSingle(o, CultureInfo.InvariantCulture);
        public static int I(this object o) => Convert.ToInt32(o, CultureInfo.InvariantCulture);
        public static object Get(this Dictionary<string, object> d, string k) => d.TryGetValue(k, out var v) ? v : null;
        public static float Num(this Dictionary<string, object> d, string k, float other = 0) => d.TryGetValue(k, out var v) && v is double ? v.F() : other;
        public static string Str(this Dictionary<string, object> d, string k) => d.TryGetValue(k, out var v) ? v as string : null;
        public static bool Is(this Dictionary<string, object> d, string k) => d.TryGetValue(k, out var v) && v is bool b && b;
        public static Vector4 Vec(this object o, float w = 0) { var l = o as List<object>; if (l == null) return new Vector4(0, 0, 0, w); return new Vector4(l.Count > 0 ? l[0].F() : 0, l.Count > 1 ? l[1].F() : 0, l.Count > 2 ? l[2].F() : 0, l.Count > 3 ? l[3].F() : w); }
    }

    /// <summary>One packed file: a head in JSON and a block of numbers.</summary>
    public class Pack
    {
        public Dictionary<string, object> Head; public byte[] Raw; public int At;
        public static Pack Open(byte[] gz)
        {
            byte[] raw; using (var z = new BufferedStream(new GZipStream(new MemoryStream(gz), CompressionMode.Decompress), 1 << 16))
            {
                var mark = new byte[16]; Fill(z, mark, 0, 4); if (mark[0] == 'M' && mark[1] == 'Y' && mark[2] == 'Z') { Fill(z, mark, 4, 12); raw = Loose(z, BitConverter.ToInt32(mark, 4), BitConverter.ToInt32(mark, 8), BitConverter.ToInt32(mark, 12)); }
                else { using var m = new MemoryStream(gz.Length * 3); m.Write(mark, 0, 4); z.CopyTo(m, 1 << 18); raw = m.ToArray(); }
            }
            int n = BitConverter.ToInt32(raw, 4); return new Pack { Head = Json.Read(Encoding.UTF8.GetString(raw, 8, n)).Map(), Raw = raw, At = 8 + n };
        }
        /// <summary>Opens a pack without a pause in the picture: on a second thread, or where there is none, as in a browser, in small bites.</summary>
        public static IEnumerator Opening(byte[] gz, Action<Pack> done)
        {
            if (!World.OneByOne) { var w = System.Threading.Tasks.Task.Run(() => Open(gz)); while (!w.IsCompleted) yield return null; if (w.IsFaulted) Debug.LogException(w.Exception); done(w.IsFaulted ? null : w.Result); yield break; }
            var raw = new byte[BitConverter.ToInt32(gz, gz.Length - 4)]; int at = 0; using (var z = new GZipStream(new MemoryStream(gz), CompressionMode.Decompress)) { float t = Time.realtimeSinceStartup; while (at < raw.Length) { int k = z.Read(raw, at, Mathf.Min(1 << 16, raw.Length - at)); if (k <= 0) break; at += k; if (Time.realtimeSinceStartup - t > .005f) { yield return null; t = Time.realtimeSinceStartup; } } }
            if (at < raw.Length) { Debug.LogWarning("SHORT PACK " + at + " of " + raw.Length); done(null); yield break; } yield return null; int n = BitConverter.ToInt32(raw, 4); done(new Pack { Head = Json.Read(Encoding.UTF8.GetString(raw, 8, n)).Map(), Raw = raw, At = 8 + n });
        }
        static void Fill(Stream z, byte[] to, int at, int n) { while (n > 0) { int k = z.Read(to, at, n); if (k <= 0) throw new EndOfStreamException(); at += k; n -= k; } }
        /// <summary>The other half of tools/tight.py: numbers of one sort lie side by side as steps, here they go back to their places.</summary>
        static byte[] Loose(Stream z, int size, int head, int runs)
        {
            var raw = new byte[size]; Fill(z, raw, 0, head); var d = new byte[14]; var b = new byte[1 << 16];
            for (; runs > 0; runs--)
            {
                Fill(z, d, 0, 14); int op = d[0], step = d[1], p = BitConverter.ToInt32(d, 2), n = BitConverter.ToInt32(d, 6), back = BitConverter.ToInt32(d, 10), wide = op == 1 || op == 4 ? 2 : op == 5 ? 4 : 1; if (op == 0) { Fill(z, raw, p, n); continue; }
                if (b.Length < n * wide) b = new byte[n * wide]; Fill(z, b, 0, n * wide); int v = 0, n2 = n * 2, n3 = n * 3;
                switch (op)
                {
                    case 1: for (int i = 0; i < n; i++, p += step) { int x = b[i] | b[n + i] << 8; v += x >> 1 ^ -(x & 1); int y = back == 0 ? v : v + (raw[p - back] | raw[p - back + 1] << 8); raw[p] = (byte)y; raw[p + 1] = (byte)(y >> 8); } break;
                    case 2: for (int i = 0; i < n; i++, p += step) { int x = b[i]; v += x >> 1 ^ -(x & 1); raw[p] = (byte)(back == 0 ? v : v + raw[p - back]); } break;
                    case 3: for (int i = 0; i < n; i++, p += step) raw[p] = b[i]; break;
                    case 4: v = -1; for (int i = 0; i < n; i++, p += 2) { int y = v + 1 - (b[i] | b[n + i] << 8); raw[p] = (byte)y; raw[p + 1] = (byte)(y >> 8); if (y > v) v = y; } break;
                    case 5: for (int i = 0; i < n; i++, p += step) { uint x = (uint)(b[i] | b[n + i] << 8 | b[n2 + i] << 16 | b[n3 + i] << 24); v += (int)(x >> 1) ^ -(int)(x & 1); raw[p] = (byte)v; raw[p + 1] = (byte)(v >> 8); raw[p + 2] = (byte)(v >> 16); raw[p + 3] = (byte)(v >> 24); } break;
                }
            }
            return raw;
        }
    }

    /// <summary>Brings files over the web or from the disk and keeps the pictures.</summary>
    public static class Files
    {
        static readonly Dictionary<string, Texture2D> pics = new Dictionary<string, Texture2D>(); public static float Progress; public static int Waiting;
        static string Url(string p) { var r = Application.streamingAssetsPath + "/" + p; return r.Contains("://") ? r : "file://" + r.Replace(" ", "%20"); }
        static readonly float slow = float.TryParse(Environment.GetEnvironmentVariable("AS_SLOW"), System.Globalization.NumberStyles.Float, System.Globalization.CultureInfo.InvariantCulture, out var mb) ? mb : 0; // a test plays a slow line: MB a second
        public static IEnumerator Bytes(string path, Action<byte[]> done, Action<float> tell = null)
        {
            Waiting++; using var q = UnityWebRequest.Get(Url(path)); var op = q.SendWebRequest();
            while (!op.isDone) { Progress = q.downloadProgress; tell?.Invoke(Mathf.Max(0, Progress)); yield return null; }
            if (slow > 0 && q.downloadHandler.data != null) { float all = q.downloadHandler.data.Length / 1e6f / slow; for (float t = 0; t < all; t += Time.unscaledDeltaTime) { tell?.Invoke(t / all); yield return null; } }
            Waiting--; if (q.result != UnityWebRequest.Result.Success) { Debug.LogWarning("MISSING " + path + " " + q.error); done(null); } else done(q.downloadHandler.data);
        }
        public static IEnumerator Picture(string path, bool data, Action<Texture2D> done, bool clamp = false, bool mips = true)
        {
            if (pics.TryGetValue(path, out var t)) { while (t == null && pics.ContainsKey(path)) { yield return null; pics.TryGetValue(path, out t); } done(t); yield break; }
            pics[path] = null; byte[] b = null; yield return Bytes(path, x => b = x);
            if (b == null) { pics[path] = Texture2D.grayTexture; done(Texture2D.grayTexture); yield break; }
            t = new Texture2D(2, 2, TextureFormat.RGBA32, mips, data); t.LoadImage(b, false); t.wrapMode = clamp ? TextureWrapMode.Clamp : TextureWrapMode.Repeat; t.anisoLevel = 6; t.name = path;
            if ((t.width & 3) == 0 && (t.height & 3) == 0 && SystemInfo.SupportsTextureFormat(TextureFormat.DXT5)) t.Compress(false);
            t.Apply(false, true); pics[path] = t; done(t);
        }
        public static void Forget(Func<string, bool> which) { foreach (var k in new List<string>(pics.Keys)) if (which(k)) { if (pics[k] && pics[k] != Texture2D.grayTexture) UnityEngine.Object.Destroy(pics[k]); pics.Remove(k); } }
    }

    /// <summary>A figure: one mesh for each frame, the corners also know where they go in the next frame.</summary>
    public class Figure
    {
        public string Name; public string[] Names; public float[,][] Steps; public Mesh[] Frames; public Texture2D Palette; public int Colours; public Vector4 Ink; public Vector3 Low, Size;
        static readonly Dictionary<string, Figure> all = new Dictionary<string, Figure>(); static Shader shader;
        public static IEnumerator Get(string name, Action<Figure> done)
        {
            if (all.TryGetValue(name, out var f)) { while (f == null && all.ContainsKey(name)) { yield return null; all.TryGetValue(name, out f); } done(f); yield break; }
            all[name] = null; byte[] b = null; yield return Files.Bytes("fig/" + name + ".bytes", x => b = x); if (b == null) { all.Remove(name); done(null); yield break; }
            f = Build(Pack.Open(b)); all[name] = f; done(f);
        }
        /// <summary>Somebody who has left: the meshes go too.</summary>
        public static void Drop(Figure f) { if (f == null || !all.ContainsKey(f.Name) && !all.ContainsValue(f)) return; foreach (var k in new List<string>(all.Keys)) if (all[k] == f) all.Remove(k); foreach (var m in f.Frames) if (m) UnityEngine.Object.Destroy(m); if (f.Palette) UnityEngine.Object.Destroy(f.Palette); }
        static Figure Build(Pack k)
        {
            var h = k.Head; int nv = h["nv"].I(), ni = h["ni"].I(), nf = h["frames"].I(); var off = h["off"].List(); Vector3 lo = h["lo"].Vec(), sz = h["sz"].Vec(); var f = new Figure { Name = h.Str("name"), Ink = h["ink"].Vec(1), Low = lo, Size = sz, Frames = new Mesh[nf] };
            var tri = new int[ni]; Buffer.BlockCopy(k.Raw, k.At + off[0].I(), tri, 0, ni * 4); var col = new Color32[nv]; int c0 = k.At + off[1].I(); for (int i = 0; i < nv; i++) col[i] = new Color32(k.Raw[c0 + i * 4], k.Raw[c0 + i * 4 + 1], k.Raw[c0 + i * 4 + 2], 255);
            var p = new Vector3[nf][]; var n = new Vector3[nf][]; var s = new Vector3[nf][];
            for (int j = 0; j < nf; j++)
            {
                p[j] = new Vector3[nv]; n[j] = new Vector3[nv]; s[j] = new Vector3[nv]; int a = k.At + off[2 + j * 3].I(), b = k.At + off[3 + j * 3].I(), c = k.At + off[4 + j * 3].I();
                for (int i = 0; i < nv; i++) { p[j][i] = new Vector3(lo.x + sz.x * BitConverter.ToUInt16(k.Raw, a + i * 8) / 65535f, lo.y + sz.y * BitConverter.ToUInt16(k.Raw, a + i * 8 + 2) / 65535f, lo.z + sz.z * BitConverter.ToUInt16(k.Raw, a + i * 8 + 4) / 65535f); n[j][i] = new Vector3((sbyte)k.Raw[b + i * 4], (sbyte)k.Raw[b + i * 4 + 1], (sbyte)k.Raw[b + i * 4 + 2]) / 127f; s[j][i] = new Vector3((sbyte)k.Raw[c + i * 4], (sbyte)k.Raw[c + i * 4 + 1], (sbyte)k.Raw[c + i * 4 + 2]) / 127f; }
            }
            for (int j = 0; j < nf; j++)
            {
                int q = (j + 1) % nf; var m = new Mesh { name = f.Name + j, indexFormat = nv > 65000 ? IndexFormat.UInt32 : IndexFormat.UInt16 }; m.SetVertices(p[j]); m.SetNormals(n[j]); m.SetColors(col); m.SetUVs(0, s[j]); m.SetUVs(1, p[q]); m.SetUVs(2, n[q]); m.SetUVs(3, s[q]); m.SetTriangles(tri, 0, false); m.bounds = new Bounds(lo + sz / 2, sz * 1.1f); m.UploadMeshData(true); f.Frames[j] = m;
            }
            var pal = h["pal"].List(); f.Colours = pal.Count; f.Steps = new float[pal.Count, 4][]; if (h.Get("names") is List<object> nl) f.Names = nl.ConvertAll(x => x as string).ToArray(); f.Palette = Paints(pal, f.Steps); return f;
        }
        public static Texture2D Paints(List<object> pal, float[,][] steps)
        {
            var t = new Texture2D(pal.Count, 4, TextureFormat.RGBAHalf, false, true) { filterMode = FilterMode.Point, wrapMode = TextureWrapMode.Clamp };
            for (int i = 0; i < pal.Count; i++) { var st = pal[i].List(); for (int r = 0; r < 4; r++) { var v = st[r].Vec(1); float w = 1; if (r == 3) w = v.x < -1.5f ? 0 : v.x < 0 ? .5f : 1; t.SetPixel(i, r, new Color(Mathf.Max(0, v.x), v.y, v.z, w)); if (steps != null) steps[i, r] = new[] { Mathf.Max(0, v.x), v.y, v.z, w }; } }
            t.Apply(false, true); return t;
        }
        /// <summary>The same figure in other colours: parts by the name of their material, light and dark stay as they are.</summary>
        public void Recolour(Material skin, (string, string)[] suit)
        {
            if (Names == null) return; var t = new Texture2D(Colours, 4, TextureFormat.RGBAHalf, false, true) { filterMode = FilterMode.Point, wrapMode = TextureWrapMode.Clamp };
            for (int i = 0; i < Colours; i++) for (int r = 0; r < 4; r++) { var q = Steps[i, r]; var c = new Color(q[0], q[1], q[2], q[3]); foreach (var (n, h) in suit) if (r < 3 && Names[i] == n && ColorUtility.TryParseHtmlString(h, out var to)) { to = to.linear; float top = Mathf.Max(.001f, Mathf.Max(Steps[i, 2][0], Mathf.Max(Steps[i, 2][1], Steps[i, 2][2]))), f = Mathf.Max(q[0], Mathf.Max(q[1], q[2])) / top; c = new Color(to.r * f, to.g * f, to.b * f, q[3]); } t.SetPixel(i, r, c); }
            t.Apply(false, true); skin.SetTexture("_Pal", t);
        }
        public Material Skin(Vector4 breath) => Skin(Palette, Colours, Ink, breath);
        public static Material Skin(Texture2D palette, int colours, Vector4 ink, Vector4 breath)
        {
            shader ??= Resources.Load<Shader>("Figure"); var m = new Material(shader); m.SetTexture("_Pal", palette); m.SetFloat("_PalN", colours); m.SetVector("_Ink", ink); m.SetVector("_Breath", breath); return m;
        }
        public GameObject Stand(Transform under, Vector4 breath, out Material skin)
        {
            var g = new GameObject(Name); g.transform.SetParent(under, false); g.AddComponent<MeshFilter>().sharedMesh = Frames[0]; var r = g.AddComponent<MeshRenderer>(); skin = Skin(breath); r.sharedMaterial = skin; return g;
        }
    }
}
