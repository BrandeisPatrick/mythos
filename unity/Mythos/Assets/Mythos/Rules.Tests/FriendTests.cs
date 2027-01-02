// Two people, two devices: the same duel seen from both seats. Every duel here is held twice, once by whoever begins and once by the other,
// and after each move both are laid over each other: state, events, whose turn it is and what the computer would do next.
using System;
using System.Collections.Generic;
using System.Linq;
using NUnit.Framework;

namespace Mythos.Rules.Tests
{
    public sealed class FriendTests
    {
        static readonly List<string> Decks = Book.Data.Texts("walk");

        /// Both devices. What one sends the other gets, as text and nothing else.
        sealed class Pair
        {
            public readonly Session[] Seat;
            public int Count;
            public readonly List<(int from, string move, string sum)> Sent = new List<(int, string, string)>();
            public Func<string, string> Bend = x => x; // a test may change a sum on its way

            public Pair(string first, string second, int seed)
            {
                Seat = new[] { Session.Friend(first, second, seed, true), Session.Friend(second, first, seed, false) };
                for (int i = 0; i < 2; i++)
                {
                    int from = i;
                    Seat[i].Moved += (move, sum) => { Sent.Add((from, move, sum)); Seat[1 - from].Arrive(move, Bend(sum)); };
                }
                Same("at the start");
            }

            public Session Mover => Seat[0].Human ? Seat[0] : Seat[1];
            public bool Over => Seat[0].Over && Seat[1].Over;

            /// The local player of one device moves, the other device follows.
            public void Play(Move move)
            {
                var me = Mover;
                var you = Seat[me == Seat[0] ? 1 : 0];
                var mine = me.DisplayStep(move);
                Assert.That(you.Due, Is.True);
                var theirs = you.DisplayStep(null);
                Count++;
                string where = $"{me.Decks[0]} against {me.Decks[1]}, seed {me.Seed}, move {Count} {me.Moves[me.Moves.Count - 1]}";
                Assert.That(you.Broken, Is.Null, where);
                Assert.That(Canon.Events(theirs), Is.EqualTo(Canon.Events(mine.Select(Flip).ToList())), where);
                for (int i = 0; i < mine.Count; i++)
                    Assert.That((theirs[i].FromHandIndex, theirs[i].FromHandCount, theirs[i].FromHandId, theirs[i].FromZone), Is.EqualTo((mine[i].FromHandIndex, mine[i].FromHandCount, mine[i].FromHandId, mine[i].FromZone)), where);
                Same(where);
            }

            void Same(string where)
            {
                Duel a = Seat[0].Game, b = Seat[1].Game;
                Assert.That(Canon.State(b.Mirror()), Is.EqualTo(Canon.State(a)), where);
                Assert.That(Canon.Shared(b), Is.EqualTo(a.Check()), where);
                Assert.That(Canon.Shared(a), Is.EqualTo(a.Check()), where);
                if (a.Winner == null) Assert.That(Seat[0].Human, Is.Not.EqualTo(Seat[1].Human), where + ": exactly one may move");
                else Assert.That(b.Winner, Is.EqualTo(1 - a.Winner), where);
            }
        }

        static Ev Flip(Ev e)
        {
            var f = new Ev(e.E, e.P == null ? (int?)null : 1 - e.P, e.Z)
            {
                T = e.T, Target = e.Target, Id = e.Id, By = e.By, Now = e.Now, N = e.N, At = e.At, FromZone = e.FromZone, Atk = e.Atk, Against = e.Against, Loss = e.Loss, Under = e.Under, Parts = e.Parts,
                AtList = e.AtList, May = e.May, Ids = e.Ids, Slug = e.Slug, Kind = e.Kind, Why = e.Why, From = e.From, Form = e.Form, Foe = e.Foe, Pos = e.Pos, Result = e.Result, When = e.When, Make = e.Make,
                Hidden = e.Hidden, Token = e.Token, Fuse = e.Fuse, Air = e.Air, Draft = e.Draft, Help = e.Help, Own = e.Own, Part = e.Part, Kept = e.Kept, Wind = e.Wind, Out = e.Out, Ground = e.Ground,
                Forced = e.Forced, Flipped = e.Flipped, Direct = e.Direct, Blow = e.Blow, Main = e.Main, Stay = e.Stay, Yard = e.Yard, CardStopped = e.CardStopped, Heads = e.Heads, Card = e.Card
            };
            if (e.Src != null) f.Src = new Source { P = 1 - e.Src.P, Kind = e.Src.Kind, Slug = e.Src.Slug };
            if (e.Attacker != null) f.Attacker = new Attacker { P = 1 - e.Attacker.P, Z = e.Attacker.Z, Slug = e.Attacker.Slug };
            return f;
        }

        /// Everything the local player may do now, as their screen offers it.
        static List<Move> Offers(Session s)
        {
            if (s.Game.Ask != null) return s.Answers().Select(o => o.Move).ToList();
            var own = s.Game.Side[0];
            return own.Hand.Concat(own.Field).Concat(own.Back).Concat(own.Extra).Where(c => c != null).SelectMany(s.Options).Select(o => o.Move).ToList();
        }

        static readonly Dictionary<string, int> kinds = new Dictionary<string, int>();
        static void Note(Session s, Move m)
        {
            string name = m.A == "answer" ? "answer " + s.Game.Ask.When + (m.Z == null && m.Id == null ? " pass" : "") : m.A == "summon" && m.Hidden ? "summon hidden" : m.A;
            kinds[name] = kinds.TryGetValue(name, out int n) ? n + 1 : 1;
        }

        [Test(Description = "every deck against every deck, the computer in both seats: the two devices never differ, and both call the same winner")]
        public void The_computer_plays_both_seats()
        {
            int duels = 0, steps = 0, first = 0;
            foreach (var a in Decks)
                foreach (var b in Decks)
                {
                    var p = new Pair(a, b, 7000 + duels * 31);
                    for (int i = 0; i < 900 && !p.Over; i++)
                    {
                        var s = p.Mover;
                        string before = Canon.State(s.Game);
                        var move = s.Advice();
                        Assert.That(Canon.State(s.Game), Is.EqualTo(before), "to ask for advice changes nothing");
                        Note(s, move);
                        p.Play(move);
                    }
                    Assert.That(p.Over, Is.True, $"{a} against {b} ends");
                    Assert.That(p.Seat[1].Moves, Is.EqualTo(p.Seat[0].Moves));
                    duels++; steps += p.Count; first += p.Seat[0].Game.Winner == 0 ? 1 : 0;
                }
            TestContext.WriteLine($"{duels} duels, {steps} moves, whoever began won {first}: " + string.Join(", ", kinds.OrderBy(x => x.Key).Select(x => x.Key + " " + x.Value)));
            Assert.That(duels, Is.EqualTo(23 * 23));
        }

        [Test(Description = "people do odd things: any move the screen offers, and every answer")]
        public void Any_offered_move_is_the_same_on_both_devices()
        {
            var rng = new Random(5);
            int duels = 0, steps = 0, ended = 0;
            kinds.Clear();
            for (int round = 0; round < 20; round++)
                foreach (var a in Decks)
                {
                    var b = Decks[rng.Next(Decks.Count)];
                    var p = new Pair(a, b, rng.Next(1, int.MaxValue));
                    for (int i = 0; i < 260 && !p.Over; i++)
                    {
                        var s = p.Mover;
                        var offers = Offers(s);
                        Move move = offers.Count == 0 || s.Game.Ask == null && rng.Next(7) == 0 ? new Move { A = "finish" } : offers[rng.Next(offers.Count)];
                        int over = s.Game.Side[0].Hand.Count - Rule.Most;
                        if (move.A == "finish" && over > 0 && rng.Next(2) == 0) move.Ids = s.Game.Side[0].Hand.OrderBy(_ => rng.Next()).Take(over).Select(c => c.Id).ToList();
                        Note(s, move);
                        p.Play(move);
                    }
                    duels++; steps += p.Count; ended += p.Over ? 1 : 0;
                }
            TestContext.WriteLine($"{duels} duels, {steps} moves, {ended} of them to the end: " + string.Join(", ", kinds.OrderBy(x => x.Key).Select(x => x.Key + " " + x.Value)));
            foreach (string kind in new[] { "summon", "summon hidden", "set", "play", "attack", "turn", "power", "call", "split", "wind", "dock", "finish", "answer attack", "answer spell", "answer summon", "answer pick", "answer draft", "answer open", "answer fall", "answer set" })
                Assert.That(kinds.Keys.Any(k => k == kind), Is.True, $"no duel had a \"{kind}\"");
        }

        [Test(Description = "whoever begins sees the duel that the rules deal to two people; the other one sees it from across the table")]
        public void The_first_seat_is_the_plain_duel()
        {
            foreach (var deck in Decks)
            {
                var s = Session.Friend(deck, "Kitchen", 99, true);
                var all = Book.Monsters.Where(m => !m.Old).ToList();
                var d = new Duel(all, Deck.Build(all.FindAll(c => c.Deck == deck), deck), Deck.Build(all.FindAll(c => c.Deck == "Kitchen"), "Kitchen"), 99, new[] { deck, "Kitchen" }) { Choice = true };
                d.Minds[0] = d.Minds[1] = Mindset.Ask;
                d.Begin();
                Assert.That(s.Game.Check(), Is.EqualTo(d.Check()));
                var other = Session.Friend("Kitchen", deck, 99, false);
                Assert.That(other.Game.Side[0].Hand.Count, Is.EqualTo(Rule.Hand + Rule.Second), "whoever goes second holds one more");
                Assert.That(other.Human, Is.False);
                Assert.That(other.Game.Side[0].Hand.Select(c => c.Id), Is.EqualTo(s.Game.Side[1].Hand.Select(c => c.Id)));
            }
        }

        [Test(Description = "riders and swallowed sharks of both sides come down in one moment: the one who began is first on both devices")]
        public void What_lands_on_both_sides_lands_in_the_same_order()
        {
            foreach (int mover in new[] { 0, 1 })
            {
                var seats = new[] { Session.Friend("Fish", "Dragon", 12, true), Session.Friend("Dragon", "Fish", 12, false) };
                var told = new List<string>();
                for (int i = 0; i < 2; i++)
                {
                    var d = seats[i].Game;
                    d.Player = i == 0 ? mover : 1 - mover;
                    Side fish = d.Side[i], dragon = d.Side[1 - i];
                    Assert.That(fish.Style, Is.EqualTo("Fish"));
                    fish.Thrown = new List<Thrown> { new Thrown { Slug = "serrath", Z = 1, C = new Card { Id = 901, Slug = "serrath", Type = "monster" } }, new Thrown { Slug = "malleor", Z = 2, C = new Card { Id = 902, Slug = "malleor", Type = "monster" } } };
                    dragon.Thrown = new List<Thrown> { new Thrown { Slug = Book.Needs.Values.First()[0], Z = 3 }, new Thrown { Slug = "serrath", Z = 0, C = new Card { Id = 903, Slug = "serrath", Type = "monster" } } };
                    var events = d.Land();
                    Assert.That(events.Select(e => e.P).Distinct().Count(), Is.EqualTo(2), "both sides had somebody in the air");
                    told.Add(Canon.Events(i == 0 ? events : events.Select(Flip).ToList()) + Canon.Shared(d));
                }
                Assert.That(told[1], Is.EqualTo(told[0]));
            }
        }

        static Pair Begun(int moves = 6)
        {
            var p = new Pair("Dragon", "Bird", 4711);
            for (int i = 0; i < moves; i++) p.Play(p.Mover.Advice());
            return p;
        }

        [Test]
        public void A_different_table_ends_the_duel_with_a_sentence()
        {
            var p = Begun();
            p.Bend = _ => "00000000";
            var me = p.Mover;
            var you = p.Seat[me == p.Seat[0] ? 1 : 0];
            me.Step(me.Advice());
            you.DisplayStep(null);
            Assert.That(you.Broken, Is.EqualTo(Session.Apart));
            Assert.That(you.Over, Is.True);
            Assert.That(you.Game.Winner, Is.Null);
            Assert.Throws<Mythos.Rules.Refused>(() => you.Step());
        }

        [TestCase("{\"a\":\"attack\",\"z\":9}")]
        [TestCase("{\"a\":\"attack\",\"z\":-1}")]
        [TestCase("{\"a\":\"attack\",\"z\":1.5}")]
        [TestCase("{\"a\":\"attack\",\"z\":\"1\"}")]
        [TestCase("{\"a\":\"finish\",\"p\":0}")]
        [TestCase("{\"a\":\"finish\",\"what\":1}")]
        [TestCase("{\"a\":\"finish\",\"ids\":[1,1]}")]
        [TestCase("{\"a\":\"summon\",\"id\":1,\"tributes\":[1,1]}")]
        [TestCase("{\"a\":\"summon\",\"id\":1,\"tributes\":[7]}")]
        [TestCase("{\"a\":\"power\",\"z\":1,\"at\":12}")]
        [TestCase("{\"a\":\"nothing\"}")]
        [TestCase("{\"z\":1}")]
        [TestCase("[1]")]
        [TestCase("")]
        [TestCase("{")]
        [TestCase(null)]
        public void Nonsense_from_the_line_ends_the_duel_and_throws_nothing(string text)
        {
            var p = Begun();
            var you = p.Seat[0].Human ? p.Seat[1] : p.Seat[0];
            string before = Canon.State(you.Game);
            you.Arrive(text, "x");
            Assert.That(you.DisplayStep(null), Is.Empty);
            Assert.That(you.Broken, Is.EqualTo(Session.Apart));
            Assert.That(Canon.State(you.Game), Is.EqualTo(before));
        }

        [Test]
        public void Nobody_moves_for_the_other()
        {
            var p = Begun();
            var me = p.Mover;
            var you = p.Seat[me == p.Seat[0] ? 1 : 0];
            var move = me.Advice();
            Assert.Throws<Mythos.Rules.Refused>(() => you.Step(new Move { A = "finish" }), "not my turn");
            Assert.Throws<Mythos.Rules.Refused>(() => you.Step(), "nothing came yet");
            Assert.That(you.Advice(), Is.Null);
            Assert.That(you.Due, Is.False);
            me.Arrive("{\"a\":\"finish\"}", me.Game.Check()); // the friend moves although it is not their turn
            me.Step();
            Assert.That(me.Broken, Is.EqualTo(Session.Apart));
            Assert.Throws<Mythos.Rules.Refused>(() => me.Step(move));
        }

        [Test]
        public void Giving_up_has_one_winner_on_both_devices_at_any_moment()
        {
            for (int moves = 0; moves < 40; moves++)
                for (int who = 0; who < 2; who++)
                {
                    var p = Begun(moves);
                    if (p.Over) continue;
                    p.Seat[who].Conclude("yield"); p.Seat[1 - who].Conclude("resign");
                    foreach (var s in p.Seat)
                    {
                        Assert.That(s.Due, Is.True);
                        var events = s.DisplayStep(null);
                        Assert.That(events.Single().E, Is.EqualTo("win"));
                        s.Conclude("resign");
                        Assert.That(s.Due, Is.False, "it is over once");
                    }
                    Assert.That(p.Seat[who].Game.Winner, Is.EqualTo(1));
                    Assert.That(p.Seat[1 - who].Game.Winner, Is.EqualTo(0));
                    Assert.That(p.Seat[0].Moves, Is.EqualTo(p.Seat[1].Moves));
                    Assert.That(Canon.Shared(p.Seat[0].Game), Is.EqualTo(Canon.Shared(p.Seat[1].Game)));
                }
        }

        [Test]
        public void An_end_from_outside_waits_for_what_was_played_before_it()
        {
            var p = Begun();
            var me = p.Mover;
            var you = p.Seat[me == p.Seat[0] ? 1 : 0];
            me.Step(me.Advice());
            you.Conclude("left");
            Assert.That(you.DisplayStep(null).Any(e => e.E == "win"), Is.False, "first the move");
            Assert.That(you.Due, Is.True);
            Assert.That(you.DisplayStep(null).Single().Why, Is.EqualTo("left"));
            Assert.That(you.Game.Winner, Is.EqualTo(0));
            var q = Begun();
            q.Seat[0].Conclude("The line is gone.");
            Assert.That(q.Seat[0].DisplayStep(null), Is.Empty);
            Assert.That(q.Seat[0].Broken, Is.EqualTo("The line is gone."));
            Assert.That(q.Seat[0].Game.Winner, Is.Null);
        }
    }
}
