using System;
using Mythos.Rules;

namespace Mythos.Prototype
{
    /// <summary>A line to the relay. Everything is asked for, nothing calls back, so all of it happens on the thread of the game.</summary>
    public interface IWire
    {
        bool Open { get; }
        /// <summary>It has ended, or never came about.</summary>
        bool Dead { get; }
        void Send(string text);
        /// <summary>The next text that came, or null.</summary>
        string Read();
        /// <summary>Sends what is still waiting, then hangs up.</summary>
        void Close();
    }

    /// <summary>
    /// One room at the relay, from the call to the last word: opens the line, keeps it alive, makes it again when it breaks, and gives the conversation (<see cref="Talk"/>) what
    /// belongs to it. The words of the relay stand in server/room/hall.js. No Unity in here, so that the tests can run it without a player.
    /// </summary>
    public sealed class Room
    {
        public const double Beat = 4, Silence = 10, Reach = 10, Again = 1.5;
        /// <summary>So long the own line may be broken: a minute in a duel. Before it, ten, because whoever sends the code from a phone leaves the game to do so.</summary>
        double Patience => Talk.Begun ? Talk.Patience : 600;

        public readonly Talk Talk;
        public readonly bool Host;
        public string Code { get; private set; }
        /// <summary>The relay has given this player a seat at least once.</summary>
        public bool Seated { get; private set; }
        /// <summary>The other one is in the room just now.</summary>
        public bool Here { get; private set; }
        /// <summary>The line of this device is broken and is being made again.</summary>
        public bool Broken => Seated && !inside && Why == null;
        /// <summary>It is over: one sentence for the player. Null while it goes on.</summary>
        public string Why { get; private set; }

        readonly Func<IWire> dial;
        readonly string key = Talk.Dice();
        IWire wire;
        bool greeted, inside;
        double now, began, opened, lastHeard, lastBeat, next;

        /// <param name="dial">Opens a new line to the relay.</param>
        /// <param name="code">Of the room to enter; null opens a new one.</param>
        public Room(Func<IWire> dial, string code, string deck, double time)
        {
            this.dial = dial;
            Host = code == null;
            Code = code;
            now = began = lastHeard = time;
            Talk = new Talk(Host, deck, text => { if (inside && wire != null) wire.Send(">" + text); });
            Talk.Unfit += () => Tell("{\"k\":\"out\"}");
        }

        /// <summary>Every frame. time: seconds from any clock that also goes on while the device sleeps.</summary>
        public void Tick(double time)
        {
            if (Why != null) return;
            now = time;
            if (wire == null) { if (now >= next) { wire = dial(); opened = now; greeted = false; } }
            else
            {
                if (wire.Open && !greeted)
                {
                    greeted = true;
                    lastBeat = now;
                    wire.Send(Host ? Code == null ? $"{{\"k\":\"host\",\"key\":\"{key}\"}}" : $"{{\"k\":\"host\",\"key\":\"{key}\",\"code\":\"{Code}\"}}" : $"{{\"k\":\"join\",\"key\":\"{key}\",\"code\":\"{Code}\"}}");
                }
                for (string text; wire != null && Why == null && (text = wire.Read()) != null;) { lastHeard = now; Hear(text); }
                if (Why != null) return;
                if (wire != null)
                {
                    if (inside && now - lastBeat >= Beat) { lastBeat = now; wire.Send("?"); }
                    if (wire.Dead || (inside ? now - lastHeard > Silence : now - opened > Reach)) Cut();
                }
            }
            if (Broken && now - lastHeard > Patience)
            {
                if (Talk.Begun) Talk.Lose(); // whoever has been away for a minute has nothing to come back to: the friend was told the same
                else End(Lost);
            }
            else if (!Seated && now - began > 2 * Reach) End(Nowhere);
            Talk.Tick(now);
            Talk.Check();
            if (Talk.Why != null) End(Say(Talk.Why), Talk.Why is "late" or "cut" ? null : Talk.Why);
        }

        /// <summary>The local player goes, for good.</summary>
        public void Leave()
        {
            if (Talk.Begun && !Talk.Match.Over) Talk.GiveUp(); // the friend hears it in its place among the moves
            End("You have left the room.", "left");
        }

        void Cut()
        {
            wire?.Close();
            wire = null;
            next = now + Again;
            if (inside) Talk.Alone();
            inside = false;
        }

        void Tell(string text) { if (inside) wire?.Send(text); }

        /// <param name="word">What the other side hears, if the relay should tell it.</param>
        void End(string why, string word = null)
        {
            if (Why != null) return;
            if (word != null) Tell($"{{\"k\":\"leave\",\"why\":\"{word}\"}}");
            Why = why;
            inside = false;
            wire?.Close();
            wire = null;
        }

        void Hear(string text)
        {
            if (text == "!") return;
            if (text.Length > 0 && text[0] == '>') { if (inside) Talk.Hear(text.Substring(1)); return; }
            JsonMap m;
            try { m = Rules.Json.Read(text) as JsonMap; } // the prototype has a Json of its own
            catch (Exception) { m = null; }
            switch (m?.Text("k"))
            {
                case "in":
                    Code = m.Text("code");
                    Seated = inside = true;
                    Here = m.Yes("here");
                    if (Here) Talk.Meet(); else Talk.Part();
                    break;
                case "here": Here = true; Talk.Meet(); break;
                case "gone": Here = false; Talk.Part(); break;
                case "left": Here = false; Talk.Leave(m.Text("why")); break;
                case "no": No(m.Text("why")); break;
            }
        }

        void No(string why)
        {
            if (!Seated || !Talk.Begun)
                End(why switch { "unknown" => Seated ? Say("left") : Unknown, "full" => Full, "slow" => Slow, "busy" => Busy, "quiet" => Closed, "odd" or "taken" => Strange, _ => Say("left") });
            else if (why is "unknown" or "busy" or "slow") Cut(); // the relay has started anew, or is full just now: the host makes the room again, so try until the minute is over
            else Talk.Leave(why is "full" or "taken" ? "left" : why);
        }

        public const string Unknown = "No room has this code. Check the five letters with your friend.";
        public const string Full = "This room already has two players.";
        public const string Slow = "Too many wrong codes. Try again in ten minutes.";
        public const string Busy = "All rooms are taken just now. Try again later.";
        public const string Nowhere = "The meeting point cannot be reached. Check your internet connection and try again.";
        public const string Lost = "The connection did not come back. Open a new room.";
        public const string Closed = "Nobody came for ten minutes, so the room was closed. Open a new one.";
        public const string Strange = "The two games do not understand each other. Update both and try again.";

        static string Say(string why) => why switch
        {
            "gone" => "Your friend did not come back within a minute.",
            "late" => "You were away for more than a minute, so the duel went to your friend.",
            "cut" => Talk.Cut,
            "version" => "Your friend has another version of the game. Update it on both devices.",
            "odd" => Session.Apart,
            "quiet" => Talk.Quiet,
            _ => "Your friend has left."
        };

        /// <summary>The code in what somebody typed or pasted, or a sentence about what is wrong with it. O and 0 are in no code, so they were a Q.</summary>
        public static (string code, string why) Clean(string typed)
        {
            const string letters = "ACDEFGHJKMNPQRTUWXY34679";
            var text = new System.Text.StringBuilder();
            foreach (char c in (typed ?? "").ToUpperInvariant())
                if (c >= 'A' && c <= 'Z' || c >= '0' && c <= '9') text.Append(c is 'O' or '0' ? 'Q' : c);
            string code = text.ToString();
            if (code.Length != 5) return (null, "A code has five letters and digits.");
            foreach (char c in code) if (letters.IndexOf(c) < 0) return (null, "No code has \"" + c + "\" in it.");
            return (code, null);
        }
    }
}
