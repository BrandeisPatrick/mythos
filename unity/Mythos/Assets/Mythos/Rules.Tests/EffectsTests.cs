// game/effects.test.js in C#: what single monsters can do, tested with those of the game and those that have made way for better ones.
using System;
using System.Collections.Generic;
using System.Linq;
using NUnit.Framework;

namespace Mythos.Rules.Tests
{
    using static Mythos.Rules.Tests.Bench;
    using Info = Mythos.Rules.Monster;

    public sealed class EffectsTests
    {
        static readonly List<Info> everybody = All.Concat(Old).ToList();
        static readonly List<Info> plain = new List<Info> { Fact("small", 4, 1800, 1300), Fact("weak", 4, 1000, 900), Fact("boss", 8, 2900, 2300) }, cards = plain.Concat(everybody).ToList();

        static Table Start()
        {
            var d = Open(cards, Deck.Build(plain, null), Deck.Build(plain, null), 3);
            d.Begin(); d.Turn = 3; d.Me.Hand = Pile(); d.Foe.Hand = Pile();
            return d;
        }
        static Effect Fx(string slug) => Book.Effects[slug];

        [Test(Description = "every effect belongs to a monster that exists, has a deed, a sentence and a sign")]
        public void Every_effect_is_whole()
        {
            string[] moments = { "come", "flip", "win", "hurt", "fall", "gone", "given", "leave", "hold", "turn", "stand", "main" }, costs = { "card", "life", "give", "rest", "part", "free" };
            string[] standing = { "aura", "dread", "hard", "pierce", "double", "lord", "toll", "face", "tiers", "columns", "wrap" };
            foreach (var slug in Book.Effects.Keys)
            {
                var f = Fx(slug); var own = everybody.Where(c => c.Slug == slug).ToList(); Assert.That(own, Is.Not.Empty, slug); bool form = own[own.Count - 1].Role == "form"; // the last one counts, where a slug is there twice
                Assert.That(moments, Does.Contain(f.When), slug);
                Assert.That(f.When == "main" || form, Is.EqualTo(costs.Contains(f.Cost) || form), slug); // a form may have its price
                if (f.When == "stand") Assert.That(standing, Does.Contain(f.Deed), slug); else Assert.That(Deeds.Names, Does.Contain(f.Deed), slug);
                Assert.That(Known(slug).Text, Does.Match("^[A-Z][^\n]*[a-z]\\.$")); Assert.That(Known(slug).Text, Does.Not.Match("undefined|NaN"));
            }
            Assert.That(Book.Effects.ContainsKey("small"), Is.False); // whoever is not listed simply fights, and has no sentence
        }

        [Test(Description = "summoned face-up it acts, set it stays silent")]
        public void Acts_only_face_up()
        {
            var a = InHand("wraithel"); var d = Start(); d.Foe.Hand = Pile(InHand("small"), InHand("weak")); d.Me.Hand = Pile(a);
            Assert.That(Kinds(d.Summon(a.Id)), Is.EqualTo(new[] { "summon", "effect", "drop" })); Assert.That(d.Foe.Hand.Count, Is.EqualTo(1)); Assert.That(d.Foe.Grave.Count, Is.EqualTo(1));
            var b = InHand("wraithel"); var f = Start(); f.Foe.Hand = Pile(InHand("small")); f.Me.Hand = Pile(b); Assert.That(Kinds(f.Summon(b.Id, hidden: true)), Is.EqualTo(new[] { "summon" })); Assert.That(f.Foe.Hand.Count, Is.EqualTo(1));
        }

        [Test(Description = "an effect without anything to do is not announced")]
        public void Nothing_to_do_is_not_announced()
        {
            var a = InHand("wraithel"); var d = Start(); d.Me.Hand = Pile(a); Assert.That(Kinds(d.Summon(a.Id)), Is.EqualTo(new[] { "summon" }));
        }

        [Test(Description = "a trap that destroys the newcomer comes before its effect")]
        public void Trap_before_effect()
        {
            var w = InHand("wraithel"); var d = Start(); d.Foe.Hand = Pile(InHand("small")); d.Me.Hand = Pile(w); d.Foe.Back[0] = Spell("pit");
            var e = Kinds(d.Summon(w.Id)); Assert.That(e, Does.Contain("snare")); Assert.That(e, Does.Not.Contain("effect")); Assert.That(d.Foe.Hand.Count, Is.EqualTo(1));
        }

        [Test(Description = "turned over by an attack: the flytrap takes the strongest within reach")]
        public void Flytrap()
        {
            var d = Start(); d.Me.Field[0] = Mon("small"); d.Me.Field[1] = Mon("weak"); d.Foe.Field[2] = Mon("vipera", pos: "def", hidden: true);
            var e = d.Attack(0, 2); Assert.That(Kinds(e), Does.Contain("effect")); Assert.That(d.Me.Field[0], Is.Null); Assert.That(d.Me.Field[1], Is.Not.Null); Assert.That(d.Foe.Field[2], Is.Not.Null);
        }

        [Test(Description = "a tough one survives one lost battle each turn, not two; the life is lost all the same")]
        public void Tough_once_a_turn()
        {
            var d = Start(); d.Me.Field[0] = Mon("boss"); d.Me.Field[1] = Mon("boss"); d.Foe.Field[0] = Mon("asterax");
            int life = d.Foe.Life; d.Attack(0, 0); Assert.That(d.Foe.Field[0], Is.Not.Null); Assert.That(d.Foe.Life, Is.EqualTo(life - (2900 - d.Atk(1, d.Foe.Field[0]))));
            d.Attack(1, 0); Assert.That(d.Foe.Field[0], Is.Null);
        }

        [Test(Description = "piercing goes through a defender")]
        public void Piercing()
        {
            var d = Start(); d.Me.Field[0] = Mon("mammorth"); d.Foe.Field[0] = Mon("weak", pos: "def"); int life = d.Foe.Life, a = d.Atk(0, d.Me.Field[0]);
            d.Attack(0, 0); Assert.That(d.Foe.Life, Is.EqualTo(life - (a - 900)));
        }

        [Test(Description = "what servants bring: they are called, made stronger, and mourned")]
        public void Servants()
        {
            var was = Known("mortiva"); // here it belongs to no deck of the game
            Table Yard() { var x = Start(); Know(x, Fact("bonelet", 1, 400, 500, "Undead", "token"), Fact("mortiva", was.Level, was.Atk, was.Defense, "Old", was.Role, was.Extra, was.Name)); x.Side[0].Style = x.Side[1].Style = "Undead"; return x; }
            Card Imp() => Mon("bonelet", token: true, pos: "def");
            var d = Yard(); var a = InHand("mortiva"); d.Me.Hand = Pile(a); d.Me.Field[0] = Mon("weak"); Assert.That(Kinds(d.Summon(a.Id, tributes: Zones(0))), Is.EqualTo(new[] { "destroy", "summon", "effect", "summon", "summon" })); Assert.That(d.Me.Field.Count(m => m != null && m.Token), Is.EqualTo(2));
            d = Yard(); a = InHand("mortiva"); d.Me.Hand = Pile(a); d.Me.Field = Five(() => Mon("weak")); d.Summon(a.Id, tributes: Zones(0)); Assert.That(d.Me.Field.All(m => m != null && !m.Token), Is.True, "there is no room");
            d = Yard(); d.Me.Field[0] = Mon("cairnhound"); d.Me.Field[1] = Imp(); d.Me.Field[2] = Mon("weak");
            Assert.That(new[] { 1, 2, 0 }.Select(z => d.Atk(0, d.Me.Field[z])).ToArray(), Is.EqualTo(new[] { 400 + Fx("cairnhound").N, 1000, Known("cairnhound").Atk })); d.Me.Field[0].Hidden = true; Assert.That(d.Atk(0, d.Me.Field[1]), Is.EqualTo(400));
            d = Yard(); d.Me.Field[0] = Mon("boss"); d.Me.Field[1] = Mon("boss"); d.Foe.Field[0] = Imp(); d.Foe.Field[1] = Mon("weak", pos: "def"); d.Foe.Field[2] = Mon("knellis");
            d.Attack(0, 0); Assert.That(d.Me.Life, Is.EqualTo(Rule.Life - Fx("knellis").N)); d.Attack(1, 1); Assert.That(d.Me.Life, Is.EqualTo(Rule.Life - Fx("knellis").N), "only for a servant");
            var f = Yard(); a = InHand("mortiva"); f.Me.Field[0] = Imp(); f.Me.Field[1] = Mon("knellis"); f.Me.Hand = Pile(a); f.Summon(a.Id, tributes: Zones(0)); Assert.That(f.Foe.Life, Is.EqualTo(Rule.Life), "not for one that is given up");
            Assert.That(Known("mortiva").Text, Is.EqualTo("When you summon it: 2 pupils rise at your side."));
        }

        [Test(Description = "the computer can weigh every power that is started, whichever deed it has")]
        public void The_computer_weighs_every_power()
        {
            var f = Fx("drakhavn"); var was = Copy(f); int used = 0;
            try
            {
                foreach (var deed in Deeds.Names.ToList())
                    foreach (var cost in new[] { "life", "rest", "card", "give" })
                    {
                        f.When = "main"; f.Deed = deed; f.N = deed == "token" || deed == "draw" ? 1 : 1500; f.Cost = cost; f.Pay = cost == "life" ? 500 : 0;
                        var d = Start(); d.Side[0].Style = "Undead"; Minds(d, Mindset.Of((x, q) => null), Mindset.Of((x, q) => null));
                        d.Me.Hand = Pile(InHand("boss")); d.Me.Grave = Pile(InHand("weak")); d.Foe.Hand = Pile(InHand("small")); d.Me.Field[0] = Mon("drakhavn"); d.Me.Field[1] = Mon("weak"); d.Foe.Field[0] = Mon("small"); d.Foe.Field[1] = Mon("weak", hidden: true, pos: "def"); d.Foe.Back[0] = Spell("pit");
                        for (int i = 0; i < 12 && d.Player == 0 && d.Winner == null; i++) if (Step(d).Any(e => e.Main)) used++;
                    }
            }
            finally { f.When = was.When; f.Deed = was.Deed; f.N = was.N; f.Cost = was.Cost; f.Pay = was.Pay; }
            Assert.That(used, Is.GreaterThan(10), $"{used} times");
        }

        [Test(Description = "aura and dread reach the others only while the monster lies open")]
        public void Aura_and_dread()
        {
            Card a = Mon("small"), m = Mon("maridelle"), t = Mon("tyrannode", hidden: true, pos: "def"); var d = Start(); d.Me.Field[0] = a; d.Me.Field[1] = m; d.Foe.Field[0] = t; int own = Known("maridelle").Atk;
            Assert.That(d.Atk(0, a), Is.EqualTo(2000)); Assert.That(d.Atk(0, m), Is.EqualTo(own)); t.Hidden = false; Assert.That(d.Atk(0, a), Is.EqualTo(1800)); Assert.That(d.Atk(0, m), Is.EqualTo(own - 200));
        }

        [Test(Description = "who falls may take the winner along or call for help from the deck")]
        public void Who_falls_takes_along_or_calls()
        {
            var d = Start(); d.Me.Field[0] = Mon("boss"); d.Foe.Field[0] = Mon("morelin"); var l = d.Attack(0, 0);
            Assert.That(Each(l.Where(x => x.E == "destroy"), x => $"{x.P} {x.Slug} {x.Why}"), Is.EqualTo(new[] { "1 morelin battle", "0 boss effect" })); Assert.That(d.Me.Field[0], Is.Null); Assert.That(d.Foe.Field[0], Is.Null);
            var f = Start(); f.Me.Field[0] = Mon("boss"); f.Foe.Field[0] = Mon("gargolet"); f.Foe.Deck.Add(InHand("weak")); var e = f.Attack(0, 0); Assert.That(Kinds(e), Does.Contain("rise")); Assert.That(Stand(f.Foe), Is.EqualTo(1));
        }

        [Test(Description = "the first damage of an attack is enough to win: nothing happens after the end")]
        public void The_first_damage_wins()
        {
            var d = Start(); d.Me.Field[0] = Mon("glitchara"); d.Foe.Hand = Pile(InHand("small")); d.Foe.Life = 100; var e = d.Attack(0, null); Assert.That(d.Winner, Is.EqualTo(0)); Assert.That(e.Last().E, Is.EqualTo("win")); Assert.That(d.Foe.Hand.Count, Is.EqualTo(1));
        }

        [Test(Description = "no effect ever empties a deck")]
        public void No_effect_empties_a_deck()
        {
            var d = Start(); d.Me.Deck = d.Me.Deck.Take(1).ToList(); Assert.That(Deeds.Do("draw", d, 0, 2, null, null, null), Is.Empty); Assert.That(d.Me.Deck.Count, Is.EqualTo(1));
        }

        [Test(Description = "no card appears or gets lost in 60 duels with every deck")]
        public void No_card_is_lost_in_sixty_duels()
        {
            var decks = All.Select(c => c.Deck).Distinct().Where(x => All.Count(c => c.Deck == x) > 4).ToList(); var seen = new HashSet<string>();
            for (int i = 0; i < 60; i++)
            {
                string A = decks[i % decks.Count], B = decks[(i * 5 + 3) % decks.Count]; var pool = i % 2 == 1 ? everybody : All; var d = Open(everybody, Deck.Build(Of(A, pool), A), Deck.Build(Of(B, pool), B), i + 1, A, B); int was = Lying(d).Count; seen.Add(A); seen.Add(B); d.Begin();
                for (int k = 0; d.Winner == null && d.Turn < 120 && k < 3000; k++) { var ev = Step(d); Assert.That(Whole(d, was), Is.True, $"{A} against {B}, {i}: after {string.Join(",", Kinds(ev))}"); }
                Assert.That(d.Winner, Is.Not.Null, $"{A} against {B}: the duel ends");
            }
            Assert.That(seen.Count, Is.EqualTo(decks.Count));
        }
    }
}
