using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Mythos.Prototype
{
    /// <summary>The racing city is not walked but ridden: a light bike on the highway, two others to race, light ribbons behind them.</summary>
    public class Ride : Walk
    {
        class Bike
        {
            public Transform Body; public Material Skin; public readonly Transform[] Mark = new Transform[2]; public float S, X, V, Lean, Want, Mind; public Mesh Trail; public readonly List<Vector3> Left = new List<Vector3>(), Ups = new List<Vector3>(); public readonly List<float> At = new List<float>();
        }
        readonly List<Bike> bikes = new List<Bike>(); float[] road; float end, steer, fov = 52, shake, boost; Figure bike, mark; Vector3 eyeP; Quaternion eyeR; bool set; const float Half = 5.6f; const int Ribs = 46; readonly List<Object> own = new List<Object>(); static Texture2D fade;
        public float Speed => bikes.Count > 0 ? bikes[0].V : 0;
        public float Boost => boost;
        public static Texture2D Fading { get { if (!fade) { fade = new Texture2D(64, 8, TextureFormat.RGBA32, false, true) { wrapMode = TextureWrapMode.Clamp }; for (int x = 0; x < 64; x++) for (int y = 0; y < 8; y++) { float a = Mathf.Pow(1 - x / 63f, 1.5f) * (.20f + .75f * Mathf.Pow(y / 7f, 6)); fade.SetPixel(x, y, new Color(1, 1, 1, a)); } fade.Apply(false, true); } return fade; } }
        public override IEnumerator Begin(Land land, char who)
        {
            Land = land; Who = who; road = land.Ride; end = (road.Length / 12 - 1) * 2f - 20; yield return Figure.Get("bike", f => bike = f); yield return Figure.Get("bike_mark", f => mark = f); if (bike == null) yield break;
            Add(24, 0, null, new Color(.0356f, .863f, .503f)); Add(38, 3.6f, new[] { ("Porcelain", "#3a4a55"), ("Jade", "#d4ff3a") }, new Color(.66f, 1, .042f)); Add(60, -3.4f, new[] { ("Jade", "#4f6a7a"), ("Porcelain", "#c9d8dc") }, new Color(.52f, .93f, .85f)); S = 24; Go(.016f);
        }
        void Add(float s, float x, (string, string)[] suit, Color light)
        {
            var b = new Bike { S = s, X = x, Want = x, V = 52 }; b.Body = new GameObject("Bike").transform; b.Body.SetParent(transform, false); var g = bike.Stand(b.Body, Vector4.zero, out b.Skin); if (suit != null) bike.Recolour(b.Skin, suit); Land.Paint(b.Skin, Vector3.one * .9f);
            for (int i = 0; i < 2 && mark != null; i++) { var m = mark.Stand(b.Body, Vector4.zero, out var ms); Land.Paint(ms, Vector3.one); b.Mark[i] = m.transform; }
            var t = new GameObject("Trail"); t.transform.SetParent(transform, false); b.Trail = new Mesh(); b.Trail.MarkDynamic(); own.Add(b.Trail); t.AddComponent<MeshFilter>().sharedMesh = b.Trail; var mt = new Material(Land.Sh("Glow")); own.Add(mt); mt.SetTexture("_MainTex", Fading); mt.SetVector("_Col", new Vector4(light.r, light.g, light.b, 1) * 1.5f); mt.SetFloat("_Src", 1); mt.SetFloat("_Dst", 10); mt.SetFloat("_Z", 0); mt.renderQueue = 2940; t.AddComponent<MeshRenderer>().sharedMaterial = mt; bikes.Add(b);
        }
        /// <summary>The road at s metres, x metres to the right.</summary>
        void Road(float s, float x, out Vector3 p, out Vector3 fwd, out Vector3 right, out Vector3 up)
        {
            float k = Mathf.Clamp(s / 2, 0, road.Length / 12 - 1.001f); int i = (int)k; float t = k - i; Vector3 R(int o) { int a = i * 12 + o, b = a + 12; return Vector3.Lerp(new Vector3(road[a], road[a + 2], road[a + 1]), new Vector3(road[b], road[b + 2], road[b + 1]), t); } fwd = R(3).normalized; right = R(6).normalized; up = R(9).normalized; p = R(0) + right * x;
        }
        public float Turn(float s) { Road(s, 0, out _, out var a, out _, out _); Road(s + 8, 0, out _, out var b, out _, out _); return Vector3.SignedAngle(a, b, Vector3.up) * Mathf.Deg2Rad / 8; }
        public override void Go(float dt)
        {
            if (bike == null || bikes.Count == 0) return; var h = bikes[0]; float want = Auto ? Mathf.Sin(Boot.Clock * .55f) * .55f + Mathf.Clamp(-h.X * .12f, -.3f, .3f) : Stick.x; steer = Mathf.MoveTowards(steer, want, dt * 4.2f); boost = Mathf.MoveTowards(boost, Auto ? .55f : Mathf.Clamp(Stick.y, -.6f, 1), dt * 1.3f);
            h.V = Mathf.Lerp(h.V, 56 + 26 * boost, 1 - Mathf.Exp(-dt * 1.1f)); h.X = Mathf.Clamp(h.X + steer * 7.5f * dt, -Half, Half); if (Mathf.Abs(h.X) >= Half - .01f) steer *= .9f; h.S += h.V * dt; S = h.S; AtEnd = 0;
            for (int i = 1; i < bikes.Count; i++)
            {
                var b = bikes[i]; b.Mind -= dt; if (b.Mind <= 0) { b.Mind = Random.Range(1.2f, 3f); b.Want = Random.Range(-Half, Half); } for (int j = 0; j < bikes.Count; j++) if (j != i && Mathf.Abs(bikes[j].S - b.S) < 5 && Mathf.Abs(bikes[j].X - b.Want) < 2.1f) b.Want = Mathf.Clamp(bikes[j].X + (b.X > bikes[j].X ? 2.6f : -2.6f), -Half, Half);
                float gap = b.S - h.S, hold = i == 1 ? 9 + 8 * Mathf.Sin(Boot.Clock * .35f) : 26 + 12 * Mathf.Sin(Boot.Clock * .23f + 2); b.V = Mathf.Lerp(b.V, h.V + Mathf.Clamp((hold - gap) * .8f, -16, 16), 1 - Mathf.Exp(-dt * 1.6f)); float x0 = b.X; b.X = Mathf.Lerp(b.X, b.Want, 1 - Mathf.Exp(-dt * 1.1f)); b.S += b.V * dt; Pose(b, (b.X - x0) / Mathf.Max(.001f, dt) / 7.5f, dt);
            }
            Pose(h, steer, dt); if (h.S > end) { float back = h.S - 24; foreach (var b in bikes) { b.S = Mathf.Max(4, b.S - back); b.At.Clear(); b.Left.Clear(); b.Ups.Clear(); } set = false; Boot.Me.Blink(); } See(dt);
        }
        void Pose(Bike b, float side, float dt)
        {
            Road(b.S, b.X, out var p, out var f, out var r, out var u); float lean = Mathf.Clamp(Turn(b.S) * 110 + side * .85f, -1, 1); b.Lean = Mathf.Lerp(b.Lean, lean, 1 - Mathf.Exp(-dt * 7)); var way = (f * 1f + r * side * .07f).normalized; b.Body.position = p; b.Body.rotation = Quaternion.LookRotation(-way, u); float k = Mathf.Abs(b.Lean), sg = b.Lean >= 0 ? 1 : -1; b.Body.localScale = new Vector3(sg, 1, 1); b.Skin.SetFloat("_Mix", k); float th = 38.7f * Mathf.Deg2Rad * k;
            for (int i = 0; i < 2; i++) if (b.Mark[i]) { float y = i == 0 ? -.86f : .86f; b.Mark[i].localPosition = new Vector3(-.39f * Mathf.Sin(th), .39f * Mathf.Cos(th) + .05f * k, y); b.Mark[i].localRotation = Quaternion.AngleAxis(th * Mathf.Rad2Deg, Vector3.forward) * Quaternion.AngleAxis(-b.S / .385f * Mathf.Rad2Deg % 360, Vector3.right); }
            if (b.At.Count == 0 || b.S - b.At[b.At.Count - 1] > .8f) { b.At.Add(b.S); b.Left.Add(p - f * 1.0f + u * .03f); b.Ups.Add(u); if (b.At.Count > Ribs) { b.At.RemoveAt(0); b.Left.RemoveAt(0); b.Ups.RemoveAt(0); } }
            int n = b.At.Count; if (n < 2) { b.Trail.Clear(); return; } var v = new Vector3[n * 2]; var uv = new Vector2[n * 2]; var tri = new int[(n - 1) * 6]; for (int i = 0; i < n; i++) { float a = (b.S - b.At[i]) / 36; var q = i == n - 1 ? p - f * .9f + u * .03f : b.Left[i]; v[i * 2] = q; v[i * 2 + 1] = q + b.Ups[i] * .34f; uv[i * 2] = new Vector2(a, .02f); uv[i * 2 + 1] = new Vector2(a, .98f); if (i < n - 1) { int t = i * 6, w = i * 2; tri[t] = w; tri[t + 1] = w + 1; tri[t + 2] = w + 3; tri[t + 3] = w; tri[t + 4] = w + 3; tri[t + 5] = w + 2; } }
            b.Trail.Clear(); b.Trail.vertices = v; b.Trail.uv = uv; b.Trail.triangles = tri; b.Trail.RecalculateBounds();
        }
        void See(float dt)
        {
            var h = bikes[0]; var c = Boot.Eye; float back = 4.6f + boost * .8f; Road(h.S - back, h.X * .82f, out var p, out _, out _, out var u); Road(h.S + 9, h.X * .62f, out var a, out var f, out var r, out var u2); shake += dt * (18 + h.V * .3f); var eye = p + u * (1.42f + CamPitch * .02f) + u * (Mathf.PerlinNoise(shake, 0) - .5f) * .035f + r * (Mathf.PerlinNoise(0, shake) - .5f) * .035f; var look = Quaternion.LookRotation(a + u2 * 1.02f - eye, Vector3.Slerp(u, Vector3.up, .35f)) * Quaternion.Euler(-CamPitch * .3f, CamYaw, -h.Lean * 4.5f);
            float k = set ? 1 - Mathf.Exp(-dt * 12) : 1; eyeR = set ? Quaternion.Slerp(eyeR, look, k) : look; set = true; c.transform.position = eye; c.transform.rotation = eyeR; fov = Mathf.Lerp(fov, 56 + Mathf.Max(0, h.V - 50) * .45f, 1 - Mathf.Exp(-dt * 2)); c.fieldOfView = fov; if (!Auto) CamYaw = Mathf.MoveTowards(CamYaw, 0, dt * 40);
        }
        public override void Snap() { if (bikes.Count == 0) return; float d = S - bikes[0].S; foreach (var b in bikes) { b.S += d; b.At.Clear(); b.Left.Clear(); b.Ups.Clear(); } bikes[0].X = T; set = false; }
        protected override void OnDestroy() { foreach (var b in bikes) if (b.Skin) Destroy(b.Skin); foreach (var o in own) if (o) Destroy(o); }
    }
}
