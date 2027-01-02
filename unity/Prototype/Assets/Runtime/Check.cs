using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Reflection;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

namespace Mythos.Prototype
{
    /// <summary>The program plays itself, in a window: -try "tap:DUEL;wait:1;snap:a;key:down;enter;list" out_dir. A tap goes through the same rays as a finger, so a button that lies under something is found.</summary>
    public partial class Boot
    {
        public Vector2? Push; public bool Hold; // a test holds the stick, or the lands
        static readonly double[] laps = new double[3]; static long lapAt; static void Lap(int k) { long n = System.Diagnostics.Stopwatch.GetTimestamp(); if (k >= 0) laps[k] += (n - lapAt) * 1000.0 / System.Diagnostics.Stopwatch.Frequency; lapAt = n; } // what each picture costs: hero, world, people
        IEnumerator Try(string steps, string dir)
        {
            Directory.CreateDirectory(dir); var size = Environment.GetEnvironmentVariable("SIZE"); if (!string.IsNullOrEmpty(size)) { var z = size.Split('x'); Screen.SetResolution(int.Parse(z[0]), int.Parse(z[1]), false); } var kept = Kept(); StartCoroutine(Home()); while (Busy || FindObjectsByType<Touchable>().Length == 0) yield return null;
            foreach (var step in steps.Split(';'))
            {
                int c = step.IndexOf(':'); string what = (c < 0 ? step : step.Substring(0, c)).Trim(), with = c < 0 ? "" : step.Substring(c + 1); Debug.Log("TRY " + step);
                switch (what)
                {
                    case "wait": yield return new WaitForSecondsRealtime(float.Parse(with, System.Globalization.CultureInfo.InvariantCulture)); break;
                    case "ready": { float t = Time.realtimeSinceStartup; while (Busy && Time.realtimeSinceStartup - t < 40) yield return null; Debug.Log("READY after " + (Time.realtimeSinceStartup - t).ToString("0.0") + " s"); break; }
                    case "duel": { float t = Time.realtimeSinceStartup; while (!(game && game.Dueling) && Time.realtimeSinceStartup - t < 60) yield return null; Debug.Log("DUEL after " + (Time.realtimeSinceStartup - t).ToString("0.0") + " s " + (game && game.Dueling)); break; }
                    case "tap": Finger(with); yield return null; break;
                    case "key": Keys.Go(page, with == "up" ? Vector2.up : with == "down" ? Vector2.down : with == "left" ? Vector2.left : Vector2.right); yield return null; break;
                    case "enter": Keys.Enter(); yield return null; break;
                    case "esc": back?.Invoke(); yield return null; break;
                    case "call": typeof(MythosGame).GetMethod(with, BindingFlags.Instance | BindingFlags.NonPublic | BindingFlags.Public, null, Type.EmptyTypes, null).Invoke(game, null); yield return null; break;
                    case "set": { var k = with.Split('='); var f = typeof(MythosGame).GetField(k[0], BindingFlags.Instance | BindingFlags.NonPublic | BindingFlags.Public); f.SetValue(game, f.FieldType.IsEnum ? Enum.Parse(f.FieldType, k[1]) : Convert.ChangeType(k[1], f.FieldType)); yield return null; break; }
                    case "win": { var all = BindingFlags.Instance | BindingFlags.NonPublic | BindingFlags.Public; var d = (Mythos.Rules.Duel)typeof(MythosGame).GetProperty("D", all).GetValue(game); d.Winner = int.Parse(with); typeof(MythosGame).GetMethod("Ready", all).Invoke(game, null); yield return null; break; } // ends the duel at once: 0 you, 1 the other side
                    case "lesson": typeof(MythosGame).GetMethod("StartGame", BindingFlags.Instance | BindingFlags.NonPublic).Invoke(game, new object[] { false, with, null }); yield return null; break;
                    case "auto": { var all = BindingFlags.Instance | BindingFlags.NonPublic | BindingFlags.Public; var busy = typeof(MythosGame).GetField("busy", all); var act = typeof(MythosGame).GetMethod("Act", all); var m = (Mythos.Rules.Session)typeof(MythosGame).GetField("match", all).GetValue(game); for (int q = int.Parse(with); q > 0 && game.Dueling && m.Game.Winner == null;) { if (!(bool)busy.GetValue(game) && m.Human) { var go = Move(m); if (go != null) { game.StartCoroutine((IEnumerator)act.Invoke(game, new object[] { go })); q--; } } yield return new WaitForSecondsRealtime(.4f); } break; } // simple moves for the player's side: what can be played is played, then the turn ends
                    case "pick": { var all = BindingFlags.Instance | BindingFlags.NonPublic | BindingFlags.Public; var d = (Mythos.Rules.Duel)typeof(MythosGame).GetProperty("D", all).GetValue(game); var z = with.Split('.'); typeof(MythosGame).GetMethod("Select", all).Invoke(game, new object[] { z[0] == "hand" ? d.Side[0].Hand[int.Parse(z[1])] : d.Side[z[0] == "mine" ? 0 : 1].Field[int.Parse(z[1])], z[0] == "theirs" ? 1 : 0 }); yield return null; break; } // pick:hand.2, pick:mine.1, pick:theirs.0
                    case "walk": { var k = with.Split(','); Push = new Vector2(k.Length > 1 ? float.Parse(k[1]) : 0, 1); yield return new WaitForSecondsRealtime(float.Parse(k[0], System.Globalization.CultureInfo.InvariantCulture)); Push = null; if (InWorld) Debug.Log("WALKED to " + hero.P + ", " + (1 / Time.smoothDeltaTime).ToString("0") + " pictures a second"); break; } // walk:3 or walk:3,-1 (sideways as well)
                    case "site": { var q = Sites[int.Parse(with)]; var p = world.Out(q.Area, q.At) + Quaternion.Euler(0, world.TurnOf(q.Area) + q.Turn, 0) * new Vector3(0, 0, -4.5f); p.y = world.Down(p.x, p.z, p.y + 1.5f); hero.Put(p, world.TurnOf(q.Area) + q.Turn); hero.CamYaw = hero.Yaw; yield return null; break; } // beside a duel station
                    case "boot": typeof(Boot).GetMethod(with, BindingFlags.Instance | BindingFlags.NonPublic | BindingFlags.Public, null, Type.EmptyTypes, null).Invoke(this, null); yield return null; break; // boot:OpenChart
                    case "ride": { var to = world.Spots.Find(q => q.Land == with[0] && q.Kind == (with.Length > 1 ? "lift" : "sub") && (with.Length == 1 || q.At.y > 20)); Travel(to); yield return null; break; }
                    case "reach": // every place where the game sets somebody down: can one walk away from it
                    {
                        void Look(string n, Vector3 p) { var t = System.Diagnostics.Stopwatch.StartNew(); var q = world.Open(p, 3); float off = new Vector2(q.x - p.x, q.z - p.z).magnitude; Debug.Log("REACH " + n + " " + p + (off > .8f ? " moved " + off.ToString("0.0") + " m to " + q : " ok") + " " + t.ElapsedMilliseconds + " ms"); }
                        foreach (char l in "FDXR") { var b = BirthOf(l); Look("start " + l, world.Out(b.Area, b.At)); } foreach (var s in world.Spots) Look(s.Kind + " " + s.Land, Before(s)); for (int i = 0; i < Sites.Length; i++) { var q = Sites[i]; var mid = world.Out(q.Area, q.At); Look("station " + i, mid); Look("before " + i, mid + Quaternion.Euler(0, world.TurnOf(q.Area) + q.Turn, 0) * new Vector3(0, 0, -4.5f)); } yield return null; break;
                    }
                    case "road": { var ring = world.Ring; int best = 0; for (int i = 0; i < ring.Length; i++) if ((ring[i] - hero.P).sqrMagnitude < (ring[best] - hero.P).sqrMagnitude) best = i; var to = ring[(best + 3) % ring.Length] - ring[best]; hero.Put(ring[best], Mathf.Atan2(to.x, to.z) * Mathf.Rad2Deg); hero.Mount(true); hero.Auto = true; break; }
                    case "where": Debug.Log("WHERE " + hero.P + " coarse " + world.Coarse + " lands " + string.Concat(world.Areas.ConvertAll(q => q.Land.ToString())) + (hero.Rides ? " on the bike" : " on foot")); break;
                    case "drop": Hold = true; foreach (char l in with) world.Leave(l); yield return null; yield return null; System.GC.Collect(); break;
                    case "fast": { float t = Time.realtimeSinceStartup; int n0 = Time.frameCount; System.Array.Clear(laps, 0, 3); yield return new WaitForSecondsRealtime(3); int n = Mathf.Max(1, Time.frameCount - n0); Debug.Log("SPEED " + (n / (Time.realtimeSinceStartup - t)).ToString("0") + " pictures a second; of each picture, hero " + (laps[0] / n).ToString("0.0") + " world " + (laps[1] / n).ToString("0.0") + " people " + (laps[2] / n).ToString("0.0") + " ms, " + (Application.isFocused ? "in front" : "behind") + ", lands " + (world ? string.Concat(world.Areas.ConvertAll(q => q.Land + (q.Ready ? "" : "."))) : "")); break; }
                    case "list": Listed(); break;
                    case "snap": { yield return new WaitForEndOfFrame(); var s = ScreenCapture.CaptureScreenshotAsTexture(); File.WriteAllBytes(Path.Combine(dir, with + ".png"), s.EncodeToPNG()); Destroy(s); break; }
                }
            }
            Kept(kept); Debug.Log("TRY DONE");
        }
        static Mythos.Rules.Move Move(Mythos.Rules.Session m)
        {
            if (m.Game.Ask != null) { Mythos.Rules.Move last = null; foreach (var o in m.Answers()) last = o.Move; return last; }
            var cards = new List<Mythos.Rules.Card>(m.Game.Side[0].Hand); foreach (var c in m.Game.Side[0].Field) if (c != null) cards.Add(c); foreach (var c in cards) foreach (var o in m.Options(c)) if (o.Move != null && o.Move.A != "set" && o.Move.A != "turn") return o.Move;
            return new Mythos.Rules.Move { A = "finish" };
        }
        static readonly string[] own = { "deck", "rival", "versus.deck", "versus.place", "story.origin", "story.place", "story.at", "story.quarter", "quiet" };
        static Dictionary<string, object> Kept() { var k = new Dictionary<string, object>(); foreach (var n in own) k[n] = !PlayerPrefs.HasKey(n) ? null : n == "quiet" ? (object)PlayerPrefs.GetInt(n) : PlayerPrefs.GetString(n); return k; } // the player's own choices come back after a check
        static void Kept(Dictionary<string, object> k) { foreach (var x in k) if (x.Value == null) PlayerPrefs.DeleteKey(x.Key); else if (x.Value is int i) PlayerPrefs.SetInt(x.Key, i); else PlayerPrefs.SetString(x.Key, (string)x.Value); PlayerPrefs.Save(); }
        Vector2 On(RectTransform r) => RectTransformUtility.WorldToScreenPoint(Glass, r.TransformPoint(r.rect.center));
        static Touchable Top(Vector2 at, out string first) { var hits = new List<RaycastResult>(); EventSystem.current.RaycastAll(new PointerEventData(EventSystem.current) { position = at }, hits); first = hits.Count > 0 ? hits[0].gameObject.name : "nothing"; return hits.Count > 0 ? hits[0].gameObject.GetComponentInParent<Touchable>() : null; }
        void Finger(string name)
        {
            foreach (var t in FindObjectsByType<Touchable>()) if (string.Equals(t.name, name, StringComparison.OrdinalIgnoreCase) || Says(t).Equals(name, StringComparison.OrdinalIgnoreCase)) { var at = On((RectTransform)t.transform); var got = Top(at, out var first); if (got != t) { Debug.Log("COVERED " + name + " by " + first); continue; } ExecuteEvents.Execute(t.gameObject, new PointerEventData(EventSystem.current) { position = at, pressPosition = at }, ExecuteEvents.pointerClickHandler); return; } Debug.Log("MISSING button " + name);
        }
        static string Says(Touchable t) { var w = t.GetComponentInChildren<Text>(); return w ? w.text : ""; }
        void Listed() // every button of the page: can it be reached, is it big enough, does its text fit
        {
            foreach (var t in FindObjectsByType<Touchable>()) { var r = (RectTransform)t.transform; var g = t.GetComponentInParent<CanvasGroup>(); if (t.Do == null || g && !g.blocksRaycasts) continue; var c = new Vector3[4]; r.GetWorldCorners(c); var a = RectTransformUtility.WorldToScreenPoint(Glass, c[0]); var b = RectTransformUtility.WorldToScreenPoint(Glass, c[2]); var got = Top(On(r), out var first); string bad = got != t ? " COVERED by " + first : ""; if (a.x < -2 || a.y < -2 || b.x > Screen.width + 2 || b.y > Screen.height + 2) bad += " OUTSIDE"; if (Mathf.Min(b.x - a.x, b.y - a.y) * Ui.Pixel < 40) bad += " SMALL"; Debug.Log("BUTTON " + t.name + " [" + Says(t) + "] " + (b.x - a.x).ToString("0") + "x" + (b.y - a.y).ToString("0") + bad); }
            foreach (var t in FindObjectsByType<Text>()) { var r = t.rectTransform.rect; if (t.text == "" || t.horizontalOverflow == HorizontalWrapMode.Wrap && t.preferredHeight <= r.height + 2) continue; var p = On(t.rectTransform); float wide = t.preferredWidth; float left = (t.alignment == TextAnchor.MiddleCenter || t.alignment == TextAnchor.UpperCenter) ? -wide / 2 : 0; if (wide > r.width + 2) Debug.Log("TEXT wider than its box: " + t.text + " " + wide.ToString("0") + " in " + r.width.ToString("0")); }
        }
    }
}
