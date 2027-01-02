using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using Mythos.Rules;
using UnityEngine;

namespace Mythos.Prototype
{
    /// <summary>The duel against a friend on the ground of a place, and the switch -friend for a duel without any screens.</summary>
    public partial class Boot
    {
        static readonly string[] Courts = { "street", "curtain", "park", "isle" };
        static House HouseWith(string deck) => Array.Find(Houses, h => h.Decks.Contains(deck)) ?? Of('X');

        /// <summary>
        /// Puts a duel against a friend on the table. Call it for every Online.Ready, for a rematch too.
        /// done: what comes when the player goes back. The line is closed by then. Null: the start page.
        /// </summary>
        public void Friendly(Session duel, Action done = null)
        {
            if (station != null && game.Resulting) game.Play(duel, station, Online.Line); // a rematch on the same ground
            else StartCoroutine(Arrive(duel, done ?? (() => Go(() => Hero(chosen), Of(chosen)))));
        }

        IEnumerator Arrive(Session duel, Action done)
        {
            while (Busy) yield return null;
            var h = HouseWith(duel.Decks[0]); var place = Courts[duel.Seed % Courts.Length]; // the seed is the same on both devices, so both stand in the same place
            yield return Cover(h.Deep, h.Accent); Empty(); chosen = h.Id; Turn("load", () => LoadPage(h, place)); yield return Uncover(); Busy = true;
            yield return Open(place, t => { var now = page ? page.Find("line/now") : null; if (now) ((RectTransform)now).sizeDelta = new Vector2(Mathf.Clamp01(t) * 320, 6); });
            if (Land) yield return Meet(place);
            if (!rival) { Busy = false; Online.Leave(); done(); yield break; } // the place is missing: the friend hears that we left
            rivalOf = HouseWith(duel.Decks[1]); chosen = h.Id;
            yield return Cover(h.Deep, h.Accent); Turn("duel", () => { }); yield return null; yield return Uncover();
            station = new Station(this) { Done = done }; game.Play(duel, station, Online.Line); // as in the street: first the place, then the camera goes to the table
        }

        // ---- -friend host|CODE  [-deck Dragon] [-auto] [-fast] [-think 2] [-rematch] [-leave 12] [-resign 12] [-menu 4] [-out folder]
        /// <summary>
        /// A duel against a friend straight from the command line. -auto: the computer plays for this side too, and the program ends after the result.
        /// -think: so many seconds before each of its moves. -leave, -resign and -menu (opens it for a moment): after so many moves. -rematch: one more duel afterwards. -out: pictures of every new situation and the list of moves, to compare the two sides.
        /// </summary>
        IEnumerator FriendRun(List<string> a, string code)
        {
            string With(string name, string other) { int i = a.IndexOf(name); return i >= 0 && i + 1 < a.Count ? a[i + 1] : other; }
            bool auto = a.Contains("-auto"), again = a.Contains("-rematch"); string dir = With("-out", null), deck = With("-deck", "Dragon"), last = null, seen = null, scene = "calling"; int leave = int.Parse(With("-leave", "-1")), resign = int.Parse(With("-resign", "-1")), menu = int.Parse(With("-menu", "-1")), count = -1, round = 0, told = 0, shot = 0; Session duel = null; float over = -1, think = float.Parse(With("-think", "0"), System.Globalization.CultureInfo.InvariantCulture), since0 = 0;
            if (a.Contains("-fast")) Time.captureDeltaTime = .1f;
            if (dir != null) Directory.CreateDirectory(dir);
            yield return Wake();
            Online.Ready += d => { duel = d; round++; over = -1; Debug.Log("FRIEND DUEL " + round + " " + d.Decks[0] + " against " + d.Decks[1] + ", " + (d.Game.First == 0 ? "first" : "second")); Friendly(d); };
            if (code == "host") Online.Host(deck); else Online.Join(code, deck);
            while (true)
            {
                string now = Online.Now + (Online.Now == Online.State.Waiting ? " " + Online.Code : "") + (Online.Why != null ? " " + Online.Why : ""); if (now != seen) { seen = now; Debug.Log("FRIEND LINE " + now); }
                if (duel == null) { if (Online.Now == Online.State.Lost && auto) break; yield return null; continue; }
                if (auto && !game.Resulting)
                {
                    int moves = duel.Moves.Count;
                    if (leave >= 0 && moves >= leave && !duel.Over) { Debug.Log("FRIEND LEAVES"); Online.Leave(); break; }
                    if (resign >= 0 && moves >= resign && !duel.Over) { resign = -1; Online.Line.GiveUp(); }
                    if (menu >= 0 && moves >= menu) { menu = -1; var pause = typeof(MythosGame).GetField("paused", System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Instance); pause.SetValue(game, true); yield return new WaitForSecondsRealtime(.3f); if (dir != null) ScreenCapture.CaptureScreenshot(Path.Combine(dir, (shot++).ToString("00") + "-menu.png")); yield return new WaitForSecondsRealtime(1); pause.SetValue(game, false); }
                    if (moves != count || !duel.Human) { count = moves; since0 = Time.realtimeSinceStartup; }
                    if (Time.realtimeSinceStartup - since0 >= think) game.PlayAlone();
                }
                scene = game.Resulting ? "result" + (Online.Line.Open ? Online.Line.Asked ? "-asked" : Online.Line.Asking ? "-asking" : "" : "-closed") : Online.Line.Broken ? "broken" : Online.Line.Left != null ? "away" : game.News != null ? "news" : station == null ? "arriving" : duel.Human ? "mine" : duel.Game.Ask != null ? "answer" : "theirs";
                if (dir != null && scene != last && shot < 60) { last = scene; yield return new WaitForSecondsRealtime(.4f); ScreenCapture.CaptureScreenshot(Path.Combine(dir, (shot++).ToString("00") + "-" + scene + ".png")); }
                if (game.Resulting)
                {
                    if (told < round)
                    {
                        told = round; Debug.Log("FRIEND RESULT " + round + " " + (duel.Broken ?? (duel.Game.Winner == 0 ? "won" : "lost")) + ", " + duel.Moves.Count + " moves, sum " + Canon.Shared(duel.Game));
                        if (dir != null) File.WriteAllLines(Path.Combine(dir, "moves-" + round + ".txt"), duel.Moves.Append("winner " + (duel.Game.Winner == null ? "none" : duel.Game.Winner == duel.Game.First ? "first" : "second")).Append("sum " + Canon.Shared(duel.Game)));
                    }
                    if (over < 0) over = Time.realtimeSinceStartup;
                    float since = Time.realtimeSinceStartup - over;
                    if (auto && again && round == 1 && since > (code == "host" ? 2 : 4) && Online.Line.Open && !Online.Line.Asking) Online.Line.Again();
                    if (auto && (!again || round > 1 || !Online.Line.Open) && since > 4) break;
                }
                yield return null;
            }
            yield return new WaitForSecondsRealtime(1); Debug.Log("FRIEND DONE"); Application.Quit();
        }
    }
}
