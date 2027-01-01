using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using UnityEngine;
using UnityEngine.Rendering;

namespace Mythos.Prototype
{
    /// <summary>Cached MYU1 meshes and materials. Put Unit.shader in Resources.</summary>
    public sealed class Unit
    {
        public string Name { get; private set; }
        public Mesh[] Frames { get; private set; }
        public float Seconds { get; private set; }
        public Material[] Materials { get; private set; }
        static readonly Dictionary<string, Unit> cache = new();
        static Shader shader;

        public static IEnumerator Get(string name, Action<Unit> done)
        {
            if (cache.TryGetValue(name, out var unit))
            {
                while (unit == null && cache.ContainsKey(name))
                {
                    yield return null;
                    cache.TryGetValue(name, out unit);
                }
                done(unit);
                yield break;
            }
            cache[name] = null;
            try
            {
                byte[] bytes = null;
                yield return Files.Bytes("unit/" + name + ".bytes", b => bytes = b);
                if (bytes != null)
                {
                    Pack pack = Pack.Open(bytes);
                    if (BitConverter.ToUInt32(pack.Raw, 0) != 0x3155594D)
                        throw new InvalidDataException("Expected MYU1 for " + name);
                    var pictures = new Dictionary<string, Texture2D>();
                    foreach (var obj in pack.Head["parts"].List())
                    {
                        string file = obj.Map().Str("tex");
                        if (file != null && !pictures.ContainsKey(file))
                            yield return Files.Picture("unit/" + file, false, t => pictures[file] = t);
                    }
                    unit = Build(pack, pictures);
                    cache[name] = unit;
                }
            }
            finally
            {
                if (unit == null) cache.Remove(name);
            }
            done(unit);
        }

        static Material Skin(Dictionary<string, object> part, Vector4 ink, Vector4 box,
                             Dictionary<string, Texture2D> pictures)
        {
            var m = new Material(shader);
            string file = part.Str("tex");
            if (file != null) m.mainTexture = pictures[file];
            m.SetVector("_Col", part["col"].Vec(1));
            m.SetVector("_Ink", ink);
            m.SetVector("_Box", box);
            m.SetVector("_Deep", part["sh"].List()[0].Vec());
            m.SetVector("_Mid", part["sh"].List()[1].Vec());
            m.SetFloat("_Glow", part.Num("glow"));
            m.SetFloat("_Clip", part.Num("clip"));
            m.SetFloat("_Val", part.Num("val", 1));
            m.SetFloat("_Sat", part.Num("sat", 1));
            if (part.Get("spec") is List<object> spec)
            {
                m.SetVector("_Flash", spec[0].Vec(spec[1].F()));
                m.SetFloat("_SpecCut", spec[2].F());
            }
            if (part.Get("rim") is List<object> rim)
            {
                m.SetVector("_Edge", rim[0].Vec(rim[3].F()));
                m.SetVector("_EdgeDir", rim[1].Vec(rim[2].F()));
            }
            return m;
        }

        static Vector3 Normal(byte[] b, int at) =>
            new Vector3(unchecked((sbyte)b[at]), unchecked((sbyte)b[at+1]), unchecked((sbyte)b[at+2])) / 127f;

        static Unit Build(Pack pack, Dictionary<string, Texture2D> pictures)
        {
            if (!shader) shader = Resources.Load<Shader>("Unit") ?? Shader.Find("Mythos/Unit");
            if (!shader) throw new InvalidOperationException("Missing Mythos/Unit shader");
            var h = pack.Head;
            var parts = h["parts"].List();
            int nv = h["nv"].I(), nf = h["frames"].I();
            Vector3 lo = h["lo"].Vec(), size = h["sz"].Vec();
            var unit = new Unit {
                Name = h.Str("name"), Seconds = h.Num("seconds"), Frames = new Mesh[nf],
                Materials = new Material[parts.Count]
            };
            var off = h["off"].List();
            int At(int slot) => pack.At + off[slot].I();
            byte[] raw = pack.Raw;
            float U16(int at) => BitConverter.ToUInt16(raw, at) / 65535f;
            var indices = new int[h["ni"].I()];
            Buffer.BlockCopy(raw, At(0), indices, 0, indices.Length * 4);
            var uv = new Vector2[nv];
            var widths = new Color32[nv];
            int u = At(1), w = At(2);
            for (int i = 0; i < nv; i++, u += 4)
            {
                uv[i] = new Vector2(U16(u), U16(u+2));
                widths[i] = new Color32(0, raw[w+i], 0, 255);
            }
            var pos = new Vector3[nf][];
            var normals = new Vector3[nf][];
            var hull = new Vector3[nf][];
            for (int j = 0; j < nf; j++)
            {
                pos[j] = new Vector3[nv];
                normals[j] = new Vector3[nv];
                hull[j] = new Vector3[nv];
                int a = At(3+j*3), b = At(4+j*3), c = At(5+j*3);
                for (int i = 0; i < nv; i++, a += 8, b += 4, c += 4)
                {
                    pos[j][i] = lo + Vector3.Scale(size, new Vector3(U16(a), U16(a+2), U16(a+4)));
                    normals[j][i] = Normal(raw, b);
                    hull[j][i] = Normal(raw, c);
                }
            }
            var box = new Vector4(lo.y, 1f / size.y, 0, 0);
            for (int k = 0; k < parts.Count; k++)
                unit.Materials[k] = Skin(parts[k].Map(), h["ink"].Vec(1), box, pictures);
            for (int j = 0; j < nf; j++)
            {
                int next = (j + 1) % nf;
                var mesh = new Mesh {
                    name = unit.Name + "_" + j,
                    indexFormat = nv > 65535 ? IndexFormat.UInt32 : IndexFormat.UInt16
                };
                mesh.SetVertices(pos[j]);
                mesh.SetNormals(normals[j]);
                mesh.SetColors(widths);
                mesh.SetUVs(0, uv);
                mesh.SetUVs(1, pos[next]);
                mesh.SetUVs(2, normals[next]);
                mesh.SetUVs(3, hull[j]);
                mesh.SetUVs(4, hull[next]);
                mesh.subMeshCount = parts.Count;
                for (int k = 0; k < parts.Count; k++)
                {
                    var part = parts[k].Map();
                    mesh.SetTriangles(indices, part["first"].I(), part["count"].I(), k, false);
                }
                mesh.bounds = new Bounds(lo + size * .5f, size + Vector3.one * .14f);
                mesh.UploadMeshData(true);
                unit.Frames[j] = mesh;
            }
            return unit;
        }

        public GameObject Stand(Transform under)
        {
            var go = new GameObject(Name);
            go.transform.SetParent(under, false);
            var filter = go.AddComponent<MeshFilter>();
            var renderer = go.AddComponent<MeshRenderer>();
            renderer.sharedMaterials = Materials;
            go.AddComponent<UnitPlayer>().Init(this, filter, renderer);
            return go;
        }

        // Shared default. UnitPlayer.SetDissolve overrides this for just one stand.
        public void SetDissolve(float amount)
        {
            foreach (var m in Materials) m.SetFloat("_Dissolve", Mathf.Clamp01(amount));
        }
    }

    public sealed class UnitPlayer : MonoBehaviour
    {
        Unit unit;
        MeshFilter filter;
        MeshRenderer target;
        MaterialPropertyBlock block;
        float elapsed;
        int frame;
        static readonly int Mix = Shader.PropertyToID("_Mix");

        internal void Init(Unit data, MeshFilter mesh, MeshRenderer renderer)
        {
            unit = data;
            filter = mesh;
            target = renderer;
            block = new MaterialPropertyBlock();
            filter.sharedMesh = unit.Frames[0];
        }

        public void SetDissolve(float amount)
        {
            target.GetPropertyBlock(block);
            block.SetFloat("_Dissolve", Mathf.Clamp01(amount));
            target.SetPropertyBlock(block);
        }

        /// <summary>Light of the board for this one stand: where it comes from, its colour, the width of the ink, the colour of the burning edge.</summary>
        public void Dress(Vector4 key, Vector4 tint, float ink, Color edge)
        {
            target.GetPropertyBlock(block);
            block.SetVector("_Key", key);
            block.SetVector("_Tint", tint);
            block.SetFloat("_InkK", ink);
            block.SetColor("_DisCol", edge);
            target.SetPropertyBlock(block);
        }

        void Update()
        {
            elapsed = Mathf.Repeat(elapsed + Time.deltaTime, unit.Seconds);
            float t = elapsed / unit.Seconds * unit.Frames.Length;
            int i = (int)t % unit.Frames.Length;
            if (i != frame) filter.sharedMesh = unit.Frames[frame = i];
            target.GetPropertyBlock(block);
            block.SetFloat(Mix, t - Mathf.Floor(t));
            target.SetPropertyBlock(block);
        }
    }
}
