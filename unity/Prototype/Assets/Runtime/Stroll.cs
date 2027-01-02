using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Mythos.Prototype
{
    /// <summary>The hero in the open world: on foot or on the bike, wherever there is ground. The eye follows and never goes through a wall.</summary>
    public class Stroll : Walk
    {
        World w; public Vector3 P; public bool Rides { get; private set; } public float Pace => pace; float pace, far = 4.6f, high, lean, wheel, kick, ride0; Transform bike; Material skin; readonly Transform[] mark = new Transform[2]; Vector3 up = Vector3.up, eyeAt, lookAt; bool set; Figure bikeF, markF, riderF; Material skinOn; readonly Transform[] tilt = new Transform[2]; float quiet; Mesh trail; readonly List<Vector3> left = new List<Vector3>(); GameObject ribbon; Material glow;
        public float Turned; // how long ago the player last turned the eye by hand
        public IEnumerator Start_(World world, char who, Vector3 at, float yaw)
        {
            w = world; Land = world.Hand; Who = who; yield return Dress(who); P = at; Yaw = CamYaw = yaw; CamPitch = 8; yield return Figure.Get("ride_" + who, f => riderF = f); yield return Figure.Get(riderF != null ? "bike_bare" : "bike", f => bikeF = f); yield return Figure.Get("bike_mark", f => markF = f);
            if (bikeF != null)
            {
                bike = new GameObject("Bike").transform; bike.SetParent(transform, false); tilt[0] = bikeF.Stand(bike, Vector4.zero, out skin).transform; if (riderF != null) tilt[1] = riderF.Stand(bike, Vector4.zero, out skinOn).transform; for (int i = 0; i < 2 && markF != null; i++) { mark[i] = markF.Stand(bike, Vector4.zero, out var ms).transform; Land.Paint(ms, Vector3.one); } Land.Blob(bike, 1.1f); bike.gameObject.SetActive(false);
                ribbon = new GameObject("Ribbon"); ribbon.transform.SetParent(transform, false); trail = new Mesh(); trail.MarkDynamic(); ribbon.AddComponent<MeshFilter>().sharedMesh = trail; glow = Ui.Shine(Boot.Accent(who), Ride.Fading, 1.5f); ribbon.AddComponent<MeshRenderer>().sharedMaterial = glow; ribbon.SetActive(false);
            }
            Snap();
        }
        public override void Snap() { set = false; placed = false; left.Clear(); pace = 0; }
        public void Run(float v) => pace = v;
        public void Put(Vector3 at, float yaw) { P = at; Yaw = CamYaw = yaw; high = 0; Snap(); }
        /// <summary>Stands in a train or a gondola.</summary>
        public void Stand(Vector3 at, float yaw, float dt) { P = at; Yaw = yaw; body.gameObject.SetActive(true); body.position = at; placed = false; speed = 0; Pose(dt, false, at.y, Vector3.one * .3125f); }
        /// <summary>On the bike or off it.</summary>
        public void Mount(bool on) { if (bike == null || on == Rides) return; if (!on) { var side = Quaternion.Euler(0, Yaw, 0) * Vector3.right; foreach (var s in new[] { -1f, 1f }) if (w.Stand(P.x + side.x * s, P.z + side.z * s, P.y, out float h)) { P = new Vector3(P.x + side.x * s, h, P.z + side.z * s); break; } } Rides = on; bike.gameObject.SetActive(on); ribbon.SetActive(on); left.Clear(); body.gameObject.SetActive(!on); soft?.Show(!on); pace = 0; quiet = 1; }
        bool Step(Vector3 by, float upTo) { float x = P.x + by.x, z = P.z + by.z; if (!w.Stand(x, z, P.y, out float h, upTo, upTo + .25f)) return false; P = new Vector3(x, h, z); return true; }
        bool Slide(Vector3 by, float upTo, out float kept) { kept = 1; if (Step(by, upTo)) return true; foreach (float a in new[] { 18f, -18f, 38f, -38f, 60f, -60f, 78f, -78f }) if (Step(Quaternion.Euler(0, a, 0) * by * (kept = Mathf.Cos(a * Mathf.Deg2Rad)), upTo)) return true; kept = 0; return false; }
        public override void Go(float dt)
        {
            if (w == null || !body || dt <= 0) return; Turned += dt; quiet = Mathf.MoveTowards(quiet, 0, dt); if (Rides) Roll(dt); else Foot(dt); See(dt);
        }
        void Foot(float dt)
        {
            float want = Mathf.Min(1, Stick.magnitude); if (want < .12f) want = 0; bool fast = Input.GetKey(KeyCode.LeftShift) || Input.GetKey(KeyCode.RightShift); pace = Mathf.MoveTowards(pace, want * (fast ? 9.5f : 6.2f), dt * (want > 0 ? 16 : 26)); if (want > 0) Yaw = Mathf.LerpAngle(Yaw, CamYaw + Mathf.Atan2(Stick.x, Stick.y) * Mathf.Rad2Deg, 1 - Mathf.Exp(-dt * 11));
            if (pace > .05f) { var go = Quaternion.Euler(0, Yaw, 0) * Vector3.forward * (pace * dt); int n = Mathf.Max(1, Mathf.CeilToInt(go.magnitude / .18f)); for (int i = 0; i < n; i++) if (!Slide(go / n, .42f, out float k)) { pace = Mathf.Min(pace, .6f); break; } else if (k < .9f) pace = Mathf.Lerp(pace, pace * k, dt * 6); }
            speed = pace; bool moving = pace > .5f; body.position = new Vector3(P.x, body.position.y, P.z); Pose(dt, moving, P.y, w.Glow(P)); if (moving && Turned > 1.2f && Mathf.Abs(Stick.x) > .15f && Stick.y > -.3f) CamYaw += Mathf.DeltaAngle(CamYaw, Yaw) * dt * .9f;
        }
        Vector3 Sit(Vector3 at)
        {
            var fw = Vector3.Cross(Quaternion.Euler(0, Yaw, 0) * Vector3.right, up); bike.position = at; bike.rotation = Quaternion.LookRotation(-fw, up); float m = Mathf.Abs(lean), sg = lean >= 0 ? 1 : -1; bike.localScale = new Vector3(sg, 1, 1); if (!skinOn) skin.SetFloat("_Mix", m); Land.Paint(skin, w.Glow(P)); float th = 38.7f * Mathf.Deg2Rad * m; if (skinOn) { Land.Paint(skinOn, w.Glow(P)); foreach (var q in tilt) { q.localPosition = Vector3.up * (.05f * m); q.localRotation = Quaternion.AngleAxis(th * Mathf.Rad2Deg, Vector3.forward); } } for (int i = 0; i < 2; i++) if (mark[i]) { mark[i].localPosition = new Vector3(-.39f * Mathf.Sin(th), .39f * Mathf.Cos(th) + .05f * m, i == 0 ? -.86f : .86f); mark[i].localRotation = Quaternion.AngleAxis(th * Mathf.Rad2Deg, Vector3.forward) * Quaternion.AngleAxis(-wheel / .385f * Mathf.Rad2Deg % 360, Vector3.right); }
            return fw;
        }
        public bool Bike => bike != null;
        /// <summary>Led along a tunnel: where the bike is and how it leans.</summary>
        public void Glide(Vector3 at, float yaw, float side, float v, float dt) { P = at; Yaw = yaw; up = Vector3.up; lean = Mathf.Lerp(lean, Mathf.Clamp(side, -1, 1), 1 - Mathf.Exp(-dt * 7)); wheel += v * dt; Trail(at, Sit(at), v); }
        void Roll(float dt)
        {
            bool road = w.Road(P.x, P.z, out _, out _, out float ry) && Mathf.Abs(ry - P.y) < 1, town = w.Plan != null && w.Plan.Here(P.x, P.z) && !road; float top = road ? 44 : town ? 15 : 24; var k = Stick; float gas = k.y > .1f ? k.y : Mathf.Abs(k.x) > .2f && k.y > -.2f ? .45f : 0; pace = k.y < -.2f ? Mathf.MoveTowards(pace, -4, dt * 34) : gas > 0 ? Mathf.Lerp(pace, top * gas, 1 - Mathf.Exp(-dt * (pace > top ? 1.8f : .85f))) : Mathf.MoveTowards(pace, 0, dt * 9);
            float v = Mathf.Abs(pace), turn = k.x * Mathf.Lerp(0, 1, v / 3) * Mathf.Lerp(105, 30, Mathf.Clamp01(v / 44)) * (pace < 0 ? -1 : 1); if (Auto && w.Road(P.x, P.z, out float s0, out float off, out _, 20)) { int i = (int)s0; var a = w.Ring[(i + 3) % w.Ring.Length]; var b = w.Ring[(i + 5) % w.Ring.Length]; var d = b - a; var side = new Vector3(d.z, 0, -d.x).normalized; a += side * 3.4f; float yy = Mathf.Atan2(a.x - P.x, a.z - P.z) * Mathf.Rad2Deg; turn = Mathf.Clamp(Mathf.DeltaAngle(Yaw, yy) * 2.2f, -60, 60); pace = Mathf.Lerp(pace, 40, 1 - Mathf.Exp(-dt)); }
            steer = Mathf.Lerp(steer, turn, 1 - Mathf.Exp(-dt * 7)); Yaw += steer * dt; var f = Quaternion.Euler(0, Yaw, 0) * Vector3.forward; var go = f * (pace * dt); int n = Mathf.Max(1, Mathf.CeilToInt(go.magnitude / .3f));
            for (int i = 0; i < n; i++) { if (!Slide(go / n, .36f, out float kept)) { pace *= .2f; break; } if (kept < .95f) { pace = Mathf.Lerp(pace, pace * kept, .25f); if (w.Road(P.x, P.z, out float s1, out float o1, out _) && Mathf.Abs(o1) > 5.5f) { int q = (int)s1; var d = w.Ring[(q + 1) % w.Ring.Length] - w.Ring[q]; float yy = Mathf.Atan2(d.x, d.z) * Mathf.Rad2Deg; if (Mathf.Abs(Mathf.DeltaAngle(Yaw, yy)) > 90) yy += 180; Yaw = Mathf.LerpAngle(Yaw, yy, dt * 9); } } }
            float a1 = High(P + f * .8f), a0 = High(P - f * .8f); var wantUp = Vector3.Cross(f + Vector3.up * Mathf.Clamp((a1 - a0) / 1.6f, -.8f, .8f), Quaternion.Euler(0, Yaw, 0) * Vector3.right).normalized; up = Vector3.Slerp(up, wantUp, 1 - Mathf.Exp(-dt * 10)); high = set ? Mathf.Lerp(high, P.y, 1 - Mathf.Exp(-dt * 16)) : P.y; var at = new Vector3(P.x, high, P.z); lean = Mathf.Lerp(lean, Mathf.Clamp(steer * v / 620, -1, 1), 1 - Mathf.Exp(-dt * 7)); wheel += pace * dt;
            var fw = Sit(at);
            if (Turned > .8f && v > 1) CamYaw = Mathf.LerpAngle(CamYaw, Yaw, 1 - Mathf.Exp(-dt * 2.6f)); Trail(at, fw, v);
        }
        float steer; float High(Vector3 p) => w.Stand(p.x, p.z, P.y, out float h, .6f, .8f) ? h : P.y;
        void Trail(Vector3 at, Vector3 f, float v)
        {
            if (left.Count == 0 || (left[left.Count - 1] - at).sqrMagnitude > .7f) { left.Add(at + up * .03f); if (left.Count > 40) left.RemoveAt(0); } int n = left.Count; if (n < 3) { trail.Clear(); return; } var vv = new Vector3[n * 2]; var uv = new Vector2[n * 2]; var t = new int[(n - 1) * 6]; float show = Mathf.Clamp01((v - 9) / 14); for (int i = 0; i < n; i++) { var q = i == n - 1 ? at - f * .9f + up * .03f : left[i]; float a = 1 - show * i / (n - 1f); vv[i * 2] = q; vv[i * 2 + 1] = q + Vector3.up * .34f; uv[i * 2] = new Vector2(a, .02f); uv[i * 2 + 1] = new Vector2(a, .98f); if (i < n - 1) { int b = i * 6, c = i * 2; t[b] = c; t[b + 1] = c + 1; t[b + 2] = c + 2; t[b + 3] = c + 1; t[b + 4] = c + 3; t[b + 5] = c + 2; } }
            trail.Clear(); trail.vertices = vv; trail.uv = uv; trail.triangles = t; trail.RecalculateBounds();
        }
        public bool Blind; // somebody else has the camera: the map, a ride
        void See(float dt)
        {
            if (Blind) { body.gameObject.SetActive(!Rides); return; } var c = Boot.Eye; CamPitch = Mathf.Clamp(CamPitch, -14, 62); float v = Mathf.Abs(pace), want = Rides ? 5.4f + v * .035f : 4.5f; want += Mathf.Max(0, CamPitch - 20) * .06f; if (!Rides) high = set ? Mathf.Lerp(high, P.y, 1 - Mathf.Exp(-dt * 9)) : P.y; var turn = Quaternion.Euler(CamPitch + 4, CamYaw, 0); var head = new Vector3(P.x, high, P.z) + Vector3.up * (Rides ? 1.25f : 1.62f) + Quaternion.Euler(0, CamYaw, 0) * Vector3.right * (Rides ? 0 : .30f); var back = turn * Vector3.back; float free = w.Free(head, head + back * want); far = !set || free < far ? Mathf.Lerp(far, free, set ? 1 - Mathf.Exp(-dt * 22) : 1) : Mathf.Lerp(far, free, 1 - Mathf.Exp(-dt * 2.5f));
            var e = head + back * far; if (!(w.Plan != null && w.Plan.Here(e.x, e.z))) e.y = Mathf.Max(e.y, w.Height(e.x, e.z) + .4f); e.y = Mathf.Max(e.y, high + .28f); set = true; c.transform.position = e; c.transform.rotation = Quaternion.LookRotation(head + Vector3.up * .12f - e); c.fieldOfView = Mathf.Lerp(c.fieldOfView, (Rides ? 54 : 48) + v * .28f, 1 - Mathf.Exp(-dt * 3)); body.gameObject.SetActive(!Rides && far > 1.05f);
        }
        protected override void OnDestroy() { base.OnDestroy(); if (skin) Destroy(skin); if (trail) Destroy(trail); if (glow) Destroy(glow); }
    }
}
