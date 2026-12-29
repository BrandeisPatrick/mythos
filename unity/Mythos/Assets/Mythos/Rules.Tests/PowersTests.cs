// game/powers.test.js in C#: monsters that are started, targets that are chosen, three more answers and their chains, help for whoever has lost the table, six cards at the end.
using System;
using System.Collections.Generic;
using System.Linq;
using NUnit.Framework;

namespace Mythos.Rules.Tests
{
    using static Mythos.Rules.Tests.Bench;
    using static Mythos.Rules.Tests.BenchAces;
    using Info = Mythos.Rules.Monster;

    public sealed class PowersTests
    {
        static readonly Info Low = Fact("low", 4, 1500, 1200), Big = Fact("big", 8, 2800, 2400);
        static readonly List<Info> Everybody = new List<Info> { Low, Big }.Concat(All).Concat(Old).ToList();
        /// The decks that are more than a sketch.
        static List<string> Decks => Book.Styles.Keys.Where(n => All.Count(c => c.Deck == n) > 4).ToList();

        /// The third turn, both hands empty, both sides are asked.
        static Table Fight(params string[] styles)
        {
            var two = Deck.Build(new List<Info> { Low, Big }, null); var d = Bench.Open(Everybody, two, Deck.Build(new List<Info> { Low, Big }, null), 7, styles);
            d.Begin(); d.Turn = 3; d.Me.Hand = Pile(); d.Foe.Hand = Pile(); Asked(d);
            return d;
        }
        /// The same, and the computer answers for both sides.
        static Table Match(params string[] styles) { var d = Fight(styles); Played(d); return d; }
        static List<Card> Spells(params string[] kinds) => kinds.Select(k => Spell(k)).ToList();
        static int Draws(IEnumerable<Ev> ev) => ev.Count(e => e.E == "draw");
        /// The computer plays the turn of the first player; who has won, or null.
        static int? Turn(Duel d, int steps = 12, int? tricks = null) { for (int i = 0; i < steps && d.Winner == null && d.Player == 0; i++) Step(d, tricks); return d.Winner; }

        [Test(Description = "every finished monster lies in its deck, and every deck holds two cards or more that can answer")]
        public void Every_deck_can_answer()
        {
            Assert.That(Decks.Count, Is.GreaterThanOrEqualTo(13));
            foreach (var n in Decks)
            {
                var l = Deck.Build(Of(n), n); foreach (var c in All.Where(x => x.Deck == n && x.Role != "token")) Assert.That(l.Any(x => x.Slug == c.Slug), Is.True, c.Slug);
                Assert.That(l.Count(c => c.Kind != null && Book.Answers.Contains(c.Kind)), Is.GreaterThanOrEqualTo(2), $"{n} can answer");
                Assert.That(l.Count(c => new[] { "deny", "dusk", "bolt", "mirror", "pit", "hush" }.Contains(c.Kind)), Is.GreaterThanOrEqualTo(2), $"{n} without the blade");
            }
        }

        [Test(Description = "one effect, one owner: what is the heart of a deck is found in that deck alone")]
        public void One_effect_one_owner()
        {
            var decks = Decks; var some = Soon.Where(c => Book.Effects.ContainsKey(c.Slug) && decks.Contains(c.Deck)).ToList();
            Func<Func<Effect, bool>, string[]> at = ok => some.Where(c => ok(Book.Effects[c.Slug])).Select(c => c.Deck).Distinct().OrderBy(n => n, StringComparer.Ordinal).ToArray();
            var heart = new Dictionary<string, Func<Effect, bool>[]>
            {
                ["Norse"] = new Func<Effect, bool>[] { f => f.Cost == "life" }, ["Magician"] = new Func<Effect, bool>[] { f => f.Cost == "give" && f.Pay == 2 }, ["Undead"] = new Func<Effect, bool>[] { f => f.Deed == "pupil" },
                ["Fish"] = new Func<Effect, bool>[] { f => f.Deed == "spit" }, ["Candy"] = new Func<Effect, bool>[] { f => f.Deed == "tiers" }, ["Shadow"] = new Func<Effect, bool>[] { f => f.Deed == "hide" },
                ["Clockwork"] = new Func<Effect, bool>[] { f => f.Deed == "bell" }, ["Egypt"] = new Func<Effect, bool>[] { f => f.Deed == "wrap" }, ["Bird"] = new Func<Effect, bool>[] { f => f.Deed == "lift" },
                ["Puppet"] = new Func<Effect, bool>[] { f => f.Deed == "feud" }, ["Topology"] = new Func<Effect, bool>[] { f => f.Deed == "face" }, ["Hero"] = new Func<Effect, bool>[] { f => f.When == "leave" },
                ["Racer"] = new Func<Effect, bool>[] { f => f.Deed == "pierce" }, ["Starship"] = new Func<Effect, bool>[] { f => f.Deed == "mark" }, ["Dragon"] = new Func<Effect, bool>[] { f => f.When == "gone", f => f.Deed == "land" },
                ["Myth"] = new Func<Effect, bool>[] { f => f.Deed == "columns" },
            };
            foreach (var n in heart.Keys) for (int i = 0; i < heart[n].Length; i++) Assert.That(at(heart[n][i]), Is.EqualTo(new[] { n }), $"{n}, {i + 1}");
            Assert.That(at(f => f.Cost == "give" && f.Pay == 0), Is.Empty, "whoever gives up a comrade gives up a servant of his own deck"); Assert.That(at(f => f.Deed == "soar" || f.Deed == "lock"), Is.Empty, "the whole deck flies, the whole fleet takes aim");
            Assert.That(at(f => f.Deed == "hard"), Is.Empty); Assert.That(at(f => f.Deed == "call"), Is.EqualTo(new[] { "Sports" }));
            Assert.That(some.Where(c => Book.Effects[c.Slug].Deed == "draw").GroupBy(c => c.Deck).Where(g => g.Count() > 1).Select(g => g.Key), Is.Empty, "one monster of a deck at most draws");
        }

        [Test(Description = "whoever begins a turn without a monster against some draws one card more, but not in the first turn")]
        public void Help_for_an_empty_table()
        {
            var d = Fight(); Func<int> draws = () => Draws(d.Do(ToFinish())); d.Foe.Hand = Pile(); Assert.That(draws(), Is.EqualTo(1), "both fields are empty"); d.Me.Field[0] = Mon("low"); Assert.That(draws(), Is.EqualTo(2)); Assert.That(d.Me.Hand.Count, Is.EqualTo(2));
            d.Me.Field[0] = Mon("low"); Assert.That(draws(), Is.EqualTo(1), "both have one"); d.Foe.Field = Places(); d.Foe.Deck.RemoveRange(2, d.Foe.Deck.Count - 2); var ev = d.Do(ToFinish()); Assert.That(Draws(ev), Is.EqualTo(1), "never the last card"); Assert.That(d.Winner, Is.Null);
            var two = new List<Info> { Low, Big }; var e = Bench.Open(Everybody, Deck.Build(two, null), Deck.Build(two, null), 7); e.Begin(); var c = e.Me.Hand.First(x => x.Slug == "low"); e.Summon(c.Id); Assert.That(Draws(e.Finish()), Is.EqualTo(1), "the second player starts like the first");
        }

        [Test(Description = "six cards stay in the hand at the end of the turn")]
        public void Six_cards_stay()
        {
            var d = Fight(); var l = Spells("burn", "mend", "gale", "hush", "draw", "smite", "field", "equip"); d.Me.Hand = l.ToList();
            Refused(d, ToFinish(l[0].Id, l[1].Id, l[2].Id)); Refused(d, ToFinish(1)); var ev = d.Do(ToFinish(l[7].Id, l[4].Id));
            Assert.That(Kinds(ev).Take(2), Is.EqualTo(new[] { "drop", "drop" })); Assert.That(d.Foe.Hand.Select(c => c.Id), Is.EqualTo(l.Where((c, i) => i != 7 && i != 4).Select(c => c.Id))); Assert.That(d.Foe.Grave.Count, Is.EqualTo(2));
            var e = Fight(); e.Me.Ground = Spell("field"); e.Me.Hand = Spells("burn", "draw", "field", "smite", "equip", "sign", "burn"); e.Finish(); Assert.That(e.Foe.Hand.Count, Is.EqualTo(Rule.Most)); Assert.That(e.Foe.Grave[0].Kind, Is.EqualTo("field"), "left alone, the least useful goes");
            Refused(e, ToFinish(e.Me.Hand[0].Id));
        }

        [Test(Description = "some small ones count as two when they are given up")]
        public void Some_count_as_two()
        {
            var d = Fight(); var b = InHand("big"); d.Me.Hand = Pile(b); d.Me.Field[1] = Mon("zephrax"); Assert.That(d.CanSummon(b), Is.True); d.Me.Field[2] = Mon("low"); Refused(d, ToSummon(b, tributes: Zones(2))); Refused(d, ToSummon(b, tributes: Zones(1, 2)));
            d.Do(ToSummon(b, tributes: Zones(1))); Assert.That(Stand(d.Me), Is.EqualTo(2)); Assert.That(d.Me.Grave.Count, Is.EqualTo(1));
            var e = Fight(); var c = InHand("big"); e.Me.Hand = Pile(c); e.Me.Field[1] = Mon("low"); Assert.That(e.CanSummon(c), Is.False);
        }

        [Test(Description = "the ground and what lies behind can be taken away")]
        public void Ground_and_back_can_go()
        {
            var d = Fight(); var g = Spell("gale"); d.Me.Hand = Pile(g); Assert.That(d.CanPlay(g), Is.False); d.Foe.Ground = Spell("field"); d.Foe.Field[0] = Mon("low"); Assert.That(d.Atk(1, d.Foe.Field[0]), Is.EqualTo(1500 + Book.Spells["field"].N)); Assert.That(d.CanPlay(g), Is.True); d.Foe.Back[1] = Spell("pit");
            var ev = d.Do(ToPlay(g)); Same(new[] { ev.Last() }, new Ev("gale", 1) { N = 2, AtList = Zones(1, 5), Ground = true }); Assert.That(d.Foe.Ground, Is.Null); Assert.That(d.Atk(1, d.Foe.Field[0]), Is.EqualTo(1500)); Assert.That(d.Foe.Grave.Count, Is.EqualTo(2));
            var f = Fight(); var b = Spell("bolt"); f.Me.Hand = Pile(b); f.Foe.Ground = Spell("field"); f.Foe.Back[3] = Up("way"); Refused(f, ToPlay(b, at: 2)); f.Do(ToPlay(b, at: 5)); Assert.That(f.Foe.Ground, Is.Null); Assert.That(f.Foe.Back[3], Is.Not.Null);
        }

        [Test(Description = "who is hit is chosen; left open, it is the strongest that lies open")]
        public void Who_is_hit_is_chosen()
        {
            var d = Fight(); Minds(d, Mindset.None, Mindset.None); Card a = Spell("smite"), b = Spell("smite"); d.Me.Hand = Pile(a, b); d.Foe.Field[0] = Mon("low"); d.Foe.Field[1] = Mon("big", "def", hidden: true); d.Foe.Field[2] = Mon("low", plus: 100);
            d.Play(a.Id); Assert.That(d.Foe.Field[2], Is.Null); Refused(d, ToPlay(b, at: 4)); d.Do(ToPlay(b, at: 1)); Assert.That(d.Foe.Field[1], Is.Null); Assert.That(d.Foe.Field[0], Is.Not.Null);
            var f = Fight("Fish", "Fish"); var c = Spell("sign"); f.Me.Hand = Pile(c); f.Foe.Field[0] = Mon("low"); f.Foe.Field[4] = Mon("big"); f.Do(ToPlay(c, at: 0)); Assert.That(f.Foe.Field[0], Is.Null); Assert.That(f.Foe.Hand.Count, Is.EqualTo(1)); Assert.That(f.Foe.Field[4], Is.Not.Null);
            var e = Fight(); var m = InHand("sorbelle"); e.Me.Hand = Pile(m); e.Foe.Field[0] = Mon("big", "def", hidden: true); e.Foe.Field[1] = Mon("low"); e.Do(ToSummon(m)); Assert.That(e.Foe.Field[1].Stuck, Is.EqualTo(1), "nobody picks out a hidden one"); Assert.That(e.Foe.Field[0].Stuck, Is.EqualTo(0));
        }

        [Test(Description = "Severed Word stops a spell for a card from the hand, and another one stops that")]
        public void Severed_Word()
        {
            Func<(Table, Card)> set = () => { var x = Fight(); var burn = Spell("burn"); x.Me.Hand = Pile(burn, Spell("mend")); x.Foe.Back[2] = Spell("deny"); x.Foe.Hand = Pile(InHand("low"), InHand("big")); return (x, burn); };
            var (d, c) = set(); Assert.That(Kinds(d.Do(ToPlay(c))), Is.EqualTo(new[] { "spell", "ask" })); Assert.That(d.Ask.Kind, Is.EqualTo("burn")); Refused(d, ToAnswer(2, 1));
            var paid = d.Foe.Hand[1]; var ev = d.Do(ToAnswer(2, paid.Id)); Assert.That(Kinds(ev), Is.EqualTo(new[] { "snare", "drop", "stopped" })); Assert.That(d.Foe.Life, Is.EqualTo(Rule.Life)); Assert.That(Names(d.Foe.Hand), Is.EqualTo(new[] { "low" })); Assert.That(d.Me.Grave.Last(), Is.SameAs(c)); Assert.That(d.Chain, Is.Null);
            (d, c) = set(); d.Do(ToPlay(c)); d.Do(ToAnswer(null)); Assert.That(d.Foe.Life, Is.EqualTo(Rule.Life - Book.Spells["burn"].N));
            (d, c) = set(); d.Me.Back[0] = Spell("deny"); d.Do(ToPlay(c)); Assert.That(Kinds(d.Do(ToAnswer(2))), Is.EqualTo(new[] { "snare", "drop", "ask" })); Assert.That(d.Ask.P, Is.EqualTo(0)); Assert.That(d.Ask.When, Is.EqualTo("open"));
            Assert.That(Kinds(d.Do(ToAnswer(0))), Is.EqualTo(new[] { "snare", "drop", "stopped", "life" })); Assert.That(d.Foe.Life, Is.EqualTo(Rule.Life - Book.Spells["burn"].N));
            (d, c) = set(); d.Foe.Hand = Pile(); Assert.That(Kinds(d.Do(ToPlay(c))), Does.Not.Contain("ask"), "without a card to give it stays closed");
            var m = Fight("Magician", "Fish"); m.Me.Back[0] = Up("way"); var s = Spell("burn"); m.Me.Hand = Pile(s); m.Foe.Back[2] = Spell("deny"); m.Foe.Hand = Pile(InHand("low")); m.Do(ToPlay(s)); m.Do(ToAnswer(2)); Assert.That(Stand(m.Me), Is.EqualTo(0), "a stopped spell leaves no ink");
        }

        [Test(Description = "a chain in the battle: mirror, word against it, word against that")]
        public void Chain_in_the_battle()
        {
            Func<Table> set = () => { var x = Fight(); x.Me.Field[2] = Mon("big"); x.Foe.Back[0] = Spell("mirror"); x.Me.Back[0] = Spell("deny"); x.Me.Hand = Pile(InHand("low")); return x; };
            var d = set(); d.Do(ToAttack(2)); Assert.That(Kinds(d.Do(ToAnswer(0, p: 1))), Is.EqualTo(new[] { "snare", "ask" })); var ev = d.Do(ToAnswer(0, p: 0)); Assert.That(Kinds(ev), Is.EqualTo(new[] { "snare", "drop", "stopped", "battle", "life" }));
            Assert.That(d.Me.Field[2], Is.Not.Null); Assert.That(d.Foe.Life, Is.EqualTo(Rule.Life - 2800));
            d = set(); d.Foe.Back[1] = Spell("deny"); d.Foe.Hand = Pile(InHand("low")); d.Do(ToAttack(2)); d.Do(ToAnswer(0)); d.Do(ToAnswer(0)); Assert.That(d.Ask.P, Is.EqualTo(1)); Assert.That(Kinds(d.Do(ToAnswer(1))), Is.EqualTo(new[] { "snare", "drop", "stopped", "destroy" }));
            Assert.That(d.Me.Field[2], Is.Null); Assert.That(d.Foe.Life, Is.EqualTo(Rule.Life));
            d = set(); d.Do(ToAttack(2)); d.Do(ToAnswer(0)); d.Do(ToAnswer(null)); Assert.That(d.Me.Field[2], Is.Null);
        }

        [Test(Description = "Curtain of Dusk: an attacker stops, a newcomer keeps silent, and in your own turn it opens the way")]
        public void Curtain_of_Dusk()
        {
            var d = Fight(); d.Me.Field[2] = Mon("big"); d.Foe.Back[0] = Spell("dusk"); d.Do(ToAttack(2)); var ev = d.Do(ToAnswer(0)); Assert.That(Kinds(ev), Is.EqualTo(new[] { "snare", "position" })); Assert.That(ev[1].Hidden, Is.True); Assert.That(d.Foe.Life, Is.EqualTo(Rule.Life));
            var m = d.Me.Field[2]; Assert.That(m.Hidden && m.Pos == "def", Is.True); Assert.That(d.CanTurn(2), Is.False); d.Do(ToFinish()); d.Do(ToFinish()); Assert.That(d.CanTurn(2), Is.True, "in the next turn it may rise again");
            d = Fight(); var w = InHand("wraithel"); d.Me.Hand = Pile(w); d.Foe.Hand = Pile(InHand("low")); d.Foe.Back[0] = Spell("dusk"); d.Do(ToSummon(w)); d.Do(ToAnswer(0)); Assert.That(d.Foe.Hand.Count, Is.EqualTo(1), "no card is lost"); Assert.That(One(d.Me).Hidden, Is.True);
            d = Fight(); var c = Spell("dusk"); d.Me.Hand = Pile(c); d.Me.Field[0] = Mon("low"); d.Foe.Field[3] = Mon("big"); Refused(d, ToPlay(c, at: 1)); d.Do(ToPlay(c, at: 5)); Assert.That(d.Me.Field[0].Hidden, Is.True, "also one of your own");
        }

        [Test(Description = "Storm Needle takes the card that is laid down in the rival’s turn")]
        public void Storm_Needle_takes_what_is_laid_down()
        {
            var d = Fight("Fish", "Fish"); var c = Spell("way"); d.Me.Hand = Pile(c); d.Foe.Back[0] = Spell("bolt"); d.Do(ToPlay(c)); Assert.That(Kinds(d.Do(ToAnswer(0))), Is.EqualTo(new[] { "snare", "stopped" })); Assert.That(d.On(0), Is.False); Assert.That(d.Me.Grave.Last(), Is.SameAs(c));
            d = Fight(); c = Spell("pit"); d.Me.Hand = Pile(c); d.Foe.Back[0] = Spell("bolt"); Assert.That(Kinds(d.Do(ToSet(c))), Is.EqualTo(new[] { "set", "ask" })); d.Do(ToAnswer(0)); Assert.That(d.Me.Back[0], Is.Null); Assert.That(d.Me.Grave.Last().Kind, Is.EqualTo("pit"));
            d = Fight(); c = Spell("burn"); d.Me.Hand = Pile(c); d.Foe.Back[0] = Spell("bolt"); Assert.That(Kinds(d.Do(ToPlay(c))), Does.Not.Contain("ask"), "what does not stay cannot be hit");
        }

        [Test(Description = "Storm Needle finds nothing where the card it was meant for has just been opened")]
        public void Storm_Needle_finds_nothing()
        {
            var d = Fight(); var c = Spell("bolt"); d.Me.Hand = Pile(c, InHand("low")); d.Me.Back[0] = Spell("deny"); d.Foe.Back[1] = Spell("deny"); d.Foe.Hand = Pile(InHand("low")); d.Do(ToPlay(c, at: 1)); d.Do(ToAnswer(1));
            Assert.That(Kinds(d.Do(ToAnswer(0))), Is.EqualTo(new[] { "snare", "drop", "stopped" })); Assert.That(d.Me.Grave.Last().Kind, Is.EqualTo("bolt"));
        }

        // This one at the first place, against a small and a great one.
        static Table At(string slug, params string[] styles) { var d = Fight(styles); d.Me.Field[0] = Mon(slug); d.Foe.Field[1] = Mon("low"); d.Foe.Field[2] = Mon("big"); return d; }

        [Test(Description = "powers are started once a turn, for a price, and hit what was chosen")]
        public void Powers_have_a_price()
        {
            var d = At("cindermaw"); Refused(d, ToPower(0, 2)); var ev = d.Do(ToPower(0, 1)); Same(new[] { ev[0] }, new Ev("effect", 0, 0) { Slug = "cindermaw", Main = true }); Assert.That(d.Foe.Field[1], Is.Null); Assert.That(d.CanAttack(0), Is.False, "instead of attacking"); Refused(d, ToPower(0));
            d.Do(ToFinish()); d.Do(ToFinish()); Assert.That(d.CanAttack(0), Is.True); d.Me.Field[0].Attacked = true; Assert.That(d.CanStart(0), Is.False, "whoever has attacked cannot do something else instead");
            d = At("anubrax"); d.Do(ToPower(0, 1)); Assert.That(d.Me.Life, Is.EqualTo(Rule.Life - 1000)); Assert.That(d.CanAttack(0), Is.True); d = At("anubrax"); d.Me.Life = 1000; Assert.That(d.CanStart(0), Is.False);
            d = At("thalgrim"); Assert.That(d.CanStart(0), Is.False, "nobody to give up"); d.Me.Field[3] = Mon("low"); Refused(d, ToPower(0, 2)); Refused(d, ToPower(0, 2, tributes: Zones(0))); d.Do(ToPower(0, 2, tributes: Zones(3)));
            Assert.That(d.Foe.Field[2], Is.Null); Assert.That(d.Foe.Hand.Last().Slug, Is.EqualTo("big")); Assert.That(d.Me.Field[3], Is.Null);
            d = At("soufflara"); Assert.That(d.CanStart(0), Is.False); d.Me.Hand = Spells("mend", "burn"); var c = d.Me.Hand[0]; d.Do(ToPower(0, id: c.Id)); Assert.That(d.Foe.Life, Is.EqualTo(Rule.Life - Book.Effects["soufflara"].N)); Assert.That(d.Me.Grave.Last(), Is.SameAs(c));
            d = At("uppercroc"); d.Foe.Field[2] = null; d.Do(ToPower(0)); d.Do(ToAttack(0, 1)); Assert.That(d.CanAttack(0), Is.True); d.Do(ToAttack(0)); Assert.That(d.CanAttack(0), Is.False);
            d = At("kagerune"); d.Do(ToPower(0)); Assert.That(d.Me.Field[0].Hidden, Is.True); d = At("cindermaw"); d.Me.Field[0].Hidden = true; Assert.That(d.CanStart(0), Is.False); d = At("cindermaw"); d.Turn = 1; Assert.That(d.CanStart(0), Is.False, "no battle, nothing to do instead of it");
            d = At("vesper"); d.Me.Hand = Pile(Spell("mend")); d.Me.Field[4] = Mon("low"); Refused(d, ToPower(0, 5)); d.Do(ToPower(0, 9)); Assert.That(d.Me.Field[4].Hidden, Is.True);
        }

        [Test(Description = "powers are started once a turn, for a price, and hit what was chosen: every monster that has one")]
        public void Every_power_can_be_started()
        {
            int n = 0;
            foreach (var slug in Book.Effects.Keys.Where(k => Book.Effects[k].When == "main" && All.Any(x => x.Slug == k)))
            {
                var f = Book.Effects[slug]; var e = At(slug, f.Cost == "part" ? "Tech" : f.Cost == "free" ? "Fish" : "Magician", "Fish"); e.Me.Back[0] = Up("way"); e.Me.Field[3] = Mon("low", token: true);
                if (f.Cost == "part" || f.Cost == "free") e.Me.Field[0].Parts = Pile(new Card { Slug = "low", Id = 1 });
                e.Me.Hand = Pile(Spell("mend")); e.Foe.Hand = Pile(Spell("mend")); e.Foe.Back[0] = Spell("mend"); e.Me.Grave = Pile(Spell("burn"), InHand("low")); Assert.That(e.CanStart(0), Is.True, slug);
                var ev = e.Do(ToPower(0, tributes: f.Cost == "give" ? Zones(3) : Zones())); n++;
                if (f.Deed == "twice") Assert.That(e.Me.Field[0].Twice, Is.True, slug); else Assert.That(ev.Count, Is.GreaterThan(f.Cost == "life" ? 2 : 1), slug);
            }
            Assert.That(n, Is.GreaterThan(0), "there are some");
        }

        [Test(Description = "the computer sees a win made of burning, a summon or a power, and leaves the unknown alone")]
        public void Computer_sees_a_win()
        {
            var d = Match("Clockwork", "Fish"); d.Me.Hand = Pile(InHand("fusilex")); d.Foe.Field[0] = Mon("big"); d.Foe.Life = 300; Assert.That(Turn(d), Is.EqualTo(0), "who burns as he comes is not set");
            d = Match("Arcade", "Fish"); d.Me.Field[0] = Mon("vectorion"); d.Foe.Field[0] = Mon("big", plus: 900); d.Foe.Life = 700; Assert.That(Turn(d), Is.EqualTo(0));
            d = Match("Dino", "Fish"); d.Me.Field[0] = Mon("low"); d.Me.Hand = Pile(InHand("low")); d.Foe.Life = 3000; Assert.That(Turn(d), Is.EqualTo(0), "a summon and two blows");
            Table a = Match("Dino", "Fish"), b = Match("Dino", "Fish");
            foreach (var (e, slug) in new[] { (a, "low"), (b, "big") })
            {
                e.Me.Field[0] = Mon("low", id: 1); e.Foe.Field[0] = Mon(slug, "def", hidden: true, id: 2); e.Foe.Back[0] = Spell(slug == "low" ? "mirror" : "burn"); e.Foe.Back[0].Id = 3; e.Foe.Life = 100;
            }
            Assert.That(Say(Sent(a, Mind.Think(a))), Is.EqualTo(Say(Sent(b, Mind.Think(b)))), "it does not peep");
        }

        [Test(Description = "it keeps those open that do something when they come, and gives up one that counts as two")]
        public void Computer_keeps_those_open_that_do_something()
        {
            var d = Match("Fish", "Fish"); var m = InHand("maelstra"); d.Me.Hand = Pile(m); d.Me.Field[0] = Mon("cyanelle"); d.Me.Field[1] = Mon("razorfin"); d.Foe.Field[0] = Mon("big", plus: 500); var ev = Mind.Think(d)();
            var e = ev.FirstOrDefault(x => x.E == "summon"); Assert.That(e, Is.Not.Null); Assert.That(e.Hidden, Is.False); Assert.That(d.Foe.Field[0], Is.Null); Assert.That(d.Me.Field[1], Is.Not.Null, "one was enough");
        }

        [Test(Description = "the rule of the other deck goes first: a needle for it, and a gale")]
        public void The_rule_of_the_other_deck_goes_first()
        {
            Func<Card, Table> at = c => { var x = Match("Fish", "Myth"); x.Foe.Back[0] = Up("way"); x.Foe.Back[4] = Spell("pit"); x.Me.Hand = Pile(c); Mind.Think(x)(); return x; };
            var d = at(Spell("bolt")); Assert.That(d.On(1), Is.False); Assert.That(d.Foe.Back[4].Kind, Is.EqualTo("pit"), "the needle has one point"); Assert.That(at(Spell("gale")).Foe.Back.All(b => b == null), Is.True);
        }

        [Test(Description = "nobody waits to lose: a full hand is played, and against a wall that nobody small breaks the great one comes")]
        public void Nobody_waits_to_lose()
        {
            foreach (var k in new int?[] { 6, 12, null })
            {
                var x = Match("Fish", "Fish"); x.Me.Hand = Spells("revive", "gale", "hush", "deny", "bolt", "pit", "mend", "mend"); x.Me.Grave = Pile(InHand("low")); x.Foe.Back[0] = Spell("mirror"); x.Foe.Field[0] = Mon("big");
                Turn(x, 30, k); Assert.That(x.Side[0].Hand.Count, Is.LessThanOrEqualTo(Rule.Most - 2), $"{k} tricks");
            }
            var d = Match("Fish", "Myth"); d.Foe.Back[0] = Up("way"); d.Foe.Field[1] = Mon("low", "def", with: m => m.Guard = 900); d.Me.Field = Five(() => Mon("low")); d.Me.Hand = Pile(InHand("big")); Turn(d, 30);
            Assert.That(Folk(d.Side[0]), Does.Contain("big")); Assert.That(d.Side[1].Field[1], Is.Null, "and breaks the wall");
        }

        [Test(Description = "it does not always send the weakest first, and never knows what lies face-down")]
        public void Computer_does_not_always_send_the_weakest_first()
        {
            var first = new HashSet<int>();
            for (int i = 0; i < 12; i++)
            {
                var d = Fight("Fish", "Fish"); d.Turn = 3 + 2 * i; d.Phase = "battle"; d.Me.Field[0] = Mon("low"); d.Me.Field[1] = Mon("big"); d.Foe.Back[0] = Spell("mirror");
                var ev = Mind.Think(d)?.Invoke(); first.Add(d.Me.Field[0] != null && d.Me.Field[0].Attacked ? 0 : 1); Assert.That(ev, Is.Not.Null);
            }
            Assert.That(first.Count, Is.EqualTo(2));
            Func<string, string> at = slug =>
            {
                var d = Match("Fish", "Fish"); d.Me.Life = 1500; d.Me.Field[0] = Mon("low", id: 1); d.Foe.Field[0] = Mon(slug, "def", hidden: true, id: 2); d.Phase = "battle"; Mind.Think(d)?.Invoke();
                return d.Phase + string.Join(",", d.Side[0].Field.Select(m => m == null ? "" : m.Attacked ? "true" : "false")) + d.Side[0].Life;
            };
            Assert.That(at("low"), Does.Match("true"), "behind, it dares"); Assert.That(at("big"), Does.Match("true|^battle"));
        }

        [Test(Description = "whatever takes life says which card it was; the blow itself does not")]
        public void Whatever_takes_life_says_which_card()
        {
            Func<Ev, string> from = e => Say(e.Src); string burn = Say(new Source { P = 0, Kind = "burn" }), smite = Say(new Source { P = 0, Kind = "smite" }), karnoth = Say(new Source { P = 0, Slug = "karnoth" });
            var d = Fight("Fish", "Fish"); var c = Spell("burn"); d.Me.Hand = Pile(c); Assert.That(from(d.Do(ToPlay(c)).Last()), Is.EqualTo(burn));
            var s = Spell("smite"); d.Me.Hand = Pile(s); d.Foe.Field[0] = Mon("low"); Assert.That(from(d.Do(ToPlay(s, at: 0)).First(e => e.E == "life")), Is.EqualTo(smite));
            d.Me.Field[0] = Mon("karnoth"); var ev = d.Do(ToAttack(0)).Where(e => e.E == "life").ToList(); Assert.That(ev[0].Src, Is.Null); Assert.That(ev[0].Blow, Is.True); Assert.That(from(ev[1]), Is.EqualTo(karnoth));
        }

        [Test(Description = "who comes is chosen by whoever owns him, if the screen can ask; otherwise the best comes")]
        public void Who_comes_is_chosen()
        {
            Func<bool, (Table, List<Ev>)> at = choice =>
            {
                var x = Fight("Fish", "Trooper"); x.Choice = choice; x.Foe.Field[0] = Mon("gargolet"); x.Foe.Deck = Pile(InHand("skirrow"), InHand("arcwright"), InHand("arcwright"), InHand("meteorn"), InHand("bastigon")); x.Me.Field[0] = Mon("big");
                return (x, x.Do(ToAttack(0, 0)));
            };
            var (d, ev) = at(false); Assert.That(ev.Last().Slug, Is.EqualTo("meteorn")); Assert.That(d.Ask, Is.Null);
            (d, ev) = at(true); Assert.That(ev.Last().E, Is.EqualTo("ask")); Assert.That(d.Ask.When, Is.EqualTo("pick")); Assert.That(d.Ask.P, Is.EqualTo(1));
            Assert.That(d.Ask.Ids.Select(i => d.Foe.Deck.First(c => c.Id == i).Slug), Is.EqualTo(new[] { "meteorn", "arcwright", "skirrow" })); Refused(d, ToAnswer(null)); Refused(d, ToAnswer(null, 1)); Refused(d, ToFinish());
            var m = ReadMove(Write(ToAnswer(null, d.Ask.Ids[2]))); Assert.That(Kinds(d.Do(m)), Is.EqualTo(new[] { "rise" })); Assert.That(One(d.Foe).Slug, Is.EqualTo("skirrow")); Assert.That(d.Ask, Is.Null); d.Do(ToFinish());
        }

        [Test(Description = "the cheap bounce reaches only 2000 ATK; only the strongest tries what is hidden")]
        public void Cheap_bounce()
        {
            var d = Fight("Topology", "Fish"); var m = InHand("sellaphyr"); d.Me.Hand = Pile(m); d.Foe.Field[0] = Mon("big"); d.Do(ToSummon(m)); Assert.That(d.Foe.Field[0], Is.Not.Null);
            d = Fight("Topology", "Fish"); m = InHand("sellaphyr"); d.Me.Hand = Pile(m); d.Foe.Field[0] = Mon("low"); d.Do(ToSummon(m)); Assert.That(d.Foe.Field[0], Is.Null);
            d = Match("Fish", "Fish"); d.Me.Field[0] = Mon("low", plus: 300); d.Me.Field[1] = Mon("big"); d.Foe.Field[0] = Mon("low", "def", hidden: true, with: x => x.Guard = 900); d.Phase = "battle"; Mind.Think(d)(); Assert.That(d.Me.Field[1].Attacked, Is.True); Assert.That(d.Me.Field[0].Attacked, Is.False);
        }

        [Test(Description = "the computer looks at the effect of a small one too, and nobody waits in its hand forever")]
        public void Computer_looks_at_small_effects()
        {
            Func<string[], string> came = l => { var d = Match("Fish", "Fish"); Know(d, Fact("joystrix", 4, 1500, 1200), Fact("low", 4, 1500, 1200), Fact("better", 4, 1700, 1200)); d.Me.Hand = l.Select(slug => InHand(slug)).ToList(); Mind.Think(d)(); return One(d.Me).Slug; };
            Assert.That(Book.Effects["joystrix"].Deed, Is.EqualTo("draw")); Assert.That(came(new[] { "better", "joystrix" }), Is.EqualTo("joystrix"), "a card is worth more than 200 ATK");
            Assert.That(came(new[] { "low", "better" }), Is.EqualTo("better")); Assert.That(came(new[] { "low", "low", "better" }), Is.EqualTo("low"), "who has waited longest");
        }

        [Test(Description = "no extra card for an empty table while its owner leads on life or the deck runs short")]
        public void No_extra_card_for_the_leader()
        {
            int Draw(int life = 5000, int? left = null) { var d = Fight(); d.Me.Field[0] = Mon("low"); d.Foe.Life = life; d.Me.Life = 5000; if (left is int n) { Assert.That(d.Foe.Deck.Count, Is.GreaterThanOrEqualTo(n)); d.Foe.Deck.RemoveRange(n, d.Foe.Deck.Count - n); } return Draws(d.Do(ToFinish())); }
            Assert.That(Draw(), Is.EqualTo(2), "level on life"); Assert.That(Draw(life: 3000), Is.EqualTo(2)); Assert.That(Draw(life: 5100), Is.EqualTo(1), "the leader needs no help");
            Assert.That(Draw(left: Rule.Spare + 1), Is.EqualTo(2)); Assert.That(Draw(left: Rule.Spare), Is.EqualTo(1), "after the usual card fewer than ten are left");
        }

        [Test(Description = "what is made of a monster that has attacked cannot attack this turn, nor do something else instead of it")]
        public void Made_of_one_that_has_attacked([Values(true, false)] bool hit)
        {
            var d = Match("Fish", "Fish"); var c = InHand("cindermaw"); d.Me.Hand = Pile(c); d.Me.Field[0] = Mon("low"); d.Me.Field[1] = Mon("low"); if (hit) d.Attack(0, null);
            d.Foe.Field[0] = Mon("low"); d.Summon(c.Id, tributes: Zones(0, 1)); int z = Seat(d.Me, m => m.Slug == "cindermaw");
            Assert.That(d.CanAttack(z), Is.EqualTo(!hit)); Assert.That(d.CanStart(z), Is.EqualTo(!hit)); Pass(d); Assert.That(d.CanAttack(z) && d.CanStart(z), Is.True, "a new turn");
        }

        [Test(Description = "new moments: given up for a giant, withstanding")]
        public void New_moments()
        {
            var g = Match("Dragon", "Fish"); Card c = InHand("cindermaw"), e = InHand("shenlao"); g.Me.Back[0] = Up("way"); g.Me.Hand = Pile(c); g.Me.Field[0] = Mon("scorvane"); g.Me.Field[1] = Mon("low"); g.Do(ToSummon(c, tributes: Zones(0, 1)));
            Assert.That(One(g.Me).Plus, Is.EqualTo(Book.Effects["scorvane"].N)); g.Me.Summoned = false; g.Me.Hand = Pile(e); g.Me.Field = Places(Mon("scorvane")); g.Do(ToSummon(e, tributes: Zones(0))); Assert.That(One(g.Me).Plus, Is.EqualTo(0), "only a giant");
            var w = Match("Fish", "Kitchen"); w.Me.Field[0] = Mon("low"); w.Foe.Field[0] = Mon("garden_club", "def", with: m => m.Guard = 900); w.Do(ToAttack(0, 0)); Assert.That(w.Foe.Life, Is.EqualTo(Rule.Life + Book.Effects["garden_club"].N), "it still stands and heals");
        }

        [Test(Description = "Starship: whom it aims at is destroyed when its next turn begins, if he still stands open, even without the ship")]
        public void Starship_aims()
        {
            Func<Table> at = () => { var x = Match("Starship", "Fish"); x.Me.Field[1] = Mon("tridorne"); x.Me.Field[2] = Mon("corvantis"); x.Foe.Field[3] = Mon("big"); x.Foe.Field[0] = Mon("low", "def", hidden: true); Refused(x, ToPower(1, 0)); x.Do(ToPower(1, 3)); return x; };
            var d = at(); Assert.That(d.CanAttack(1), Is.False, "instead of attacking"); Assert.That(d.CanStart(2), Is.False, "nobody else is left to aim at"); Assert.That(d.Foe.Field[3], Is.Not.Null); d.Finish(); Assert.That(d.Me.Field[3], Is.Not.Null, "a whole turn to do something about it");
            d.Foe.Field[1] = null; var ev = d.Finish(); Assert.That(d.Foe.Field[3], Is.Null); Assert.That(ev.Any(e => e.E == "shot"), Is.True); Assert.That(ev.First(e => e.E == "shot").Z, Is.Null); Assert.That(d.Me.Aims, Is.Not.Null); Assert.That(d.Me.Aims, Is.Empty);
            d = at(); d.Finish(); d.Me.Field[3] = null; d.Me.Field[4] = Mon("big"); ev = d.Finish(); Assert.That(d.Foe.Field[4], Is.Not.Null, "another one in his place is not meant"); Assert.That(ev.Any(e => e.E == "shot"), Is.False);
            d = at(); d.Finish(); d.Me.Field[3].Hidden = true; d.Finish(); Assert.That(d.Foe.Field[3], Is.Not.Null, "nor one that has gone into hiding");
        }

        [Test(Description = "Topology: whoever stands across from a knot cannot attack, as long as it lies open; the computer ties up the strongest")]
        public void Across_from_a_knot()
        {
            var d = Match("Fish", "Topology"); d.Me.Field[1] = Mon("big"); d.Me.Field[2] = Mon("low"); d.Foe.Field[3] = Mon("strophane", plus: 500); Assert.That(d.CanAttack(1), Is.False); Assert.That(d.CanAttack(2), Is.True); Refused(d, ToAttack(1, 3));
            d.Foe.Field[3].Hidden = true; Assert.That(d.CanAttack(1), Is.True); d.Foe.Field[3].Hidden = false; d.Foe.Field[0] = d.Foe.Field[3]; d.Foe.Field[3] = null; Assert.That(d.CanAttack(1), Is.True);
            var t = Match("Topology", "Fish"); t.Me.Hand = Pile(InHand("strophane")); t.Foe.Field[0] = Mon("big"); t.Foe.Field[3] = Mon("low", plus: -400); for (int i = 0; i < 5 && Stand(t.Me) == 0; i++) Mind.Think(t)?.Invoke(); Assert.That(t.Me.Field[4]?.Slug, Is.EqualTo("strophane"));
        }

        [Test(Description = "Dragon: a rider and his own dragon become one, and whatever brings it down, he lands on his feet")]
        public void Rider_and_dragon()
        {
            Func<Card> rides = () => new Card { Id = 7001, Type = "monster", Slug = "kaishenar", Extra = true };
            var f = rides(); var d = Match("Dragon", "Fish"); var bond = Spell("make"); var call = ToPlay(bond, @as: f.Id); d.Me.Extra = Pile(f); d.Me.Hand = Pile(bond); d.Me.Field[0] = Mon("rimelda"); d.Me.Field[1] = Mon("shenlao"); Refused(d, call);
            Assert.That(Say(d.Recipe(f)), Is.EqualTo(Say(new Recipe { Card = f, Of = Given(FromTable(1)), Missing = new List<string> { "kaivorn" }, Ok = false })), "not his own rider");
            var rider = InHand("kaivorn"); d.Me.Hand.Add(rider); Assert.That(Who(d.Recipe(f).Of), Is.EqualTo($"id{rider.Id}, z1"), "the rider from the hand, the dragon from the table"); d.Do(call); Assert.That(d.Me.Field[1].Slug, Is.EqualTo("kaishenar")); Assert.That(d.Me.Field[1].Of, Is.Null); Assert.That(d.CanAttack(1), Is.True);
            Assert.That(Names(d.Me.Grave), Is.EqualTo(new[] { "make", "kaivorn", "shenlao" })); Assert.That(d.Me.Summoned, Is.False, "that is no normal summon");
            d.Finish(); var c = Spell("smite"); d.Me.Hand = Pile(c); var ev = d.Do(ToPlay(c, at: 1)); Assert.That(Kinds(ev).Skip(ev.Count - 3), Is.EqualTo(new[] { "destroy", "effect", "rise" }));
            Assert.That(d.Foe.Field[1].Slug, Is.EqualTo("kaivorn")); Assert.That(d.Foe.Field[1].Id, Is.EqualTo(rider.Id)); Assert.That(d.Foe.Field[1].Pos, Is.EqualTo("def")); Assert.That(d.Foe.Grave.Where(x => x.Slug != null).Select(x => x.Slug), Is.EquivalentTo(new[] { "kaishenar", "shenlao" }));
            var b = Match("Dragon", "Fish"); b.Me.Field[1] = Mon("glacendra", plus: -2000); b.Me.Grave = Pile(InHand("rimelda"), InHand("frostvane")); b.Foe.Field[2] = Mon("big"); b.Do(ToAttack(1, 2)); Assert.That(b.Me.Field[1].Slug, Is.EqualTo("rimelda")); Assert.That(b.CanAttack(1), Is.False); // in battle too
            var t = Match("Dragon", "Fish"); t.Me.Extra = Pile(rides()); t.Me.Hand = Pile(Spell("make")); t.Me.Field[0] = Mon("kaivorn"); t.Me.Field[1] = Mon("shenlao"); t.Foe.Field[2] = Mon("low", plus: 1050); Mind.Think(t)?.Invoke(); Assert.That(Folk(t.Me), Does.Contain("kaishenar"), "the computer joins them when only the one gets through");
        }

        [Test(Description = "Sports: each turn three different players are on offer; one is taken, the others go under the deck")]
        public void Three_players_on_offer()
        {
            Func<Mindset, (Table, List<Ev>)> at = mind =>
            {
                var x = Fight("Fish", "Sports"); Minds(x, Mindset.Computer, mind); x.Choice = true; x.Foe.Deck = Pile(Spell("mend"), InHand("kickstar"), InHand("kickstar"), InHand("skyhook"), InHand("hardknock"), InHand("quickstep"));
                return (x, x.Finish());
            };
            var (d, ev) = at(Mindset.Ask); Assert.That(ev.Last().E, Is.EqualTo("ask")); Assert.That(d.Ask.When, Is.EqualTo("draft")); Assert.That(d.Ask.P, Is.EqualTo(1)); Assert.That(d.Me.Hand.Count, Is.EqualTo(0), "instead of the card that is drawn");
            int n = d.Me.Deck.Count, a = d.Ask.Ids[0], b = d.Ask.Ids[1], c = d.Ask.Ids[2]; Assert.That(d.Ask.Ids.Select(i => d.Me.Deck.First(x => x.Id == i).Slug), Is.EqualTo(new[] { "kickstar", "skyhook", "hardknock" }));
            Refused(d, ToFinish()); Refused(d, ToAnswer(null)); Refused(d, ToAnswer(null, d.Me.Deck[0].Id)); ev = d.Do(ToAnswer(null, b, 1)); Assert.That(Kinds(ev), Is.EqualTo(new[] { "draw" })); Assert.That(Names(d.Me.Hand), Is.EqualTo(new[] { "skyhook" }));
            Assert.That(d.Me.Deck.Count, Is.EqualTo(n - 1)); Assert.That(d.Me.Deck.Skip(d.Me.Deck.Count - 2).Select(x => x.Id), Is.EqualTo(new[] { a, c })); Assert.That(d.Ask, Is.Null); d.Do(ToFinish());
            (d, ev) = at(Mindset.Computer); Assert.That(ev.Last().Draft, Is.True); Assert.That(d.Ask, Is.Null); Assert.That(d.Me.Hand[0].Slug, Is.EqualTo("skyhook"), "the computer takes the strongest");
        }
    }
}
