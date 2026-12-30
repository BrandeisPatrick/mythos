// game/answers.test.js in C#. Cards set before may answer in the rival's turn: who is asked, what each card does then, and what a set spell is good for.
using System;
using System.Collections.Generic;
using System.Linq;
using NUnit.Framework;

namespace Mythos.Rules.Tests
{
    using static Mythos.Rules.Tests.Bench;
    using Info = Mythos.Rules.Monster;

    public sealed class AnswersTests
    {
        static readonly List<Info> cards = new List<Info> { Fact("low", 4, 1500, 1200), Fact("mid", 6, 2000, 1600), Fact("big", 8, 2800, 2400) };

        static Table Start(params string[] styles)
        {
            var d = Open(cards, Deck.Build(cards, null), Deck.Build(cards, null), 7, styles);
            d.Begin(); d.Turn = 3; d.Me.Hand = Pile(); d.Foe.Hand = Pile(); Minds(d, Mindset.Ask, Mindset.Ask);
            return d;
        }
        static Move Answer(int? z, int? p = null, int? id = null) => new Move { A = "answer", Z = z, P = p, Id = id };
        static Move Attack(int z, int? t = null) => new Move { A = "attack", Z = z, T = t };
        static Move Play(Card c, int? at = null) => new Move { A = "play", Id = c.Id, At = at };
        static Move Summon(Card c) => new Move { A = "summon", Id = c.Id };
        static Move Lay(Card c) => new Move { A = "set", Id = c.Id };
        static readonly Move Finish = new Move { A = "finish" };

        [Test(Description = "a card that can answer is set, is played from there, and needs no second place")]
        public void Set_and_played_from_there()
        {
            var c = Spell("hush"); var d = Start(); d.Me.Hand = Pile(c); d.Me.Back = new[] { null, Spell("pit"), Spell("pit"), Spell("pit"), Spell("pit") };
            Same(d.Do(Lay(c)), new Ev("set", 0, 0)); Assert.That(d.Me.Back[0], Is.SameAs(c)); Assert.That(d.Me.Hand.Count, Is.EqualTo(0));
            var ev = d.Do(Play(c)); Assert.That(ev[0].FromZone, Is.EqualTo(0)); Assert.That(d.Foe.Hushed, Is.True); Assert.That(d.Me.Back[0], Is.Null); Assert.That(d.Me.Grave.Last(), Is.SameAs(c));
            var y = Spell("way"); var w = Start("Fish", "Fish"); w.Me.Back = new[] { y, Spell("pit"), Spell("pit"), Spell("pit"), Spell("pit") }; Assert.That(w.CanPlay(y), Is.True); w.Do(Play(y)); Assert.That(w.On(0), Is.True); // the deck's own power opens where it lies
            var m = Spell("mirror"); var t = Start(); t.Me.Back[0] = m; Assert.That(t.CanPlay(m), Is.False); Refused(() => t.Do(Play(m)));
            var x = Spell("pit"); var f = Start(); f.Me.Hand = Pile(x); f.Me.Back = Five(() => Spell("pit")); Assert.That(f.CanSet(x), Is.False); Refused(() => f.Do(Lay(x)));
            Assert.That(f.CanSet(new Card { Type = "monster", Slug = "low", Id = 1 }), Is.False);
        }

        [Test]
        public void A_set_destination_must_be_open_and_the_card_must_be_settable()
        {
            var d = Start();
            var trap = Spell("pit");
            var draw = Spell("draw");
            d.Me.Hand = Pile(trap, draw);
            d.Me.Back[0] = Spell("mirror");
            foreach (int slot in new[] { -1, 0, Rule.Zones })
                Refused(d, new Move { A = "set", Id = trap.Id, Rear = slot });
            Refused(d, new Move { A = "set", Id = draw.Id, Rear = 3 });
            Same(d.Do(Lay(trap)), new Ev("set", 0, 1));
            Assert.That(d.Me.Back[1], Is.SameAs(trap));
        }

        [Test]
        public void Storm_Needle_answers_the_chosen_slot()
        {
            var d = Start();
            var trap = Spell("mirror");
            var previous = Spell("pit");
            d.Me.Hand = Pile(trap);
            d.Me.Back[0] = previous;
            d.Foe.Back[1] = Spell("bolt");
            var events = d.Do(new Move { A = "set", Id = trap.Id, Rear = 4 });
            Assert.That(events.First().Z, Is.EqualTo(4));
            Assert.That(d.Ask.Z, Is.EqualTo(4));
            Assert.That(d.Me.Back[4], Is.SameAs(trap));
            d.Do(Answer(1));
            Assert.That(d.Me.Back[4], Is.Null);
            Assert.That(d.Me.Back[0], Is.SameAs(previous));
            Assert.That(d.Me.Grave.Single().Id, Is.EqualTo(trap.Id));
        }

        [Test]
        public void A_legacy_set_ignores_the_summon_destination()
        {
            var d = Start();
            var card = Spell("dusk");
            card.Id = 30;
            d.Me.Hand = Pile(card);
            var move = ReadMove("{\"a\":\"set\",\"id\":30,\"to\":3}");
            Assert.That(move.Rear, Is.Null);
            Same(d.Do(move), new Ev("set", 0, 0));
            Assert.That(d.Me.Back[0], Is.SameAs(card));
        }

        [TestCase(null)]
        [TestCase(0)]
        [TestCase(3)]
        public void A_saved_set_keeps_its_destination(int? destination)
        {
            var s = Practice.Open("Hero");
            var trap = s.Game.Me.Hand.Single(c => c.Kind == "pit");
            var move = s.Options(trap).Single(o => o.Move.A == "set").Move;
            Assert.That(move.Rear, Is.Null);
            move.Rear = destination;
            if (!destination.HasValue) Assert.That(Write(move), Does.Not.Contain("\"rear\""));
            Assert.That(ReadMove(Write(move)).Rear, Is.EqualTo(destination));
            s.Step(move);
            var saved = s.Save();
            var loaded = Session.Load(saved);
            Assert.That(loaded.Game.Me.Back[destination ?? 0]?.Id, Is.EqualTo(trap.Id));
            Assert.That(loaded.Save(), Is.EqualTo(saved));
        }

        [Test(Description = "the duel waits for the one who is asked")]
        public void The_duel_waits()
        {
            var d = Start(); d.Me.Field[2] = Mon("mid"); d.Foe.Field[2] = Mon("low"); d.Foe.Back[1] = Spell("mirror");
            Same(d.Do(Attack(2, 2)), new Ev("ask", 1, 2) { When = "attack", T = 2, May = Zones(1) }); Assert.That(d.Foe.Field[2], Is.Not.Null);
            foreach (var m in new[] { Finish, Attack(2, 2), Answer(1, p: 0), Answer(3, p: 1) }) Refused(d, m);
            var on = d.Do(Answer(null, p: 1)); Assert.That(Kinds(on), Is.EqualTo(new[] { "battle", "destroy", "life" })); Assert.That(d.Ask, Is.Null); Assert.That(d.Foe.Back[1].Kind, Is.EqualTo("mirror"), "whoever passes keeps the card");
            Refused(() => d.Do(Answer(null, p: 1)));
        }

        [Test(Description = "what each card answers")]
        public void What_each_card_answers()
        {
            Table At(string k, Card foe = null) { var x = Start(); x.Me.Field[2] = Mon("mid"); x.Foe.Field[2] = foe ?? Mon("low"); x.Foe.Back[0] = Spell(k); return x; }
            var d = At("mirror"); d.Do(Attack(2, 2)); Assert.That(Kinds(d.Do(Answer(0))), Is.EqualTo(new[] { "snare", "destroy" })); Assert.That(d.Me.Field[2], Is.Null); Assert.That(d.Foe.Field[2], Is.Not.Null);
            d = At("hush"); d.Me.Field[1] = Mon("big"); d.Do(Attack(2, 2)); Assert.That(Kinds(d.Do(Answer(0))), Is.EqualTo(new[] { "snare", "hush" })); Assert.That(d.CanAttack(1), Is.False, "the battle is over for this turn");
            Assert.That(d.Me.Field[2] != null && d.Foe.Field[2] != null, Is.True); d.Do(Finish); d.Do(Finish); Assert.That(d.CanAttack(1), Is.True, "and only for this one");
            d = At("equip"); d.Do(Attack(2, 2)); var ev = d.Do(Answer(0)); Assert.That(Kinds(ev), Is.EqualTo(new[] { "snare", "boost", "battle", "destroy", "life" })); Assert.That(d.Me.Field[2], Is.Null, "2000 runs into 1500 + 700"); Assert.That(d.Me.Life, Is.EqualTo(Rule.Life - 200));
            foreach (bool hidden in new[] { false, true }) { d = At("equip", Mon("low", pos: "def", hidden: hidden)); Assert.That(d.Do(Attack(2, 2))[0].E, Is.Not.EqualTo("ask"), "a blade only helps who stands in attack"); }
            var c = InHand("low"); d = At("pit"); d.Me.Field[2] = null; d.Me.Hand = Pile(c); Assert.That(Kinds(d.Do(Summon(c))), Is.EqualTo(new[] { "summon", "ask" })); Assert.That(Kinds(d.Do(Answer(0))), Is.EqualTo(new[] { "snare", "destroy" })); Assert.That(d.Me.Grave.Last().Slug, Is.EqualTo("low"));
            foreach (var k in new[] { "mend", "burn", "gale", "field" }) { d = At(k); Assert.That(d.Do(Attack(2, 2))[0].E, Is.Not.EqualTo("ask"), $"{k} is only a bluff"); }
        }

        [Test(Description = "the question says in a few words what the card would do now, and what both answers bring")]
        public void The_question_in_a_few_words()
        {
            Table At(string k, Card foe = null) { var x = Start(); x.Me.Field[2] = Mon("mid"); if (foe != null) x.Foe.Field[2] = foe; x.Foe.Back[0] = Spell(k); x.Foe.Hand = Pile(Spell("pit")); return x; }
            string Strike(Table x, int? t) { x.Do(Attack(2, t)); return Brief(x, x.Foe.Back[0].Kind); }
            Assert.That(Strike(At("mirror"), null), Is.EqualTo("Destroy the attacker. | use: skull 2000 | pass: heart −2000"), "the blow goes at the player");
            Assert.That(Strike(At("mirror", Mon("low")), 2), Is.EqualTo("Destroy the attacker. | use: skull 2000 | pass: skull 1500"), "his own one would fall");
            Assert.That(Strike(At("hush", Mon("low", pos: "def", hidden: true)), 2), Does.EndWith("| pass: skull 1200"), "he knows his own face-down one");
            Assert.That(Strike(At("equip", Mon("big")), 2), Does.EndWith("| pass: -"), "the attacker would run into a greater one: nothing to fear");
            var c = InHand("low"); var d = At("pit"); d.Me.Field[2] = null; d.Me.Hand = Pile(c); d.Do(Summon(c)); Assert.That(Brief(d, "pit"), Is.EqualTo("Destroy it. | use: skull 1500 | pass: -"));
            var s = Spell("smite"); var e = At("deny", Mon("big")); e.Me.Hand = Pile(s); e.Do(Play(s, at: 2)); Assert.That(Brief(e, "deny"), Is.EqualTo("That card does nothing. | use: hand −1 | pass: skull 2800"));
            foreach (var k in new[] { "mirror", "pit", "deny", "hush", "equip", "dusk", "bolt" }) { Assert.That(Book.Spells.ContainsKey(k), Is.True, k); Assert.That(Why.Brief(d, k).Does.Split(' ').Length, Is.LessThanOrEqualTo(5), k); }
        }

        /// What Why.Brief says about this card, as one text: what it does, and the sign and the number under both answers; "-" where there is nothing.
        static string Brief(Duel d, string kind)
        {
            var b = Why.Brief(d, kind);
            return $"{b.Does} | use: {Foot(b.Use)} | pass: {Foot(b.Pass)}";
        }
        static string Foot(Why.Sign s) => s == null ? "-" : $"{s.Name} {s.Text}";

        [Test(Description = "without anyone to ask, the first trap goes off by itself; the computer decides at once")]
        public void Without_anyone_to_ask()
        {
            var d = Start(); Minds(d, Mindset.None, Mindset.None); d.Me.Field[2] = Mon("mid"); d.Foe.Back = new[] { Spell("hush"), Spell("mirror"), null, null, null }; Assert.That(Kinds(d.Attack(2)), Is.EqualTo(new[] { "snare", "destroy" })); Assert.That(d.Foe.Back[0].Kind, Is.EqualTo("hush"));
            d = Start(); Minds(d, Mindset.Ask, Mindset.Computer); d.Me.Field[2] = Mon("mid"); d.Foe.Field[1] = Mon("low"); d.Foe.Back[0] = Spell("equip"); Assert.That(d.Do(Attack(2, 1))[0].Kind, Is.EqualTo("equip"), "the blade turns this one");
            d = Start(); Minds(d, Mindset.Ask, Mindset.Computer); d.Me.Field[2] = Mon("low"); d.Foe.Back[0] = Spell("hush"); d.Foe.Field[1] = Mon("low", pos: "def", hidden: true); Assert.That(d.Do(Attack(2, 1))[0].E == "ask", Is.False);
        }

        [Test(Description = "whole duels: both sides answer, nothing is lost or doubled, and two devices agree")]
        public void Whole_duels_with_answers()
        {
            var names = Book.Styles.Keys.ToList(); var used = new HashSet<string>();
            var known = new[] { "summon", "play", "attack", "turn", "set", "power", "dock", "wind", "split", "call", "answer", "finish" }; // the moves of Duel.Do
            for (int seed = 1; seed <= 60; seed++)
            {
                string one = names[seed % names.Count], two = names[(seed * 7 + 3) % names.Count];
                Table Fresh() { var d = Open(cards, Deck.Build(cards, one), Deck.Build(cards, two), seed, one, two); Minds(d, Mindset.Ask, Mindset.Ask); d.Begin(); return d; }
                Table a = Fresh(), b = Fresh(); int n = a.Ids;
                for (int i = 0; a.Winner == null; i++)
                {
                    Assert.That(i, Is.LessThan(3000)); Move m;
                    if (a.Ask != null) m = Answer(Mind.Reply(a, a.Ask), p: a.Ask.P); else { m = Sent(a, Mind.Think(a)); m.P = a.Player; }
                    var text = Write(m); Assert.That(known, Does.Contain(m.A)); if (m.A == "answer" && m.Z != null) used.Add(a.Side[m.P.Value].Back[m.Z.Value].Kind); if (m.A == "set") used.Add("set");
                    a.Do(m); b.Do(ReadMove(text)); Assert.That(Sum(b), Is.EqualTo(Sum(a)), $"{one},{two} {seed}: {text}");
                    Assert.That(Whole(a, n), Is.True, $"{one},{two} {seed}: cards lost or doubled after {text}");
                }
            }
            foreach (var k in new[] { "set", "mirror", "pit", "hush", "equip", "deny", "dusk", "bolt" }) Assert.That(used.Contains(k), Is.True, $"{k} was used");
        }

        [Test(Description = "with a single other card in the hand its owner is still asked about Severed Word, and with none he is not")]
        public void Severed_Word_needs_a_card()
        {
            foreach (int n in new[] { 0, 1 })
            {
                var d = Start("Fish", "Undead"); Minds(d, Mindset.Ask, Mindset.Computer); d.Me.Hand = n == 0 ? Pile() : Pile(Spell("mend")); d.Me.Field[0] = Mon("big"); d.Foe.Field[0] = Mon("big"); d.Me.Back[1] = Spell("deny"); d.Foe.Back[0] = Spell("dusk"); d.Do(Attack(0, 0));
                if (n == 0) { Assert.That(d.Ask, Is.Null); Assert.That(d.Me.Field[0].Hidden, Is.True); continue; }
                Assert.That($"{d.Ask.P} {d.Ask.When} {d.Ask.Kind}", Is.EqualTo("0 open dusk")); Assert.That(d.Ask.May, Is.EqualTo(new[] { 1 }));
                d.Do(Answer(1, id: d.Me.Hand[0].Id)); Assert.That(d.Me.Hand.Count, Is.EqualTo(0)); Assert.That(d.Foe.Field[0], Is.Null, "the curtain is stopped, the blow lands");
            }
        }

        [Test(Description = "the computer does not hide: behind, a new monster stands open and strikes what it can beat, and who acts when it comes is not set")]
        public void The_computer_does_not_hide()
        {
            var more = new[] { Fact("tiny", 3, 1000, 800), Fact("umbrisse", 4, 1100, 1100) }; var d = Start("Fish", "Fish"); Know(d, more); Minds(d, Mindset.Computer, Mindset.Computer); d.Me.Life = 3000; d.Foe.Life = 7000;
            d.Me.Hand = Pile(InHand("low")); d.Foe.Field[0] = Mon("mid", pos: "atk"); d.Foe.Field[1] = Mon("tiny"); for (int i = 0; i < 6 && d.Player == 0; i++) Step(d);
            Assert.That(d.Side[1].Field[1], Is.Null, "the small one is beaten, the strong one beside it does not frighten");
            var u = Start("Undead", "Fish"); Know(u, more); Minds(u, Mindset.Computer, Mindset.Computer); u.Me.Hand = Pile(InHand("umbrisse")); u.Foe.Hand = Pile(Spell("mend")); u.Foe.Field[0] = Mon("big"); Mind.Think(u)(); Assert.That(u.Me.Field.First(m => m != null).Hidden, Is.False);
        }
    }
}
