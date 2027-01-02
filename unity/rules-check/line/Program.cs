// Real sockets, the real relay program, two players in one process, each played by the computer.
using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.Linq;
using System.Net.Http;
using System.Threading;
using Mythos.Prototype;
using Mythos.Rules;

static class Program
{
    static readonly HttpClient Web = new HttpClient();
    static readonly Stopwatch Clock = Stopwatch.StartNew();
    static string port;
    static int failed;

    /// One device: the room, and a player who takes what is due and makes the computer's move.
    sealed class Player
    {
        public readonly Room Room;
        public Session Duel;
        public int Duels;
        public bool Plays = true;
        /// The last line, to break it.
        public Wire Wire;
        /// Asleep: nothing of the game runs, as on a phone in a pocket.
        public bool Asleep;
        public readonly List<string> Logs = new List<string>();

        public Player(string code, string deck, string to = null)
        {
            Room = new Room(() => Wire = new Wire(to ?? "ws://127.0.0.1:" + port + "/room"), code, deck, Clock.Elapsed.TotalSeconds);
            Room.Talk.Ready += d => { Duel = d; Duels++; };
        }
        public void Turn()
        {
            if (Asleep) return;
            Room.Tick(Clock.Elapsed.TotalSeconds);
            if (Duel == null || !Plays) return;
            if (Duel.Due) Duel.Step();
            else if (!Duel.Over && Duel.Human && !Duel.Yielding) Duel.Step(Duel.Advice());
        }
        public string End => Duel.Broken ?? (Duel.Game.Winner == 0 ? "won" : Duel.Game.Winner == 1 ? "lost" : "runs");
    }

    static bool Until(Func<bool> done, double seconds, params Player[] all)
    {
        double end = Clock.Elapsed.TotalSeconds + seconds;
        while (Clock.Elapsed.TotalSeconds < end)
        {
            foreach (var p in all) p.Turn();
            if (done()) return true;
            Thread.Sleep(1);
        }
        return false;
    }
    static void Check(string what, bool good, string more = "")
    {
        if (!good) failed++;
        Console.WriteLine((good ? "ok    " : "FAIL  ") + what + (more == "" ? "" : "   " + more) + "   at " + Clock.Elapsed.TotalSeconds.ToString("0.0") + " s");
    }
    static (Player, Player) Pair(string a, string b)
    {
        var host = new Player(null, a);
        Until(() => host.Room.Seated, 5, host);
        var guest = new Player(host.Room.Code, b);
        Until(() => host.Duel != null && guest.Duel != null, 5, host, guest);
        return (host, guest);
    }
    static bool Same(Player a, Player b) => a.Duel.Moves.SequenceEqual(b.Duel.Moves) && Canon.Shared(a.Duel.Game) == Canon.Shared(b.Duel.Game);
    static void Break(Player p, int seat, double seconds) => Web.GetStringAsync($"http://127.0.0.1:{port}/test/cut?code={p.Room.Code}&seat={seat}&for={seconds}").Wait();
    static int Rooms() => System.Text.RegularExpressions.Regex.Matches(Web.GetStringAsync($"http://127.0.0.1:{port}/test/rooms").Result, "\"code\"").Count;

    static int Main(string[] args)
    {
        port = args[0];
        string data = AppContext.BaseDirectory;
        while (!File.Exists(Path.Combine(data, "Mythos/Assets/Mythos/Resources/mythos-data.json"))) data = Path.GetDirectoryName(data);
        Book.Load(File.ReadAllText(Path.Combine(data, "Mythos/Assets/Mythos/Resources/mythos-data.json")));
        var decks = Book.Data.Texts("walk").ToList();

        // 1. whole duels, each followed by a rematch
        int moves = 0, same = 0, full = 20;
        for (int i = 0; i < full; i++)
        {
            var (a, b) = Pair(decks[i % decks.Count], decks[(i * 7 + 3) % decks.Count]);
            bool over = Until(() => a.Duel.Over && b.Duel.Over, 60, a, b);
            bool first = over && Same(a, b) && a.Duel.Game.Winner == 1 - b.Duel.Game.Winner;
            moves += a.Duel.Moves.Count;
            a.Room.Talk.Again();
            Until(() => b.Room.Talk.Asked, 5, a, b);
            b.Room.Talk.Again();
            over = Until(() => a.Duels == 2 && b.Duels == 2 && a.Duel.Over && b.Duel.Over, 60, a, b);
            if (first && over && Same(a, b) && a.Duel.Game.Winner == 1 - b.Duel.Game.Winner) same++;
            moves += a.Duel.Moves.Count;
            a.Room.Leave();
            Until(() => b.Room.Why != null, 5, b);
            if (b.Room.Why != "Your friend has left.") Check("the other one hears that the friend has left", false, b.Room.Why);
        }
        Check($"{full} duels and {full} rematches end alike on both sides", same == full, same + ", " + moves + " moves");

        // 2. wrong codes and a third player
        {
            var lone = new Player("ACDEF", decks[0]);
            Until(() => lone.Room.Why != null, 5, lone);
            Check("a wrong code", lone.Room.Why == Room.Unknown, lone.Room.Why);
            var (a, b) = Pair(decks[0], decks[1]);
            var third = new Player(a.Room.Code, decks[2]);
            a.Plays = b.Plays = false;
            Until(() => third.Room.Why != null, 5, a, b, third);
            Check("a third player", third.Room.Why == Room.Full && a.Room.Why == null && b.Room.Why == null, third.Room.Why);
            a.Plays = b.Plays = true;
            Until(() => a.Duel.Over && b.Duel.Over, 60, a, b);
            Check("the two play on", Same(a, b) && a.Duel.Game.Winner != null);
            a.Room.Leave(); b.Room.Leave();
        }

        // 3. lines that break in the middle and come back
        {
            int good = 0, cuts = 0, n = 6;
            for (int i = 0; i < n; i++)
            {
                var (a, b) = Pair(decks[(i * 5 + 1) % decks.Count], decks[(i * 3 + 2) % decks.Count]);
                int next = 8;
                bool over = Until(() =>
                {
                    if (a.Duel.Moves.Count >= next && !a.Duel.Over) { Break(a, cuts++ % 2, .2); next = a.Duel.Moves.Count + 12; }
                    return a.Duel.Over && b.Duel.Over;
                }, 120, a, b);
                if (over && Same(a, b) && a.Duel.Game.Winner != null) good++; else Console.WriteLine("      " + a.End + " / " + b.End + ", " + a.Room.Why + " / " + b.Room.Why);
                a.Room.Leave(); b.Room.Leave();
            }
            Check($"{n} duels with broken lines end alike", good == n, cuts + " cuts");
        }

        // 4. giving up, leaving, going away in the middle
        {
            var (a, b) = Pair(decks[3], decks[4]);
            Until(() => a.Duel.Moves.Count > 5, 20, a, b);
            a.Room.Talk.GiveUp();
            Until(() => a.Duel.Over && b.Duel.Over, 10, a, b);
            Check("giving up", a.End == "lost" && b.End == "won" && Same(a, b) && b.Room.Why == null);
            b.Room.Talk.Again();
            Until(() => a.Room.Talk.Asked, 5, a, b);
            a.Room.Talk.Again();
            Until(() => a.Duels == 2 && b.Duels == 2 && a.Duel.Moves.Count > 5, 20, a, b);
            b.Room.Leave();
            Until(() => a.Duel.Over, 10, a);
            Check("a rematch after it, and leaving in the middle", a.End == "won" && a.Room.Why != null, a.Room.Why);
            Until(() => Rooms() == 0, 5, a);
            Check("no room is left over", Rooms() == 0);
        }

        // 5. a minute of silence: one device sleeps, the other one wins; and what the sleeper hears afterwards
        {
            var (a, b) = Pair(decks[5], decks[6]);
            Until(() => a.Duel.Moves.Count > 5, 20, a, b);
            b.Asleep = true;
            bool told = Until(() => a.Room.Talk.Left != null, 20, a);
            Check("the friend's silence is noticed", told, a.Room.Talk.Left?.ToString("0") + " s left");
            Until(() => a.Room.Talk.Left < 35, 40, a);
            b.Asleep = false;
            bool back = Until(() => a.Room.Talk.Left == null, 20, a, b);
            Check("back in time, the duel goes on", back && a.Duel.Broken == null && !a.Duel.Over);
            int at = a.Duel.Moves.Count;
            Until(() => a.Duel.Over || a.Duel.Moves.Count > at + 3, 20, a, b);
            Check("and both see the same", Same(a, b) || Until(() => Same(a, b), 5, a, b));
            if (!a.Duel.Over)
            {
                b.Asleep = true;
                Until(() => a.Duel.Over, 90, a);
                Check("away for a minute: the friend wins", a.End == "won" && a.Room.Why == "Your friend did not come back within a minute.", a.Room.Why);
                b.Asleep = false;
                b.Plays = false;
                Until(() => b.Room.Why != null, 20, b);
                b.Plays = true;
                Until(() => b.Duel.Over, 5, b);
                Check("and the sleeper does not", b.Duel.Over && b.Duel.Game.Winner != 0, b.Room.Why);
            }
        }

        // 6. nobody answers at the address
        {
            var lone = new Player(null, decks[0], "ws://127.0.0.1:9/room");
            Until(() => lone.Room.Why != null, 30, lone);
            Check("no relay", lone.Room.Why == Room.Nowhere, lone.Room.Why);
        }
        Console.WriteLine(failed == 0 ? "ALL GOOD" : failed + " FAILED");
        return failed == 0 ? 0 : 1;
    }
}
