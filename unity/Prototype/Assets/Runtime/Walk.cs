using System.Collections;
using UnityEngine;

namespace Mythos.Prototype
{
    /// <summary>The hero on foot: runs where the path is free, the camera stays behind and can be turned.</summary>
    public class Walk : MonoBehaviour
    {
        public Land Land; public float S, T, Yaw, CamYaw, CamPitch; public bool Auto; public char Who = 'X'; public Vector2 Stick; public float AtEnd; protected Figure run, stand; protected Transform body; protected MeshFilter mesh; protected MeshRenderer draw; protected Material skinRun, skinStand; protected float phase, speed, bob, rest = 9, breath; protected Vector3 eye, aim; protected bool placed; protected Soft soft;
        public virtual IEnumerator Begin(Land land, char who)
        {
            Land = land; Who = who; yield return Dress(who); S = land.Mood != null ? land.Mood.Start : 2.2f; T = 0; land.At(S, out var t); Yaw = Mathf.Atan2(t.x, t.z) * Mathf.Rad2Deg; placed = false;
        }
        protected IEnumerator Dress(char who)
        {
            yield return Figure.Get("run_" + who, f => run = f); yield return Figure.Get("stand_" + who, f => stand = f); yield return Soft.Get(who, transform, x => soft = x); body = new GameObject("Hero").transform; body.SetParent(transform, false); mesh = body.gameObject.AddComponent<MeshFilter>(); draw = body.gameObject.AddComponent<MeshRenderer>(); skinRun = run.Skin(Vector4.zero); skinStand = (stand ?? run).Skin(Vector4.zero); mesh.sharedMesh = run.Frames[0]; draw.sharedMaterial = skinRun; Land.Blob(body, .6f);
        }
        public virtual void Go(float dt)
        {
            if (!Land || !body) return; if (Post.HasValue) { Stay(dt); return; } var q = Land.At(S, out var tan); float way = Mathf.Atan2(tan.x, tan.z) * Mathf.Rad2Deg; var k = Stick; if (Auto) k = new Vector2(Mathf.Clamp(-T * .8f, -.3f, .3f), 1);
            float want = Mathf.Min(1, k.magnitude); if (want < .12f) want = 0; speed = Mathf.MoveTowards(speed, want * 6.2f, dt * (want > 0 ? 14 : 22));
            if (want > 0) { float dir = way + CamYaw + Mathf.Atan2(k.x, k.y) * Mathf.Rad2Deg; Yaw = Mathf.LerpAngle(Yaw, dir, 1 - Mathf.Exp(-dt * 11)); }
            var go = Quaternion.Euler(0, Yaw, 0) * Vector3.forward * (speed * dt); S += Vector3.Dot(go, tan); T += Vector3.Dot(go, q.Side); S = Mathf.Clamp(S, 1, Land.Length - 1.5f); q = Land.At(S, out tan); T = Mathf.Clamp(T, -Mathf.Max(0, q.L - .45f), Mathf.Max(0, q.R - .45f)); AtEnd = Mathf.Clamp01(1 - (Land.Length - 1.5f - S) / 7);
            var p = Land.Point(S, T, out q, out tan); bool moving = speed > .5f; body.position = new Vector3(p.x, body.position.y, p.z); Pose(dt, moving, p.y, q.Light);
            if (moving && Mathf.Abs(Stick.x) < .9f) CamYaw = Mathf.MoveTowards(CamYaw, 0, dt * 24 * speed / 6); See(dt, way, moving);
        }
        /// <summary>A place to run to and stay at, in the land's own numbers. The path and the camera are left alone.</summary>
        public Vector3? Post; public float PostYaw;
        public void Place(Vector3 at, float yaw) { Post = at; PostYaw = Yaw = yaw; if (body) body.position = at; rest = 9; speed = 0; placed = false; }
        void Stay(float dt)
        {
            var to = Post.Value; var d = to - body.position; d.y = 0; float far = d.magnitude; bool moving = far > .06f; speed = moving ? Mathf.MoveTowards(speed, 6.2f, dt * 20) : 0; if (moving) body.position += d / far * Mathf.Min(far, dt * Mathf.Max(1.5f, Mathf.Min(speed, far * 5)));
            Yaw = Mathf.LerpAngle(Yaw, moving && far > .3f ? Mathf.Atan2(d.x, d.z) * Mathf.Rad2Deg : PostYaw, 1 - Mathf.Exp(-dt * 10)); Pose(dt, moving, to.y, Vector3.Max(Land.At(S, out _).Light, Vector3.one * .35f));
        }
        protected void Pose(float dt, bool moving, float ground, Vector3 light)
        {
            rest = moving ? 0 : rest + dt; phase += dt * 24 * Mathf.Lerp(.55f, 1, speed / 6.2f); body.rotation = Quaternion.Euler(0, Yaw, 0); float mix;
            if (moving) { int i = (int)phase % run.Frames.Length; mix = phase - Mathf.Floor(phase); mesh.sharedMesh = run.Frames[i]; skinRun.SetFloat("_Mix", mix); draw.sharedMaterial = skinRun; }
            else { var f = stand ?? run; breath += dt * 1.15f; int i = (int)breath % f.Frames.Length; mix = Mathf.SmoothStep(0, 1, breath - Mathf.Floor(breath)); mesh.sharedMesh = f.Frames[i]; skinStand.SetFloat("_Mix", mix); draw.sharedMaterial = skinStand; }
            var b = body.position; b.y = placed || Post.HasValue ? Mathf.Lerp(b.y, ground, 1 - Mathf.Exp(-dt * 14)) : ground; body.position = b; Land.Paint(skinRun, light); Land.Paint(skinStand, light); if (soft != null) { Land.Paint(soft.Skin, light); soft.Go(dt, body, moving, moving ? phase : breath, mix, ground); }
        }
        /// <summary>Somebody to face: the camera glides to the side until both stand free in the picture.</summary>
        public Vector3? Meet; float meet; Vector3 met;
        void See(float dt, float way, bool moving)
        {
            var c = Boot.Eye; float yaw = way + CamYaw; var back = Quaternion.Euler(0, yaw, 0) * Vector3.back; const float D = 4.7f; var q = Land.At(S, out var tan); float ds = Vector3.Dot(back, tan) * D, dtt = Vector3.Dot(back, q.Side) * D; float s2 = S + ds, t2 = T + dtt;
            var far = Land.At(Mathf.Clamp(s2, 0, Land.Length), out var t3); float over = Mathf.Min(0, s2); t2 = Mathf.Clamp(t2, -Mathf.Max(.2f, far.L - .25f), Mathf.Max(.2f, far.R - .25f)); var g = Land.Point(Mathf.Clamp(s2, 0, Land.Length), t2, out far, out t3) + t3 * over; bob += dt * (moving ? 12 : 0);
            var e = g + Vector3.up * (1.62f + Mathf.Sin(bob) * .018f + Mathf.Max(0, -CamPitch) * .035f); var look = body.position + Quaternion.Euler(0, yaw, 0) * new Vector3(.42f, 0, 0) + Vector3.up * (1.72f - CamPitch * .05f) + (q.P - body.position) * .25f + tan * 1.5f; look.y += .25f;
            meet = Mathf.MoveTowards(meet, Meet.HasValue ? 1 : 0, placed ? dt * 1.3f : 1); if (Meet.HasValue) met = Meet.Value;
            if (meet > 0) { float m = Mathf.SmoothStep(0, 1, meet); var side = Vector3.Cross(Vector3.up, tan).normalized; e = Vector3.Lerp(e, body.position - tan * 2.5f + side * 2.5f + Vector3.up * 1.6f, m); look = Vector3.Lerp(look, Vector3.Lerp(body.position, met, .42f) + Vector3.up * 1.3f, m); }
            float w = placed ? 1 - Mathf.Exp(-dt * 7) : 1; eye = Vector3.Lerp(eye, e, w); aim = Vector3.Lerp(aim, look, placed ? 1 - Mathf.Exp(-dt * 10) : 1); placed = true; c.transform.position = eye; c.transform.rotation = Quaternion.LookRotation(aim - eye); c.fieldOfView = Mathf.Lerp(c.fieldOfView, 47 + speed * .5f, 1 - Mathf.Exp(-dt * 3));
        }
        public virtual void Snap() => placed = false;
        protected virtual void OnDestroy() { if (skinRun) Destroy(skinRun); if (skinStand) Destroy(skinStand); soft?.Drop(); }
    }
}
