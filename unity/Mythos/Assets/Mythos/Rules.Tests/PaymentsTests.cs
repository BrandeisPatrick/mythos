// game/payments.test.js in C#. Play both seats from a real deal; who pays for a great one is chosen, refused and traded. Every test runs once for each seat.
// The seeds are those of the browser game: they only lead to the same hands while the decks are built and shuffled exactly as there.
using System;
using System.Collections.Generic;
using System.Linq;
using NUnit.Framework;

namespace Mythos.Rules.Tests
{
    using static Mythos.Rules.Tests.Bench;
    using Info = Mythos.Rules.Monster;

    public sealed class PaymentsTests
    {
        static readonly List<Info> cards = Knitted(All);

        static List<Card> DeckOf(string name)
        {
            var l = cards.Where(c => c.Deck == name).OrderBy(c => c.Level).ToList();
            return Deck.Build(l.Where(c => !c.Extra && c.Role != "token" && c.Role != "form").Concat(l.Where(c => c.Extra)).ToList(), name);
        }

        /// A duel that is played move by move. Every move is kept with the sum it left behind, so that the whole duel can be played again.
        sealed class Deal
        {
            public readonly Table D;
            readonly int seat, many;
            readonly Func<Table> fresh;
            readonly List<(Move M, string Sum)>[] moves = { new List<(Move M, string Sum)>(), new List<(Move M, string Sum)>() };

            public Deal(int p, string name, string other, params int[] seeds)
            {
                var names = p == 1 ? new[] { other, name } : new[] { name, other }; List<Card> a = DeckOf(names[0]), b = DeckOf(names[1]); seat = p; many = a.Count + b.Count;
                fresh = () => { var d = Open(cards, a, b, seeds[p], names); Minds(d, Mindset.Ask, Mindset.Ask); d.Choice = true; d.Begin(); return d; };
                D = fresh();
            }
            public void Do(Move m)
            {
                int who = D.Ask != null ? D.Ask.P : D.Player; m.P = who; D.Do(m);
                moves[who].Add((m, Sum(D)));
            }
            public void Refuse(Move m) { m.P = seat; Refused(D, m); }
            public void Verify()
            {
                var twin = fresh(); var at = new[] { 0, 0 };
                while (twin.Winner == null)
                {
                    int p = twin.Ask != null ? twin.Ask.P : twin.Player; if (at[p] >= moves[p].Count) break;
                    var next = moves[p][at[p]++]; twin.Do(ReadMove(Write(next.M))); Assert.That(Sum(twin), Is.EqualTo(next.Sum), Write(next.M));
                }
                Assert.That(at, Is.EqualTo(new[] { moves[0].Count, moves[1].Count }), "every move was played again");
                Assert.That(Sum(twin), Is.EqualTo(Sum(D))); Assert.That(Whole(D, many), Is.True);
            }
            public void Pass()
            {
                int over = D.Me.Hand.Count - Rule.Most;
                Do(over > 0 ? new Move { A = "finish", Ids = D.Me.Hand.Skip(D.Me.Hand.Count - over).Select(c => c.Id).ToList() } : new Move { A = "finish" });
            }
            public int? Spell(string kind) => D.Me.Hand.FirstOrDefault(c => c.Kind == kind)?.Id;
            public int? Monster(string slug = null) => D.Me.Hand.FirstOrDefault(c => c.Slug != null && (slug == null || c.Slug == slug))?.Id;

            public void Summon(int? id, int to) => Do(new Move { A = "summon", Id = id, To = to });
            public void Play(int? id, int? at = null, int? @as = null) => Do(new Move { A = "play", Id = id, At = at, As = @as });
            public void Lay(int? id) => Do(new Move { A = "set", Id = id });
            public void Answer(int? z, int? id = null) => Do(new Move { A = "answer", Z = z, Id = id });
        }

        static List<Payer> Payers(params Payer[] who) => who.ToList();
        static Payer FromTable(int z) => new Payer(z, null);
        static Payer FromHand(int id) => new Payer(null, id);

        [TestCase(0, Description = "Tech seat 0: a machine turned face-down by Dusk keeps its part but cannot take the last one")]
        [TestCase(1, Description = "Tech seat 1: a machine turned face-down by Dusk keeps its part but cannot take the last one")]
        public void Tech_hidden_machine_cannot_take_the_last_part(int p)
        {
            var g = new Deal(p, "Tech", "Fish", 61, 31); var d = g.D;
            if (p == 1) g.Pass();
            g.Summon(g.Monster(), 0); g.Do(new Move { A = "dock", Id = g.Monster(), Z = 0 }); g.Pass();
            g.Play(g.Spell("dusk"), at: 0); g.Pass();
            g.Summon(g.Monster(), 1); g.Do(new Move { A = "dock", Id = g.Monster(), Z = 1 }); g.Pass(); g.Pass();
            var x = d.Hails()[0]; Card hidden = d.Me.Field[0], open = d.Me.Field[1]; int id = x.Of[1].Id.Value;
            Assert.That(hidden.Hidden && hidden.Parts.Count == 1 && !d.Snaps(0), Is.True);
            Assert.That(!open.Hidden && open.Parts.Count == 1 && d.Snaps(1), Is.True);
            Assert.That(Say(x.Of), Is.EqualTo(Say(Payers(FromTable(1), FromHand(id)))));
            Assert.That(d.Trade(x.Card, x.Of, FromTable(0)), Is.Null);
            Move Call(List<int> tributes, params int[] ids) => new Move { A = "call", As = x.Card.Id, Tributes = tributes, Ids = ids.ToList() };
            g.Refuse(Call(Zones(0), id));
            g.Refuse(Call(Zones(1, 0), id));
            var other = d.Me.Hand.First(c => c.Slug != null && c.Id != id);
            g.Refuse(Call(Zones(1), other.Id, id));
            Assert.That(Say(d.Trade(x.Card, x.Of, FromHand(other.Id))), Is.EqualTo(Say(Payers(FromTable(1), FromHand(other.Id)))));
            int part = open.Parts[0].Id;
            g.Do(Call(Zones(1), other.Id));
            Assert.That(d.Me.Field[1].Slug, Is.EqualTo("polarion"));
            Assert.That(d.Me.Field[1].Parts.Select(c => c.Id).OrderBy(i => i).ToArray(), Is.EqualTo(new[] { open.Id, part, other.Id }.OrderBy(i => i).ToArray()));
            Assert.That(d.Me.Hand.Any(c => c.Id == id), Is.True);
            Assert.That(d.Me.Field[0], Is.SameAs(hidden));
            g.Verify();
        }

        [TestCase(0, Description = "Shark seat 0: exactly two real zones pay, even when an extra choice points nowhere")]
        [TestCase(1, Description = "Shark seat 1: exactly two real zones pay, even when an extra choice points nowhere")]
        public void Shark_exactly_two_pay(int p)
        {
            var g = new Deal(p, "Fish", "Tech", 1, 1); var d = g.D;
            if (p == 1) g.Pass();
            g.Summon(g.Monster(), 0); g.Pass(); g.Pass();
            g.Summon(g.Monster(), 1);
            var x = d.Hails()[0]; Move Call(List<int> tributes, params int[] ids) => new Move { A = "call", As = x.Card.Id, Tributes = tributes, Ids = ids.ToList() };
            g.Refuse(Call(Zones(0)));
            g.Refuse(Call(Zones(0, 1, 3)));
            g.Refuse(Call(Zones(0, 1), 9999));
            g.Do(Call(Zones(0, 1)));
            Assert.That(d.Me.Field.First(m => m?.Slug == "megalorn").Parts.Count, Is.EqualTo(2));
            g.Verify();
        }

        [TestCase(0, Description = "Topology seat 0: on a full table use 2 + 1 + 1 instead of 2 + 2 from the hand")]
        [TestCase(1, Description = "Topology seat 1: on a full table use 2 + 1 + 1 instead of 2 + 2 from the hand")]
        public void Topology_full_table(int p)
        {
            var g = new Deal(p, "Topology", "Fish", 11, 28); var d = g.D;
            if (p == 1) g.Pass();
            g.Play(g.Spell("sign")); g.Do(new Move { A = "summon", Id = g.Monster("torulon") });
            g.Pass(); g.Pass(); g.Play(g.Spell("sign"));
            Assert.That(d.Me.Field.All(m => m?.Slug == "torulon"), Is.True);
            Assert.That(d.Me.Hand.Count(c => c.Slug == "catenyx"), Is.EqualTo(2));
            var x = d.Calls().First(y => y.Card.Slug == "tetranyx");
            Assert.That(x.Ok, Is.True);
            Assert.That(x.Of.Count(y => y.Z != null), Is.EqualTo(2));
            g.Play(g.Spell("make"), @as: x.Card.Id);
            var knot = d.Me.Field.First(m => m?.Id == x.Card.Id);
            Assert.That(knot.Of.Select(c => Book.Loops[c.Slug]).OrderBy(n => n).ToArray(), Is.EqualTo(new[] { 1, 1, 2 }));
            g.Verify();
        }

        [TestCase(0, "Kitchen", 2, "cheddar", "bun", "patty", "burger", Description = "Kitchen seat 0: in battle use the field copy when the hand alone cannot make room")]
        [TestCase(1, "Kitchen", 6, "cheddar", "bun", "patty", "burger", Description = "Kitchen seat 1: in battle use the field copy when the hand alone cannot make room")]
        [TestCase(0, "Dragon", 122, "dravenna", "rimelda", "frostvane", "glacendra", Description = "Dragon seat 0: in battle use the field copy when the hand alone cannot make room")]
        [TestCase(1, "Dragon", 6, "dravenna", "rimelda", "frostvane", "glacendra", Description = "Dragon seat 1: in battle use the field copy when the hand alone cannot make room")]
        public void In_battle_the_field_copy_makes_room(int p, string name, int seed, string other, string first, string second, string target)
        {
            var g = new Deal(p, name, "Fish", seed, seed); var d = g.D;
            if (p == 1) g.Pass();
            for (int q = 0; q < Rule.Zones; q++)
            {
                if (d.Me.Field[q] != null) continue;
                g.Summon(g.Monster(other) ?? g.Monster(first), q);
                if (d.Free(p) != null) { g.Pass(); g.Pass(); }
            }
            g.Do(new Move { A = "attack", Z = Array.FindIndex(d.Me.Field, m => m.Slug == other), T = null });
            Assert.That(d.Free(p), Is.Null);
            int? held = g.Monster(first); var x = d.Calls().First(y => y.Card.Slug == target);
            Assert.That(held != null && g.Monster(second) != null && x.Ok, Is.True);
            int z = x.Of.First(y => y.Z != null).Z.Value;
            Assert.That(d.Me.Field[z].Slug, Is.EqualTo(first));
            Assert.That(d.Me.Field[z].Attacked, Is.False);
            g.Play(g.Spell("make"), @as: x.Card.Id);
            Assert.That(d.Me.Field[z].Id, Is.EqualTo(x.Card.Id));
            Assert.That(g.Monster(first), Is.EqualTo(held));
            g.Verify();
        }

        [TestCase(0, Description = "Hero seat 0: the last card can keep Quick Change alive and Aurorin still comes")]
        [TestCase(1, Description = "Hero seat 1: the last card can keep Quick Change alive and Aurorin still comes")]
        public void Hero_the_last_card(int p)
        {
            var g = new Deal(p, "Hero", "Trooper", 21, 18); var d = g.D;
            if (p == 1) { g.Lay(g.Spell("deny")); g.Pass(); }
            g.Summon(g.Monster(), 0); g.Play(g.Spell("way"));
            if (d.Ask != null) g.Answer(null);
            g.Lay(g.Spell("deny"));
            foreach (var c in d.Me.Hand.ToList()) if (c.Kind != "make") g.Lay(c.Id);
            g.Pass();
            if (p == 0) { g.Lay(g.Spell("deny")); if (d.Ask != null) g.Answer(null); }
            g.Pass();
            var x = d.Calls().First(y => y.Card.Slug == "aurorin");
            Assert.That(x.Ok && d.Asks(x.Card) && d.Me.Hand.Count == 2, Is.True);
            g.Play(g.Spell("make"), @as: x.Card.Id);
            g.Answer(0, d.Foe.Hand[0].Id);
            int last = d.Me.Hand[0].Id;
            g.Answer(1, last);
            Assert.That(d.Me.Field[0].Slug, Is.EqualTo("aurorin"));
            Assert.That(d.Me.Hand.Count, Is.EqualTo(0));
            Assert.That(d.Me.Grave.Count(c => c.Id == last), Is.EqualTo(1));
            g.Verify();
        }
    }
}
