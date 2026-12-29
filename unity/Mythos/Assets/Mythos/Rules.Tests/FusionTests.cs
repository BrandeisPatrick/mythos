// game/fusion.test.js in C#: nothing becomes one without the deck's own card: Cook, Tie, Bond, Quick Change. What all these decks have in common; what each of them does stands in MakesTests.cs and PowersTests.cs.
using System;
using System.Collections.Generic;
using System.Linq;
using NUnit.Framework;

namespace Mythos.Rules.Tests
{
    using static Mythos.Rules.Tests.Bench;
    using static Mythos.Rules.Tests.BenchAces;

    public sealed class FusionTests
    {
        /// The name of the card in each of these decks.
        static readonly Dictionary<string, string> Family = new Dictionary<string, string> { ["Kitchen"] = "Cook", ["Topology"] = "Tie", ["Dragon"] = "Bond", ["Hero"] = "Quick Change" };
        /// Two that go together, and what becomes of them.
        static readonly Dictionary<string, string[]> Meet = new Dictionary<string, string[]> { ["Kitchen"] = new[] { "bun", "patty", "burger" }, ["Topology"] = new[] { "torulon", "catenyx", "trefyrn" }, ["Dragon"] = new[] { "rimelda", "frostvane", "glacendra" } };

        static string[] L(params string[] slugs) => slugs;
        static List<Card> DeckOf(string n) => Deck.Build(Of(n, Soon), n);
        static Table Open(string way, string foe = "Fish", int seed = 7) { var d = Bench.Open(Soon, DeckOf(way), DeckOf(foe), seed, way, foe); Played(d); d.Begin(); return d; }
        /// The third turn with the card (c) and these in the hand and those on the table. x: who waits for two of them.
        static Table Set(string way, string[] inHand, string[] onField, out Card c, out Card x)
        {
            var d = Bench.Open(Soon, DeckOf(way), DeckOf("Sports"), 7, way, "Sports"); Asked(d); d.Begin(); d.Turn = 3; c = Spell("make"); d.Me.Hand = Pile(c); d.Me.Hand.AddRange(inHand.Select(slug => InHand(slug))); d.Foe.Hand = Pile();
            d.Me.Field = Places(onField.Select(slug => slug == null ? null : Mon(slug)).ToArray()); x = Meet.TryGetValue(way, out var l) ? d.Me.Extra.FirstOrDefault(y => y.Slug == l[2]) : null;
            return d;
        }
        static Table Set(string way, string[] inHand, params string[] onField) => Set(way, inHand, onField, out _, out _);

        [Test(Description = "a deck that calls has its own name for the card, three copies of it, and one in every first hand")]
        public void Its_own_name_for_the_card()
        {
            foreach (var n in Book.Styles.Keys) { var s = Book.Styles[n]; Assert.That(!string.IsNullOrEmpty(s.Call) && !Free(s.Call), Is.EqualTo(s.Make != null), n); Assert.That(s.Call == "fusion", Is.EqualTo(Family.ContainsKey(n)), n); }
            foreach (var way in Family.Keys)
            {
                Assert.That(Face("make", way).Name, Is.EqualTo(Family[way])); Assert.That(Face("make", way).Text.Length, Is.LessThan(95), $"{way}: one short sentence"); var main = DeckOf(way).Where(c => !c.Extra).ToList(); Assert.That(main.Count, Is.EqualTo(32)); Assert.That(main.Count(c => c.Kind == "make"), Is.EqualTo(Rule.Copies));
                for (int s = 0; s < 40; s++) foreach (var p in new[] { 0, 1 })
                {
                    var two = p == 1 ? new[] { "Fish", way } : new[] { way, "Fish" }; var d = Bench.Open(Soon, DeckOf(two[0]), DeckOf(two[1]), s, two); var h = d.Side[p].Hand; Assert.That(h.Count, Is.EqualTo(Rule.Hand + p * Rule.Second), "among the usual ones, not beside them");
                    Assert.That(h.Any(c => c.Kind == "make") && h.Any(c => c.Kind == "way") && h.Any(c => c.Slug != null && d.Tier(c) == 0), Is.True, $"{way} {s}");
                }
            }
        }

        [Test(Description = "only these decks have monsters that wait beside them")]
        public void Only_these_wait_beside_the_deck()
        {
            foreach (var n in Soon.Select(c => c.Deck).Distinct()) Assert.That(Soon.Any(c => c.Deck == n && c.Extra), Is.EqualTo(Family.ContainsKey(n)), n);
        }

        [Test(Description = "without the card nothing becomes one, and the old move without a card is gone")]
        public void Nothing_without_the_card()
        {
            foreach (var way in Meet.Keys)
            {
                var d = Set(way, L(), L(Meet[way][0], Meet[way][1]), out _, out var x); d.Me.Hand = Pile(); Assert.That(x, Is.Not.Null, way); Assert.That(d.Recipe(x).Ok, Is.True, "everything is there");
                Refused(d, new Move { A = "fuse", Id = x.Id }); Refused(d, new Move { A = "fuse", Id = x.Id, Tributes = Zones(0, 1) }); Refused(d, new Move { A = "play", Id = x.Id, As = x.Id });
            }
        }

        [Test(Description = "from the hand, from the table, or one from each; it may attack at once, and it is no normal summon")]
        public void From_the_hand_or_the_table()
        {
            foreach (var way in Meet.Keys)
            {
                string a = Meet[way][0], b = Meet[way][1], slug = Meet[way][2];
                foreach (var (inHand, on) in new[] { (L(a, b), L()), (L(), L(a, b)), (L(a), L(null, b)), (L(b), L(a)) })
                {
                    string say = $"{way} {string.Join(",", inHand)} | {string.Join(",", on)}"; var d = Set(way, inHand, on, out var c, out var x); var ev = d.Do(ToPlay(c, @as: x.Id)); int z = Seat(d.Me, m => m.Slug == slug); Assert.That(z, Is.GreaterThanOrEqualTo(0), say);
                    Assert.That(Kinds(ev), Is.EquivalentTo(new[] { "spell", "summon" }.Concat(inHand.Select(_ => "drop")).Concat(on.Where(y => y != null).Select(_ => "destroy"))), say); Assert.That(ev[0].Make, Is.EqualTo(slug));
                    Assert.That(ev.Last().Fuse && ev.Where(e => e.E == "drop").All(e => e.Part) && ev.Where(e => e.E == "destroy").All(e => e.Why == "fuse"), Is.True, say);
                    Assert.That(Stand(d.Me), Is.EqualTo(1)); Assert.That(d.Me.Hand.Count, Is.EqualTo(0)); Assert.That(d.CanAttack(z), Is.True); Assert.That(d.Me.Summoned, Is.False); Assert.That(d.Me.Field[z].Of?.Count ?? d.Me.Grave.Count(y => y.Slug != null), Is.EqualTo(2), say);
                    if (on.Length > 0) Assert.That(z < on.Length && on[z] != null, Is.True, $"{say}: it stands where one of them stood");
                }
            }
        }

        [Test(Description = "five of yours on the table and all of it in the hand: there is no place")]
        public void No_place()
        {
            var d = Set("Kitchen", L("bun", "patty"), L("cheddar", "cheddar", "cheddar", "cheddar", "cheddar"), out var c, out _); Assert.That(d.Makes().Any(x => x.Slug == "burger"), Is.False); Assert.That(d.CanPlay(c), Is.True, "with cheese from the table there is");
        }

        [Test(Description = "in battle those who have attacked go in first, and the new one waits for the next turn")]
        public void In_battle()
        {
            var d = Set("Kitchen", L("patty"), L("patty", "bun", "patty"), out var c, out var x); d.Me.Field[2].Attacked = true; d.Phase = "battle"; Assert.That(Who(d.Recipe(x).Of), Is.EqualTo("z1, z2")); d.Do(ToPlay(c, @as: x.Id)); Assert.That(d.CanAttack(0), Is.True); Assert.That(d.CanAttack(1), Is.False); Pass(d); Assert.That(d.CanAttack(1), Is.True);
        }

        [Test(Description = "the card can be stopped: then everybody stays where they are; and whoever arrives can still fall into a trap")]
        public void The_card_can_be_stopped()
        {
            foreach (var way in Meet.Keys)
            {
                string a = Meet[way][0], b = Meet[way][1], slug = Meet[way][2];
                var d = Set(way, L(a), L(b), out var c, out var x); d.Foe.Back[0] = Spell("deny"); d.Foe.Hand = Pile(InHand("serrath")); Assert.That(d.Do(ToPlay(c, @as: x.Id)).Last().E, Is.EqualTo("ask"), way); d.Do(ToAnswer(0));
                Assert.That(d.Me.Field[0].Slug, Is.EqualTo(b)); Assert.That(d.Me.Hand[0].Slug, Is.EqualTo(a)); Assert.That(d.Me.Extra.Any(y => ReferenceEquals(y, x)), Is.True, way);
                d = Set(way, L(a), L(b), out c, out x); d.Foe.Back[0] = Spell("pit"); d.Do(ToPlay(c, @as: x.Id)); Assert.That(d.Ask?.When, Is.EqualTo("summon"), way); d.Do(ToAnswer(0)); Assert.That(Folk(d.Me), Does.Not.Contain(slug)); Assert.That(d.Me.Grave.Any(y => y.Slug == slug), Is.True, way);
            }
        }

        [Test(Description = "if what it needs is given away while the card is being answered, nothing happens")]
        public void What_it_needs_is_given_away()
        {
            var d = Set("Kitchen", L("bun", "patty"), L(), out var c, out var x); d.Me.Back[0] = Spell("deny"); d.Foe.Back[0] = Spell("deny"); d.Foe.Hand = Pile(InHand("serrath")); var patty = d.Me.Hand[2]; d.Do(ToPlay(c, @as: x.Id)); d.Do(ToAnswer(0)); Assert.That(d.Ask.P, Is.EqualTo(0)); d.Do(ToAnswer(0, patty.Id));
            Assert.That(Stand(d.Me), Is.EqualTo(0)); Assert.That(d.Me.Extra.Any(y => ReferenceEquals(y, x)), Is.True); Assert.That(Names(d.Me.Hand), Is.EqualTo(new[] { "bun" }));
        }

        [Test(Description = "the computer calls with every one of these decks, and never leaves the greater one lying")]
        public void Computer_calls_with_every_deck()
        {
            foreach (var way in Family.Keys)
            {
                int made = 0; for (int s = 1; s <= 12; s++) { var t = Open(way, "Norse", s); for (int i = 0; t.Winner == null && i < 900; i++) if (Step(t).Any(e => e.P == 0 && (e.Fuse || e.Form != null))) made++; }
                Assert.That(made, Is.GreaterThanOrEqualTo(12), $"{way}: {made} in 12 duels");
            }
            var d = Set("Kitchen", L("bun", "patty", "cheddar")); Played(d); Mind.Think(d)(); Assert.That(Folk(d.Me), Does.Contain("cheeseburger"));
        }

        [Test(Description = "the only card waits for a much greater dish of which one piece is missing, unless something presses")]
        public void The_only_card_waits()
        {
            string At(int life, string foe = null)
            {
                var d = Set("Kitchen", L("bun", "patty")); Played(d); d.Me.Life = life; if (foe != null) d.Foe.Field[1] = Mon(foe, "def"); d.Me.Summoned = true;
                for (int i = 0; i < 9 && d.Player == 0 && d.Winner == null; i++) { var f = Mind.Think(d); if (f == null) return null; var e = f().FirstOrDefault(y => y.Fuse); if (e != null) return e.Slug; }
                return null;
            }
            Assert.That(At(8000, "murarin"), Is.Null, "cheese is all that is missing"); Assert.That(At(3000, "murarin"), Is.EqualTo("burger"), "low on life"); Assert.That(At(8000), Is.EqualTo("burger"), "nobody in the way: it is worth it at once");
        }

        [Test(Description = "the greatest of each deck come only from their owner’s second turn on, the smaller ones at once")]
        public void The_greatest_come_later()
        {
            var parts = new Dictionary<string, string[]> { ["Kitchen"] = L("bun", "patty", "patty", "cheddar", "cheddar"), ["Topology"] = L("trefyrn", "trefyrn", "torulon", "catenyx"), ["Dragon"] = L("rimelda", "frostvane", "dravenna", "cindermaw"), ["Hero"] = L("masquerin") };
            foreach (var way in Family.Keys)
            {
                var d = Set(way, way == "Hero" ? L("masquerin") : L(), parts[way]); var great = Book.Styles[way].Great; Assert.That(great, Is.Not.Null.And.Not.Empty, way); Func<string, Recipe> of = slug => d.Calls(0).First(x => x.Card.Slug == slug);
                foreach (var slug in great) Assert.That(of(slug).Ok, Is.True, slug); d.Turn = 2; foreach (var slug in great) Assert.That(of(slug).Why, Is.EqualTo("turn"), slug);
                if (way != "Dragon") Assert.That(d.Calls(0).Any(x => x.Ok), Is.True, $"{way}: a smaller one is free");
            }
        }

        [Test(Description = "a duel saved before these cards existed goes on: the deck gets one, and who no longer waits goes into the deck")]
        public void A_duel_from_before_goes_on()
        {
            var d = Set("Kitchen", L("bun", "patty")); var side = d.Side[0]; side.Hand = side.Hand.Where(c => c.Kind != "make").ToList(); side.Deck = side.Deck.Where(c => c.Kind != "make").ToList(); side.Grave = side.Grave.Where(c => c.Kind != "make").ToList();
            d.Side[1].Extra.Add(new Card { Type = "monster", Slug = "quickstep", Id = 9999, Extra = true });
            Deck.Renew(d); Assert.That(d.Side[0].Hand.Count(c => c.Kind == "make"), Is.EqualTo(1)); Assert.That(Names(d.Side[1].Extra), Is.EqualTo(new[] { "overtime", "overtime" })); Assert.That(d.Side[1].Deck.Any(c => c.Id == 9999 && !c.Extra), Is.True);
            int again = d.Side[0].Hand.Count; Deck.Renew(d); Assert.That(d.Side[0].Hand.Count, Is.EqualTo(again), "only once");
        }

        [Test(Description = "whatever is still needed is a card of this game, on both sides, with any hand")]
        public void Whatever_is_needed_is_a_card()
        {
            foreach (var way in Family.Keys) for (int some = 0; some <= 2; some++)
            {
                var d = Set(way, L()); var own = Soon.Where(c => c.Deck == way && !c.Extra).Select(c => c.Slug).ToList(); d.Me.Hand = Enumerable.Range(0, some).Select(i => InHand(own[i % own.Count])).ToList(); var l = d.Calls(0); Assert.That(l.Count, Is.GreaterThan(1), way);
                foreach (var x in l)
                {
                    Assert.That(x.Ok, Is.EqualTo(x.Missing.Count == 0), $"{way} {x.Card.Slug}");
                    foreach (var slug in x.Missing) Assert.That(d.Cards.ContainsKey(slug) && !d.Cards[slug].Extra, Is.True, $"{way}: {slug}");
                }
            }
        }
    }
}
