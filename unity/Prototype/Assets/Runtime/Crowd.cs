using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Mythos.Prototype
{
    /// <summary>The people of the open world: few, and all of them move. Some walk the pavements, some stand and talk or work where the town has a place for them.</summary>
    public class Crowd : MonoBehaviour
    {
        class Kind { public string Id; public readonly Dictionary<string, Figure> Loops = new Dictionary<string, Figure>(); public readonly Dictionary<string, float> Time = new Dictionary<string, float>(); public float Step = 1.3f; }
        class Man { public Kind Kind; public string Does; public GameObject Body; public MeshFilter Mesh; public MeshRenderer Draw; public readonly Dictionary<string, Material> Skins = new Dictionary<string, Material>(); public Vector3 At; public float Yaw, Want, Phase, Wait, Pace; public bool Walks; public Vector3 Home; }
        World w; char land = ' '; readonly List<Kind> kinds = new List<Kind>(); readonly List<Man> men = new List<Man>(); readonly List<(Vector3 At, float Yaw)> spots = new List<(Vector3, float)>(); public int Many => men.Count; bool busy; float look; Dictionary<string, object> all; System.Random r = new System.Random(7); int many;
        public static Crowd Make(World w) { var c = new GameObject("People").AddComponent<Crowd>(); c.transform.SetParent(w.transform, false); c.w = w; c.many = new[] { 6, 8, 13 }[Boot.Level]; return c; }
        float R(float a, float b) => Mathf.Lerp(a, b, (float)r.NextDouble());
        IEnumerator Fetch(char c)
        {
            busy = true; foreach (var m in men) Drop(m); men.Clear(); foreach (var k in kinds) foreach (var f in k.Loops.Values) Figure.Drop(f); kinds.Clear(); spots.Clear(); land = c;
            if (all == null) { byte[] b = null; yield return Files.Bytes("people.json", x => b = x); all = b == null ? new Dictionary<string, object>() : Json.Read(System.Text.Encoding.UTF8.GetString(b)).Map(); }
            int n = Boot.Level == 0 ? 3 : Boot.Level == 1 ? 4 : 6; for (int i = 0; i < n; i++) if (all.TryGetValue("man_" + c + "_" + i, out var o))
            {
                var h = o.Map(); var k = new Kind { Id = "man_" + c + "_" + i, Step = h.Num("metres_per_walk_cycle", 1.3f) }; foreach (var l in h["loops"].Map()) { if (l.Key == "sit") continue; var q = l.Value.Map(); Figure f = null; yield return Figure.Get(q.Str("file").Replace(".bytes", ""), x => f = x); if (f == null) continue; k.Loops[l.Key] = f; k.Time[l.Key] = q.Num("seconds", 1); } if (k.Loops.ContainsKey("walk")) kinds.Add(k); yield return null;
            }
            busy = false;
        }
        /// <summary>The places where somebody stood when the town was drawn.</summary>
        void Spots(Vector3 near)
        {
            spots.Clear(); foreach (var a in w.Areas) { if (!a.Ready || a.Land != 'W' && (a.transform.position - near).sqrMagnitude > 260 * 260) continue; foreach (var o in a.File.Head["men"].List()) { var m = o.Map(); var p = m["p"].List(); var at = w.Out(a.Land, new Vector3(p[0].F(), p[2].F(), p[1].F())); if ((at - near).sqrMagnitude > 70 * 70) continue; spots.Add((at, 180 - m["a"].F() * Mathf.Rad2Deg + w.TurnOf(a.Land))); } }
        }
        void Drop(Man m) { if (m.Body) Destroy(m.Body); foreach (var s in m.Skins.Values) Destroy(s); }
        void Does(Man m, string what) { if (!m.Kind.Loops.TryGetValue(what, out var f)) { what = m.Kind.Loops.ContainsKey("idle") ? "idle" : "walk"; f = m.Kind.Loops[what]; } if (m.Does == what) return; m.Does = what; if (!m.Skins.TryGetValue(what, out var s)) m.Skins[what] = s = f.Skin(Vector4.zero); m.Draw.sharedMaterial = s; m.Phase = R(0, f.Frames.Length); }
        bool Born(Vector3 near, Vector3 eye, Vector3 ahead, bool first)
        {
            if (kinds.Count == 0) return false; bool walks = spots.Count == 0 || r.NextDouble() < .55; Vector3 at; float yaw = R(0, 360); var k = kinds[r.Next(kinds.Count)]; if (walks) { float a = R(0, 360), d = R(first ? 6 : 22, 46); at = near + Quaternion.Euler(0, a, 0) * Vector3.forward * d; if (!w.Stand(at.x, at.z, near.y, out float h, 2.2f, 2.2f)) return false; at.y = h; if (w.Road(at.x, at.z, out _, out float off, out float ry) && Mathf.Abs(ry - h) < .5f) return false; }
            else { var s = spots[r.Next(spots.Count)]; at = s.At; yaw = s.Yaw; if ((at - near).sqrMagnitude > 50 * 50 || Mathf.Abs(at.y - near.y) > 9) return false; }
            if (!first && (at - near).magnitude < 20 && Vector3.Dot((at - eye).normalized, ahead) > .5f) return false; foreach (var m in men) if ((m.At - at).sqrMagnitude < (walks ? 9 : .5f)) return false; if (!Room(at, walks ? .5f : 0)) return false;
            var g = new GameObject(k.Id); g.transform.SetParent(transform, false); var n = new Man { Kind = k, Body = g, Mesh = g.AddComponent<MeshFilter>(), Draw = g.AddComponent<MeshRenderer>(), At = at, Home = at, Yaw = yaw, Want = yaw, Walks = walks, Wait = walks ? 0 : 1e9f }; w.Hand.Blob(g.transform, .55f); if (walks) { n.Want = n.Yaw = Way(n); if (float.IsNaN(n.Yaw)) { Drop(n); return false; } } Does(n, walks ? "walk" : k.Loops.ContainsKey("work") && r.NextDouble() < .6 ? "work" : k.Loops.ContainsKey("talk") ? "talk" : "idle"); men.Add(n); return true;
        }
        bool Room(Vector3 p, float far) { if (far == 0) return true; for (int i = 0; i < 8; i++) { float a = i * Mathf.PI / 4; if (!w.Stand(p.x + Mathf.Sin(a) * far, p.z + Mathf.Cos(a) * far, p.y, out _, .2f, .2f)) return false; } return true; }
        /// <summary>The longest free way from here, straight along the town.</summary>
        float Way(Man m)
        {
            float best = 0, yaw = float.NaN, turn = Mathf.Round(m.Yaw / 90) * 90; for (int i = 0; i < 8; i++) { float a = turn + i * 45, got = 0; var d = Quaternion.Euler(0, a, 0) * Vector3.forward; var p = m.At; for (float t = .5f; t < 16; t += .5f) { if (!w.Stand(p.x + d.x * .5f, p.z + d.z * .5f, p.y, out float h, .09f, .09f)) break; p = new Vector3(p.x + d.x * .5f, h, p.z + d.z * .5f); got = t; } float back = Mathf.Abs(Mathf.DeltaAngle(a, m.Yaw)) > 150 ? .45f : 1; got *= back * R(.7f, 1.2f) * (i % 2 == 0 ? 1 : .55f); if (got > best) { best = got; yaw = a; } } return best > 2 ? yaw : float.NaN;
        }
        public void Go(float dt, Vector3 hero, Vector3 eye, Vector3 ahead, bool hide = false)
        {
            char c = w.LandAt(hero); if (c != land && !busy) { StartCoroutine(Fetch(c)); return; } if (busy) return; look -= dt; if (look < 0) { look = 1.2f; Spots(hero); for (int i = men.Count - 1; i >= 0; i--) if ((men[i].At - hero).sqrMagnitude > 62 * 62) { Drop(men[i]); men.RemoveAt(i); } bool first = men.Count == 0; for (int i = 0; i < (first ? 90 : 14) && men.Count < many; i++) Born(hero, eye, ahead, first); }
            foreach (var m in men)
            {
                bool seen = Vector3.Dot(m.At - eye, ahead) > -3 && !hide; if (m.Body.activeSelf != seen) m.Body.SetActive(seen); float free = (m.At - hero).magnitude;
                if (m.Walks)
                {
                    if (m.Wait > 0) { m.Wait -= dt; m.Pace = Mathf.MoveTowards(m.Pace, 0, dt * 4); if (m.Wait <= 0) { float y = Way(m); if (float.IsNaN(y)) m.Wait = 3; else { m.Want = y; Does(m, "walk"); } } }
                    else
                    {
                        var d = Quaternion.Euler(0, m.Want, 0) * Vector3.forward; bool stop = free < 1.5f && Vector3.Dot(hero - m.At, d) > 0; foreach (var o in men) if (o != m && (o.At - m.At).sqrMagnitude < 1.2f && Vector3.Dot(o.At - m.At, d) > 0) stop = true; float pace = m.Kind.Step / m.Kind.Time["walk"]; m.Pace = Mathf.MoveTowards(m.Pace, stop ? 0 : pace, dt * 3); m.Yaw = Mathf.MoveTowardsAngle(m.Yaw, m.Want, dt * 200);
                        if (stop && m.Pace < .05f) { m.Wait = R(1, 2.5f); Does(m, "idle"); } else if (!w.Stand(m.At.x + d.x * .7f, m.At.z + d.z * .7f, m.At.y, out _, .12f, .12f) || r.NextDouble() < dt * .03f) { m.Wait = R(.4f, 3.5f); Does(m, "idle"); } else { var p = m.At + d * (m.Pace * dt); if (w.Stand(p.x, p.z, m.At.y, out float h, .2f, .2f)) m.At = new Vector3(p.x, Mathf.Lerp(m.At.y, h, .3f), p.z); }
                    }
                }
                var f = m.Kind.Loops[m.Does]; float len = m.Kind.Time[m.Does]; m.Phase += dt * f.Frames.Length / len * (m.Does == "walk" ? Mathf.Max(.25f, m.Pace / (m.Kind.Step / len)) : 1); if (!seen) continue; int fr = (int)m.Phase % f.Frames.Length; var skin = m.Skins[m.Does]; m.Mesh.sharedMesh = f.Frames[fr]; skin.SetFloat("_Mix", m.Phase - Mathf.Floor(m.Phase)); w.Hand.Paint(skin, w.Glow(m.At)); m.Body.transform.SetPositionAndRotation(m.At, Quaternion.Euler(0, m.Yaw, 0)); m.Draw.shadowCastingMode = free < 24 ? UnityEngine.Rendering.ShadowCastingMode.On : UnityEngine.Rendering.ShadowCastingMode.Off;
            }
        }
        void OnDestroy() { foreach (var m in men) Drop(m); foreach (var k in kinds) foreach (var f in k.Loops.Values) Figure.Drop(f); }
    }
}
