// A duel between two people on two devices. Each device plays the whole duel from the same seed and the same moves; the local player is side 0 on both.
// So one device holds the mirror of the other: same cards, same numbers, same throws, the sides swapped. Every move travels as MoveText with a short sum
// of the state after it. The sum is taken as the one who began sees the table, so both devices write the same one; if it differs, the duel ends with a sentence.
using System;
using System.Collections.Generic;
using System.Linq;

namespace Mythos.Rules
{
    public sealed partial class Session
    {
        /// The other side is a person on another device.
        public readonly bool Friendly;
        /// Why the duel ended without a winner: one sentence for the player, or null.
        public string Broken { get; private set; }
        public bool Over => Game.Winner.HasValue || Broken != null;
        /// Everything that was played, the same on both devices.
        public IReadOnlyList<string> Moves => moves;
        /// Called after each move of the local player, with what the friend's device needs: the move and the sum after it.
        public event Action<string, string> Moved;

        sealed class Item { public string Move, Sum, End; }
        readonly Queue<Item> arrived = new Queue<Item>();

        /// first: the local player is dealt first and begins. The friend's device opens the same seed with the decks swapped and the other value.
        public static Session Friend(string mine, string theirs, int seed, bool first) => new Session(mine, theirs, seed, first);

        Session(string mine, string theirs, int seed, bool first)
        {
            Friendly = true;
            Decks = new[] { mine, theirs };
            Seed = seed;
            var all = Book.Monsters.Where(m => !m.Old).ToList();
            Game = new Heard(all, Pack(all, mine), Pack(all, theirs), seed, Decks, first ? 0 : 1) { Choice = true };
            Game.Minds[0] = Game.Minds[1] = Mindset.Ask; // both are asked, so that no device decides for the other
            Game.Begin();
        }

        // ---- what comes from the other device
        /// Does something wait that Step() without a move can take now?
        public bool Due => !Over && arrived.Count > 0;

        /// A move of the friend's and the sum that their device has after it. It waits until the table has shown what came before.
        public void Arrive(string move, string sum) { if (!Over) arrived.Enqueue(new Item { Move = move, Sum = sum }); }

        /// The duel ends from outside: "resign" the friend gives up, "left" they left, "gone" they did not come back in time, "yield" the local player gives up,
        /// "late" the local player was away too long. Any other word is a whole sentence, and nobody wins.
        /// A duel that has found its end on the table keeps that end.
        public void Conclude(string how)
        {
            if (!Over && arrived.All(x => x.End == null)) arrived.Enqueue(new Item { End = how });
        }

        /// The local player has said that they give up: they make no more moves, and the end comes as soon as the friend has heard it.
        public bool Yielding;

        List<Ev> FriendStep(Move move)
        {
            if (Over || (move != null && (!Human || Yielding || arrived.Any(x => x.End != null)))) throw new Refused("Wait for your turn.");
            if (move != null)
            {
                move.P = null; // on the other device the same player has the other number
                var events = Game.Do(move);
                moves.Add(MoveText.Write(move));
                Moved?.Invoke(moves[moves.Count - 1], Canon.Shared(Game));
                return events;
            }
            if (arrived.Count == 0) throw new Refused("Wait for your friend.");
            var item = arrived.Dequeue();
            if (item.End != null)
            {
                int? winner = item.End switch { "resign" => 0, "left" => 0, "gone" => 0, "yield" => 1, "late" => 1, _ => (int?)null };
                if (winner == null) { Broken = item.End; return new List<Ev>(); }
                moves.Add("end " + (Game.First == winner ? 0 : 1)); // who has won, counted from the one who began: the same word on both devices
                return Game.End(winner.Value, item.End);
            }
            try
            {
                if (Human) throw new Refused("It is not their turn.");
                var events = Game.Do(Clean(item.Move));
                moves.Add(item.Move);
                if (Canon.Shared(Game) != item.Sum) Broken = Apart;
                return events;
            }
            catch (Exception) // not a move of this duel: the other device sees another table, or is not this game
            {
                Broken = Apart;
                return new List<Ev>();
            }
        }

        public const string Apart = "The two devices no longer show the same duel. It ends here without a winner.";

        /// What comes next is the end of the duel, not a move.
        bool Ending => !Over && arrived.Count > 0 && arrived.Peek().End != null;
        /// The next move that came, for the annotations of DisplayStep.
        Move Coming()
        {
            if (arrived.Count == 0 || arrived.Peek().Move == null) return null;
            try { return Clean(arrived.Peek().Move); } catch (Exception) { return null; }
        }

        /// A move from a stranger: only what a move may hold, every number in its range, nothing twice. The rules check the rest.
        public static Move Clean(string text)
        {
            if (text == null || text.Length > 600) throw new FormatException("Too long for a move.");
            var map = Json.Read(text) as JsonMap ?? throw new FormatException("Not a move.");
            foreach (var name in map.Names)
            {
                bool fits = map[name] switch
                {
                    double n => Whole(n), bool _ => name == "hidden", string _ => name == "a",
                    List<object> l => name is "ids" or "tributes" && l.Count <= 40 && l.All(x => x is double n && Whole(n)) && l.Distinct().Count() == l.Count,
                    _ => false
                };
                if (!fits) throw new FormatException("Not a move.");
            }
            var m = MoveText.ReadMove(map);
            bool Zone(int? z) => z == null || z < Rule.Zones;
            if (m.P != null || m.A == null || !Zone(m.Z) || !Zone(m.T) || !Zone(m.To) || !Zone(m.Rear) || m.At >= 2 * Rule.Zones ||
                (m.Tributes != null && !m.Tributes.All(z => Zone(z)))) throw new FormatException("Not a move.");
            return m;
        }
        static bool Whole(double n) => n >= 0 && n <= 99999 && n == Math.Floor(n);

        // ---- the computer in the place of the local player, for tests and for a duel that plays itself
        /// What the computer would do now. Nothing changes.
        public Move Advice()
        {
            if (!Human || Over) return null;
            var q = Game.Ask;
            if (q == null) return ((Heard)Game).Sent(Mind.Think(Game));
            if (q.When == "draft") return new Move { A = "answer", Id = Mind.Scout(Game, q.Ids.Select(Find).ToList()).Id };
            if (q.When == "pick") return new Move { A = "answer", Id = q.Ids[0] };
            int? z = Mind.Reply(Game, q);
            return new Move { A = "answer", Z = z != null && q.May.Contains(z.Value) ? z : null };
        }

        /// A duel that can write down a step of the computer instead of taking it.
        sealed class Heard : Duel
        {
            bool catching;
            Move caught;

            public Heard(List<Monster> cards, List<Card> a, List<Card> b, int seed, string[] styles, int first) : base(cards, a, b, seed, styles, first) { }

            /// f: what Mind.Think returned.
            public Move Sent(Func<List<Ev>> f)
            {
                if (f == null) return new Move { A = "finish" };
                caught = null;
                catching = true;
                try { f(); } finally { catching = false; }
                return caught;
            }

            bool Held(Move m)
            {
                if (catching) caught = m;
                return catching;
            }
            static List<Ev> Nothing => new List<Ev>();
            static Move Paid(Move m, List<Payer> given)
            {
                if (given == null) return m;
                m.Tributes = given.Where(x => x.Z != null).Select(x => x.Z.Value).ToList();
                m.Ids = given.Where(x => x.Z == null).Select(x => x.Id.Value).ToList();
                return m;
            }

            public override List<Ev> Do(Move m) => Held(m) ? Nothing : base.Do(m);
            public override List<Ev> Summon(int id, bool hidden = false, List<int> tributes = null, int? zone = null) =>
                Held(new Move { A = "summon", Id = id, Hidden = hidden, Tributes = tributes, To = zone }) ? Nothing : base.Summon(id, hidden, tributes, zone);
            public override List<Ev> Play(int id, int? target = null, int? at = null, int? @as = null, List<Payer> given = null) =>
                Held(Paid(new Move { A = "play", Id = id, Z = target, At = at, As = @as }, given)) ? Nothing : base.Play(id, target, at, @as, given);
            public override List<Ev> Attack(int z, int? target = null) => Held(new Move { A = "attack", Z = z, T = target }) ? Nothing : base.Attack(z, target);
            public override List<Ev> TurnTo(int z) => Held(new Move { A = "turn", Z = z }) ? Nothing : base.TurnTo(z);
            public override List<Ev> Set(int id) => Held(new Move { A = "set", Id = id }) ? Nothing : base.Set(id);
            public override List<Ev> Start(int z, int? id = null, int? give = null, int? at = null) =>
                Held(new Move { A = "power", Z = z, Id = id, At = at, Tributes = give == null ? null : new List<int> { give.Value } }) ? Nothing : base.Start(z, id, give, at);
            public override List<Ev> Dock(int id, int z) => Held(new Move { A = "dock", Id = id, Z = z }) ? Nothing : base.Dock(id, z);
            public override List<Ev> Split(int z) => Held(new Move { A = "split", Z = z }) ? Nothing : base.Split(z);
            public override List<Ev> Call(int @as, List<Payer> given = null) => Held(Paid(new Move { A = "call", As = @as }, given)) ? Nothing : base.Call(@as, given);
        }
    }
}
