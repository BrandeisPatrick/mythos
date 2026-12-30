// game/makes.test.js in C#: what waits beside the deck and is called by the deck's own card: the forms of the hero, the dishes of the kitchen, the knots, the dragon riders.
using System;
using System.Collections.Generic;
using System.Linq;
using NUnit.Framework;

namespace Mythos.Rules.Tests
{
    using static Mythos.Rules.Tests.Bench;
    using static Mythos.Rules.Tests.BenchAces;
    using Info = Mythos.Rules.Monster;

    public sealed class MakesTests
    {
        static readonly List<Info> Foes = new List<Info> { Fact("low", 4, 1500, 1200), Fact("mid", 6, 2400, 2000), Fact("big", 8, 3500, 3000) };
        static readonly List<Info> Everybody = Foes.Concat(Soon).Concat(Old).ToList(); // the stashed ones still have to work, they are only in no deck

        static List<Card> DeckOf(string way) => Deck.Build(Of(way, Soon), way);
        /// The third turn, both hands empty, both sides are asked.
        static Table Fight(string way)
        {
            var d = Bench.Open(Everybody, DeckOf(way), Deck.Build(Foes, "Fish"), 7, way, "Fish");
            d.Begin(); d.Turn = 3; d.Me.Hand = Pile(); d.Foe.Hand = Pile(); Asked(d);
            return d;
        }
        /// One more of those that wait beside the deck.
        static void Waits(Duel d, string slug) => d.Me.Extra.Add(new Card { Type = "monster", Slug = slug, Id = Next(), Extra = true });
        /// The recipe of whoever waits beside the deck under this name.
        static Recipe Gap(Duel d, string slug) => d.Recipe(d.Me.Extra.First(c => c.Slug == slug));
        static string[] Sorted(IEnumerable<string> l) => l.OrderBy(x => x, StringComparer.Ordinal).ToArray();
        /// What can be made now.
        static string[] Can(Duel d) => Sorted(d.Makes().Select(c => c.Slug));
        /// The zone of the dish or knot that stands there, or -1.
        static int Made(Duel d) => Seat(d.Me, m => m.Of != null);

        /// Plays a card for it that is nowhere else, so that the others can be counted. tell: with the event of the card itself.
        static List<Ev> Make(Duel d, string slug, bool tell = false)
        {
            var c = Spell("make"); d.Me.Hand.Add(c); var ev = d.Do(ToPlay(c, @as: Waiting(d, slug))); int at = d.Me.Grave.FindIndex(x => x.Id == c.Id);
            Assert.That(at, Is.GreaterThanOrEqualTo(0), "the card that made it lies in the graveyard"); d.Me.Grave.RemoveAt(at); Assert.That(ev[0].Make, Is.EqualTo(slug));
            return tell ? ev : ev.Skip(1).ToList();
        }

        // ---- Kitchen, what is cooked by hand

        [Test(Description = "Cook keeps its shown face-down bun even when there is another in hand")]
        public void Cook_keeps_its_shown_bun()
        {
            var d = Fight("Kitchen"); Card cook = Spell("make"), bun = InHand("bun"), patty = InHand("patty"), set = Mon("bun", "def", hidden: true);
            d.Me.Field[2] = set; d.Me.Hand = Pile(cook, bun, patty);
            var x = d.Calls().First(q => q.Card.Slug == "burger"); Assert.That(x.Ok, Is.True); Assert.That(Who(x.Of), Is.EqualTo($"z2, id{patty.Id}"));
            Assert.That(d.Trade(x.Card, x.Of, FromHand(bun.Id)), Is.Null);
            d.Do(ToPlay(cook, @as: x.Card.Id));
            Assert.That(d.Me.Hand.Count, Is.EqualTo(1)); Assert.That(d.Me.Hand[0], Is.SameAs(bun)); Assert.That(d.Me.Field[2].Of.Select(c => c.Id), Is.EqualTo(new[] { set.Id, patty.Id }));
        }

        [Test(Description = "a burger cooked after the first attack says when it can attack")]
        public void Burger_after_the_first_attack()
        {
            var d = Fight("Kitchen"); var cook = Spell("make"); d.Me.Hand = Pile(cook, InHand("patty"), InHand("bun")); d.Me.Field[1] = Mon("cheddar");
            d.Do(ToAttack(1)); d.Do(ToPlay(cook, @as: Waiting(d, "burger"))); int z = Seat(d.Me, m => m.Slug == "burger");
            Assert.That(d.CanAttack(z), Is.False);
            Assert.That(Why.Of(d, z).Attack?.Say, Is.EqualTo("Wait until your next turn"));
            Pass(d); Assert.That(d.CanAttack(z), Is.True);
            Assert.That(Why.Of(d, z).Attack, Is.Null);
        }

        // ---- Hero

        // A hero stands there, and two changes lie in the hand.
        static Table Masked(out Card c, out Card c2, Action<Card> with = null)
        {
            var d = Fight("Hero"); c = Spell("make"); c2 = Spell("make"); d.Me.Hand = Pile(c, c2); d.Me.Field[1] = Mon("masquerin", with: with); return d;
        }
        static Table Masked(out Card c, Action<Card> with = null) => Masked(out c, out _, with);
        static Table Masked(Action<Card> with = null) => Masked(out _, out _, with);

        [Test(Description = "Hero: thirty cards and two of its power, one hero, five forms beside the deck")]
        public void Hero_deck()
        {
            var l = DeckOf("Hero"); var main = l.Where(c => !c.Extra).ToList(); Assert.That(main.Count, Is.EqualTo(32)); Assert.That(main.Where(c => c.Type == "monster").Select(c => c.Slug).Distinct().Count(), Is.EqualTo(1)); Assert.That(l.Count - main.Count, Is.EqualTo(5));
            Assert.That(Fight("Hero").Me.Extra.Count, Is.EqualTo(5)); Assert.That(Face("make", "Hero").Name, Is.EqualTo("Quick Change"));
            Assert.That(Words("aurorin"), Is.EqualTo("Costs a card from your hand. When the hero takes this form: destroy up to 5 rival cards. Back row first, field spell last.")); Assert.That(Words("galerin"), Does.Match(@"it may attack twice this turn\.$"));
        }

        [Test(Description = "the spell puts a form over the hero: his strength, his place and what he has done stay; the old form waits again")]
        public void A_form_over_the_hero()
        {
            var d = Masked(out var c, out var c2, x => x.Plus = 700); int n = Tally(d); Refused(d, ToPlay(c)); Refused(d, ToPlay(c, @as: 1)); Refused(d, ToPlay(c, z: 2, @as: Waiting(d, "lancerin")));
            var ev = d.Do(ToPlay(c, @as: Waiting(d, "lancerin"))); Assert.That(Kinds(ev), Is.EqualTo(new[] { "spell", "summon" })); Assert.That(ev[0].Make, Is.EqualTo("lancerin")); Assert.That(ev[1].Form, Is.EqualTo("masquerin"));
            var m = d.Me.Field[1]; Assert.That(m.Slug, Is.EqualTo("lancerin")); Assert.That(d.Atk(0, m), Is.EqualTo(d.Cards["lancerin"].Atk + 700)); Assert.That(d.Me.Extra.Count, Is.EqualTo(4)); Assert.That(Tally(d), Is.EqualTo(n));
            d.Do(ToAttack(1)); Assert.That(d.Foe.Life, Is.EqualTo(Rule.Life - d.Cards["lancerin"].Atk - 700)); d.Do(ToPlay(c2, @as: Waiting(d, "cinderin"))); Assert.That(d.CanAttack(1), Is.False, "a new face is no new attack");
            Assert.That(d.Me.Extra.Any(x => x.Slug == "lancerin"), Is.True); Assert.That(Tally(d), Is.EqualTo(n));
        }

        [Test(Description = "no hero, no form; two heroes, and it is chosen which")]
        public void Which_hero_is_chosen()
        {
            var d = Masked(out var c); d.Me.Field[1] = null; Assert.That(d.CanPlay(c), Is.False); d.Me.Field[1] = Mon("masquerin", with: m => m.Attacked = true); d.Me.Field[3] = Mon("masquerin"); Assert.That(Who(d.Recipe(d.Me.Extra[0]).Of), Is.EqualTo("z3"), "by itself the one who can still strike");
            d.Do(ToPlay(c, z: 1, @as: Waiting(d, "galerin"))); Assert.That(d.Me.Field[1].Slug, Is.EqualTo("galerin")); d.Me.Barred = true; Assert.That(d.Makes(), Is.Empty);
        }

        [Test(Description = "broken in battle, the plain hero stands there again; a spell takes both")]
        public void Broken_in_battle()
        {
            var d = Masked(out var c); int n = Tally(d); d.Do(ToPlay(c, @as: Waiting(d, "galerin"))); d.Foe.Field[0] = Mon("big"); d.Foe.Field[1] = Mon("low"); int everything = n + 2;
            var ev = d.Do(ToAttack(1, 0)); Assert.That(Kinds(ev), Is.EqualTo(new[] { "battle", "destroy", "life", "rise" })); Assert.That(new[] { d.Me.Field[1].Slug, d.Me.Field[1].Pos, d.Me.Grave.Last().Slug }, Is.EqualTo(new[] { "masquerin", "def", "galerin" })); Assert.That(Tally(d), Is.EqualTo(everything));
            var e = Masked(out c); e.Do(ToPlay(c, @as: Waiting(e, "galerin"))); e.Finish(); var s = Spell("smite"); e.Me.Hand = Pile(s); e.Do(ToPlay(s, at: 1)); Assert.That(e.Foe.Field[1], Is.Null); Assert.That(e.Foe.Grave.Where(x => x.Slug != null).Select(x => x.Slug), Is.EqualTo(new[] { "masquerin", "galerin" }));
            var f = Masked(out c); f.Do(ToPlay(c, @as: Waiting(f, "galerin"))); f.Finish(); var r = Spell("sign"); f.Me.Hand = Pile(r); f.Do(ToPlay(r, at: 1)); Assert.That(f.Foe.Extra.Count, Is.EqualTo(5), "sent back, the form waits beside the deck"); Assert.That(f.Foe.Hand.Last().Slug, Is.EqualTo("masquerin"));
        }

        [TestCase(5, true)]
        [TestCase(4, false)]
        public void Aurorin_clears_the_back_row_before_spending_any_remaining_hit_on_the_field(int count,bool fieldSurvives)
        {
            var d=Masked(out var change);
            for(int i=0;i<count;i++)d.Foe.Back[i]=Spell("mend");
            d.Foe.Ground=Spell("land");
            var effects=d.Do(ToPlay(change,@as:Waiting(d,"aurorin")));
            Assert.That(effects.Single(e=>e.E=="gale").N,Is.EqualTo(5));
            Assert.That(d.Foe.Back.All(c=>c==null),Is.True);
            Assert.That(d.Foe.Ground!=null,Is.EqualTo(fieldSurvives));
        }

        [Test(Description = "what the forms do")]
        public void What_the_forms_do()
        {
            Func<string, Action<Table>, Table> take = (slug, set) => { var t = Masked(out var with); set?.Invoke(t); t.Do(ToPlay(with, @as: Waiting(t, slug))); return t; };
            var d = take("galerin", null); d.Do(ToAttack(1)); d.Do(ToAttack(1)); Assert.That(d.Foe.Life, Is.EqualTo(Rule.Life - 2 * d.Cards["galerin"].Atk)); Assert.That(d.CanAttack(1), Is.False);
            d = take("alarin", t => { Waits(t, "alarin"); t.Foe.Field[0] = Mon("big"); }); d.Do(ToAttack(1)); Assert.That(d.Foe.Life, Is.EqualTo(Rule.Life - 1800));
            d = take("cinderin", t => { t.Foe.Field[0] = Mon("low"); t.Foe.Field[1] = Mon("big"); }); Assert.That(d.Foe.Field[0], Is.Null); Assert.That(d.Foe.Field[1], Is.Not.Null);
            d = take("murarin", t => t.Do(ToAttack(1))); Assert.That(d.Me.Field[1].Pos, Is.EqualTo("def"), "also after an attack"); Assert.That(d.CanTurn(1), Is.False);
            d = take("aurorin", t => { t.Foe.Back[0] = Spell("mirror"); t.Foe.Back[1] = Spell("mend"); }); Assert.That(d.Me.Life, Is.EqualTo(Rule.Life)); Assert.That(d.Foe.Back.All(b => b == null), Is.True); Assert.That(d.Me.Hand.Count, Is.EqualTo(0), "the other card is its price");
            var x = Masked(out var c); x.Me.Hand = Pile(c); Refused(x, ToPlay(c, @as: Waiting(x, "aurorin")));
        }

        [Test(Description = "the change can be stopped, and whoever arrives can be answered")]
        public void The_change_can_be_stopped()
        {
            var d = Masked(out var c); d.Foe.Back[0] = Spell("deny"); d.Foe.Hand = Pile(InHand("low")); Assert.That(Kinds(d.Do(ToPlay(c, @as: Waiting(d, "lancerin")))), Is.EqualTo(new[] { "spell", "ask" })); d.Do(ToAnswer(0)); Assert.That(d.Me.Field[1].Slug, Is.EqualTo("masquerin")); Assert.That(d.Me.Extra.Count, Is.EqualTo(5));
            d = Masked(out c); d.Foe.Back[0] = Spell("pit"); Assert.That(Kinds(d.Do(ToPlay(c, @as: Waiting(d, "lancerin")))), Is.EqualTo(new[] { "spell", "summon", "ask" })); d.Do(ToAnswer(0)); Assert.That(d.Me.Field[1], Is.Null); Assert.That(d.Me.Grave.Count, Is.EqualTo(3), "spell, hero and form");
        }

        [Test(Description = "while a hero stands, a change is drawn instead of the top card")]
        public void A_change_is_drawn()
        {
            var d = Masked(); d.Me.Back[0] = Up("way"); d.Me.Hand = Pile(); int deck = d.Me.Deck.Count; var c = Spell("make"); d.Me.Grave.Add(c); Pass(d); Assert.That(d.Me.Hand[0], Is.SameAs(c)); Assert.That(d.Me.Deck.Count, Is.EqualTo(deck)); Pass(d); Assert.That(d.Me.Deck.Count, Is.EqualTo(deck - 1), "holding one, it draws as usual");
            d.Me.Hand = Pile(); d.Me.Grave.Add(c); d.Me.Field[1] = null; Pass(d); Assert.That(d.Me.Deck.Count, Is.EqualTo(deck - 2), "and without a hero");
        }

        [Test(Description = "Last Stand: a hero comes back, stronger for every form that has fallen")]
        public void Last_Stand()
        {
            var d = Masked(); var c = Spell("sign"); d.Me.Field[1] = null; d.Me.Hand = Pile(c); int last = d.Me.Extra.Count - 1; Card a = d.Me.Extra[last], b = d.Me.Extra[last - 1]; d.Me.Extra.RemoveRange(last - 1, 2); d.Me.Grave = Pile(InHand("masquerin"), a, b);
            var ev = d.Do(ToPlay(c)); int z = Seat(d.Me); Assert.That(Kinds(ev), Is.EqualTo(new[] { "spell", "rise", "boost" })); Assert.That(d.Atk(0, d.Me.Field[z]), Is.EqualTo(d.Cards["masquerin"].Atk + 2 * Book.Styles["Hero"].Sign.N)); Assert.That(d.CanAttack(z), Is.True); Assert.That(d.Me.Field[z].Slug, Is.EqualTo("masquerin"));
        }

        [Test(Description = "the computer takes the form that helps, and sees the win")]
        public void Computer_takes_the_form_that_helps()
        {
            Func<Table, Table> play = x => { Played(x); for (int i = 0; i < 20 && x.Winner == null && x.Player == 0; i++) Step(x); return x; };
            var d = Masked(); Waits(d, "alarin"); d.Foe.Field[0] = Mon("big"); d.Foe.Life = 1800; Assert.That(play(d).Winner, Is.EqualTo(0), "past the wall"); d = Masked(); d.Foe.Life = 2 * d.Cards["galerin"].Atk; Assert.That(play(d).Winner, Is.EqualTo(0), "twice");
            d = Masked(); d.Foe.Field[0] = Mon("low", plus: 300); play(d); Assert.That(d.Side[1].Field[0], Is.Null, "burns what stands in the way");
        }

        [Test(Description = "Last Stand, once set: when the hero is destroyed he may get up at once, in anybody’s turn")]
        public void Last_Stand_once_set()
        {
            Func<Action<Card>, Table> set = with => { var t = Fight("Hero"); var c = Spell("sign"); t.Me.Hand = Pile(c); t.Me.Field[1] = Mon("masquerin", with: with); Assert.That(t.CanSet(c), Is.True); t.Do(ToSet(c)); return t; };
            var d = set(null); d.Finish(); d.Me.Field[0] = Mon("big"); d.Me.Field[2] = Mon("mid"); var ev = d.Do(ToAttack(0, 1)); Assert.That(Kinds(ev), Is.EqualTo(new[] { "battle", "destroy", "life", "ask" })); Assert.That(d.Ask.When, Is.EqualTo("fall")); Assert.That(d.Ask.P, Is.EqualTo(0)); Refused(d, ToAttack(2));
            ev = d.Do(ToAnswer(0, p: 0)); Assert.That(Kinds(ev), Is.EqualTo(new[] { "snare", "rise" })); var m = One(d.Foe); Assert.That(new[] { m.Slug, m.Pos }, Is.EqualTo(new[] { "masquerin", "def" })); Assert.That(d.CanAttack(2), Is.True, "the turn goes on");
            d = set(x => { x.Under = InHand("masquerin"); x.Slug = "galerin"; }); d.Finish(); d.Me.Field[0] = Mon("big"); Assert.That(Kinds(d.Do(ToAttack(0, 1))), Does.Not.Contain("ask"), "a broken form is no fallen hero");
            d = set(null); d.Finish(); var s = Spell("smite"); d.Me.Hand = Pile(s); Assert.That(Kinds(d.Do(ToPlay(s, at: 1))), Does.Contain("ask")); d.Do(ToAnswer(null)); Assert.That(Stand(d.Foe), Is.EqualTo(0));
            d = set(null); d.Foe.Field[0] = Mon("big"); Assert.That(Kinds(d.Do(ToAttack(1, 0))), Does.Contain("ask"), "also in his own turn"); d.Do(ToAnswer(0)); Assert.That(One(d.Me).Pos, Is.EqualTo("atk"));
            d = set(null); d.Finish(); d.Me.Field[0] = Mon("big"); d.Me.Back[2] = Spell("deny"); d.Me.Hand = Pile(InHand("low")); d.Do(ToAttack(0, 1)); d.Do(ToAnswer(0)); Assert.That(d.Ask.P, Is.EqualTo(1)); d.Do(ToAnswer(2)); Assert.That(Stand(d.Foe), Is.EqualTo(0), "and it can be stopped");
        }

        [Test(Description = "only a card that can answer something is set")]
        public void Only_answers_are_set()
        {
            void All_(string way, bool ok, params string[] kinds) { foreach (var k in kinds) { var d = Fight(way); var c = Spell(k); d.Me.Hand = Pile(c); Assert.That(d.CanSet(c), Is.EqualTo(ok), $"{way} {k}"); } }
            All_("Hero", false, "make", "way", "field", "mend", "draw", "burn"); All_("Hero", true, "sign", "mirror", "deny", "equip");
            All_("Kitchen", false, "make", "sign", "gale", "revive"); All_("Kitchen", true, "dusk", "bolt", "hush", "pit");
        }

        [Test(Description = "the computer weighs a word against a hero who gets up")]
        public void Computer_weighs_a_word([Values(1, 4)] int n)
        {
            var d = Fight("Hero"); Played(d); d.Me.Back[0] = Spell("sign"); d.Me.Back[1] = Spell("deny"); d.Me.Hand = Pile(InHand("low"), InHand("low"), InHand("low")); d.Me.Field[1] = Mon("masquerin"); d.Finish();
            d.Me.Back[2] = Spell("deny"); d.Me.Hand = Enumerable.Range(0, n).Select(_ => InHand("low")).ToList(); d.Me.Field[0] = Mon("big"); Assert.That(Kinds(d.Do(ToAttack(0, 1))), Does.Contain("snare")); Assert.That(d.Chain, Is.Null);
        }

        [Test(Description = "a form that costs a card comes also if the last card went for keeping the change alive")]
        public void The_last_card_for_the_change()
        {
            var d = Masked(out var c); var last = InHand("masquerin"); d.Me.Hand = Pile(c, last); d.Me.Back[0] = Spell("deny"); d.Foe.Back[0] = Spell("deny"); d.Foe.Hand = Pile(Spell("mend")); d.Do(ToPlay(c, @as: Waiting(d, "aurorin"))); d.Do(ToAnswer(0)); d.Do(ToAnswer(0, last.Id));
            if (d.Ask != null) d.Do(ToAnswer(null)); Assert.That(d.Me.Field[1].Slug, Is.EqualTo("aurorin")); Assert.That(d.Me.Hand.Concat(d.Me.Grave).All(x => x != null), Is.True);
        }

        [Test(Description = "a hero who leaves the lancer draws")]
        public void Leaving_the_lancer_draws()
        {
            var d = Masked(out var c, out var c2); d.Do(ToPlay(c, @as: Waiting(d, "lancerin"))); int n = d.Me.Hand.Count; var ev = d.Do(ToPlay(c2, @as: Waiting(d, "cinderin"))); Assert.That(ev.Any(e => e.E == "effect" && e.Slug == "lancerin"), Is.True); Assert.That(d.Me.Hand.Count, Is.EqualTo(n), "one card played, one drawn");
        }

        // ---- Kitchen

        static Table Cook(string[] inHand, params string[] onField)
        {
            var d = Fight("Kitchen"); d.Me.Back[4] = Up("way"); d.Me.Hand = inHand.Select(slug => InHand(slug)).ToList(); for (int z = 0; z < onField.Length; z++) if (onField[z] != null) d.Me.Field[z] = Mon(onField[z]); return d;
        }
        static string[] L(params string[] slugs) => slugs;

        [Test(Description = "Kitchen: thirty cards and two of its power, three ingredients, three dishes beside the deck")]
        public void Kitchen_deck()
        {
            var l = DeckOf("Kitchen"); var main = l.Where(c => !c.Extra).ToList(); Assert.That(main.Count, Is.EqualTo(32)); Assert.That(main.Where(c => c.Type == "monster").Select(c => c.Slug).Distinct().Count(), Is.EqualTo(3)); Assert.That(l.Count - main.Count, Is.EqualTo(3));
            foreach (var c in l.Where(x => x.Extra)) Assert.That(Book.Needs[c.Slug].All(x => main.Any(y => y.Slug == x)), Is.True, c.Slug);
        }

        [Test(Description = "a dish is cooked from the table and the hand, and holds what is in it until it falls")]
        public void A_dish_is_cooked()
        {
            var d = Cook(L("cheddar", "bun", "bun"), null, null, null, "patty"); int n = Tally(d); Assert.That(Can(d), Is.EqualTo(new[] { "burger", "cheeseburger" })); var pan = Spell("make"); d.Me.Hand.Add(pan); Refused(d, ToPlay(pan, @as: Waiting(d, "clubossus"))); Refused(d, ToPlay(pan)); d.Me.Hand.Remove(pan);
            var ev = Make(d, "cheeseburger"); Assert.That(Kinds(ev), Is.EqualTo(new[] { "drop", "destroy", "drop", "summon" }), "in the order of the recipe"); Assert.That(d.Me.Field[3].Slug, Is.EqualTo("cheeseburger")); Assert.That(Sorted(d.Me.Field[3].Of.Select(c => c.Slug)), Is.EqualTo(new[] { "bun", "cheddar", "patty" }));
            Assert.That(d.Me.Hand.Count, Is.EqualTo(1)); Assert.That(d.Me.Grave.Count, Is.EqualTo(0)); Assert.That(Tally(d), Is.EqualTo(n)); Assert.That(d.CanAttack(3), Is.True); Assert.That(d.Me.Summoned, Is.False);
            d.Destroy(0, 3, "effect"); Assert.That(Sorted(d.Me.Grave.Select(c => c.Slug)), Is.EqualTo(new[] { "bun", "cheddar", "cheeseburger", "patty" })); Assert.That(Tally(d), Is.EqualTo(n));
        }

        [Test(Description = "a smaller dish goes in whole; whoever has attacked makes a dish that has")]
        public void A_smaller_dish_goes_in_whole()
        {
            var d = Cook(L("cheddar"), null, "patty", "bun"); int n = Tally(d); Make(d, "burger"); Assert.That(d.Me.Field[1].Slug, Is.EqualTo("burger")); Assert.That(Can(d), Is.EqualTo(new[] { "cheeseburger" })); d.Phase = "battle"; Make(d, "cheeseburger");
            Assert.That(d.Me.Field[1].Slug, Is.EqualTo("cheeseburger")); Assert.That(d.CanAttack(1), Is.False); Assert.That(d.Me.Extra.Any(c => c.Slug == "burger"), Is.True, "its card waits again"); Assert.That(Tally(d), Is.EqualTo(n));
            Assert.That(Can(Cook(L("bun", "cheddar"), "tomato", "tomato", "tomato", "tomato", "tomato")), Is.Empty, "all from the hand need a free place");
        }

        [Test(Description = "taken apart, once a turn, everything is back on the table; who finds no place goes to the hand")]
        public void Taken_apart()
        {
            var d = Cook(L(), "patty", "cheddar", "bun"); int n = Tally(d); Make(d, "cheeseburger"); Assert.That(d.CanSplit(0), Is.True); var ev = d.Do(ToSplit(0)); Assert.That(Kinds(ev), Is.EqualTo(new[] { "destroy", "rise", "rise", "rise" })); Assert.That(Sorted(Folk(d.Me)), Is.EqualTo(new[] { "bun", "cheddar", "patty" })); Assert.That(Tally(d), Is.EqualTo(n));
            Assert.That(new[] { 0, 1, 2 }.All(z => d.CanAttack(z)), Is.True); Make(d, "burger"); Assert.That(d.CanSplit(Made(d)), Is.False); Refused(d, ToSplit(0));
            var f = Cook(L(), "patty", "cheddar", "bun"); Make(f, "cheeseburger"); f.Phase = "battle"; foreach (var z in new[] { 1, 2, 3 }) f.Me.Field[z] = Mon("tomato"); f.Do(ToSplit(0)); Assert.That(f.Me.Hand.Count, Is.EqualTo(1)); Assert.That(f.CanAttack(0), Is.False);
            var g = Cook(L(), "patty", "bun"); g.Me.Back[4] = null; Make(g, "burger"); Assert.That(g.CanSplit(0), Is.False, "only with the spell on the table");
        }

        [Test(Description = "Order Up brings what the next dish still lacks, the card that cooks among it")]
        public void Order_Up()
        {
            Func<IEnumerable<Ev>, string[]> drawn = ev => Names(ev.Where(x => x.E == "draw").Select(x => x.Card));
            var d = Cook(L("bun", "bun"), "patty"); Card c = Spell("sign"), pan = Spell("make"); d.Me.Hand.AddRange(Pile(c, pan)); d.Me.Deck = Pile(InHand("bun"), InHand("bun"), InHand("patty"), InHand("cheddar"), InHand("cheddar"));
            Assert.That(drawn(d.Do(ToPlay(c))), Is.EqualTo(new[] { "patty", "cheddar", "cheddar" })); Assert.That(d.Me.Deck.Count, Is.EqualTo(2));
            var e = Cook(L("bun", "patty")); var o = Spell("sign"); e.Me.Hand.Add(o); e.Me.Deck = Pile(InHand("bun"), InHand("cheddar"), Spell("burn"), Spell("make")); Assert.That(drawn(e.Do(ToPlay(o))), Is.EqualTo(new[] { "make", "cheddar", "bun" }), "none in the hand: Cook comes first");
        }

        [Test(Description = "the greatest burger takes two patties and two slices, in burgers or one by one")]
        public void The_greatest_burger()
        {
            var d = Cook(L("patty", "cheddar"), "cheddar", null, "bun", "patty"); int n = Tally(d); Assert.That(Can(d), Is.EqualTo(new[] { "burger", "cheeseburger", "clubossus" })); Make(d, "cheeseburger"); Assert.That(Can(d), Is.EqualTo(new[] { "clubossus" })); Make(d, "clubossus");
            Assert.That(Sorted(d.Me.Field[Made(d)].Of.Select(c => c.Slug)), Is.EqualTo(new[] { "bun", "cheddar", "cheddar", "patty", "patty" })); Assert.That(d.Me.Hand.Count, Is.EqualTo(0)); Assert.That(Tally(d), Is.EqualTo(n));
            Assert.That(Can(Cook(L("patty", "cheddar", "bun", "bun", "cheddar"))), Is.EqualTo(new[] { "burger", "cheeseburger" }), "one patty is not enough");
        }

        [Test(Description = "one Cook can make Clubossus from five raw cards without first cooking either burger")]
        public void One_Cook_from_five_raw_cards()
        {
            var d = Cook(L("bun", "patty", "cheddar", "patty", "cheddar")); var pan = Spell("make"); var ingredients = d.Me.Hand.Select(x => x.Id).ToList(); int dish = Waiting(d, "clubossus"); var smaller = new[] { Waiting(d, "burger"), Waiting(d, "cheeseburger") };
            d.Me.Hand.Add(pan); int n = Tally(d); var ev = d.Do(ToPlay(pan, @as: dish)); Assert.That(ev.Count(x => x.E == "spell"), Is.EqualTo(1)); Assert.That(d.Me.Hand.Count, Is.EqualTo(0)); Assert.That(d.Me.Grave.Select(c => c.Id), Is.EqualTo(new[] { pan.Id }));
            var ready = d.Me.Field.FirstOrDefault(x => x != null && x.Id == dish); Assert.That(ready, Is.Not.Null); Assert.That(ready.Of.Select(x => x.Id), Is.EquivalentTo(ingredients)); Assert.That(new[] { Waiting(d, "burger"), Waiting(d, "cheeseburger") }, Is.EqualTo(smaller)); Assert.That(Tally(d), Is.EqualTo(n));
        }

        [Test(Description = "the cook serves by itself")]
        public void The_cook_serves_by_itself()
        {
            var d = Cook(L("bun", "patty")); Played(d); d.Me.Hand.Add(Spell("make")); for (int i = 0; i < 6 && d.Player == 0; i++) Step(d); Assert.That(d.Side[0].Field.Any(m => m?.Of != null), Is.True);
        }

        // ---- Topology

        static Table Knots(params string[] l) { var d = Fight("Topology"); d.Me.Back[4] = Up("way"); for (int z = 0; z < l.Length; z++) if (l[z] != null) d.Me.Field[z] = Mon(l[z]); return d; }
        static int[] Loops(IEnumerable<string> slugs) => slugs.Select(s => Book.Loops[s]).ToArray();

        [Test(Description = "Topology: as many as you like tie into one, from the table and the hand, and their loops add up")]
        public void Loops_add_up()
        {
            var l = DeckOf("Topology"); Assert.That(l.Count(c => !c.Extra), Is.EqualTo(32)); Assert.That(Loops(l.Where(c => c.Extra).Select(c => c.Slug)), Is.EquivalentTo(new[] { 2, 3, 4, 5, 7 })); Assert.That(l.Any(c => !c.Extra && Book.LoopsOf(c.Slug) > 3), Is.False);
            var d = Knots("torulon", null, "strophane", "catenyx"); int n = Tally(d); Assert.That(Can(d), Is.EqualTo(new[] { "catenyx", "tetranyx", "trefyrn" }), "wherever they stand"); Assert.That(Kinds(Make(d, "tetranyx")).Take(4), Is.EqualTo(new[] { "destroy", "destroy", "destroy", "summon" }));
            Assert.That(Stand(d.Me), Is.EqualTo(1)); Assert.That(Tally(d), Is.EqualTo(n)); Assert.That(d.Me.Grave.Count, Is.EqualTo(0)); Assert.That(One(d.Me).Of.Count, Is.EqualTo(3));
            Assert.That(Can(Knots("tetranyx", "trefyrn")), Is.EqualTo(new[] { "nodurath" })); Assert.That(Can(Knots("tetranyx", "catenyx")), Is.Empty, "six loops: nobody has them"); Assert.That(Can(Knots("nodurath", "torulon")), Is.Empty); Assert.That(Can(Knots("torulon", "torulon")), Is.EqualTo(new[] { "catenyx" }));
            var h = Knots("trefyrn", "torulon"); h.Me.Hand = Pile(InHand("trefyrn"), InHand("strophane"), InHand("strophane")); Assert.That(Can(h), Is.EqualTo(new[] { "catenyx", "nodurath", "pentavyrn", "tetranyx", "trefyrn" }));
            Assert.That(Who(Gap(h, "nodurath").Of), Is.EqualTo($"z0, id{h.Me.Hand[0].Id}, z1"), "as few as possible, the table before the hand"); Make(h, "nodurath"); Assert.That(h.Me.Hand.Count, Is.EqualTo(2));
        }

        [Test(Description = "what is missing is told by who would fill it")]
        public void What_is_missing()
        {
            var d = Knots("catenyx"); Assert.That(Loops(Gap(d, "nodurath").Missing), Is.EqualTo(new[] { 3, 2 })); Assert.That(Loops(Gap(d, "catenyx").Missing), Is.EqualTo(new[] { 1, 1 })); Assert.That(Gap(d, "nodurath").Ok, Is.False);
            var k = Cook(L("bun")); Assert.That(Gap(k, "cheeseburger").Missing, Is.EqualTo(new[] { "patty", "cheddar" })); Assert.That(Who(Gap(k, "cheeseburger").Of), Is.EqualTo($"id{k.Me.Hand[0].Id}")); k.Player = 1; Assert.That(k.Recipe(k.Side[0].Extra[0], null, 0).Of.Count, Is.EqualTo(1), "also while the rival plays");
        }

        [Test(Description = "a knot of knots comes apart one by one, and falls with all that is in it")]
        public void A_knot_of_knots()
        {
            var d = Knots("torulon", "strophane", "catenyx"); int n = Tally(d); Make(d, "catenyx"); Make(d, "tetranyx"); Assert.That(Tally(d), Is.EqualTo(n));
            d.Do(ToSplit(Made(d))); Assert.That(Folk(d.Me), Is.EqualTo(new[] { "catenyx", "catenyx" })); Assert.That(Tally(d), Is.EqualTo(n)); Assert.That(d.Me.Extra.Any(c => c.Slug == "tetranyx"), Is.True); Assert.That(d.CanSplit(Made(d)), Is.False, "once a turn"); d.Me.Pulled = false;
            d.Do(ToSplit(Made(d))); Assert.That(Loops(Folk(d.Me)), Is.EquivalentTo(new[] { 1, 1, 2 })); Assert.That(Tally(d), Is.EqualTo(n));
            var f = Knots("torulon", "strophane", "catenyx"); int m = Tally(f); Make(f, "catenyx"); Make(f, "tetranyx"); f.Destroy(0, Seat(f.Me), "effect"); Assert.That(f.Me.Grave.Count, Is.EqualTo(5)); Assert.That(Tally(f), Is.EqualTo(m)); Assert.That(f.Me.Grave.All(c => c.Of == null), Is.True);
            var g = Knots("torulon", "strophane", "catenyx"); int k = Tally(g); Make(g, "catenyx"); Make(g, "tetranyx"); int z = Seat(g.Me); foreach (var q in new[] { 0, 1, 2, 3 }) if (q != z) g.Me.Field[q] = Mon("catenyx"); g.Me.Field[4] = null; if (z == 4) g.Me.Field[3] = null;
            g.Do(ToSplit(z)); g.Me.Pulled = false; Assert.That(Tally(g), Is.GreaterThan(k)); Assert.That(Stand(g.Me), Is.EqualTo(5));
        }

        [Test(Description = "no place for all of them: the others go to the hand, a knot among them to its own place")]
        public void No_place_for_all_of_them()
        {
            var d = Knots("torulon", "strophane", "catenyx", "torulon"); Make(d, "catenyx"); Make(d, "pentavyrn"); int z = Seat(d.Me), n = Tally(d); Assert.That(d.Me.Field[z].Of.Count, Is.EqualTo(3)); foreach (var q in new[] { 0, 1, 2, 3, 4 }) if (q != z && q != (z != 0 ? 0 : 1)) d.Me.Field[q] = Mon("trefyrn"); int more = Tally(d) - n;
            d.Do(ToSplit(z)); Assert.That(Tally(d), Is.EqualTo(n + more)); Assert.That(Stand(d.Me), Is.EqualTo(5)); Assert.That(d.Me.Hand.Count, Is.GreaterThan(0)); Assert.That(d.Me.Hand.All(c => c.Of == null && !c.Extra), Is.True);
        }

        [Test(Description = "Loose Ends: two dragons with one loop stand side by side")]
        public void Loose_Ends()
        {
            var d = Knots(); var c = Spell("sign"); d.Me.Hand = Pile(c); d.Do(ToPlay(c)); var l = Enumerable.Range(0, 5).Where(z => d.Me.Field[z] != null).ToList(); Assert.That(l.Count, Is.EqualTo(2)); Assert.That(l[1] - l[0], Is.EqualTo(1)); Assert.That(Can(d), Is.EqualTo(new[] { "catenyx" }));
        }

        // ---- all of them

        [Test(Description = "two devices agree on every change")]
        public void Two_devices_agree([Values("Hero", "Kitchen", "Topology", "Dragon")] string way)
        {
            // The computer plays, and every move goes to a second device as plain data.
            int made = 0; var others = Soon.Select(c => c.Deck).Where(n => !string.IsNullOrEmpty(n) && n != way && Book.Styles.ContainsKey(n)).Distinct().ToList();
            for (int seed = 1; seed <= 40; seed++)
            {
                string other = others[seed % others.Count]; var two = seed % 2 == 1 ? new[] { way, other } : new[] { other, way }; int s = seed;
                Func<Table> open = () => { var d = Bench.Open(Everybody, DeckOf(two[0]), DeckOf(two[1]), s, two); Played(d); d.Begin(); return d; };
                Table a = open(), b = open(); int n = Tally(a);
                for (int i = 0; a.Winner == null; i++)
                {
                    Assert.That(i, Is.LessThan(3000)); var m = Sent(a, Mind.Think(a)); Assert.That(m, Is.Not.Null, "a step that is no move"); var text = Write(m); if (m.As != null) made++;
                    a.Do(m); b.Do(ReadMove(text)); Assert.That(Sum(b), Is.EqualTo(Sum(a)), $"{two[0]} against {two[1]}, seed {seed}, step {i}: {text}"); Assert.That(Tally(a), Is.EqualTo(n), text);
                }
            }
            Assert.That(made, Is.GreaterThan(way == "Topology" ? 40 : way == "Dragon" ? 25 : 60));
        }

        [Test(Description = "the log tells what was made of what")]
        public void Events_tell_what_was_made_of_what()
        {
            // The sentences belong to the log; here is what it reads them from.
            var d = Cook(L("patty"), "bun"); var ev = Make(d, "burger", tell: true); Assert.That(Kinds(ev), Is.EqualTo(new[] { "spell", "destroy", "drop", "summon" })); Assert.That(ev[0].Kind, Is.EqualTo("make")); Assert.That(Face("make", "Kitchen").Name, Is.EqualTo("Cook"));
            Assert.That(ev[1].Slug, Is.EqualTo("bun")); Assert.That(ev[1].Why, Is.EqualTo("fuse")); Assert.That(ev[2].Card.Slug, Is.EqualTo("patty")); Assert.That(ev[2].Part, Is.True); Assert.That(ev[3].Slug, Is.EqualTo("burger")); Assert.That(Kinds(d.Do(ToSplit(0)))[0], Is.EqualTo("destroy"));
            var h = Masked(out var c); ev = h.Do(ToPlay(c, @as: Waiting(h, "lancerin"))); Assert.That(ev[0].Kind, Is.EqualTo("make")); Assert.That(ev[0].Make, Is.EqualTo("lancerin")); Assert.That(ev.Any(e => e.E == "destroy" || e.E == "drop"), Is.False, "nobody paid"); Assert.That(Face("make", "Hero").Name, Is.EqualTo("Quick Change"));
        }
    }
}
