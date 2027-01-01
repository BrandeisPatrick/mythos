using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using UnityEngine;

namespace Mythos.Prototype
{
    /// <summary>Starts the prototype, holds the cameras and the switch between the screens.</summary>
    public partial class Boot : MonoBehaviour
    {
        public static Boot Me; public static Camera Eye, Glass; public static Finish Touch; public static bool Phone; public static int Level; public Land Land; public Walk Walk; public static float Clock; public bool Busy; bool film;
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)] static void Start_() { if (!Me) new GameObject("Mythos prototype").AddComponent<Boot>(); }
        void Awake()
        {
            Me = this; Phone = Application.isMobilePlatform || Input.touchSupported && Screen.width < 1000; Application.targetFrameRate = 60; QualitySettings.vSyncCount = 1; Level = Phone ? 0 : Application.platform == RuntimePlatform.WebGLPlayer ? 1 : 2; var url = Application.absoluteURL; int at = string.IsNullOrEmpty(url) ? -1 : url.IndexOf("level="); if (at > 0 && at + 6 < url.Length && char.IsDigit(url[at + 6])) Level = Mathf.Clamp(url[at + 6] - '0', 0, 2); QualitySettings.antiAliasing = Level == 2 ? 4 : 2; QualitySettings.shadows = ShadowQuality.All; QualitySettings.shadowDistance = new[] { 30, 42, 60 }[Level]; QualitySettings.shadowCascades = Level == 2 ? 2 : 1; QualitySettings.shadowResolution = new[] { ShadowResolution.Medium, ShadowResolution.High, ShadowResolution.VeryHigh }[Level]; QualitySettings.shadowProjection = ShadowProjection.StableFit; QualitySettings.anisotropicFiltering = AnisotropicFiltering.Enable; if (Level > 0) Shader.EnableKeyword("FINE"); else Shader.DisableKeyword("FINE");
            Eye = new GameObject("Eye").AddComponent<Camera>(); Eye.allowHDR = true; Eye.allowMSAA = true; Eye.nearClipPlane = .08f; Eye.farClipPlane = 2500; Eye.fieldOfView = 47; Eye.clearFlags = CameraClearFlags.Skybox; Eye.cullingMask = ~(1 << 5); Touch = Eye.gameObject.AddComponent<Finish>();
            Glass = new GameObject("Glass").AddComponent<Camera>(); Glass.clearFlags = CameraClearFlags.Depth; Glass.cullingMask = 1 << 5; Glass.orthographic = true; Glass.depth = 2; Glass.allowHDR = false; Glass.allowMSAA = false; Glass.nearClipPlane = -50; Glass.farClipPlane = 50; Glass.transform.position = new Vector3(0, -500, 0); Screens(); StartCoroutine(Run());
        }
        IEnumerator Run()
        {
            var a = new List<string>(Environment.GetCommandLineArgs()); int i = a.IndexOf("-shots"); if (i >= 0) { film = true; yield return Shots(a[i + 1], a[i + 2]); Application.Quit(); yield break; }
            yield return Home();
        }
        void Update() { float dt = Mathf.Min(.05f, Time.deltaTime); Clock += dt; Shader.SetGlobalFloat("_Clock", Clock); if (!film) Tick(dt); }

        /// <summary>Leaves whatever is open and brings a place.</summary>
        public IEnumerator Open(string name, Action<float> tell = null)
        {
            Close(); if (stage) { Destroy(stage); stage = null; } Eye.ResetProjectionMatrix(); Eye.clearFlags = CameraClearFlags.Skybox; Eye.fieldOfView = 47; var mood = Places.Mood(name); Touch.Mood = mood; Land l = null; yield return Land.Load(name, mood, x => l = x, tell); if (!l) yield break; Land = l; Touch.Mood = l.Mood; char who = Places.Hero(name); Walk = l.Ride != null ? new GameObject("Ride").AddComponent<Ride>() : new GameObject("Walk").AddComponent<Walk>(); yield return Walk.Begin(l, who); Walk.Go(.016f);
        }
        public void Close() { Clear(); rival = null; if (Walk) { Destroy(Walk.gameObject); Walk = null; } if (Land) { Destroy(Land.gameObject); Land = null; } Files.Forget(k => k.StartsWith("tex/") || k.StartsWith("art/")); }

        // ---- pictures and films for checking: place:s=20,yaw=10,t=0; ...   or  place:film=0-120
        IEnumerator Shots(string what, string dir)
        {
            Directory.CreateDirectory(dir); int w = 1280, h = 720; var size = Environment.GetEnvironmentVariable("SIZE"); if (!string.IsNullOrEmpty(size)) { var z = size.Split('x'); w = int.Parse(z[0]); h = int.Parse(z[1]); } var rt = new RenderTexture(w, h, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB) { antiAliasing = 1 }; Eye.targetTexture = rt; Glass.targetTexture = rt; var pic = new Texture2D(w, h, TextureFormat.RGB24, false); string open = null; int n = 0;
            void Take(string name, bool glass) { Eye.Render(); if (game && game.Board.Eye.enabled) { game.Board.Eye.targetTexture = rt; game.Board.Eye.Render(); game.Board.Eye.targetTexture = null; } if (glass) Glass.Render(); RenderTexture.active = rt; pic.ReadPixels(new Rect(0, 0, w, h), 0, 0); pic.Apply(); RenderTexture.active = null; File.WriteAllBytes(Path.Combine(dir, name), pic.EncodeToPNG()); }
            foreach (var job in what.Split(';'))
            {
                var j = job.Split(':'); var o = new Dictionary<string, string>(); if (j.Length > 1) foreach (var x in j[1].Split(',')) { var y = x.Split('='); o[y[0]] = y.Length > 1 ? y[1] : "1"; } float G(string k, float d) => o.TryGetValue(k, out var v) ? float.Parse(v, System.Globalization.CultureInfo.InvariantCulture) : d;
                if (j[0].StartsWith("ui-")) { yield return Show(j[0].Substring(3), o); for (int q = 0; q < 12; q++) { Tick(.05f); yield return null; } Canvas.ForceUpdateCanvases(); Take(j[0] + (n++) + ".png", true); continue; }
                float t0 = Time.realtimeSinceStartup; if (open != j[0]) { yield return Open(j[0]); open = j[0]; Debug.Log("OPEN " + j[0] + " " + (Time.realtimeSinceStartup - t0).ToString("0.0") + " s, path " + Land?.Length); } if (!Land) { Debug.LogError("NO LAND " + j[0]); continue; }
                Walk.S = G("s", 3); Walk.T = G("t", 0); Walk.CamYaw = G("yaw", 0); Walk.CamPitch = G("pitch", 0); Walk.Snap(); var tt = Land.At(Walk.S, out var tan); Walk.Yaw = Mathf.Atan2(tan.x, tan.z) * Mathf.Rad2Deg;
                if (o.TryGetValue("film", out var fr)) { int nf = int.Parse(fr); var sub = Path.Combine(dir, j[0]); Directory.CreateDirectory(sub); Walk.Auto = true; for (int q = 0; q < 14; q++) Walk.Go(1 / 24f); Walk.S = G("s", 3); Walk.Snap(); for (int q = 0; q < nf; q++) { Clock += 1 / 24f; Shader.SetGlobalFloat("_Clock", Clock); Walk.Go(1 / 24f); Take(Path.Combine(j[0], (q + 1).ToString("0000") + ".png"), false); if (q % 8 == 0) yield return null; } Walk.Auto = false; Debug.Log("FILM " + sub); continue; }
                if (o.TryGetValue("act", out var ac)) // a reel for cloth and hair: run, stop, turn round, run back; eye = the side it is seen from
                {
                    int nf = int.Parse(ac); var sub = j[0] + "_act" + G("eye", 0); Directory.CreateDirectory(Path.Combine(dir, sub)); float eyeAt = G("eye", 0); for (int q = -24; q < nf; q++) { float u = q / (float)nf; Walk.Stick = u < .40f ? Vector2.up : u < .66f ? Vector2.zero : Vector2.down; Walk.CamYaw = 0; Clock += 1 / 24f; Shader.SetGlobalFloat("_Clock", Clock); Walk.Go(1 / 24f); if (q < 0) continue; var at = Land.Point(Walk.S, Walk.T, out _, out var ahead); Eye.transform.position = at + Quaternion.Euler(0, eyeAt, 0) * -ahead * 3.1f + Vector3.up * 1.25f; Eye.transform.LookAt(at + Vector3.up * .95f); Eye.fieldOfView = 44; Take(Path.Combine(sub, (q + 1).ToString("0000") + ".png"), false); if (q % 8 == 0) yield return null; } Walk.Stick = Vector2.zero; Walk.Snap(); continue;
                }
                Walk.Stick = new Vector2(0, G("run", 0)); for (int q = 0; q < 3; q++) { Walk.Go(.001f); yield return null; } Walk.Stick = Vector2.zero;
                if (o.ContainsKey("alone")) // the place without its walker, seen from any height: a backdrop for a card
                {
                    foreach (var r in Walk.GetComponentsInChildren<Renderer>()) r.enabled = false; var at = Land.Point(Walk.S, Walk.T, out _, out var ahead); Eye.transform.position = at + Vector3.up * G("high", .6f); Eye.transform.rotation = Quaternion.LookRotation(ahead) * Quaternion.Euler(G("pitch", 0), G("yaw", 0), G("roll", 0)); Eye.fieldOfView = G("fov", 62);
                }
                Take(j[0] + "_" + (n++).ToString("00") + ".png", o.ContainsKey("glass"));
            }
            Eye.targetTexture = null; Glass.targetTexture = null; Debug.Log("SHOTS DONE");
        }
    }

    /// <summary>The places of the four lands and how each is lit.</summary>
    public static class Places
    {
        public static string Title(string n) { foreach (var p in All) if (p.Name == n) return p.Title; return n; }
        public static readonly (char Land, string Name, string Title)[] All = { ('D', "curtain", "Curtain Street"), ('D', "opera", "The opera palace"), ('D', "works", "Below the stage"), ('F', "street", "Sunrise Street"), ('F', "city", "The ring road"), ('X', "camp", "The night camp"), ('X', "lane", "Crow Lane"), ('X', "park", "Luna Park"), ('X', "gate", "Ghost Gate"), ('X', "hide", "The hideout"), ('X', "hall", "Pump hall"), ('X', "market", "Night market"), ('R', "isle", "The observatory") };
        public static char Hero(string n) { foreach (var p in All) if (p.Name == n) return p.Land; return 'X'; }
        public static Mood Mood(string n)
        {
            var m = new Mood();
            switch (n)
            {
                case "park": m.People = 1.25f; m.Rim = new Vector4(.55f, .50f, .72f, .60f); m.Bright = 1.15f; m.Far = new Vector4(60, 420, 0, .5f); m.FarCol = new Vector3(.20f, .19f, .25f); m.Gain = new Vector3(1.12f, 1.08f, 1.12f); m.Key = new Vector4(.35f, .75f, -.55f, 1); break;
                case "curtain": m.Folk = 'D'; m.Calm = new Vector2(.72f, 1.12f); m.Lift = 1.42f; m.Bright = 1.2f; m.Fill = new Vector3(.030f, .030f, .040f); m.Start = 17; m.Key = new Vector4(-.55f, .62f, -.55f, 1); m.Gain = new Vector3(1.04f, 1.02f, 1.03f); m.Sat = 1.05f; m.Vig = .22f; m.Bloom = .40f; m.Floor = .62f; m.Far = new Vector4(60, 420, 0, .35f); m.FarCol = new Vector3(.62f, .54f, .66f); break;
                case "opera": m.Folk = 'D'; m.Key = new Vector4(-.55f, .62f, -.55f, 1); m.Gain = new Vector3(1.03f, 1.02f, 1.04f); m.Sat = 1.05f; m.Vig = .25f; m.Bloom = .42f; m.Floor = .62f; break;
                case "works": m.Folk = 'D'; m.Axis = Vector3.right; m.Far = new Vector4(40, 160, .0012f, .35f); m.FarCol = new Vector3(.10f, .05f, .14f); m.Gain = new Vector3(1.08f, 1.06f, 1.07f); m.Floor = .55f; m.Vig = .35f; break;
                case "isle": m.Folk = 'R'; m.Calm = new Vector2(.5f, 1.15f); m.Key = new Vector4(-.5f, .78f, -.35f, 1); m.Bright = .52f; m.Sun = .70f; m.Lift = 1.55f; m.Fill = new Vector3(.08f, .14f, .22f); m.Gain = new Vector3(.95f, .95f, .96f); m.Sat = 1.14f; m.Vig = .15f; m.Bloom = .30f; m.Thr = 1.2f; m.Floor = .8f; break;
                case "city": m.Folk = 'F'; m.Key = new Vector4(-.75f, .5f, -.3f, 0); m.Far = new Vector4(180, 1500, 0, .86f); m.FarCol = new Vector3(.53f, .74f, .72f); m.Sun = .60f; m.Bright = .78f; m.Sat = .92f; m.Gain = new Vector3(.94f, .93f, .93f); m.Bloom = .30f; m.Thr = 1.25f; m.Vig = .20f; m.Halo = 0; m.Floor = .8f; break;
                case "street": m.Folk = 'F'; m.Calm = new Vector2(.34f, 1.35f); m.Key = new Vector4(.35f, .8f, .5f, 1); m.Far = new Vector4(90, 900, 0, .55f); m.FarCol = new Vector3(.62f, .80f, .78f); m.Gain = new Vector3(1.08f, 1.03f, 1.00f); m.Sat = 1.02f; m.Bright = 1.08f; m.Bloom = .36f; m.Vig = .18f; m.Floor = .8f; break;
                case "camp": m.Key = new Vector4(.3f, .6f, .6f, 0); m.Far = new Vector4(60, 520, .0006f, .5f); m.FarCol = new Vector3(.13f, .11f, .19f); m.Gain = new Vector3(1.12f, 1.08f, 1.12f); m.Lift = 1.5f; m.People = 1.9f; m.Rim = new Vector4(.95f, .70f, .50f, .60f); break;
                case "lane": m.Key = new Vector4(-.5f, .72f, -.48f, 0); m.Far = new Vector4(40, 260, .001f, .45f); m.FarCol = new Vector3(.12f, .09f, .17f); m.Gain = new Vector3(1.14f, 1.09f, 1.13f); m.Lift = 1.4f; m.People = 1.9f; m.Rim = new Vector4(.95f, .66f, .42f, .60f); break;
                case "gate": case "hall": case "hide": case "market": m.People = 1.45f; m.Rim = new Vector4(.80f, .58f, .48f, .62f); m.Lift = n == "hide" ? 1.6f : 1.8f; m.Far = new Vector4(20, 120, .004f, .5f); m.FarCol = new Vector3(.10f, .08f, .13f); m.Gain = new Vector3(1.12f, 1.08f, 1.12f); break;
            }
            return m;
        }
    }
}
