// game/rules.test.js in C#: the duel itself, spells and traps, the ways of playing, the signature cards, the computer, and one duel on two devices.
using System;
using System.Collections.Generic;
using System.Linq;
using System.Text.RegularExpressions;
using NUnit.Framework;

namespace Mythos.Rules.Tests
{
    using static Mythos.Rules.Tests.Bench;
    using Info = Mythos.Rules.Monster;

    public sealed class RulesTests
    {
        // Invented monsters, so that the numbers of the game may change without touching these tests.
        static List<Info> Cards() => new List<Info> {
            Fact("small", 4, 1800, 1300), Fact("mid", 6, 2400, 2000), Fact("boss", 8, 2900, 2300), Fact("wall", 4, 800, 2100),
            Fact("kaivorn", 4, 1700, 1100), Fact("shenlao", 6, 2300, 2000) };
        static readonly List<Info> cards = Cards(), three = cards.Take(3).ToList();
        static List<string> Styles => Book.Styles.Keys.ToList();

        static Table Start(int seed = 1)
        {
            var d = Open(cards, Deck.Build(three, null), Deck.Build(three, null), seed);
            d.Begin(); d.Turn = 3; d.Me.Hand = Pile(); d.Foe.Hand = Pile();
            return d;
        }
        [Test]
        public void Home_bonus_never_stacks_with_a_field()
        {
            var d = Start();
            var m = d.Me.Field[0] = Mon("small");
            d.Me.Home = 300;
            Assert.That(d.Atk(0, m), Is.EqualTo(2100));
            Assert.That(d.Def(0, m), Is.EqualTo(1600));
            d.Me.Ground = Spell("field");
            Assert.That(d.Atk(0, m), Is.EqualTo(2100));
            Assert.That(d.Atk(1, d.Foe.Field[0] = Mon("small")), Is.EqualTo(1800));
            d.Me.Home = 0;
            Assert.That(d.Atk(0, m), Is.EqualTo(2100));
        }

        // Both decks' own spells already lie on the table.
        static Table Styled(string a, string b = null)
        {
            var d = Start(); var two = new[] { a, b };
            for (int p = 0; p < 2; p++) { d.Side[p].Style = two[p]; if (two[p] != null) d.Side[p].Back[4] = Up("way"); }
            return d;
        }
        static string[] Standing(Side s) => s.Field.Where(m => m != null).Select(m => m.Slug).ToArray();
        static int Blots(Side s) => s.Field.Count(m => m != null && m.Token);

        // ---- the duel

        [Test(Description = "start: 8000 life, five cards; both players draw from their first turn on")]
        public void Start_life_and_cards()
        {
            var d = Open(cards, Deck.Build(cards, null), Deck.Build(cards, null), 5);
            Assert.That(d.Side[0].Life, Is.EqualTo(8000)); Assert.That(d.Side[0].Hand.Count, Is.EqualTo(5));
            Assert.That(d.Begin()[0].E, Is.EqualTo("draw")); Assert.That(d.Me.Hand.Count, Is.EqualTo(6));
            d.Finish(); Assert.That(d.Me.Hand.Count, Is.EqualTo(7), "whoever goes second starts with one more"); Assert.That(d.Me.Deck.Count, Is.EqualTo(17));
        }

        [Test(Description = "nobody attacks on the very first turn")]
        public void No_attack_on_the_first_turn()
        {
            var d = Start(); d.Turn = 1; d.Me.Field[0] = Mon("small");
            Assert.That(d.CanAttack(0), Is.False); d.Turn = 2; Assert.That(d.CanAttack(0), Is.True);
        }

        [Test(Description = "one summon a turn")]
        public void One_summon_a_turn()
        {
            Card a = InHand("small"), b = InHand("small"); var d = Start(); d.Me.Hand = Pile(a, b);
            d.Summon(a.Id); Assert.That(d.CanSummon(b), Is.False); Refused(() => d.Summon(b.Id));
        }

        [Test(Description = "level 5 and 6 cost one monster, 7 and up cost two")]
        public void Tributes_by_level()
        {
            Card mid = InHand("mid"), boss = InHand("boss"); var d = Start(); d.Me.Hand = Pile(mid, boss);
            Assert.That(d.CanSummon(mid), Is.False); d.Me.Field[0] = Mon("small");
            Assert.That(d.CanSummon(mid), Is.True); Assert.That(d.CanSummon(boss), Is.False);
            Refused(() => d.Summon(mid.Id)); d.Me.Field[1] = Mon("small");
            d.Summon(boss.Id, tributes: Zones(0, 1));
            Assert.That(Standing(d.Me), Is.EqualTo(new[] { "boss" })); Assert.That(d.Me.Grave.Count, Is.EqualTo(2));
        }

        [Test(Description = "a full field can still summon by tribute, but not without")]
        public void Full_field_summons_by_tribute()
        {
            Card mid = InHand("mid"), s = InHand("small"); var d = Start(); d.Me.Hand = Pile(mid, s);
            d.Me.Field = Five(() => Mon("small"));
            Assert.That(d.CanSummon(s), Is.False); d.Summon(mid.Id, tributes: Zones(3)); Assert.That(d.Me.Field[3].Slug, Is.EqualTo("mid"));
        }

        [Test(Description = "attack against attack: the weaker falls and its owner loses the difference")]
        public void Attack_against_attack()
        {
            var d = Start(); d.Me.Field[0] = Mon("mid"); d.Foe.Field[2] = Mon("small");
            d.Attack(0, 2); Assert.That(d.Foe.Field[2], Is.Null); Assert.That(d.Foe.Life, Is.EqualTo(7400)); Assert.That(d.Me.Life, Is.EqualTo(8000));
            Refused(() => d.Attack(0, 2));
        }

        [Test(Description = "losing an attack hurts the attacker; a tie destroys both")]
        public void Losing_and_tying()
        {
            var d = Start(); d.Me.Field[0] = Mon("small"); d.Foe.Field[0] = Mon("mid"); d.Attack(0, 0);
            Assert.That(d.Me.Field[0], Is.Null); Assert.That(d.Me.Life, Is.EqualTo(7400)); Assert.That(d.Foe.Field[0], Is.Not.Null);
            d = Start(); d.Me.Field[0] = Mon("small"); d.Foe.Field[0] = Mon("small"); d.Attack(0, 0);
            Assert.That(d.Me.Field[0] ?? d.Foe.Field[0], Is.Null); Assert.That(d.Me.Life + d.Foe.Life, Is.EqualTo(16000));
        }

        [Test(Description = "against defence: no damage through it, the difference back if it holds")]
        public void Against_defence()
        {
            var d = Start(); d.Me.Field[0] = Mon("mid"); d.Foe.Field[0] = Mon("small", pos: "def"); d.Attack(0, 0);
            Assert.That(d.Foe.Field[0], Is.Null); Assert.That(d.Foe.Life, Is.EqualTo(8000));
            d = Start(); d.Me.Field[0] = Mon("small"); d.Foe.Field[0] = Mon("wall", pos: "def", hidden: true);
            var b = d.Attack(0, 0)[0]; Assert.That(b.Flipped, Is.True); Assert.That(d.Me.Field[0], Is.Not.Null); Assert.That(d.Foe.Field[0], Is.Not.Null); Assert.That(d.Me.Life, Is.EqualTo(7700));
        }

        [Test(Description = "direct attacks only on an empty field")]
        public void Direct_only_on_an_empty_field()
        {
            var d = Start(); d.Me.Field[0] = Mon("small"); d.Foe.Field[0] = Mon("wall");
            Refused(() => d.Attack(0)); d.Foe.Field[0] = null; d.Attack(0); Assert.That(d.Foe.Life, Is.EqualTo(6200));
        }

        [Test(Description = "defenders cannot attack, new arrivals cannot switch")]
        public void Defenders_and_new_arrivals()
        {
            var d = Start(); d.Me.Field[0] = Mon("small", pos: "def"); Assert.That(d.CanAttack(0), Is.False);
            d.TurnTo(0); Assert.That(d.CanAttack(0), Is.True); Assert.That(d.CanTurn(0), Is.False);
            var a = InHand("small"); d.Me.Hand = Pile(a); d.Summon(a.Id, hidden: true); Assert.That(d.CanTurn(2), Is.False);
        }

        [Test(Description = "after the first attack cards can still be played, but whoever arrives then waits a turn")]
        public void After_the_first_attack()
        {
            Card a = InHand("small"), b = Spell("mirror"), c = Spell("burn"); var d = Start(); d.Me.Hand = Pile(a, b, c); d.Me.Field[0] = Mon("small"); d.Me.Field[1] = Mon("small");
            d.Attack(0); d.Play(b.Id); d.Play(c.Id); d.Summon(a.Id, zone: 4);
            Assert.That(d.CanAttack(4), Is.False); Assert.That(d.CanAttack(1), Is.True); Assert.That(d.CanTurn(0), Is.False);
            d.Attack(1); int life = d.Foe.Life; d.Finish(); d.Finish(); Assert.That(d.CanAttack(4), Is.True); Assert.That(d.Foe.Life, Is.LessThanOrEqualTo(life));
        }

        [Test(Description = "every opening hand holds the own rule and a monster that can be summoned; a saved duel starts from empty decks")]
        public void Opening_hands()
        {
            Assert.DoesNotThrow(() => Open(cards, Pile(), Pile(), 1, "Dragon", "Fish"));
            foreach (var n in Styles)
                for (int i = 0; i < 60; i++)
                    foreach (var s in Open(cards, Deck.Build(three, n), Deck.Build(three, n), i * 77 + 5, n, n).Side)
                    {
                        Assert.That(s.Hand.Count == 5 || s.Hand.Count == 6, Is.True);
                        Assert.That(s.Hand.Any(c => c.Kind == "way"), Is.EqualTo(Book.Styles[n].Ace == null), n);
                        Assert.That(s.Hand.Any(c => c.Type == "monster" && cards.First(x => x.Slug == c.Slug).Level <= 4), Is.True, n);
                    }
        }

        [Test(Description = "spells")]
        public void Spells()
        {
            var d = Start(); d.Me.Field[0] = Mon("small"); d.Foe.Field[1] = Mon("boss"); d.Foe.Field[2] = Mon("small");
            var hand = new[] { "field", "equip", "smite", "mend", "burn" }.Select(k => Spell(k)).ToArray(); d.Me.Hand = Pile(hand);
            d.Play(hand[0].Id); Assert.That(d.Atk(0, d.Me.Field[0]), Is.EqualTo(2100)); Assert.That(d.Atk(1, d.Foe.Field[1]), Is.EqualTo(2900));
            Refused(() => d.Play(hand[1].Id)); d.Play(hand[1].Id, 0); Assert.That(d.Atk(0, d.Me.Field[0]), Is.EqualTo(2800));
            d.Play(hand[2].Id); Assert.That(d.Foe.Field[1], Is.Null); Assert.That(d.Foe.Field[2], Is.Not.Null);
            d.Play(hand[3].Id); d.Play(hand[4].Id); Assert.That(d.Me.Life, Is.EqualTo(8000), "the star took 1000, the spring gave it back"); Assert.That(d.Foe.Life, Is.EqualTo(7200));
            Assert.That(d.Me.Hand.Count, Is.EqualTo(1), "the card that came with the spring");
            var s = Spell("smite"); d.Me.Hand = Pile(s); d.Me.Life = 1000; Assert.That(d.CanPlay(s), Is.False, "nobody can die of the price");
        }

        [Test(Description = "the snare destroys one attacker")]
        public void Snare_takes_one_attacker()
        {
            var d = Start(); d.Foe.Back[0] = Spell("mirror"); d.Me.Field[0] = Mon("boss"); d.Me.Field[1] = Mon("small");
            d.Attack(0); Assert.That(d.Me.Field[0], Is.Null); Assert.That(d.Foe.Life, Is.EqualTo(8000)); d.Attack(1); Assert.That(d.Foe.Life, Is.EqualTo(6200));
        }

        [Test(Description = "an empty deck loses, zero life loses")]
        public void Empty_deck_or_no_life()
        {
            var d = Start(); d.Foe.Deck = Pile(); Assert.That(d.Finish().Last().E, Is.EqualTo("win")); Assert.That(d.Winner, Is.EqualTo(0));
            d = Start(); d.Foe.Life = 100; d.Me.Field[0] = Mon("small"); d.Attack(0); Assert.That(d.Winner, Is.EqualTo(0)); Assert.That(d.Foe.Life, Is.EqualTo(0));
        }

        [Test(Description = "400 whole duels between two rivals: always legal, always end, fair")]
        public void Four_hundred_duels()
        {
            var wins = new[] { 0, 0 }; int turns = 0, bosses = 0;
            for (int seed = 1; seed <= 400; seed++)
            {
                var d = Open(cards, Deck.Build(three, null), Deck.Build(three, null), seed); d.Begin();
                for (int step = 0; d.Winner == null; step++)
                {
                    Assert.That(step, Is.LessThan(2000), "duel does not end");
                    var ev = Step(d);
                    bosses += ev.Count(e => e.E == "summon" && e.Slug == "boss");
                    foreach (var p in d.Side)
                    {
                        int all = p.Deck.Count + p.Hand.Count + p.Grave.Count + p.Field.Count(m => m != null) + p.Back.Count(b => b != null) + (p.Ground != null ? 1 : 0);
                        Assert.That(all, Is.EqualTo(24), "cards lost or doubled");
                        Assert.That(p.Life, Is.GreaterThanOrEqualTo(0));
                    }
                }
                wins[d.Winner.Value]++; turns += d.Turn;
            }
            TestContext.WriteLine($"first {wins[0]} second {wins[1]}, {turns / 400.0:F1} turns, {bosses / 400.0:F1} bosses a duel");
            Assert.That(wins.Min(), Is.GreaterThan(120), $"one side wins too often: {wins[0]},{wins[1]}");
            Assert.That(bosses, Is.GreaterThan(200), "bosses hardly appear");
        }

        // ---- the ways of playing

        [Test(Description = "new spells: draw, revive, hush, gale")]
        public void Draw_revive_hush_gale()
        {
            var d = Start(); var hand = new[] { "draw", "revive", "hush", "gale" }.Select(k => Spell(k)).ToArray(); d.Me.Hand = Pile(hand);
            Assert.That(d.CanPlay(hand[1]), Is.False); Assert.That(d.CanPlay(hand[3]), Is.False);
            d.Play(hand[0].Id); Assert.That(d.Me.Hand.Count, Is.EqualTo(5));
            d.Me.Grave.Add(InHand("small")); d.Me.Grave.Add(InHand("boss")); d.Play(hand[1].Id);
            Assert.That(d.Me.Field[2].Slug, Is.EqualTo("boss")); Assert.That(d.Me.Field[2].Pos, Is.EqualTo("def")); Assert.That(d.CanAttack(2), Is.False);
            d.Foe.Back[1] = Spell("mirror"); d.Play(hand[3].Id); Assert.That(d.Foe.Back.All(b => b == null), Is.True);
            d.Foe.Field[0] = Mon("small"); d.Play(hand[2].Id); d.Finish(); Assert.That(d.CanAttack(0), Is.False); Round(d); Assert.That(d.CanAttack(0), Is.True);
        }

        [Test(Description = "the pit takes a strong new monster, not a weak or a hidden one")]
        public void Pit_takes_the_strong()
        {
            Card a = InHand("wall"), b = InHand("small"); var d = Start(); d.Foe.Back[0] = Spell("pit"); d.Me.Hand = Pile(a, b);
            d.Summon(a.Id); Assert.That(d.Me.Field[2], Is.Not.Null); d.Me.Summoned = false;
            var ev = d.Summon(b.Id); Assert.That(ev.Last().Why, Is.EqualTo("trap")); Assert.That(d.Foe.Back[0], Is.Null); Assert.That(Stand(d.Me), Is.EqualTo(1));
        }

        [Test(Description = "a deck has its power only while its own spell lies on the table")]
        public void Power_only_with_the_own_spell()
        {
            Card c = Spell("way"), boss = InHand("shenlao"), g = Spell("gale"); var d = Start(); d.Me.Style = "Dragon"; d.Me.Field[0] = Mon("kaivorn"); d.Me.Hand = Pile(c, boss, Spell("way")); Assert.That(d.Cost(boss), Is.EqualTo(1));
            d.Play(c.Id); Assert.That(d.Cost(boss), Is.EqualTo(0)); Assert.That(d.On(0), Is.True); Assert.That(d.CanPlay(d.Me.Hand[1]), Is.False);
            d.Finish(); d.Me.Hand = Pile(g); d.Play(g.Id); d.Finish(); Assert.That(d.Cost(boss), Is.EqualTo(1)); Assert.That(d.CanPlay(d.Me.Hand[1]), Is.True);
        }

        [Test(Description = "the opening hand always holds the deck’s own spell")]
        public void Opening_hand_holds_the_own_spell()
        {
            for (int i = 0; i < 40; i++)
            {
                var l = Deck.Build(cards, "Dragon"); var d = Open(cards, l, l, i, "Dragon", "Dragon");
                for (int p = 0; p < 2; p++) { Assert.That(d.Side[p].Hand.Any(c => c.Kind == "way"), Is.True); Assert.That(d.Side[p].Hand.Count, Is.EqualTo(5 + p)); }
            }
        }

        [Test(Description = "Dragon: beside its own rider a dragon needs no tribute")]
        public void Dragon_beside_its_rider()
        {
            var c = InHand("shenlao"); var d = Styled("Dragon"); d.Me.Hand = Pile(c); d.Me.Field[0] = Mon("small"); Assert.That(d.Cost(c), Is.EqualTo(1));
            d.Me.Field[0] = Mon("kaivorn", hidden: true); Assert.That(d.Cost(c), Is.EqualTo(1)); d.Me.Field[0].Hidden = false; Assert.That(d.Cost(c), Is.EqualTo(0));
            d.Summon(c.Id); Assert.That(Stand(d.Me), Is.EqualTo(2)); Assert.That(d.Cost(InHand("boss")), Is.EqualTo(2));
        }

        // An invented ink creature.
        static Table Ink(string a = "Magician", string b = null) { var d = Styled(a, b); Know(d, Fact("blot", 1, 500, 500, "Magician", "token")); return d; }

        [Test(Description = "Magician: every spell leaves an ink creature while there is a place, also one that answers, but no trap")]
        public void Magician_ink()
        {
            Card back = Spell("revive"), burn = Spell("burn"), old = InHand("boss"); var r = Ink(); r.Me.Field = new[] { Mon("small"), Mon("small"), null, Mon("small"), Mon("small") }; r.Me.Grave = Pile(old); r.Me.Hand = Pile(back, burn); int all = Lying(r).Count;
            r.Play(back.Id); Assert.That(r.Me.Field[2].Id, Is.EqualTo(old.Id), "whoever is called back has the last place"); Assert.That(Lying(r).Count, Is.EqualTo(all));
            r.Play(burn.Id); Assert.That(r.Foe.Life, Is.EqualTo(8000 - Book.Spells["burn"].N), "a full table stops no spell"); Assert.That(Blots(r.Me), Is.EqualTo(0));
            foreach (var (kind, k) in new[] { ("hush", 1), ("dusk", 1), ("mirror", 0) })
            {
                var a = Ink("Fish", "Magician"); Minds(a, Mindset.Ask, Mindset.Ask); a.Foe.Back[0] = Spell(kind); a.Me.Field[0] = Mon("small"); a.Attack(0); a.Do(new Move { A = "answer", Z = 0 });
                Assert.That(Blots(a.Foe), Is.EqualTo(k), $"{kind} as an answer");
            }
        }

        // Invented servants.
        static readonly List<Info> dust = new List<Info> { Fact("bonelet", 1, 400, 500, "Magician", "token"), Fact("graveling", 2, 700, 700, "Magician", "token") };
        static Card Servant(string slug) => Mon(slug, token: true, pos: "def");
        static Table Night(string a = "Magician", string b = null, params Info[] more) { var d = Styled(a, b); Know(d, dust.Concat(more).ToArray()); return d; }

        [Test(Description = "a servant can be given up, falls for nothing in defence, and leaves no card behind")]
        public void Servants_leave_no_card()
        {
            var c = InHand("boss"); var d = Night(); d.Me.Hand = Pile(c); d.Me.Field[0] = Servant("bonelet"); d.Me.Field[1] = Servant("graveling");
            Assert.That(Each(d.Summon(c.Id, tributes: Zones(0, 1)).Take(2), e => $"{e.Why} {e.Token}"), Is.EqualTo(new[] { "tribute True", "tribute True" })); Assert.That(d.Me.Grave.Count, Is.EqualTo(0));
            d.Finish(); d.Me.Field[0] = Mon("boss"); d.Foe.Field[1] = Servant("bonelet"); d.Attack(0, 1); Assert.That(d.Side[0].Life, Is.EqualTo(8000)); Assert.That(d.Side[0].Grave.Count, Is.EqualTo(0));
            Card s = Spell("sign"), g = InHand("small"); var e2 = Night("Fish"); e2.Me.Hand = Pile(s); e2.Foe.Grave = Pile(g); e2.Foe.Field[0] = Servant("graveling");
            Same(new[] { e2.Do(new Move { A = "play", Id = s.Id, At = 0 })[1] }, new Ev("destroy", 1, 0) { Slug = "graveling", Why = "return", Token = true });
            Assert.That(e2.Foe.Hand.Count, Is.EqualTo(0)); Assert.That(Say(e2.Foe.Grave), Is.EqualTo(Say(Pile(g))), "nobody else is taken for it");
        }

        [Test(Description = "servants lie in no deck and no hand; a deck without any calls the weakest of its small ones at half its strength")]
        public void Servants_are_called()
        {
            var l = new[] { Fact("small", 4, 1800, 1300, "Magician"), Fact("mid", 6, 2400, 2000, "Magician"), Fact("boss", 8, 2900, 2300, "Magician") }.Concat(dust).ToList();
            Assert.That(Deck.Build(l, "Magician").All(c => !dust.Any(x => x.Slug == c.Slug)), Is.True);
            var d = Night("Magician", null, Fact("pup", 3, 1300, 1100, "Magician"), Fact("dog", 4, 1800, 1000, "Magician"));
            Assert.That(Each(d.Servants(0), c => c.Slug), Is.EqualTo(Each(dust, c => c.Slug))); foreach (var c in dust) Forget(d, c.Slug);
            Assert.That(Each(d.Servants(0), c => c.Slug), Is.EqualTo(new[] { "pup" })); d.Servant(0); var m = d.Me.Field[2];
            Assert.That(m.Slug, Is.EqualTo("pup")); Assert.That(d.Atk(0, m), Is.EqualTo(600)); Assert.That(d.Def(0, m), Is.EqualTo(500));
            d.Me.Field = Five(() => Mon("small")); Assert.That(d.Servant(0), Is.Empty);
        }

        [Test(Description = "a monster goes to the chosen zone, never onto a taken one")]
        public void The_chosen_zone()
        {
            var a = InHand("small"); var d = Styled(null); d.Me.Hand = Pile(a); d.Me.Field[4] = Mon("wall");
            Refused(() => d.Do(new Move { A = "summon", Id = a.Id, To = 4 })); Assert.That(d.Me.Hand.Count, Is.EqualTo(1));
            d.Do(new Move { A = "summon", Id = a.Id, To = 3 }); Assert.That(d.Me.Field[3].Slug, Is.EqualTo("small"));
        }

        // ---- the signature cards

        sealed class Scene
        {
            public Table D; public Card C; public int N;
            public List<Ev> Play(int? z = null) => D.Do(new Move { A = "play", Id = C.Id, Z = z });
        }
        // A duel of this way of playing with its signature card in the hand. n: the number in its text.
        static Scene Sign(string way, Action<Table> set = null)
        {
            var c = Spell("sign"); var d = Styled(way); d.Me.Hand = Pile(c); set?.Invoke(d);
            int? n = Book.Styles[way].Sign.N; return new Scene { D = d, C = c, N = n ?? 0 };
        }

        [Test(Description = "Dragon: the call brings the dragon of an open rider out of the deck")]
        public void Dragon_sign()
        {
            var s = Sign("Dragon"); var (d, c) = (s.D, s.C); d.Me.Hand = Pile(c); d.Me.Deck.Add(InHand("shenlao")); Assert.That(d.CanPlay(c), Is.False); d.Me.Field[2] = Mon("kaivorn"); int n = d.Me.Deck.Count;
            d.Play(c.Id); Assert.That(d.Me.Field.Any(m => m?.Slug == "shenlao"), Is.True); Assert.That(d.Me.Deck.Count, Is.EqualTo(n - 1)); Assert.That(d.Me.Summoned, Is.False);
        }

        [Test(Description = "Candy: all rivals weaker, never below nothing")]
        public void Candy_sign()
        {
            var s = Sign("Candy", x => { x.Foe.Field[0] = Mon("wall", plus: -700); x.Foe.Field[1] = Mon("small"); }); s.Play();
            Assert.That(s.D.Atk(1, s.D.Foe.Field[1]), Is.EqualTo(1800 - s.N)); Assert.That(s.D.Atk(1, s.D.Foe.Field[0]), Is.EqualTo(0));
        }

        [Test(Description = "Dino: two attacks. Racer: past the defenders")]
        public void Dino_and_Racer_sign()
        {
            var s = Sign("Dino", x => { x.Me.Field[0] = Mon("boss"); x.Foe.Field[0] = Mon("small"); x.Foe.Field[1] = Mon("small"); }); var d = s.D;
            s.Play(0); d.Attack(0, 0); Assert.That(d.CanAttack(0), Is.True); d.Attack(0, 1); Assert.That(d.CanAttack(0), Is.False);
            s = Sign("Racer", x => { x.Me.Field[0] = Mon("small"); x.Foe.Field[0] = Mon("wall", pos: "def"); }); var e = s.D;
            Assert.That(e.Direct(0), Is.False); Refused(() => e.Attack(0)); s.Play(0); Assert.That(e.Direct(0), Is.True); e.Attack(0); Assert.That(e.Foe.Life, Is.EqualTo(6200)); Round(e); Assert.That(e.Direct(0), Is.False);
        }

        [Test(Description = "Shadow: a small one from the deck, set")]
        public void Shadow_sign()
        {
            var s = Sign("Shadow"); int n = s.D.Me.Deck.Count; var ev = s.Play(); Assert.That(ev.Last().Hidden, Is.True); Assert.That(s.D.Me.Deck.Count, Is.EqualTo(n - 1));
            var m = s.D.Me.Field.First(x => x != null); Assert.That(m.Hidden, Is.True); Assert.That(m.Pos, Is.EqualTo("def"));
        }

        [Test(Description = "Clockwork: for one turn the rival can only set")]
        public void Clockwork_sign()
        {
            var s = Sign("Clockwork"); var d = s.D; var a = InHand("small"); s.Play(); d.Finish(); d.Me.Hand = Pile(a);
            Refused(d, new Move { A = "summon", Id = a.Id }); d.Do(new Move { A = "summon", Id = a.Id, Hidden = true }); Assert.That(d.Me.Field.First(x => x != null).Hidden, Is.True);
            d.Finish(); d.Finish(); var b = InHand("small"); d.Me.Hand = Pile(b); d.Do(new Move { A = "summon", Id = b.Id }); Assert.That(d.Me.Field.Count(m => m != null && !m.Hidden), Is.EqualTo(1), "one turn only");
        }

        [Test(Description = "Band: loud together, for one turn. Western: all or nothing")]
        public void Band_and_Western_sign()
        {
            var s = Sign("Band", x => { foreach (int z in new[] { 0, 1, 2 }) x.Me.Field[z] = Mon("small"); }); var d = s.D; s.Play();
            Assert.That(d.Atk(0, d.Me.Field[0]), Is.EqualTo(1800 + 3 * s.N)); d.Finish(); Assert.That(d.Atk(0, d.Foe.Field[0]), Is.EqualTo(1800));
            var seen = new HashSet<bool>(); int price = Sign("Western").N;
            for (int i = 1; i < 30; i++)
            {
                var c = Spell("sign"); d = Start(i); d.Side[0].Style = "Western"; d.Me.Hand = Pile(c); d.Foe.Field[1] = Mon("boss"); var ev = d.Play(c.Id); bool heads = ev.First(e => e.E == "coin").Heads; seen.Add(heads);
                Assert.That(d.Foe.Field[1] == null, Is.EqualTo(heads)); Assert.That(d.Me.Life, Is.EqualTo(heads ? 8000 : 8000 - price));
            }
            Assert.That(seen.Count, Is.EqualTo(2));
        }

        [Test(Description = "monsters marked extra stay beside the deck, for later")]
        public void Extra_stays_beside_the_deck()
        {
            var list = Deck.Build(cards.Append(Fact("fused", 9, 3500, 3000, extra: true)).ToList(), "Kitchen"); Assert.That(list.Count, Is.EqualTo(33));
            var d = Open(cards, list, Deck.Build(cards, "Kitchen"), 3, "Kitchen", "Kitchen"); Assert.That(d.Side[0].Deck.Count + d.Side[0].Hand.Count, Is.EqualTo(32));
            Assert.That(Each(d.Side[0].Extra, c => c.Slug), Is.EqualTo(new[] { "fused" })); Assert.That(d.Side[1].Extra.Count, Is.EqualTo(0));
        }

        [Test(Description = "every style: 32 cards, two of them the deck’s own spell where it has one, known spells, legal duels to the end")]
        public void Every_style_against_every_other()
        {
            foreach (var k in Styles)
            {
                var s = Book.Styles[k]; var spells = s.Spells;
                Assert.That(s.Mix.Sum() + spells.Values.Sum(), Is.EqualTo(s.Ace != null ? 32 : 30), k); Assert.That(spells.Keys.All(x => Book.Spells.ContainsKey(x)), Is.True);
                Assert.That(spells["sign"] >= 2 && spells["sign"] <= 3 && spells.Values.Max() <= Rule.Copies, Is.True, k);
                foreach (var o in Styles)
                    for (int seed = 1; seed <= 4; seed++)
                    {
                        var d = Open(cards, Deck.Build(three, k), Deck.Build(three, o), seed, k, o); d.Begin();
                        for (int i = 0; d.Winner == null; i++)
                        {
                            Assert.That(i, Is.LessThan(3000)); Step(d);
                            Assert.That(Whole(d, 64), Is.True, $"{k} against {o}: cards lost or doubled"); // the dead may change sides
                        }
                    }
            }
        }

        [Test(Description = "Band: once more. Western: heads or tails")]
        public void Band_and_Western_ways()
        {
            var d = Styled("Band"); d.Me.Field[0] = Mon("boss"); foreach (int z in new[] { 0, 1, 2 }) d.Foe.Field[z] = Mon("small");
            d.Attack(0, 0); Assert.That(d.CanAttack(0), Is.True); Assert.That(d.Atk(0, d.Me.Field[0]), Is.EqualTo(2900 + Book.Styles["Band"].N)); d.Attack(0, 1); Assert.That(d.CanAttack(0), Is.False);
            var seen = new HashSet<int>();
            for (int i = 0; i < 40; i++)
            {
                d = Start(i + 1); d.Side[0].Style = "Western"; d.Side[0].Back[4] = Up("way"); d.Me.Field[0] = Mon("small"); var ev = d.Attack(0); Assert.That(ev[0].E, Is.EqualTo("coin")); seen.Add(8000 - d.Foe.Life);
            }
            Assert.That(seen.OrderBy(x => x).ToArray(), Is.EqualTo(new[] { 1800, 1800 + Book.Styles["Western"].N }));
        }

        // ---- the words on the cards

        static readonly Dictionary<int, string> WORDS = new Dictionary<int, string> { [2] = "two|second|twice", [3] = "three|third", [4] = "four|fourth", [5] = "five|fifth", [12] = "twelve|twelfth" };
        static bool Says(string text, int n) => text.Contains(n.ToString()) || WORDS.ContainsKey(n) && Regex.IsMatch(text, $@"\b({WORDS[n]})\b", RegexOptions.IgnoreCase);
        static int Num(int? n) => n ?? 0;

        [Test(Description = "the texts name the numbers that the rules use, as a number or as a word")]
        public void Texts_name_the_numbers()
        {
            Assert.That(Says("the fourth part", 4) && !Says("often", 3), Is.True);
            void Check(string k, string text, int? n, int? most = null)
            {
                if (Num(n) > 2) Assert.That(Says(text, Num(n)), Is.True, $"{k}, n {n}: {text}");
                if (Num(most) > 1) Assert.That(Says(text, Num(most)), Is.True, $"{k}, most {most}: {text}");
            }
            foreach (var k in Styles)
            {
                var s = Book.Styles[k]; Check(k, s.Ace != null ? $"{s.Text} {Known(s.Ace).Text}" : s.Text, s.N, s.Most);
                Check($"{k} card", s.Sign.Text, s.Sign.N);
            }
            foreach (var k in Book.Spells.Keys) Check(k, Book.Spells[k].Text, Book.Spells[k].N);
            Assert.That(Face("sign", "Fish").Name, Is.EqualTo(Book.Styles["Fish"].Sign.Name)); Assert.That(Face("burn", "Fish"), Is.SameAs(Book.Spells["burn"]));
        }

        [Test(Description = "no text of a card is longer than 160 letters")]
        public void No_text_is_too_long()
        {
            var all = Styles.Select(k => (k, Book.Styles[k].Text)).Concat(Book.Spells.Keys.Select(k => (k, Book.Spells[k].Text))).Concat(Styles.Select(k => (k: $"{k} card", Book.Styles[k].Sign.Text)));
            Assert.That(all.Where(x => x.Text.Length > 160).Select(x => $"{x.k}: {x.Text.Length} letters").ToArray(), Is.Empty);
        }

        [Test(Description = "the screen shows the numbers the rules count with, 2900 and not 29, and every one of them is a full hundred")]
        public void Full_hundreds()
        {
            var texts = Styles.Select(k => Book.Styles[k]).SelectMany(s => new[] { s.Text, s.Sign?.Text, s.Make?.Text }).Concat(Book.Spells.Values.Select(s => s.Text)).Concat(Book.Effects.Keys.Select(k => Known(k).Text)).Where(t => !string.IsNullOrEmpty(t));
            foreach (var t in texts) foreach (Match m in Regex.Matches(t, "[0-9]+")) { int n = int.Parse(m.Value); Assert.That(n < 10 || n % 100 == 0, Is.True, t); }
            foreach (var c in All) Assert.That(c.Atk % 100 == 0 && c.Defense % 100 == 0, Is.True, c.Slug);
            void Full(string what, int? n) => Assert.That(!(Num(n) >= 100) || Num(n) % 100 == 0, Is.True, $"{what} {n}");
            foreach (var k in Styles) { Full(k, Book.Styles[k].N); Full(k, Book.Styles[k].Most); }
            foreach (var k in Book.Effects.Keys) { Full(k, Book.Effects[k].N); Full(k, Book.Effects[k].Pay); }
        }

        [Test(Description = "no hidden help: whoever is far behind draws one card like anybody else")]
        public void No_hidden_help()
        {
            var d = Start(); d.Foe.Life = 1000; d.Finish(); Assert.That(d.Me.Hand.Count, Is.EqualTo(1));
        }

        [Test(Description = "nothing happens after the end")]
        public void Nothing_after_the_end()
        {
            foreach (var (a, b) in new (string, string)[] { (null, "Candy"), ("Candy", null) })
            {
                var d = Styled(a, b); d.Me.Field[0] = Mon("boss"); d.Foe.Field[0] = Mon("small", plus: 1100); d.Me.Field[0].Plus = 100; d.Foe.Life = 100;
                Assert.That(d.Attack(0, 0).Last().E, Is.EqualTo("win"));
            }
        }

        [Test(Description = "a face-down monster that goes back is marked as unknown")]
        public void Face_down_goes_back_unknown()
        {
            var e = Sign("Sports"); e.D.Me.Field[0] = Mon("small", hidden: true, pos: "def"); Assert.That(e.Play(0).First(x => x.E == "destroy").Hidden, Is.True);
        }

        // ---- the computer

        [Test(Description = "the rival takes a win that lies on the table")]
        public void Rival_takes_the_win()
        {
            int? Run(Duel x) { for (var f = Mind.Think(x); f != null && x.Winner == null; f = Mind.Think(x)) f(); return x.Winner; }
            var d = Start(); d.Me.Field[0] = Mon("small"); d.Me.Field[1] = Mon("small"); d.Me.Hand = Pile(InHand("boss")); d.Foe.Life = 3500; Assert.That(Run(d), Is.EqualTo(0), "does not give up both attackers for a bigger one");
            d = Start(); d.Me.Field[0] = Mon("mid"); d.Foe.Field[0] = Mon("wall"); d.Foe.Field[1] = Mon("small"); d.Foe.Life = 1500; Assert.That(Run(d), Is.EqualTo(0), "strikes the weak one when that ends the duel");
        }

        [Test(Description = "the rival wastes nothing plain to see")]
        public void Rival_wastes_nothing()
        {
            var d = Styled("Magician"); d.Me.Field = Five(() => Mon("wall", pos: "def")); d.Me.Hushed = true; d.Me.Back[4] = null; d.Me.Ground = Spell("field"); d.Me.Hand = Pile(Spell("field"));
            Assert.That(Mind.Think(d), Is.Null, "no second field where there is no room for ink");
            d = Start(); d.Me.Field[0] = Mon("mid", pos: "def"); d.Me.Hushed = true; Assert.That(Mind.Think(d), Is.Null, "stays in defence while it cannot attack");
            var low = cards.Append(Fact("thin", 4, 1800, 900)).ToList(); d = Open(low, Deck.Build(cards, null), Deck.Build(cards, null), 1); d.Begin(); d.Turn = 3; d.Me.Hand = Pile(InHand("thin")); d.Foe.Field[0] = Mon("mid");
            Mind.Think(d)(); Assert.That(d.Me.Field.First(m => m != null).Hidden, Is.True, "sets a weak one instead of offering it");
        }

        // ---- the decks of the second set

        [Test(Description = "Trooper: one is given up, the two strongest open rivals fall")]
        public void Trooper_sign()
        {
            var s = Sign("Trooper"); var d = s.D; d.Me.Field[1] = Mon("small"); d.Foe.Field[4] = Mon("boss", hidden: true, pos: "def"); Assert.That(d.CanPlay(s.C), Is.False);
            d.Foe.Field[0] = Mon("small"); d.Foe.Field[1] = Mon("mid", pos: "def"); d.Foe.Field[3] = Mon("boss");
            Refused(() => s.Play()); Refused(() => s.Play(0));
            Assert.That(Each(s.Play(1).Skip(1), e => $"{e.E} {e.P} {e.Z} {e.Why}"), Is.EqualTo(new[] { "destroy 0 1 tribute", "destroy 1 3 spell", "destroy 1 1 spell" }));
            Assert.That(Row(d.Foe), Is.EqualTo(new[] { "small", "-", "-", "-", "boss" }));
        }

        [Test(Description = "Bird: the storm throws all open rivals into defence, and nobody attacks in the next turn")]
        public void Bird_sign()
        {
            var s = Sign("Bird"); var d = s.D; Assert.That(d.CanPlay(s.C), Is.False);
            d.Foe.Field[0] = Mon("small"); d.Foe.Field[1] = Mon("mid", pos: "def"); d.Foe.Field[2] = Mon("boss"); d.Foe.Field[3] = Mon("wall", hidden: true, pos: "def");
            var ev = s.Play(); Assert.That(Each(ev.Skip(1), e => $"{e.E} {e.P} {e.Z}"), Is.EqualTo(new[] { "position 1 0", "position 1 2", "hush 1 " }));
            Assert.That(d.Foe.Field.All(m => m == null || m.Pos == "def"), Is.True); Assert.That(d.CanPlay(Spell("sign")), Is.False, "not twice for the same turn");
            d.Finish(); d.TurnTo(2); Assert.That(d.CanAttack(2), Is.False); Round(d); Assert.That(d.CanAttack(2), Is.True);
        }

        [Test(Description = "Starship: behind the shields nobody falls until its next turn begins, but life is lost, and what goes back goes back")]
        public void Starship_sign()
        {
            var s = Sign("Starship"); var d = s.D; d.Me.Field[0] = Mon("small"); d.Me.Field[1] = Mon("wall", pos: "def"); s.Play(); Assert.That(d.CanPlay(Spell("sign")), Is.False); Assert.That(s.C, Is.Not.Null);
            d.Foe.Back[0] = Spell("mirror"); d.Foe.Field[0] = Mon("mid"); var ev = d.Attack(0, 0); Assert.That(Kinds(ev), Is.EqualTo(new[] { "snare", "style", "battle", "style", "life" })); Assert.That(ev[1].Kind, Is.EqualTo("sign"));
            Assert.That(d.Me.Field[0], Is.Not.Null); Assert.That(d.Me.Life, Is.EqualTo(7400)); Assert.That(d.Foe.Field[0], Is.Not.Null);
            d.Finish(); d.Me.Hand = Pile(Spell("smite"), Spell("sign")); d.Me.Style = "Fish"; d.Attack(0, 1); d.Play(d.Me.Hand[0].Id, null, 1); Assert.That(d.Foe.Field[0] != null && d.Foe.Field[1] != null, Is.True);
            d.Play(d.Me.Hand[0].Id, null, 0); Assert.That(d.Foe.Field[0], Is.Null, "back to the hand is not destroyed"); Assert.That(d.Foe.Hand.Count, Is.EqualTo(1));
            d.Finish(); d.Me.Life = 8000; d.Foe.Field[0] = Mon("boss"); d.Finish(); d.Attack(0, 1); Assert.That(d.Foe.Field[1], Is.Null, "the shields are down again");
            s = Sign("Starship"); d = s.D; s.Play(); var a = InHand("small"); d.Me.Hand = Pile(a); d.Foe.Back[0] = Spell("pit"); d.Summon(a.Id); Assert.That(d.Me.Field[2], Is.Not.Null);
            s = Sign("Norse"); d = s.D; d.Foe.Shield = true; foreach (int z in new[] { 0, 1 }) { d.Me.Field[z] = Mon("small"); d.Foe.Field[z] = Mon("small"); }
            Assert.That(Each(s.Play().Skip(1), e => $"{e.E} {e.P}"), Is.EqualTo(new[] { "style 1", "destroy 0", "destroy 0" }), "said once");
        }

        [Test(Description = "Puppy: a small one that is summoned brings the weakest small one along, a big or a set one nobody")]
        public void Puppy_brings_a_friend()
        {
            Card a = InHand("small"), b = InHand("small"), c = InHand("mid"); var d = Styled("Puppy"); d.Me.Hand = Pile(a, b, c); d.Me.Deck.Add(InHand("wall")); int n = d.Me.Deck.Count;
            Assert.That(Kinds(d.Summon(a.Id)), Is.EqualTo(new[] { "summon", "style", "rise" }));
            Assert.That(Each(d.Me.Field, m => m == null ? "-" : $"{m.Slug} {m.Pos} {m.Hidden}"), Is.EqualTo(new[] { "-", "wall def False", "small atk False", "-", "-" })); Assert.That(d.Me.Deck.Count, Is.EqualTo(n - 1)); Assert.That(d.CanTurn(1), Is.False);
            Round(d); d.Summon(b.Id, hidden: true); Assert.That(Stand(d.Me), Is.EqualTo(3)); Round(d); d.Summon(c.Id, tributes: Zones(1)); Assert.That(Stand(d.Me), Is.EqualTo(3));
            var x = InHand("small"); var e = Styled("Puppy"); e.Me.Hand = Pile(x); e.Foe.Back[0] = Spell("pit"); e.Summon(x.Id); Assert.That(e.Me.Field.All(m => m == null), Is.True, "whoever is caught calls nobody");
        }

        [Test(Description = "Puppy: a card for each monster, not more than the text says")]
        public void Puppy_sign()
        {
            var s = Sign("Puppy"); var d = s.D; Assert.That(d.CanPlay(s.C), Is.False); d.Me.Field[0] = Mon("small"); s.Play(); Assert.That(d.Me.Hand.Count, Is.EqualTo(1));
            d.Me.Field = Five(() => Mon("small")); var c = Spell("sign"); d.Me.Hand = Pile(c); d.Play(c.Id); Assert.That(d.Me.Hand.Count, Is.EqualTo(s.N));
        }

        [Test(Description = "Egypt: the scale takes the strongest open one of each side, and life from a side without one")]
        public void Egypt_sign()
        {
            var s = Sign("Egypt"); var d = s.D; d.Foe.Field[0] = Mon("boss", hidden: true, pos: "def"); Assert.That(d.CanPlay(s.C), Is.False);
            d.Me.Field[0] = Mon("small"); d.Me.Field[1] = Mon("mid"); d.Foe.Field[2] = Mon("boss"); d.Foe.Field[3] = Mon("small"); s.Play();
            Assert.That(d.Me.Field[1], Is.Null); Assert.That(d.Foe.Field[2], Is.Null); Assert.That(d.Me.Field[0] != null && d.Foe.Field[0] != null && d.Foe.Field[3] != null, Is.True); Assert.That(d.Me.Life + d.Foe.Life, Is.EqualTo(16000));
            s = Sign("Egypt"); d = s.D; d.Foe.Field[2] = Mon("boss"); d.Me.Life = s.N; Assert.That(d.CanPlay(s.C), Is.False, "nobody dies of the price");
            d.Me.Life = s.N + 100; s.Play(); Assert.That(d.Foe.Field[2], Is.Null); Assert.That(d.Me.Life, Is.EqualTo(100));
            s = Sign("Egypt"); d = s.D; d.Me.Field[2] = Mon("small"); d.Foe.Life = s.N; s.Play(); Assert.That(d.Winner, Is.EqualTo(0));
        }

        [Test(Description = "Norse: the winter takes everybody, on both sides")]
        public void Norse_sign()
        {
            var s = Sign("Norse"); var d = s.D; Assert.That(d.CanPlay(s.C), Is.False); d.Me.Field[0] = Mon("small"); d.Foe.Field[1] = Mon("boss"); d.Foe.Field[3] = Mon("wall", hidden: true, pos: "def");
            Assert.That(Each(s.Play().Skip(1), e => $"{e.P} {e.Z} {e.Why}"), Is.EqualTo(new[] { "1 1 spell", "1 3 spell", "0 0 spell" }));
            Assert.That(d.Side.All(x => x.Field.All(m => m == null) && x.Grave.Any(c => c.Type == "monster")), Is.True);
        }

        [Test(Description = "Puppet: a rival monster strikes the strongest other one of its side, and the life is lost there")]
        public void Puppet_sign()
        {
            var by = new Source { P = 0, Kind = "sign" };
            var s = Sign("Puppet"); var d = s.D; d.Foe.Field[0] = Mon("small"); d.Foe.Field[2] = Mon("boss", hidden: true, pos: "def"); d.Foe.Field[0].Hidden = true; Assert.That(d.CanPlay(s.C), Is.False, "it needs one that lies open");
            d.Foe.Field[0].Hidden = false; Assert.That(d.Marks(s.C), Is.EqualTo(new[] { 0 })); d.Foe.Field[1] = Mon("mid"); d.Foe.Field[3] = Mon("wall"); Assert.That(d.Marks(s.C), Is.EqualTo(new[] { 0, 1, 3 }));
            Same(d.Do(new Move { A = "play", Id = s.C.Id, At = 0 }).Skip(1),
                new Ev("feud", 1, 0) { Target = 1, Slug = "small", Foe = "mid", Pos = "atk", Atk = 1800, Against = 2400 },
                new Ev("destroy", 1, 0) { Slug = "small", Why = "spell" },
                new Ev("life", 1) { By = -600, Now = 7400, Src = by });
            Assert.That(d.Me.Life, Is.EqualTo(8000));
            string Run(Card first, Card second, int at) { var x = Sign("Puppet"); x.D.Foe.Field[0] = first; x.D.Foe.Field[1] = second; x.D.Do(new Move { A = "play", Id = x.C.Id, At = at }); return $"{string.Join(" ", Row(x.D.Foe).Take(2))} {x.D.Foe.Life}"; }
            Assert.That(Run(Mon("mid"), Mon("small", pos: "def"), 0), Is.EqualTo("mid - 8000"), "through a defender nothing is lost");
            Assert.That(Run(Mon("small"), Mon("wall", pos: "def"), 0), Is.EqualTo("small wall 7700")); Assert.That(Run(Mon("small"), Mon("small"), 1), Is.EqualTo("- - 8000"));
            s = Sign("Puppet"); d = s.D; d.Foe.Field[1] = Mon("mid"); // alone it strikes its own player
            Same(d.Do(new Move { A = "play", Id = s.C.Id, At = 1 }).Skip(1), new Ev("feud", 1, 1) { Slug = "mid", Atk = 2400, Against = 0 }, new Ev("life", 1) { By = -2400, Now = 5600, Src = by });
            s = Sign("Puppet"); d = s.D; d.Foe.Shield = true; d.Foe.Field[0] = Mon("small"); d.Foe.Field[1] = Mon("small");
            Assert.That(d.Do(new Move { A = "play", Id = s.C.Id, At = 0 }).Count(e => e.E == "style"), Is.EqualTo(1)); Assert.That(d.Foe.Field[0] != null && d.Foe.Field[1] != null, Is.True);
        }

        [Test(Description = "Puppet: once set, the card turns an attack on the attacker’s own side")]
        public void Puppet_sign_as_an_answer()
        {
            Table Set(bool more) { var x = Styled("Fish", "Puppet"); Minds(x, Mindset.Ask, Mindset.Ask); x.Foe.Back[0] = Spell("sign"); x.Me.Field[0] = Mon("boss"); x.Foe.Field[3] = Mon("small"); if (more) x.Me.Field[1] = Mon("mid"); return x; }
            var d = Set(true); d.Attack(0, 3); Assert.That(d.Ask.May, Is.EqualTo(new[] { 0 })); var ev = d.Do(new Move { A = "answer", Z = 0, P = 1 });
            Assert.That(Each(ev, e => $"{e.E} {e.P}"), Is.EqualTo(new[] { "snare 1", "feud 0", "destroy 0", "life 0" })); Assert.That(d.Me.Life, Is.EqualTo(7500)); Assert.That(d.CanAttack(0), Is.False, "the attack is spent");
            Assert.That(d.Foe.Field[3], Is.Not.Null); Assert.That(d.Foe.Grave.Last().Kind, Is.EqualTo("sign"));
            d = Set(false); d.Attack(0, 3); Assert.That(d.Ask.May, Is.EqualTo(new[] { 0 })); ev = d.Do(new Move { A = "answer", Z = 0, P = 1 });
            Assert.That(Each(ev, e => $"{e.E} {e.P}"), Is.EqualTo(new[] { "snare 1", "feud 0", "life 0" })); Assert.That(d.Me.Life, Is.EqualTo(8000 - 2900), "one alone strikes its own player");
            Assert.That(d.Me.Field[0] != null && d.Foe.Field[3] != null, Is.True); Assert.That(d.CanAttack(0), Is.False);
            d = Styled("Fish", "Fish"); Minds(d, Mindset.Ask, Mindset.Ask); d.Foe.Back[0] = Spell("sign"); d.Me.Field[0] = Mon("boss"); d.Me.Field[1] = Mon("mid"); d.Attack(0); Assert.That(d.Ask, Is.Null, "no other deck has such a card");
        }

        [Test(Description = "Pixel is Arcade under another name")]
        public void Pixel_is_Arcade()
        {
            Assert.That(Say(Book.Styles["Pixel"]), Is.EqualTo(Say(Book.Styles["Arcade"])));
            string Run(string a) { var d = Open(cards, Deck.Build(three, a), Deck.Build(three, "Dino"), 11, a, "Dino"); d.Begin(); while (d.Winner == null) Step(d); return Sum(d); }
            Assert.That(Run("Pixel"), Is.EqualTo(Run("Arcade"))); Assert.That(Open(cards, Pile(), Pile(), 1, "Pixel").Side[0].Style, Is.EqualTo("Arcade")); Assert.That(Face("sign", "Pixel").Name, Is.EqualTo("Insert Coin"));
        }

        [Test(Description = "the computer plays the new decks with sense")]
        public void Computer_plays_the_new_decks()
        {
            void Run(Duel x) { Minds(x, Mindset.Computer, Mindset.Computer); for (int i = 0; i < 20 && x.Winner == null && x.Player == 0; i++) Step(x); }
            bool Plays(string way, Action<Table> set) { var s = Sign(way, set); Run(s.D); return !s.D.Side[0].Hand.Contains(s.C); }
            var d = Styled("Undead"); d.Me.Ground = Spell("field"); d.Me.Hand = Pile(Spell("field")); Assert.That(Mind.Think(d), Is.Null);
            Assert.That(d.Side[1].Field[0], Is.Null);
            Assert.That(Plays("Norse", x => { x.Foe.Field[0] = Mon("boss"); x.Foe.Field[1] = Mon("mid"); x.Me.Field[0] = Mon("small"); }), Is.True);
            Assert.That(Plays("Norse", x => { x.Foe.Field[0] = Mon("small"); x.Me.Field[0] = Mon("boss"); x.Me.Field[1] = Mon("small"); }), Is.False);
            Assert.That(Plays("Egypt", x => { x.Foe.Field[0] = Mon("boss"); x.Me.Field[0] = Mon("small"); }), Is.True);
            Assert.That(Plays("Egypt", x => { x.Foe.Field[0] = Mon("small"); x.Me.Field[0] = Mon("boss"); }), Is.False);
            Assert.That(Plays("Trooper", x => { x.Foe.Field[0] = Mon("boss"); x.Foe.Field[1] = Mon("mid"); x.Me.Field[0] = Mon("small"); x.Me.Field[1] = Mon("mid"); }), Is.True);
            Assert.That(Plays("Trooper", x => { x.Foe.Field[0] = Mon("small"); x.Me.Field[0] = Mon("boss"); }), Is.False);
            Assert.That(Plays("Starship", x => { x.Foe.Field[0] = Mon("boss"); x.Me.Field[0] = Mon("small"); }), Is.True);
            Assert.That(Plays("Bird", x => { x.Foe.Field[0] = Mon("boss"); }), Is.False, "no storm for nobody");
            Assert.That(Plays("Puppet", x => { x.Foe.Field[0] = Mon("boss"); x.Foe.Field[1] = Mon("mid"); }), Is.True);
            d = Styled("Fish", "Puppet"); d.Foe.Back[0] = Spell("sign"); Minds(d, Mindset.Computer, Mindset.Computer); d.Me.Field[0] = Mon("boss"); d.Me.Field[1] = Mon("mid"); d.Attack(0); Assert.That(d.Me.Field[1], Is.Null); Assert.That(d.Foe.Life, Is.EqualTo(8000));
            d = Styled("Fish", "Starship"); d.Me.Style = "Sports"; d.Me.Hand = Pile(Spell("smite")); d.Foe.Shield = true; d.Foe.Field[0] = Mon("boss"); d.Foe.Field[1] = Mon("boss"); Run(d); Assert.That(d.Side[0].Hand.Count, Is.EqualTo(1), "nothing is wasted on the shields");
        }

        [Test(Description = "every deck has its cards in plain words, its colours and its place")] // the part about the log belongs to the screens
        public void Every_deck_in_plain_words()
        {
            var decks = Book.Data.Map("decks");
            foreach (var n in Styles)
            {
                foreach (var k in new[] { "way", "sign" })
                {
                    var x = Face(k, n); Assert.That(x.Text, Does.Match("^[A-Z][^\n]*\\.$"), $"{n} {k}"); Assert.That(x.Text, Does.Not.Match("undefined|NaN|ATK|DEF")); Assert.That(x.Name, Is.Not.Null.And.Not.Empty);
                }
                var look = decks.Map(n); Assert.That(look.Text("color"), Does.Match("^#[0-9a-f]{6}$")); Assert.That(look.Text("ink"), Does.Match("^#")); Assert.That(look.Text("place"), Is.Not.Null.And.Not.Empty);
            }
            Assert.That(decks.Names.OrderBy(k => k, StringComparer.Ordinal).ToArray(), Is.EqualTo(Styles.OrderBy(k => k, StringComparer.Ordinal).ToArray()));
            Assert.That(decks.Map("Pixel").Map("art").Text("sign"), Is.EqualTo("assets/spells/sign_pixel.webp")); Assert.That(decks.Map("Pixel").Text("emblem"), Is.EqualTo(decks.Map("Arcade").Text("emblem")));
        }

        // ---- one duel on two devices

        /// A small dice of its own, so that the choice of the moves does not touch the duel's.
        sealed class Dice
        {
            long roll = 1;
            public double Next() { roll = roll * 16807 % 2147483647; return roll / 2147483647.0; }
            public T Of<T>(IList<T> l) => l[(int)Math.Floor(Next() * l.Count)];
        }

        // A legal move of any kind, as plain data.
        static Move AnyMove(Duel d, Dice dice)
        {
            int[] z = { 0, 1, 2, 3, 4 }; var all = new List<Move>();
            foreach (var c in d.Me.Hand)
            {
                if (c.Type == "monster" && d.CanSummon(c)) all.Add(new Move { A = "summon", Id = c.Id, Hidden = !d.Openly(c) || dice.Next() < 0.4, Tributes = z.Where(i => d.Me.Field[i] != null).Take(d.Cost(c)).ToList() });
                if (d.CanDock(c)) all.Add(new Move { A = "dock", Id = c.Id, Z = dice.Of(d.Docks()) });
                if (d.CanSet(c)) all.Add(new Move { A = "set", Id = c.Id });
                if (c.Type == "spell" && d.CanPlay(c)) { var aims = d.Aims(c); all.Add(new Move { A = "play", Id = c.Id, Z = aims == null ? (int?)null : dice.Of(aims) }); }
            }
            foreach (int i in z)
            {
                if (d.CanTurn(i)) all.Add(new Move { A = "turn", Z = i });
                if (d.CanAttack(i)) { var t = z.Where(q => d.Foe.Field[q] != null).ToList(); all.Add(new Move { A = "attack", Z = i, T = d.Direct(i) && (t.Count == 0 || dice.Next() < 0.5) ? (int?)null : dice.Of(t) }); }
            }
            return dice.Next() < 0.25 || all.Count == 0 ? new Move { A = "finish" } : dice.Of(all);
        }

        [Test(Description = "the same seed and the same moves, sent as text, give the same duel on both sides")]
        public void Two_devices_agree()
        {
            var names = Styles; var dice = new Dice(); var turned = Enumerable.Reverse(three).ToList();
            for (int seed = 1; seed <= 60; seed++)
            {
                string one = names[seed % names.Count], two = names[(seed * 7 + 3) % names.Count];
                Table Fresh() { var d = Open(cards, Deck.Build(three, one), Deck.Build(turned, two), seed, one, two); d.Begin(); return d; }
                Table a = Fresh(), b = Fresh(); Assert.That(Sum(b), Is.EqualTo(Sum(a)));
                for (int i = 0; a.Winner == null; i++)
                {
                    Assert.That(i, Is.LessThan(3000)); var move = AnyMove(a, dice); string text = Write(move), before = Sum(a); var ev = a.Do(move);
                    Assert.That(Say(b.Do(ReadMove(text))), Is.EqualTo(Say(ev)), $"{one} against {two}, seed {seed}: {text}"); Assert.That(Sum(b), Is.EqualTo(Sum(a))); Assert.That(Sum(a), Is.Not.EqualTo(before));
                    Assert.That(Whole(a, 64), Is.True, $"{one},{two}: cards lost or doubled after {text}");
                }
            }
        }

        [Test(Description = "moves that are wrong, or come out of turn, are refused and change nothing")]
        public void Wrong_moves_are_refused()
        {
            var c = InHand("mid"); var d = Start(); d.Me.Hand = Pile(c); d.Me.Field[0] = Mon("small"); d.Foe.Field[1] = Mon("small", hidden: true, pos: "def");
            var was = Sum(d);
            Assert.Catch(() => d.Do(null)); Assert.That(Sum(d), Is.EqualTo(was));
            foreach (var m in new[] {
                new Move(), new Move { A = "destroy" }, new Move { A = "finish", P = 1 }, new Move { A = "summon", Id = c.Id },
                new Move { A = "summon", Id = c.Id, Tributes = Zones(9) }, // in the browser game a word stands where the list belongs; C# has no such move
                new Move { A = "summon", Id = c.Id, Tributes = Zones(3) }, new Move { A = "summon", Id = 1 },
                new Move { A = "attack" }, new Move { A = "attack", Z = 9 }, // in the browser game a word as the zone
                new Move { A = "attack", Z = 0 }, new Move { A = "attack", Z = 0, T = 4 }, new Move { A = "attack", Z = 2, T = 1 }, new Move { A = "turn", Z = -1 }, new Move { A = "play", Id = c.Id } })
            {
                Refused(d, m); Assert.That(Sum(d), Is.EqualTo(was), Write(m));
            }
            d.Do(new Move { A = "summon", P = 0, Id = c.Id, Tributes = Zones(0) }); Assert.That(Sum(d), Is.Not.EqualTo(was));
            d.Winner = 1; Refused(() => d.Do(new Move { A = "finish" }));
        }

        // ---- what a blow would bring

        [Test(Description = "a forecast says who falls and what it costs, and changes nothing")]
        public void Forecast()
        {
            var d = Start(); void Is_(int z, int? t, string x) { var was = Sum(d); Assert.That(Foresee(d, z, t), Is.EqualTo(x)); Assert.That(Sum(d), Is.EqualTo(was)); }
            d.Me.Field[0] = Mon("small"); d.Me.Field[2] = Mon("small"); Is_(0, null, Fate(Zones(), Zones(), 0, -1800));
            d.Foe.Field[1] = Mon("mid"); Is_(0, null, "none"); Is_(0, 1, Fate(Zones(0), Zones(), -600, 0)); Is_(1, 1, "none"); Is_(0, 3, "none");
            d.Foe.Field[3] = Mon("small"); Is_(2, 3, Fate(Zones(2), Zones(3), 0, 0)); d.Foe.Field[3] = Mon("wall"); Is_(0, 3, Fate(Zones(), Zones(3), 0, -1000));
            d.Foe.Field[3].Pos = "def"; Is_(0, 3, Fate(Zones(), Zones(), -300, 0));
            d.Foe.Field[3].Hidden = true; Is_(0, 3, "unknown"); d.Side[0].Style = "Western"; d.Me.Back[4] = Up("way"); Is_(0, 1, "unknown");
            d.Foe.Field[1] = Mon("small", pos: "def"); Is_(0, 1, Fate(Zones(), Zones(1), 0, 0)); // the coin changes nothing here
        }

        [Test(Description = "in every duel each blow does what the forecast said, unless a trap answers")]
        public void Forecast_comes_true()
        {
            var names = Styles.Where(n => Of(n, Soon).Count >= 6).ToList(); var decks = names.ToDictionary(n => n, n => Deck.Build(Of(n, Soon), n)); int known = 0, dark = 0, dear = 0, both = 0; Assert.That(names.Count, Is.GreaterThan(20));
            for (int s = 1; s <= 552; s++)
            {
                string one = names[s % names.Count], two = names[(s * 7 + 3) % names.Count]; var d = Open(Soon, decks[one], decks[two], s, one, two); Minds(d, Mindset.Computer, Mindset.Computer);
                d.Watch = (z, t, strike) =>
                {
                    var sides = new[] { d.Side[d.Player], d.Side[1 - d.Player] }; var was = Sum(d); var f = Foresee(d, z, t); bool blind = t != null && d.Foe.Field[t.Value].Hidden && !d.Foe.Field[t.Value].Known;
                    var life = sides.Select(x => x.Life).ToArray(); var had = sides.Select(x => x.Field.Select(m => m?.Id).ToArray()).ToArray(); Assert.That(Sum(d), Is.EqualTo(was), "trying it out changes nothing");
                    int player = d.Player; var ev = strike();
                    if (f == "unknown") { Assert.That(blind || d.Is(player, "Western"), Is.True, "only what nobody can know"); dark++; return ev; }
                    var gone = sides.Select((x, i) => Enumerable.Range(0, 5).Where(q => had[i][q] != null && !x.Field.Any(m => m?.Id == had[i][q]) && !(x.Sky != null && x.Sky.Any(o => o.M.Id == had[i][q]))).ToList()).ToArray(); var by = sides.Select((x, i) => x.Life - life[i]).ToArray();
                    Assert.That(f, Is.EqualTo(Fate(gone[0], gone[1], by[0], by[1])), $"{one},{two}, seed {s}: {z} against {t}"); known++; if (by[0] < 0) dear++; if (gone[0].Count > 0 && gone[1].Count > 0) both++; return ev;
                };
                d.Begin(); for (int i = 0; d.Winner == null && i < 2000; i++) Step(d);
            }
            var seen = $"known {known}, dark {dark}, dear {dear}, both {both}"; TestContext.WriteLine(seen);
            Assert.That(known > 2000 && dark > 400 && dear > 60 && both > 4, Is.True, seen);
        }

        [Test(Description = "a rival that knows fewer tricks seldom plays the others: only before it would throw them away")]
        public void Fewer_tricks()
        {
            Dictionary<string, int> Played(int k)
            {
                var seen = new Dictionary<string, int>();
                for (int s = 0; s < 12; s++)
                {
                    var d = Open(cards, Deck.Build(three, "Band"), Deck.Build(three, "Dragon"), s, "Band", "Dragon"); d.Begin();
                    for (int i = 0; d.Winner == null && i < 900; i++)
                        foreach (var e in Step(d, k)) if (e.E == "spell" && (e.FromZone ?? 0) == 0 && e.Kind != "way") seen[e.Kind] = (seen.TryGetValue(e.Kind, out int n) ? n : 0) + 1;
                }
                return seen;
            }
            Dictionary<string, int> none = Played(0), every = Played(Book.Tricks.Count);
            Assert.That(none.ContainsKey("sign"), Is.False); Assert.That(none.Values.Sum(), Is.LessThan(0.7 * every.Values.Sum()), $"{none.Values.Sum()} against {every.Values.Sum()}"); Assert.That(every.Count, Is.GreaterThan(5));
        }

        [Test(Description = "a duel that is lost stays lost, a ban lasts through the next turn, and who falls does not raise itself")]
        public void Lost_stays_lost()
        {
            var real = new List<Info> { Fact("cabinox", 3, 1000, 100, "Arcade"), Fact("shagrune", 3, 1000, 100, "Clockwork"), Fact("ossuard", 3, 1000, 1800, "Undead"), Fact("skullip", 3, 900, 300, "Undead"), Fact("tarrok", 4, 1500, 1000, "Dino"), Fact("hayabane", 4, 2000, 1000, "Shadow") };
            List<Card> Twenty() => Enumerable.Range(0, 20).Select(_ => new Card { Type = "monster", Slug = "tarrok" }).ToList();
            Table Against(string way) { var x = Open(real, Twenty(), Twenty(), 3, "Dino", way); x.Begin(); x.Turn = 3; return x; }
            var d = Against("Arcade"); d.Me.Life = 800; d.Foe.Life = 100; d.Me.Field[0] = Mon("hayabane"); d.Foe.Field[0] = Mon("cabinox", pos: "def", hidden: true); d.Attack(0, 0);
            Assert.That(d.Winner, Is.EqualTo(1)); Assert.That(d.Side[1].Life, Is.EqualTo(100), "the blow does not land any more");
            d = Against("Clockwork"); d.Me.Field[0] = Mon("hayabane"); d.Foe.Field[0] = Mon("shagrune", pos: "def", hidden: true); d.Attack(0, 0); d.Finish(); d.Finish(); Assert.That(d.CanAttack(0), Is.False, "it rests in its own next turn"); d.Finish(); d.Finish(); Assert.That(d.CanAttack(0), Is.True);
            d = Against("Undead"); d.Me.Field[0] = Mon("hayabane"); d.Foe.Field[0] = Mon("ossuard"); d.Attack(0, 0); Assert.That(d.Foe.Field.All(m => m == null), Is.True, "alone it stays down");
            d = Against("Undead"); d.Me.Field[0] = Mon("hayabane"); d.Foe.Field[0] = Mon("ossuard"); d.Foe.Grave.Add(InHand("skullip")); d.Attack(0, 0); Assert.That(Standing(d.Foe), Is.EqualTo(new[] { "skullip" }));
        }

        [Test(Description = "six to eight monsters in every deck, and no card more than three times where all six are drawn")]
        public void Deck_sizes_and_copy_limits()
        {
            foreach (var n in Styles)
            {
                var own = Of(n, Soon); if (own.Count == 0) continue; AssertRoster(own, n); int most = own.Count(c => !c.Extra && c.Role != "token") < 6 ? 6 : 3;
                foreach (var g in Deck.Build(own, n).Where(c => !c.Extra).GroupBy(c => c.Slug ?? c.Kind))
                    Assert.That(g.Count() <= most || Book.Styles[n].Make != null && own.Any(c => c.Slug == g.Key), Is.True, $"{n}: {g.Count()} times {g.Key}"); // one hero: a deck built round so few holds more of them
            }
        }

        [Test(Description = "two devices notice when a hand, a grave, a mark or a bird in the air differs")]
        public void Differences_are_noticed()
        {
            var set = new Dictionary<string, Action<Side>> {
                ["count"] = s => s.Count = 5, ["tomb"] = s => s.Tomb[2] = "mid", ["mark"] = s => s.Mark = 5, ["sky"] = s => s.Sky = new List<Flight> { new Flight { M = Mon("small", id: 9), Z = 1 } },
                ["parts"] = s => s.Field[0].Parts = Pile(new Card { Slug = "small", Id = 9 }), ["leaf"] = s => s.Field[0].Leaf = 1, ["column"] = s => s.Field[0].Column = true };
            Table At() { var x = Start(); x.Me.Field[0] = Mon("small"); x.Me.Field[0].Id = 5; return x; }
            var same = Sum(At()); Assert.That(Sum(At()), Is.EqualTo(same));
            foreach (var kv in set)
            {
                var x = At(); kv.Value(x.Me); Assert.That(Sum(x), Is.Not.EqualTo(same), kv.Key);
                var y = At(); for (int p = 0; p < 2; p++) y.Side[p] = Copy(x.Side[p]); Assert.That(Sum(y), Is.EqualTo(Sum(x)), $"{kv.Key}: a duel that was kept goes on the same");
            }
        }
    }
}
