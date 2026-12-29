// game/why.test.js in C#: whatever cannot be done says why, in words short enough for a button.
using System;
using System.Collections.Generic;
using System.Linq;
using NUnit.Framework;

namespace Mythos.Rules.Tests
{
    using static Mythos.Rules.Tests.Bench;
    using Info = Mythos.Rules.Monster;

    public sealed class WhyTests
    {
        [Test(Description = "whatever cannot be done says why, and whatever can be done says nothing")]
        public void Says_why()
        {
            var names = Book.Styles.Keys.Where(n => Of(n, Soon).Count >= 6).ToList(); var decks = names.ToDictionary(n => n, n => Deck.Build(Of(n, Soon), n)); var seen = new Dictionary<string, int>();
            void Fits(Why.No no, bool can, string what)
            {
                var say = no == null ? null : no.Say ?? $"cost {no.Cost}{(no.Rider != null ? " or rider" : "")}"; Assert.That(no == null, Is.EqualTo(can), $"{what}: {say}");
                if (say != null) seen[say] = (seen.TryGetValue(say, out int k) ? k : 0) + 1;
            }
            for (int s = 1; s <= 184; s++)
            {
                string one = names[s % names.Count], other = names[(s * 7 + 3) % names.Count], two = $"{one},{other}"; var d = Open(Soon, decks[one], decks[other], s, one, other); Minds(d, Mindset.Computer, Mindset.Computer); d.Begin();
                for (int i = 0; d.Winner == null && i < 2000; i++)
                {
                    foreach (var c in d.Me.Hand.Concat(d.Me.Back.Where(b => b != null && !b.Up && b.Slug == null)).ToList())
                    {
                        var no = Why.Of(d, c);
                        if (c.Type == "monster")
                        {
                            if (d.Me.Style == "Clockwork") Fits(no.Wind, d.Winds(id: c.Id) != null, $"{c.Slug} Wind");
                            if (d.Me.Style == "Tech" || d.Me.Style == "Candy" && d.Me.Field.Any(m => d.Has(m, "tiers"))) Fits(no.Dock, d.CanDock(c), $"{c.Slug} Dock"); else Assert.That(no.Dock, Is.Null);
                            Fits(no.Summon, d.CanSummon(c) && d.Openly(c), $"{two} {c.Slug} Summon"); Fits(no.Set, d.CanSummon(c), $"{c.Slug} Set"); continue;
                        }
                        bool trap = c.Kind == "mirror" || c.Kind == "pit" || c.Kind == "deny"; if (!trap) Fits(no.Play, d.CanPlay(c), $"{two} {c.Kind} Play");
                        if (d.Me.Hand.Contains(c) && d.Answers(c)) Fits(no.Set, d.CanSet(c), $"{c.Kind} Set");
                    }
                    for (int z = 0; z < d.Me.Field.Length; z++)
                    {
                        var m = d.Me.Field[z]; if (m == null) continue; var no = Why.Of(d, z);
                        if (m.Pos == "atk") Fits(no.Attack, d.CanAttack(z), $"{two} {m.Slug} Attack"); Fits(no.Turn, d.CanTurn(z), $"{m.Slug} Turn");
                        if (d.Fx(m)?.When == "main") Fits(no.Power, d.CanStart(z), $"{two} {m.Slug} Power");
                        if (d.Me.Style == "Clockwork" && !m.Token && !Deck.IsAce(d.Info(m))) Fits(no.Wind, d.Winds(z) != null, $"{m.Slug} Wind");
                        if (no.By != null) Assert.That(d.Foe.Field[no.By.Value], Is.Not.Null, "somebody stands there");
                    }
                    foreach (var x in d.Calls())
                    {
                        var call = Book.Styles[d.Me.Style].Call;
                        Fits(Why.Of(d, x).Call, x.Ok && (call == "stack" || call == "sum" || d.Me.Hand.Any(c => c.Kind == "make")), $"{two} {x.Card.Slug} Call");
                    }
                    Step(d);
                }
            }
            Assert.That(seen.Count, Is.GreaterThan(30), string.Join(", ", seen.Keys));
            foreach (var x in new[] { "You already summoned this turn", "cost 2", "cost 2 or rider", "No open zone", "Only face-down this turn", "Has attacked this turn", "Effect already used", "No attack in the first turn", "Cannot attack this turn", "Has just arrived", "No target to destroy", "Available from your second turn", "Already on the field", "Already used this turn", "One small shark is missing", "Wind the clock to twelve", "No Sunrise in your hand", "Carries the sun", "Holdfast is missing", "You need a face-up machine" })
                Assert.That(seen.ContainsKey(x), Is.True, $"never said: {x}");
            Assert.That(seen.ContainsKey("No valid target"), Is.False, "every card has its own reason");
            foreach (var x in seen.Keys) Assert.That(x.Length, Is.LessThanOrEqualTo(34), $"{x}: too long to be read at a glance");
        }

        [Test(Description = "what the fan says is missing is always a card of this game")] // on the list the game loads, which has fewer monsters than the rules know
        public void The_missing_one_is_known()
        {
            int n = 0;
            foreach (var deck in new[] { "Topology", "Kitchen", "Dragon", "Hero" })
                foreach (var one in new Info[] { null }.Concat(Of(deck).Where(c => !c.Extra)))
                {
                    var d = Open(All, Deck.Build(Of(deck), deck), Deck.Build(Of("Fish"), "Fish"), 1, deck, "Fish"); d.Me.Hand = Pile(); if (one != null) d.Me.Field[0] = Mon(one.Slug, id: 9001);
                    foreach (var x in d.Calls(0)) foreach (var slug in x.Missing) { n++; Assert.That(d.Cards.ContainsKey(slug), Is.True, $"{deck}: {slug} is missing, but nobody knows him"); }
                }
            Assert.That(n, Is.GreaterThan(20));
        }
    }
}
