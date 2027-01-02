// The conversation of two devices over a line that breaks: nothing is lost, nothing is doubled, and both tell the same end.
using System;
using System.Collections.Generic;
using System.Linq;
using NUnit.Framework;

namespace Mythos.Rules.Tests
{
    public sealed class TalkTests
    {
        /// Two conversations and the relay between them, without sockets. Cut() loses whatever is on its way.
        sealed class Two
        {
            public readonly Talk[] Seat = new Talk[2];
            public readonly List<Session>[] Duels = { new List<Session>(), new List<Session>() };
            public readonly string[] Why = new string[2];
            readonly Queue<string>[] way = { new Queue<string>(), new Queue<string>() }; // way[i]: on its way to seat i
            public bool Up;
            public double Now;
            public int Texts;
            public Func<int, string, string> Bend = (to, x) => x;

            public Two(string a = "Dragon", string b = "Bird", int dice = 0)
            {
                int n = dice * 1000;
                Func<string> draw = dice == 0 ? (Func<string>)null : () => (++n).ToString("x32");
                for (int i = 0; i < 2; i++)
                {
                    int me = i;
                    Seat[i] = new Talk(i == 0, i == 0 ? a : b, x => { if (Up) way[1 - me].Enqueue(x); }, draw);
                    Seat[i].Ready += m => Duels[me].Add(m);
                    Seat[i].Ended += why => Why[me] = why;
                }
            }
            public void Join() { Up = true; Seat[0].Meet(); Seat[1].Meet(); }
            /// alone: the seat whose own line broke; the other one hears from the relay that they are away.
            public void Cut(int alone) { Up = false; way[0].Clear(); way[1].Clear(); Seat[alone].Alone(); Seat[1 - alone].Part(); }
            public bool Deliver(int to)
            {
                if (way[to].Count == 0) return false;
                Texts++;
                Seat[to].Hear(Bend(to, way[to].Dequeue()));
                return true;
            }
            public void Settle() { while (Deliver(0) | Deliver(1)) { } }
            public void Wait(double seconds) { Now += seconds; foreach (var s in Seat) s.Tick(Now); }
            public Session this[int i] => Seat[i].Match;
            /// One step on this device: what came is shown, or the local player moves.
            public bool Act(int i)
            {
                var s = this[i];
                if (s == null || s.Over) return false;
                if (s.Due) s.DisplayStep(null); else if (s.Human && !s.Yielding) s.DisplayStep(s.Advice()); else return false;
                Seat[i].Check();
                return true;
            }
            public void Finish() { while (Act(0) | Act(1) | Deliver(0) | Deliver(1)) { } }
        }

        static Two Met(int dice = 0) { var t = new Two(dice: dice); t.Join(); t.Settle(); return t; }

        [Test]
        public void Both_begin_the_same_duel_from_a_seed_that_neither_chose()
        {
            var t = Met(3);
            Assert.That(t.Duels[0].Count, Is.EqualTo(1));
            Assert.That(t.Duels[1].Count, Is.EqualTo(1));
            Assert.That(t[0].Seed, Is.EqualTo(t[1].Seed));
            Assert.That(t[0].Decks, Is.EqualTo(new[] { "Dragon", "Bird" }));
            Assert.That(t[1].Decks, Is.EqualTo(new[] { "Bird", "Dragon" }));
            Assert.That(t[0].Human, Is.True, "whoever opened the room begins the first duel");
            Assert.That(Canon.Shared(t[0].Game), Is.EqualTo(Canon.Shared(t[1].Game)));
            Assert.That(Met(4)[0].Seed, Is.Not.EqualTo(t[0].Seed));
            string a = new string('a', 32), b = new string('b', 32);
            Assert.That(Talk.SeedOf(a, b), Is.Not.EqualTo(Talk.SeedOf(b, a)));
            Assert.That(Talk.Sealed(a), Has.Length.EqualTo(64));
            Assert.That(Talk.Dice(), Has.Length.EqualTo(32).And.Not.EqualTo(Talk.Dice()));
        }

        [Test(Description = "the line breaks again and again in the middle of duels, in every phase; both devices play the same duel to the same end")]
        public void A_line_that_breaks_changes_nothing()
        {
            var decks = Book.Data.Texts("walk");
            int cuts = 0, moves = 0, texts = 0;
            for (int seed = 1; seed <= 120; seed++)
            {
                var rng = new Random(seed);
                var t = new Two(decks[rng.Next(decks.Count)], decks[rng.Next(decks.Count)], seed);
                int broken = 0;
                for (int i = 0; i < 20000 && !(t[0]?.Over == true && t[1]?.Over == true); i++)
                {
                    if (!t.Up) { if (--broken <= 0) t.Join(); }
                    else if (rng.Next(60) == 0) { t.Cut(rng.Next(2)); broken = rng.Next(1, 12); cuts++; }
                    switch (rng.Next(4)) { case 0: t.Deliver(0); break; case 1: t.Deliver(1); break; case 2: t.Act(0); break; default: t.Act(1); break; }
                    t.Wait(.05);
                }
                Assert.That(t[0].Game.Winner, Is.Not.Null, $"seed {seed}");
                Assert.That(t[1].Game.Winner, Is.EqualTo(1 - t[0].Game.Winner), $"seed {seed}");
                Assert.That(t[1].Moves, Is.EqualTo(t[0].Moves));
                Assert.That(t[0].Broken ?? t[1].Broken, Is.Null);
                moves += t[0].Moves.Count; texts += t.Texts;
            }
            TestContext.WriteLine($"120 duels, {moves} moves, {cuts} breaks, {texts} texts");
            Assert.That(cuts, Is.GreaterThan(300));
        }

        [Test(Description = "somebody gives up at any moment, also both at once, also while moves cross on the line: one winner, the same on both devices")]
        public void Giving_up_while_moves_are_on_their_way()
        {
            int both = 0, crossed = 0;
            for (int seed = 1; seed <= 600; seed++)
            {
                var rng = new Random(seed);
                var t = Met(seed);
                int until = rng.Next(0, 300);
                for (int i = 0; i < until; i++) switch (rng.Next(4)) { case 0: t.Deliver(0); break; case 1: t.Deliver(1); break; case 2: t.Act(0); break; default: t.Act(1); break; }
                int who = rng.Next(3);
                if (who != 1) t.Seat[0].GiveUp();
                for (int i = rng.Next(4); i > 0; i--) { t.Act(rng.Next(2)); if (rng.Next(2) == 0) t.Deliver(rng.Next(2)); }
                if (who != 0) t.Seat[1].GiveUp();
                if (who == 2) both++;
                t.Act(0); t.Act(1); crossed++;
                t.Finish();
                Assert.That(t[0].Game.Winner, Is.Not.Null, $"seed {seed}");
                Assert.That(t[1].Game.Winner, Is.EqualTo(1 - t[0].Game.Winner), $"seed {seed}");
                Assert.That(t[1].Moves, Is.EqualTo(t[0].Moves), $"seed {seed}");
            }
            TestContext.WriteLine($"{crossed} duels given up, {both} of them by both at once");
        }

        [Test]
        public void Giving_up_over_a_broken_line_counts_after_a_moment_and_is_told_later()
        {
            var t = Met();
            t.Cut(0);
            t.Seat[0].GiveUp();
            Assert.That(t[0].Due, Is.False);
            t.Wait(1); Assert.That(t[0].Due, Is.False);
            t.Wait(2.5); Assert.That(t[0].Due, Is.True);
            t.Act(0);
            Assert.That(t[0].Game.Winner, Is.EqualTo(1));
            t.Join(); t.Finish();
            Assert.That(t[1].Game.Winner, Is.EqualTo(0));
            Assert.That(t[1].Moves, Is.EqualTo(t[0].Moves));
        }

        [Test]
        public void A_friend_who_does_not_come_back_has_lost_after_a_minute()
        {
            var t = Met();
            t.Wait(5);
            t.Cut(1);
            t.Wait(59);
            Assert.That(t.Seat[0].Left, Is.EqualTo(1).Within(.01));
            Assert.That(t.Seat[1].Left, Is.Null, "whoever lost the line does not count the other's time");
            Assert.That(t[0].Due, Is.False);
            t.Join(); t.Settle();
            Assert.That(t.Seat[0].Left, Is.Null, "back in time");
            t.Cut(1);
            t.Wait(61);
            Assert.That(t.Why[0], Is.EqualTo("gone"));
            t.Act(0);
            Assert.That(t[0].Game.Winner, Is.EqualTo(0));
            t.Seat[1].Leave("gone"); // what the relay says to whoever comes back too late
            t.Act(1);
            Assert.That(t[1].Game.Winner, Is.EqualTo(1));
            Assert.That(t.Why[1], Is.EqualTo("late"));
            Assert.That(t[1].Moves, Is.EqualTo(t[0].Moves));
        }

        [Test]
        public void Whoever_leaves_gives_the_duel_away()
        {
            var t = Met();
            t.Seat[0].Leave("left");
            t.Act(0);
            Assert.That(t[0].Game.Winner, Is.EqualTo(0));
            Assert.That(t.Why[0], Is.EqualTo("left"));
            var q = Met();
            q.Seat[1].Lose();
            q.Act(1);
            Assert.That(q[1].Game.Winner, Is.Null);
            Assert.That(q[1].Broken, Is.EqualTo(Talk.Cut));
        }

        [Test]
        public void A_rematch_needs_both_and_the_other_one_begins_it()
        {
            var t = Met();
            t.Seat[0].Again();
            Assert.That(t.Seat[0].Asking, Is.False, "not in the middle of a duel");
            for (int round = 1; round <= 4; round++)
            {
                Assert.That(t[0].Game.First, Is.EqualTo(round % 2 == 1 ? 0 : 1));
                Assert.That(t[1].Game.First, Is.EqualTo(round % 2 == 1 ? 1 : 0));
                t.Seat[1].GiveUp(); t.Finish();
                Assert.That(t[0].Over && t[1].Over, Is.True);
                int seed = t[0].Seed, asks = round % 2;
                t.Seat[asks].Again(round == 2 ? "Kitchen" : null); t.Settle();
                Assert.That(t.Seat[asks].Asking, Is.True);
                Assert.That(t.Seat[1 - asks].Asked, Is.True);
                Assert.That(t.Duels[0].Count, Is.EqualTo(round), "one alone begins nothing");
                if (round == 3) { t.Cut(0); t.Join(); t.Settle(); }
                t.Seat[1 - asks].Again(); t.Settle();
                Assert.That(t.Duels[0].Count, Is.EqualTo(round + 1));
                Assert.That(t.Duels[1].Count, Is.EqualTo(round + 1));
                Assert.That(t[0].Seed, Is.EqualTo(t[1].Seed).And.Not.EqualTo(seed));
                Assert.That(t.Seat[0].Asked || t.Seat[1].Asked || t.Seat[0].Asking || t.Seat[1].Asking, Is.False);
                if (round == 2) Assert.That(t[1].Decks[1], Is.EqualTo("Kitchen"));
                for (int i = 0; i < 30; i++) { t.Act(0); t.Act(1); t.Settle(); }
            }
            t.Finish();
            Assert.That(t[1].Moves, Is.EqualTo(t[0].Moves));
        }

        [Test]
        public void A_different_table_is_told_to_both()
        {
            var t = Met();
            t.Bend = (to, x) => to == 1 ? x.Replace("\"h\":\"", "\"h\":\"z") : x;
            t.Act(0); t.Settle(); t.Act(1);
            Assert.That(t[1].Broken, Is.EqualTo(Session.Apart));
            Assert.That(t.Why[1], Is.EqualTo("odd"));
            t.Seat[0].Leave("odd"); t.Act(0);
            Assert.That(t[0].Broken, Is.EqualTo(Session.Apart));
            Assert.That(t[0].Game.Winner, Is.Null);
        }

        [Test]
        public void Nonsense_ends_it_without_an_error()
        {
            foreach (string text in new[] { null, "", "x", "{}", "[]", "{\"k\":\"do\",\"n\":3}", "{\"k\":\"ok\",\"n\":99}", "{\"k\":\"ok\",\"n\":-1}", "{\"k\":\"ok\",\"n\":1.5}", "{\"k\":\"hi\",\"n\":3}", "{\"k\":\"what\",\"n\":3}", new string('9', 3000) })
            {
                var t = Met();
                Assert.DoesNotThrow(() => t.Seat[0].Hear(text));
                Assert.That(t.Why[0], Is.EqualTo("odd"), text);
                t.Act(0);
                Assert.That(t[0].Broken, Is.EqualTo(Session.Apart));
            }
            var open = new Two();
            int shown = 0;
            open.Seat[0].Unfit += () => shown++;
            open.Up = true; open.Seat[0].Meet();
            open.Seat[0].Hear("{\"k\":\"at\",\"n\":0}");
            Assert.That(open.Why[0], Is.Null, "before the duel the host only waits for somebody else");
            Assert.That(shown, Is.EqualTo(1));
            open.Join(); open.Settle();
            Assert.That(open.Duels[0].Count, Is.EqualTo(1));
        }

        [Test]
        public void A_guest_who_goes_before_the_start_makes_room_for_another()
        {
            var t = new Two();
            t.Join(); t.Deliver(0);
            t.Seat[0].Part(); t.Seat[0].Leave("left");
            Assert.That(t.Why[0], Is.Null);
            var way = new Queue<string>[] { new Queue<string>(), new Queue<string>() };
            Session theirs = null;
            var next = new Talk(false, "Fish", x => way[0].Enqueue(x));
            next.Ready += m => theirs = m;
            // the host's words go to the new guest from here on
            var host = new Talk(true, "Dragon", x => way[1].Enqueue(x));
            host.Meet(); next.Meet();
            while (way[0].Count + way[1].Count > 0) { if (way[0].Count > 0) host.Hear(way[0].Dequeue()); if (way[1].Count > 0) next.Hear(way[1].Dequeue()); }
            Assert.That(theirs.Decks[1], Is.EqualTo("Dragon"));
        }

        [Test]
        public void Another_version_is_told_and_the_room_stays_open()
        {
            var t = new Two();
            t.Bend = (to, x) => x.Replace(Talk.Version, "0-other");
            t.Join(); t.Settle();
            Assert.That(t.Why[1], Is.EqualTo("version"));
            Assert.That(t.Why[0], Is.Null);
            Assert.That(t.Duels[0].Count + t.Duels[1].Count, Is.EqualTo(0));
        }
    }
}
