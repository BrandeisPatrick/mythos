// game/aces.test.js in C#: the decks that live for one ace (Book.Styles[X].Ace), called by a stack, a sum or a ritual.
// What all of them have in common is tested with one row of the table for each deck; what is special about a deck stands below.
using System;
using System.Collections.Generic;
using System.Linq;
using NUnit.Framework;

namespace Mythos.Rules.Tests
{
    using static Mythos.Rules.Tests.Bench;
    using static Mythos.Rules.Tests.BenchAces;

    public sealed class AcesTests
    {
        /// What the ace of a deck costs. On: who stands on the table and pays, zone by zone; Hand: who pays from the hand; Yard: who pays out of the graveyard of side Whose; More: another one who could pay as well.
        /// Keep: they become its fuel. Fuel: so many of them, if somebody on the table has gathered parts already. Mark: how they stand there. Side: what else must be there.
        /// Stay: who pays stays on the table; Sorts: the deck itself has a word on who pays first; Flies: the call takes a turn; Lead: the first is a certain one; Quick: it strikes in the same battle.
        sealed class Price
        {
            public string[] On = new string[0], Hand = new string[0], Yard = new string[0];
            public int Whose;
            public string More;
            public bool Keep, Stay, Sorts, Flies, Lead, Quick;
            public int? Fuel;
            public Action<Card> Mark;
            public Action<Duel> Side;
            public int Count => On.Length + Hand.Length + Yard.Length;
        }

        static string[] L(params string[] slugs) => slugs;
        static Card Part(string slug, int id) => new Card { Slug = slug, Id = id };

        static readonly Dictionary<string, Price> Pay = new Dictionary<string, Price>
        {
            ["Fish"] = new Price { On = L("serrath", "malleor"), More = "rhincora", Keep = true },
            ["Candy"] = new Price { On = L("cupalier", "macarella"), More = "slicerath", Keep = true },
            ["Tech"] = new Price { On = L("coilopter"), Mark = m => m.Parts = Pile(Part("lodegar", 890)), Hand = L("medusync"), Keep = true, Fuel = 3 },
            ["Arcade"] = new Price { On = L("gelbit", "tesserax"), Hand = L("pinxel"), More = "voxalier", Keep = true },
            // the rituals
            ["Myth"] = new Price { On = L("amphorax", "trileon"), More = "strixaspis", Stay = true, Sorts = true },
            ["Norse"] = new Price { On = L("vargrim", "hrafnor"), More = "verdorm" },
            ["Magician"] = new Price { On = L("blottle", "blottle"), More = "blottle", Mark = m => m.Token = true },
            ["Egypt"] = new Price { Yard = L("selkarth", "akridos"), Whose = 0, Stay = true },
            ["Dino"] = new Price { On = L("pipraptor"), Yard = L("patty"), Whose = 1, More = "domelet" },
            ["Garden"] = new Price { On = L("girasolde"), More = "amanitor", Mark = m => m.Leaf = 1 },
            ["Puppet"] = new Price { On = L("gantodile", "springald"), More = "kernelith", Keep = true },
            ["Trooper"] = new Price { On = L("skirrow", "salvard", "arcwright"), More = "meteorn", Keep = true },
            ["Undead"] = new Price { On = L("taperling", "hushby", "taperling"), More = "hushby", Keep = true },
            ["Bird"] = new Price { On = L("tytonelle", "balaenor"), More = "pavorion", Keep = true, Flies = true },
            // the sums
            ["Racer"] = new Price { On = L("kartouche", "quartermane"), More = "endurion", Lead = true, Quick = true },
            ["Sports"] = new Price { On = L("holdfast", "quickstep"), Hand = L("kickstar"), More = "hardknock", Lead = true },
            ["Starship"] = new Price { On = L("corvantis", "bombarque"), Hand = L("hangarde"), More = "velocyne", Lead = true },
            ["Shadow"] = new Price { On = L("chochinra", "kurohane", "origamune"), More = "shizuren", Lead = true },
            ["Clockwork"] = new Price { On = L("tintamar"), More = "tintamar", Side = d => d.Me.Count = 7 },
        };
        // The rows, as the test runner asks for them. That no deck is missing here is the first test.
        static readonly string[] Decks = Pay.Keys.ToArray();
        static readonly string[] Landing = Decks.Where(n => !Pay[n].Flies).ToArray(); // the ace stands there at once
        static readonly string[] Trading = Decks.Where(n => Pay[n].More != null).ToArray(); // somebody else could pay as well

        // ---- the table of a deck

        static List<Card> DeckOf(string way) => Deck.Build(Of(way == "Arcade" ? "Pixel" : way, Soon), way);
        static bool Small(Duel d, Card c) => c.Slug != null && !Deck.IsAce(d.Info(c));

        static Table Open(string a, string b = "Dragon", int seed = 7)
        {
            var d = Bench.Open(Soon, DeckOf(a), DeckOf(b), seed, a, b);
            d.Begin(); d.Turn = 3; Asked(d);
            return d;
        }
        // The table with the whole price on it. less: so many of those who pay are missing. The spell that calls lies in the hand, if the deck has one.
        static Table Set(string way, int less = 0, bool more = false)
        {
            var q = Pay[way]; var d = Open(way); int left = q.Count - less;
            d.Ask = null; d.Me.Hand = Pile(); d.Foe.Hand = Pile(); d.Me.Field = Places(); d.Foe.Field = Places();
            for (int z = 0; z < q.On.Length; z++) if (left-- > 0) d.Me.Field[z] = Mon(q.On[z], with: q.Mark);
            foreach (var slug in q.Hand) if (left-- > 0) d.Me.Hand.Add(InHand(slug));
            foreach (var slug in q.Yard) if (left-- > 0) d.Side[q.Whose].Grave.Add(InHand(slug));
            if (more) d.Me.Field[4] = Mon(q.More, with: q.Mark);
            q.Side?.Invoke(d);
            if (!Free(Book.Styles[way].Call)) d.Me.Hand.Add(Spell("make"));
            return d;
        }
        // The move that calls the ace: with the card of the deck, or without one where none is needed.
        static Move Called(Duel d, List<int> tributes = null, List<int> ids = null) =>
            Free(Book.Styles[d.Me.Style].Call) ? ToCall(d.Me.Extra[0].Id, tributes, ids) : ToPlay(d.Me.Hand.First(c => c.Kind == "make"), @as: d.Me.Extra[0].Id, tributes: tributes, ids: ids);
        static List<Ev> Go(Duel d, List<int> tributes = null, List<int> ids = null) => d.Do(Called(d, tributes, ids));

        // ---- what all of them have in common

        [Test(Description = "every deck that lives for an ace: 32 cards, two aces beside them, no power card, one sentence, one colour")]
        public void Every_ace_deck_is_built_alike()
        {
            var living = Book.Styles.Keys.Where(n => Book.Styles[n].Ace != null && n != "Pixel").ToList();
            Assert.That(living, Is.EquivalentTo(Decks), "every one of them has its row here");
            foreach (var n in living)
            {
                var l = DeckOf(n); var main = l.Where(c => !c.Extra).ToList(); var s = Book.Styles[n]; var ace = Soon.First(x => x.Slug == s.Ace);
                Assert.That(main.Count, Is.EqualTo(32), n);
                Assert.That(Names(l.Where(x => x.Extra)), Is.EqualTo(new[] { s.Ace, s.Ace }), n);
                Assert.That(main.Any(x => x.Kind == "way" || x.Slug == s.Ace), Is.False, n);
                Assert.That(main.Count(x => x.Kind == "make"), Is.EqualTo(s.Make != null ? 3 : 0), n);
                Assert.That(s.Make != null, Is.EqualTo(!Free(s.Call)), n);
                Assert.That(s.Text.Split(' ').Length, Is.LessThanOrEqualTo(26), $"{n}: {s.Text}");
                Assert.That(Words(s.Ace).Length, Is.GreaterThan(10), n);
                foreach (var x in All.Where(y => y.Slug == s.Ace)) Assert.That(new[] { x.Level, x.Atk, x.Defense }, Is.EqualTo(new[] { ace.Level, ace.Atk, ace.Defense }), $"{n}: packed as written");
                foreach (var slug in main.Select(x => x.Slug).Where(x => x != null).Distinct()) Assert.That(Open(n).Cost(new Card { Slug = slug }, 0), Is.EqualTo(0), $"{n}: {slug}");
                for (int i = 0; i < 20; i++) foreach (var p in new[] { 0, 1 })
                {
                    var d = p == 1 ? Bench.Open(Soon, DeckOf("Dragon"), DeckOf(n), i, "Dragon", n) : Bench.Open(Soon, DeckOf(n), DeckOf("Dragon"), i, n, "Dragon"); var h = d.Side[p].Hand;
                    Assert.That(h.Count, Is.EqualTo(Rule.Hand + p * Rule.Second), n);
                    Assert.That(h.Any(x => x.Slug != null) && (s.Make == null || h.Any(x => x.Kind == "make")), Is.True, $"{n}: the first hand");
                }
            }
        }

        [Test(Description = "{deck}: a piece of the price is missing"), TestCaseSource(nameof(Decks))]
        public void A_piece_of_the_price_is_missing(string way)
        {
            var d = Set(way, less: 1); var x = d.Calls()[0];
            Assert.That(x.Ok, Is.False); Assert.That(x.Missing.Count, Is.EqualTo(1));
            Assert.That(d.Cards.ContainsKey(x.Missing[0]), Is.True, x.Missing[0]); Assert.That(d.Hails().Count, Is.EqualTo(0));
            Refused(d, Called(d), way);
        }

        [Test(Description = "{deck}: the price is there, it is paid, and the ace stands where the first one stood"), TestCaseSource(nameof(Landing))]
        public void The_price_is_paid(string way)
        {
            var q = Pay[way]; var d = Set(way); var x = d.Calls()[0]; var was = d.Me.Field.Where(c => c != null).Select(c => c.Id).ToList(); var first = x.Of.FirstOrDefault(y => y.Z != null)?.Z;
            Assert.That(x.Ok, Is.True); Assert.That(x.Of.Count, Is.EqualTo(q.Count)); Assert.That(d.Me.Summoned, Is.False);
            var ev = Go(d); int z = Ace(d); Assert.That(z, Is.GreaterThanOrEqualTo(0));
            if (first != null && !q.Stay) Assert.That(z, Is.EqualTo(first.Value));
            var m = d.Me.Field[z]; Assert.That(m.Pos, Is.EqualTo("atk")); Assert.That(m.Hidden, Is.False);
            Assert.That(ev.First(e => e.E == "summon" && e.Slug == Book.Styles[way].Ace).Fuse, Is.True);
            Assert.That(d.Me.Summoned, Is.False, "it is not the summon of the turn"); Assert.That(d.Me.Extra.Count, Is.EqualTo(1));
            if (!q.Stay) Assert.That(was.All(id => !d.Me.Field.Any(y => y != null && y.Id == id)), Is.True, "who paid is gone");
            Assert.That(m.Parts?.Count ?? 0, Is.EqualTo(q.Keep ? q.Fuel ?? q.Count : 0));
            if (q.Keep) Assert.That(d.Me.Grave.Any(c => c.Slug != null), Is.False, "fuel lies in no graveyard");
            Assert.That(d.CanAttack(z), Is.True, "called before the battle it attacks at once"); Assert.That(d.Calls()[0].Why, Is.EqualTo("one"), "never two of them");
        }

        [Test(Description = "{deck}: not in the first turn, and not while its owner may only set"), TestCaseSource(nameof(Decks))]
        public void Not_in_the_first_turn_and_not_while_barred(string way)
        {
            var d = Set(way); d.Turn = 2; Assert.That(d.Calls()[0].Why, Is.EqualTo("turn")); Refused(d, Called(d), way);
            d.Turn = 3; d.Me.Barred = true; Assert.That(d.Calls()[0].Why, Is.EqualTo("barred")); Refused(d, Called(d), way);
        }

        [Test(Description = "{deck}: called after the first attack it waits for the next turn"), TestCaseSource(nameof(Landing))]
        public void Called_in_battle_it_waits(string way)
        {
            var d = Set(way); d.Phase = "battle"; Go(d); Assert.That(d.CanAttack(Ace(d)), Is.EqualTo(Pay[way].Quick)); d.Finish();
        }

        [Test(Description = "{deck}: the ace falls: into the graveyard, and the second one waits; sent back it goes beside the deck again"), TestCaseSource(nameof(Landing))]
        public void The_ace_falls_or_is_sent_back(string way)
        {
            var d = Set(way); Go(d); int z = Ace(d), n = d.Me.Field[z].Parts?.Count ?? 0, back = d.Me.Extra.Count; d.Destroy(0, z, "effect"); d.After();
            Assert.That(d.Me.Grave.Any(c => c.Slug != null && Deck.IsAce(d.Info(c))), Is.True); Assert.That(d.Me.Extra.Count, Is.EqualTo(back));
            Assert.That(d.Me.Grave.Concat(d.Me.Field.Where(m => m != null)).Count(c => Small(d, c)), Is.GreaterThanOrEqualTo(n), "no fuel is lost");
            var e = Set(way); Go(e); e.Bounce(0, Ace(e)); e.After();
            Assert.That(e.Me.Extra.Count, Is.EqualTo(2)); Assert.That(e.Me.Hand.Any(c => c.Slug != null && Deck.IsAce(e.Info(c))), Is.False);
            Assert.That(e.Me.Extra.Any(c => c.Parts != null), Is.False);
        }

        [Test(Description = "{deck}: another one may pay, whoever has attacked goes first, and nobody else is taken"), TestCaseSource(nameof(Trading))]
        public void Another_one_may_pay(string way)
        {
            var q = Pay[way]; var d = Set(way, more: true); var x = d.Calls()[0]; d.Me.Field[4].Attacked = true;
            if (!q.Lead && !q.Sorts) Assert.That(d.Calls()[0].Of.Any(y => y.Z == 4), Is.True, "whoever has attacked goes first");
            d.Me.Field[4].Attacked = false; var g = d.Trade(x.Card, x.Of, FromTable(4)) ?? x.Of;
            Assert.That(g.Count, Is.EqualTo(q.Count)); Assert.That(g.Any(y => y.Z == 4), Is.True, "the fifth one can pay");
            Refused(d, Called(d, Zones(q.Count > 1 ? 4 : 3)), way);
            Go(d, g.Where(y => y.Z != null).Select(y => y.Z.Value).ToList(), g.Where(y => y.Id != null).Select(y => y.Id.Value).ToList());
            Assert.That(q.Stay ? d.Me.Field[4].Column : d.Me.Field[4] == null || Deck.IsAce(d.Info(d.Me.Field[4])), Is.True);
        }

        [Test(Description = "{deck}: it can fall into a trap as it comes, and the card can be stopped"), TestCaseSource(nameof(Landing))]
        public void It_can_fall_into_a_trap(string way)
        {
            var d = Set(way); d.Foe.Back[0] = Spell("pit"); Go(d); Assert.That(d.Ask?.When, Is.EqualTo("summon")); d.Do(ToAnswer(0)); Assert.That(Ace(d), Is.EqualTo(-1));
            if (Book.Styles[way].Make == null) return; // there is no card that could be stopped
            var e = Set(way); int was = Stand(e.Me); e.Foe.Back[0] = Spell("deny"); e.Foe.Hand = Pile(InHand("bun")); Go(e); e.Do(ToAnswer(0));
            Assert.That(Ace(e), Is.EqualTo(-1)); Assert.That(e.Me.Extra.Count, Is.EqualTo(2)); Assert.That(Stand(e.Me), Is.EqualTo(was), "nothing is paid");
        }

        [Test(Description = "{deck}: saved and gone on, the same duel; one from before is not taken up again"), TestCaseSource(nameof(Decks))]
        public void Saved_and_gone_on(string way)
        {
            var d = Set(way); var e = Bench.Open(Soon, Pile(), Pile(), 1, way, "Dragon");
            e.Ask = Copy(d.Ask); e.Chain = Copy(d.Chain); e.Side[0] = Copy(d.Side[0]); e.Side[1] = Copy(d.Side[1]); e.Turn = d.Turn; e.Player = d.Player; e.Phase = d.Phase; e.Winner = d.Winner; e.Ids = d.Ids; e.Studied = d.Studied; e.Rolls = d.Rolls;
            e.Minds[0] = d.Minds[0]; e.Minds[1] = d.Minds[1];
            Assert.That(Sum(e), Is.EqualTo(Sum(d))); Go(d); Go(e); Assert.That(Sum(e), Is.EqualTo(Sum(d)));
            Assert.That(Deck.Outdated(d.Me), Is.False); var old = Copy(d.Me); old.Deck.Add(Spell("way")); Assert.That(Deck.Outdated(old), Is.True);
        }

        [Test(Description = "{deck}: the computer brings its ace from both seats, and two devices see the same"), TestCaseSource(nameof(Decks))]
        public void The_computer_brings_its_ace(string way)
        {
            foreach (var p in new[] { 0, 1 })
            {
                int seen = 0;
                for (int s = 1; s <= 16; s++)
                {
                    var two = p == 1 ? new[] { "Myth", way } : new[] { way, "Myth" }; int seed = s;
                    Func<Table> make = () => { var x = Bench.Open(Soon, DeckOf(two[0]), DeckOf(two[1]), seed, two); Asked(x); x.Choice = true; x.Begin(); return x; };
                    var d = make(); var moves = new List<string>(); var sums = new List<string>(); bool came = false;
                    for (int i = 0; d.Winner == null && i < 900; i++)
                    {
                        var m = d.Ask == null ? Sent(d, Mind.Think(d)) : d.Ask.Ids != null ? ToAnswer(null, d.Ask.Ids[0]) : ToAnswer(Mind.Reply(d, d.Ask));
                        Assert.That(m, Is.Not.Null, $"seed {s}, step {i}: a step that is no move"); m.P = d.Ask != null ? d.Ask.P : d.Player;
                        moves.Add(Write(m)); d.Do(m); sums.Add(Sum(d)); came |= Ace(d, p) >= 0;
                    }
                    Assert.That(d.Winner, Is.Not.Null, $"seat {p}, seed {s}"); Assert.That(Whole(d, 32 + 2 + DeckOf("Myth").Count), Is.True, $"seat {p}, seed {s}: no card is lost or doubled");
                    var other = make(); // the second device: the same moves, and the same sum after each
                    for (int i = 0; i < moves.Count; i++) { other.Do(ReadMove(moves[i])); Assert.That(Sum(other), Is.EqualTo(sums[i]), $"seat {p}, seed {s}, step {i}: {moves[i]}"); }
                    if (came) seen++;
                }
                Assert.That(seen, Is.GreaterThanOrEqualTo(8), $"{seen} of 16 duels from seat {p}");
            }
        }

        // ---- the stacks

        [Test(Description = "Fish: once a turn the giant spits a shark out, to hunt from the next turn on; when it leaves, the others swim free")]
        public void Fish_spits_a_shark()
        {
            var d = Set("Fish"); d.Me.Field[1].Plus = 0; Go(d); int z = Ace(d); var ev = d.Do(ToPower(z)); Assert.That(Kinds(ev), Is.EqualTo(new[] { "effect", "rise" }));
            int q = Seat(d.Me, m => Small(d, m)); var shark = d.Me.Field[q]; Assert.That(shark.Slug, Is.EqualTo("serrath"), "the stronger one"); Assert.That(shark.Pos, Is.EqualTo("atk"));
            Assert.That(d.CanAttack(q), Is.False); Assert.That(d.CanAttack(z), Is.True); Assert.That(d.CanStart(z), Is.False, "once a turn"); Assert.That(d.Me.Field[z].Parts.Count, Is.EqualTo(1));
            d.Destroy(0, z, "battle"); var l = d.After(); Assert.That(Each(l, e => $"{e.E} {e.From}"), Is.EqualTo(new[] { "rise belly" })); Assert.That(d.Me.Field[l[0].Z.Value].Pos, Is.EqualTo("def"));

            var full = Set("Fish"); Go(full); for (int i = 0; i < 5; i++) full.Me.Field[i] ??= Mon("rhincora"); Assert.That(full.CanStart(Ace(full)), Is.False, "no place for it");

            var f = Set("Fish"); Go(f); f.Destroy(0, Ace(f), "effect"); f.After(); var c = Spell("revive"); f.Me.Field = Places(); f.Me.Hand = Pile(c); f.Do(ToPlay(c));
            Assert.That(f.Me.Field[Ace(f)].Parts, Is.Null, "called back from the graveyard it has nothing in its belly");
        }

        [Test(Description = "Drowning Current: only a face-up one with 2000 ATK or less")]
        public void Drowning_Current()
        {
            var d = Set("Fish"); var c = Spell("sign"); d.Me.Hand = Pile(c); d.Foe.Field[0] = Mon("patty"); d.Foe.Field[1] = Mon("ashkarion"); d.Foe.Field[2] = Mon("bun", "def", hidden: true);
            Assert.That(d.Marks(c), Is.EqualTo(new[] { 0 })); Refused(d, ToPlay(c, at: 1)); d.Do(ToPlay(c, at: 0)); Assert.That(d.Foe.Hand.Last().Slug, Is.EqualTo("patty"));
        }

        [Test(Description = "Candy: each tier makes the ace stronger, one a turn from the hand and five at most; a lost battle takes only the top one")]
        public void Candy_tiers()
        {
            var d = Set("Candy"); int n = Book.Styles["Candy"].N; var l = Enumerable.Range(0, 4).Select(_ => InHand("krullor")).ToArray(); d.Me.Hand = Pile(l); Assert.That(d.Docks(), Is.Empty, "only the ace has tiers");
            Go(d); int z = Ace(d); var m = d.Me.Field[z]; Assert.That(new[] { d.Atk(0, m), d.Def(0, m) }, Is.EqualTo(new[] { 2500, 2500 }));
            d.Do(ToDock(l[0], z)); Assert.That(d.Atk(0, m), Is.EqualTo(2500 + n)); Refused(d, ToDock(l[1], z));
            foreach (var c in new[] { l[1], l[2] }) { Round(d); d.Do(ToDock(c, z)); }
            Assert.That(m.Parts.Count, Is.EqualTo(5)); Round(d); Assert.That(d.CanDock(l[3]), Is.False, "five at most");
            d.Finish(); Quiet(d); d.Me.Field[0] = Mon("clubossus", plus: 5000); d.Me.Field[1] = Mon("clubossus", plus: 5000); d.Foe.Life = 99999; d.Attack(0, z);
            Assert.That(m.Parts.Count, Is.EqualTo(4)); Assert.That(d.Atk(1, m), Is.EqualTo(1900 + 4 * n)); Assert.That(d.Foe.Grave.Last().Id, Is.EqualTo(l[2].Id));
            m.Parts = Pile(); d.Attack(1, z); Assert.That(d.Foe.Field[z], Is.Null, "without tiers it falls");
        }

        [Test(Description = "Tech: once a turn a machine snaps on, without more ATK; the third makes the dragon, and he throws them off again")]
        public void Tech_snaps()
        {
            const int z = 0; var d = Set("Tech"); var l = new[] { "solenake", "medusync", "lodegar" }.Select(slug => InHand(slug)).ToArray(); d.Me.Field = Places(Mon("coilopter")); d.Me.Hand = Pile(l);
            Assert.That(d.Calls()[0].Missing.Count, Is.EqualTo(2)); d.Do(ToDock(l[0], z)); Assert.That(d.Atk(0, d.Me.Field[z]), Is.EqualTo(1700));
            Assert.That(d.Calls()[0].Missing.Count, Is.EqualTo(1), "one a turn"); Refused(d, ToDock(l[1], z));
            Card c = Spell("sign"), dead = InHand("fluxara"); d.Me.Hand.Add(c); d.Me.Grave = Pile(dead); var e = d.Do(ToPlay(c, z)); Assert.That(e.Any(x => x.Fuse), Is.True);
            Assert.That(d.Me.Field[z].Slug, Is.EqualTo("polarion"), "the salvaged one is the third"); Assert.That(d.Me.Field[z].Parts.Any(x => x.Id == dead.Id), Is.True); Assert.That(d.CanAttack(z), Is.True);
            d.Foe.Field[1] = Mon("clubossus"); d.Do(ToPower(z, 1)); Assert.That(d.Foe.Field[1], Is.Null); Assert.That(d.Me.Field[z].Parts.Count, Is.EqualTo(2)); Assert.That(d.CanAttack(z), Is.True);
            d.Me.Field[1] = Mon("coilopter", with: m => m.Parts = Pile(Part("lodegar", 891))); d.Me.Pulled = false; Assert.That(d.Docks(), Is.Empty, "no third one while the dragon stands");
            var f = Set("Tech"); f.Destroy(0, 0, "battle"); Assert.That(f.Me.Grave.Count(x => x.Slug != null), Is.EqualTo(2), "if it falls, all of it is lost");
            var g = Set("Tech"); g.Do(ToDock(g.Me.Hand[0], 0)); Assert.That(Ace(g), Is.EqualTo(0), "the third one from the hand calls it as well");
        }

        [Test(Description = "Pixel: at least two of the three stand on the table; once a turn a cube buys a second attack")]
        public void Pixel_cubes()
        {
            var d = Set("Arcade"); d.Me.Field[1] = null; d.Me.Hand.Add(InHand("rotorix")); Assert.That(d.Calls()[0].Ok, Is.False, "only one may come from the hand");
            d.Me.Field[1] = Mon("tesserax"); d.Me.Field[2] = Mon("voxalier"); Assert.That(d.Calls()[0].Of.Count(x => x.Id != null), Is.EqualTo(1));
            Go(d); int z = Ace(d); var m = d.Me.Field[z]; Assert.That(m.Parts.Count, Is.EqualTo(3));
            d.Foe.Life = 20000; d.Do(ToPower(z)); Assert.That(m.Parts.Count, Is.EqualTo(2)); Assert.That(d.Me.Grave.Count(x => x.Slug != null), Is.EqualTo(1));
            d.Attack(z); Assert.That(d.CanAttack(z), Is.True); d.Attack(z); Assert.That(d.CanAttack(z), Is.False); Assert.That(d.CanStart(z), Is.False, "once a turn");
            var c = Spell("sign"); var e = Set("Arcade"); e.Me.Hand = Pile(c); e.Phase = "battle"; var last = e.Do(ToPlay(c)).Last();
            Assert.That(last.Slug, Is.EqualTo("voxalier")); Assert.That(e.CanAttack(last.Z.Value), Is.True, "the coin brings one who may attack");
        }

        // ---- the rituals

        [Test(Description = "Myth: two statues, open or set, the best walls first, turn open to defence and stand as columns between which he rises; he needs a place of his own")]
        public void Myth_columns()
        {
            var d = Set("Myth", more: true); d.Me.Field[1].Hidden = true; d.Me.Field[1].Pos = "def"; Assert.That(Who(d.Calls()[0].Of), Is.EqualTo("z0, z1"), "the best walls");
            var ev = Go(d); int z = Ace(d); Assert.That(Kinds(ev), Is.EqualTo(new[] { "spell", "offer", "offer", "summon" })); Assert.That(d.Columns(0), Is.EqualTo(new[] { 0, 1 }));
            foreach (var q in new[] { 0, 1 })
            {
                var m = d.Me.Field[q]; Assert.That(m.Pos, Is.EqualTo("def")); Assert.That(m.Hidden, Is.False); Assert.That(d.CanAttack(q), Is.False); Assert.That(d.CanTurn(q), Is.False);
            }
            Round(d); Assert.That(d.CanTurn(0), Is.False, "as long as he stands"); Assert.That(d.CanAttack(z), Is.True);
            var e = Set("Myth"); for (int i = 0; i < 5; i++) e.Me.Field[i] ??= Mon("strixaspis", hidden: i > 3);
            Assert.That(e.Calls()[0].Why, Is.EqualTo("room")); Refused(e, Called(e)); e.Me.Field[4] = null; Go(e); Assert.That(Ace(e), Is.EqualTo(4));
        }

        [Test(Description = "Myth: while a column stands he cannot fall in battle, but life is lost, and cards still reach him; when he is gone they are statues again as their owner’s turn begins")]
        public void Myth_carried_by_columns()
        {
            var d = Set("Myth"); Go(d); int z = Ace(d); Func<List<Ev>> hit = () => { d.Me.Field[0] = Mon("clubossus", plus: 2000); return d.Attack(0, z); };
            Quiet(d); d.Finish(); int was = d.Foe.Life; var ev = hit(); Assert.That(d.Foe.Field[z], Is.Not.Null); Assert.That(d.Foe.Life, Is.LessThan(was)); Assert.That(ev.Any(x => x.E == "effect" && x.Slug == "heliantheon"), Is.True);
            d.Destroy(0, 0, "effect"); hit(); Assert.That(d.Foe.Field[z], Is.Not.Null, "one is enough");
            d.Foe.Life = 8000; d.Destroy(0, 1, "effect"); hit(); Assert.That(d.Foe.Field[z], Is.Null, "without columns he falls like anybody else");
            var e = Set("Myth"); Go(e); e.Destroy(0, Ace(e), "effect"); Assert.That(e.CanTurn(0), Is.False); Assert.That(e.Calls()[0].Missing.Count, Is.EqualTo(2), "columns do not pay again");
            Round(e); Assert.That(e.Columns(0), Is.Empty); Assert.That(e.CanTurn(0), Is.True); Assert.That(e.Calls()[0].Missing.Count, Is.EqualTo(0));
        }

        [Test(Description = "First Light: two fallen statues, the best walls first, stand again in defence")]
        public void First_Light()
        {
            var d = Set("Myth"); var c = Spell("sign"); d.Me.Hand = Pile(c); d.Me.Field = Places(); Assert.That(d.CanPlay(c), Is.False);
            d.Me.Grave = Pile(InHand("strixaspis"), InHand("heliantheon"), InHand("stylodrax"), InHand("amphorax")); d.Do(ToPlay(c));
            Assert.That(d.Me.Field.Where(m => m != null).Select(m => $"{m.Slug} {m.Pos}"), Is.EquivalentTo(new[] { "amphorax def", "stylodrax def" }));
        }

        [Test(Description = "Garden: a plant blooms when its owner’s next turn begins, open or set, and only such a one pays; the tree grows with every turn")]
        public void Garden_blooms()
        {
            var d = Set("Garden"); d.Me.Field = Places(Mon("snaptrix", "def", hidden: true)); Assert.That(d.Calls()[0].Missing.Count, Is.EqualTo(1), "just planted"); Refused(d, Called(d));
            Quiet(d); d.Finish(); Assert.That(d.Side[0].Field[0].Leaf, Is.EqualTo(0), "not in the rival’s turn"); d.Finish(); Assert.That(d.Me.Field[0].Leaf, Is.EqualTo(1));
            Assert.That(d.Atk(0, d.Me.Field[0]), Is.EqualTo(1600), "blooming makes nobody stronger"); Go(d);
            var m = d.Me.Field[0]; int n = Book.Effects["sylvagrand"].N, was = d.Atk(0, m); Assert.That(m.Slug, Is.EqualTo("sylvagrand"));
            foreach (var k in new[] { 1, 2 }) { d.Finish(); Assert.That(d.Atk(0, m), Is.EqualTo(was + (k - 1) * n)); d.Finish(); Assert.That(d.Atk(0, m), Is.EqualTo(was + k * n)); }
            Assert.That(m.Leaf, Is.EqualTo(0));
        }

        [Test(Description = "Crimson Harvest: the strongest fallen plant grows back in defence, already in bloom")]
        public void Crimson_Harvest()
        {
            var d = Set("Garden"); var c = Spell("sign"); d.Me.Field = Places(); d.Me.Hand.Insert(0, c); Assert.That(d.CanPlay(c), Is.False);
            d.Me.Grave = Pile(InHand("girasolde"), InHand("sylvagrand"), InHand("nepelikar")); d.Do(ToPlay(c)); int z = Seat(d.Me);
            Assert.That(d.Me.Field[z].Slug, Is.EqualTo("nepelikar")); Assert.That(d.Me.Field[z].Pos, Is.EqualTo("def")); Go(d); Assert.That(Ace(d), Is.EqualTo(z));
        }

        [Test(Description = "Puppet: once a turn a string is cut, and a rival monster strikes its own side; he attacks as well")]
        public void Puppet_strings()
        {
            var d = Set("Puppet"); Go(d); int z = Ace(d); d.Foe.Field[0] = Mon("clubossus"); d.Foe.Field[1] = Mon("patty"); d.Foe.Field[2] = Mon("bun", "def", hidden: true);
            Assert.That(d.Marks(d.Me.Field[z]), Is.EqualTo(new[] { 0, 1 })); Refused(d, ToPower(z, 2));
            var ev = d.Do(ToPower(z, 0)); Assert.That(Kinds(ev).Take(3), Is.EqualTo(new[] { "effect", "shed", "feud" })); Assert.That(d.Foe.Field[1], Is.Null); Assert.That(d.Foe.Field[0], Is.Not.Null);
            Assert.That(d.CanAttack(z), Is.True); Assert.That(d.CanStart(z), Is.False); Assert.That(d.Me.Grave.Count(c => c.Slug != null), Is.EqualTo(1), "the puppet falls from its string");
            Round(d); d.Foe.Field = Places(Mon("clubossus")); int life = d.Foe.Life; d.Do(ToPower(z, 0)); Assert.That(d.Foe.Life, Is.EqualTo(life - d.Cards["clubossus"].Atk), "alone it strikes its own player");
            Round(d); Assert.That(d.CanStart(z), Is.False, "no string is left");
        }

        [Test(Description = "Norse: two beasts wake the ship, with 4000 life or less one is enough; its owner pays life for each blow of its power")]
        public void Norse_wake()
        {
            var d = Set("Norse", less: 1); int n = Book.Styles["Norse"].N; Assert.That(d.Calls()[0].Missing.Count, Is.EqualTo(1)); d.Me.Life = n + 100; Assert.That(d.Calls()[0].Ok, Is.False);
            d.Me.Life = n; Assert.That(Who(d.Calls()[0].Of), Is.EqualTo("z0")); Go(d); int z = Ace(d); Assert.That(z, Is.EqualTo(0));
            d.Foe.Field[1] = Mon("patty"); Assert.That(d.Atk(0, d.Me.Field[z]), Is.EqualTo(2900), "lost life makes nobody stronger"); d.Do(ToPower(z, 1)); Assert.That(d.Foe.Field[1], Is.Null);
            Assert.That(d.Me.Life, Is.EqualTo(n - Book.Effects["drakhavn"].Pay)); Assert.That(d.CanStart(z), Is.False);
            var e = Set("Norse"); e.Me.Life = n; Assert.That(e.Calls()[0].Of.Count, Is.EqualTo(1), "never more than it costs"); Refused(e, Called(e, Zones(0, 1)));
        }

        [Test(Description = "Trooper: as long as one stands another one lands each turn, the strongest first, but not beside the tank; the tank fires them off one by one")]
        public void Trooper_lands()
        {
            var d = Open("Trooper"); Quiet(d); d.Me.Field = Places(); d.Foe.Deck = d.Foe.Deck.Select(c => new Card { Type = "spell", Kind = "mend", Id = c.Id }).ToList(); d.Foe.Hand = Pile();
            Assert.That(Round(d).Any(x => x.E == "rise"), Is.False, "nobody lands on an empty table");
            d.Me.Field[0] = Mon("salvard", "def", hidden: true); var e = Round(d).First(x => x.E == "rise");
            Assert.That(e.Slug, Is.EqualTo("meteorn")); Assert.That(e.From, Is.EqualTo("deck")); Assert.That(d.Me.Field[e.Z.Value].Pos, Is.EqualTo("def"));
            Round(d); Assert.That(Stand(d.Me), Is.EqualTo(3)); Assert.That(d.Calls()[0].Ok, Is.True); d.Do(ToCall(d.Me.Extra[0].Id)); Assert.That(Round(d).Any(x => x.E == "rise"), Is.False, "the tank is there");
            int z = Ace(d); d.Foe.Field[1] = Mon("clubossus"); d.Foe.Field[2] = Mon("bun", "def", hidden: true); Assert.That(d.Marks(d.Me.Field[z]), Is.EqualTo(new[] { 1 }));
            d.Do(ToPower(z, 1)); Assert.That(d.Foe.Field[1], Is.Null, "however strong it is"); Assert.That(d.CanAttack(z), Is.True); Assert.That(d.Me.Field[z].Parts.Count, Is.EqualTo(2));
        }

        [Test(Description = "Magician: every spell spills an ink creature as long as there is a place, only Write and the traps do not; ink alone pays, and the great book lives on it")]
        public void Magician_ink()
        {
            var d = Set("Magician", less: 1); Card mend = Spell("mend"), sign = Spell("sign"), mirror = Spell("mirror"); Func<Duel, int> ink = x => x.Me.Field.Count(m => m != null && m.Token);
            d.Me.Field[4] = Mon("snaptome"); d.Me.Hand.AddRange(Pile(mend, sign, mirror)); Assert.That(d.Calls()[0].Missing[0], Is.EqualTo("blottle"), "a comrade is no ink");
            d.Do(ToPlay(mirror)); Assert.That(ink(d), Is.EqualTo(1)); d.Do(ToPlay(mend)); Assert.That(ink(d), Is.EqualTo(2)); d.Do(ToPlay(sign)); Assert.That(ink(d), Is.EqualTo(4), "two at once");
            Assert.That(d.CanPlay(Spell("sign")), Is.False, "no room");
            int had = d.Me.Hand.Count; Go(d); int z = Ace(d); Assert.That(ink(d), Is.EqualTo(2)); Assert.That(d.Cards["blottle"].Role, Is.EqualTo("token"), "the mark must not get lost again");
            Assert.That(d.Me.Grave.Any(c => c.Slug != null), Is.False, "ink is no card"); Assert.That(d.Me.Hand.Count, Is.EqualTo(had - 1));
            d.Do(ToPower(z, tributes: Zones(d.Gives(z)[0]))); Assert.That(ink(d), Is.EqualTo(1)); Assert.That(d.Me.Hand.Count, Is.EqualTo(had)); Assert.That(d.CanStart(z), Is.False); Refused(d, ToPower(z, tributes: Zones(4)));
            var e = Set("Magician"); e.Me.Field = Places(); var s = Spell("sign"); e.Me.Hand = Pile(s); e.Do(ToPlay(s)); Assert.That(ink(e), Is.EqualTo(2), "two at once");
        }

        [Test(Description = "Undead: a teacher who is summoned brings a pupil, from the hand before the deck; only pupils pay, and she sends one home for a rival monster")]
        public void Undead_pupils()
        {
            var d = Set("Undead", less: 1); Card t = InHand("foliander"), k = InHand("hushby"); d.Me.Hand = Pile(t, k); d.Me.Field[4] = Mon("catafalco"); Assert.That(d.Calls()[0].Ok, Is.False, "a teacher does not pay");
            var ev = d.Do(ToSummon(t)); Assert.That(Kinds(ev), Is.EqualTo(new[] { "summon", "effect", "rise" })); Assert.That(ev.Last().From, Is.EqualTo("hand")); Assert.That(d.Me.Hand.Count, Is.EqualTo(0));
            Assert.That(d.Me.Field.First(m => m != null && m.Id == k.Id).Pos, Is.EqualTo("def"));
            Go(d); int z = Ace(d); Assert.That(d.Me.Field.Count(m => m != null && d.Info(m).Level == 4), Is.EqualTo(2), "the teachers stay");
            d.Foe.Field[0] = Mon("patty"); d.Foe.Field[1] = Mon("clubossus"); Assert.That(d.Marks(d.Me.Field[z]), Is.EqualTo(new[] { 0 })); d.Do(ToPower(z, 0)); Assert.That(d.Foe.Field[0], Is.Null); Assert.That(d.Me.Field[z].Parts.Count, Is.EqualTo(2));
            var e = Set("Undead", less: 3); var c = InHand("umbrisse"); e.Me.Hand = Pile(c); Assert.That(e.Do(ToSummon(c)).Last().From, Is.EqualTo("deck"));
            var f = Set("Undead", less: 3); var h = InHand("umbrisse"); f.Me.Hand = Pile(h); f.Do(ToSummon(h, hidden: true)); Assert.That(Stand(f.Me), Is.EqualTo(1), "not one that is set");
        }

        [Test(Description = "Raise the Yard: two pupils, from the graveyard before the deck")]
        public void Raise_the_Yard()
        {
            var d = Set("Undead", less: 3); Card c = Spell("sign"), dead = InHand("hushby"); d.Me.Hand = Pile(c); d.Me.Grave = Pile(InHand("catafalco"), dead); var ev = d.Do(ToPlay(c));
            Assert.That(Each(ev.Skip(1), e => e.From), Is.EqualTo(new[] { "grave", "deck" })); Assert.That(d.Me.Field.Any(m => m != null && m.Id == dead.Id), Is.True);
            Assert.That(d.Me.Field.Where(m => m != null).Select(m => m.Pos), Is.EqualTo(new[] { "def", "def" }));
        }

        [Test(Description = "Bird: two fly up together, nobody reaches them and nobody guards; as the next turn begins the condor comes down and may attack")]
        public void Bird_takes_off()
        {
            var d = Set("Bird"); Quiet(d); d.Foe.Deck = d.Foe.Deck.Select(c => new Card { Type = "spell", Kind = "mend", Id = c.Id }).ToList(); d.Phase = "battle";
            var ev = Go(d); Assert.That(Kinds(ev), Is.EqualTo(new[] { "style", "soar", "soar" })); Assert.That(Stand(d.Me), Is.EqualTo(0)); Assert.That(d.Calls()[0].Why, Is.EqualTo("one"), "one flight at a time");
            d.Finish(); d.Foe.Field[0] = null; d.Me.Field[1] = Mon("bun"); Assert.That(d.Direct(1), Is.True, "the way is free");
            var e = d.Finish().First(x => x.Air); Assert.That(e.E, Is.EqualTo("summon")); Assert.That(e.Z, Is.EqualTo(0)); Assert.That(e.Slug, Is.EqualTo("kondorath"));
            Assert.That(d.CanAttack(0), Is.True); Assert.That(d.Ask, Is.Null, "nobody can answer that"); d.Foe.Field = Places();
            d.Attack(0); Assert.That(d.CanStart(0), Is.True, "also after its attack"); var up = d.Do(ToPower(0)); Assert.That(Kinds(up), Is.EqualTo(new[] { "effect", "shed", "soar" }));
            Assert.That(d.Me.Field[0], Is.Null); Assert.That(Ace(d), Is.EqualTo(-1)); Round(d); Assert.That(Ace(d), Is.EqualTo(0)); Assert.That(d.Me.Field[0].Parts.Count, Is.EqualTo(1)); Assert.That(d.CanAttack(0), Is.True);
            var f = Set("Bird"); Quiet(f); Go(f); f.Me.Field = Five(() => Mon("pavorion")); Round(f); Assert.That(Ace(f), Is.EqualTo(-1), "no place: it waits in the air"); f.Me.Field[3] = null; Round(f); Assert.That(Ace(f), Is.EqualTo(3));
        }

        [Test(Description = "Egypt: two of the own fallen, the weakest first or whoever is chosen, go under the deck; only the pharaoh wraps what he beats, three at most")]
        public void Egypt_unseals()
        {
            var d = Set("Egypt"); Card third = InHand("papyrath"), ace = InHand("khepharon"); int deck = d.Me.Deck.Count; d.Me.Grave.AddRange(Pile(third, ace, Spell("mend")));
            var x = d.Calls()[0]; Assert.That(x.Of.Any(y => y.Id == third.Id), Is.False); var g = d.Trade(x.Card, x.Of, FromHand(third.Id)); Assert.That(g, Is.Not.Null); Assert.That(g.Any(y => y.Id == third.Id), Is.True);
            Assert.That(d.Trade(x.Card, x.Of, FromHand(ace.Id)), Is.Null, "an ace never pays");
            var ev = Go(d, ids: g.Select(y => y.Id.Value).ToList()); Assert.That(Kinds(ev), Is.EqualTo(new[] { "spell", "offer", "offer", "summon" })); Assert.That(d.Me.Deck.Count, Is.EqualTo(deck + 2));
            Assert.That(d.Me.Deck.Any(c => c.Id == third.Id), Is.True); Assert.That(d.Me.Grave.Count(c => c.Slug != null), Is.EqualTo(2));
            var full = Set("Egypt"); full.Me.Field = Five(() => Mon("selkarth")); Assert.That(full.Calls()[0].Why, Is.EqualTo("room"));

            Quiet(d); d.Foe.Life = 99999; int z = Ace(d); Func<int, bool, List<Ev>> hit = (t, token) => { d.Me.Field[z].Attacked = false; d.Foe.Field[t] = Mon("bun", token: token); return d.Attack(z, t); };
            var l = hit(1, false); Assert.That(l.Any(e => e.E == "wrap" && e.P == 1 && e.Z == 1), Is.True); Assert.That(d.Foe.Tomb[1], Is.EqualTo("bun"));
            Assert.That(d.Foe.Grave.Last().Slug, Is.EqualTo("bun"), "the card itself stays with its owner"); Assert.That(d.Vacant(1, 1), Is.False);
            Assert.That(hit(0, true).Any(e => e.E == "wrap"), Is.False, "a servant is dust");
            d.Me.Field[4] = Mon("mantepher"); d.Foe.Field[0] = Mon("bun"); Assert.That(d.Attack(4, 0).Any(e => e.E == "wrap"), Is.False, "only the pharaoh");
            hit(2, false); hit(3, false); Assert.That(hit(4, false).Any(e => e.E == "wrap"), Is.False); Assert.That(d.Foe.Tomb.Count(y => y != null), Is.EqualTo(3));
            var own = Set("Egypt"); Go(own); Quiet(own); own.Finish(); own.Me.Field[2] = Mon("patty"); own.Attack(2, Ace(own)); Assert.That(own.Me.Tomb[2], Is.EqualTo("patty"), "in defence of his own too");
        }

        [Test(Description = "Dino: a dinosaur of the table eats a fallen rival monster, no ace and no fused one, and stands there as the great one; the prey lies under its owner’s deck")]
        public void Dino_eats()
        {
            var d = Set("Dino"); Card prey = d.Foe.Grave[0], other = InHand("bun"); d.Foe.Grave = Pile(InHand("megalorn"), InHand("ashkarion"), Spell("mend")); Assert.That(d.Calls()[0].Missing.Count, Is.EqualTo(1), "nothing to eat");
            Assert.That(d.Cards[d.Calls()[0].Missing[0]].Deck, Is.EqualTo("Dragon"), "what is missing is a rival"); d.Foe.Grave.Add(prey); d.Foe.Grave.Add(other);
            Assert.That(Who(d.Calls()[0].Of), Is.EqualTo($"z0, id{other.Id}"), "the weakest first"); int n = d.Foe.Deck.Count;
            var ev = Go(d, Zones(0), Zones(prey.Id)); Assert.That(Kinds(ev), Is.EqualTo(new[] { "spell", "offer", "destroy", "summon" })); Assert.That(d.Foe.Deck.Count, Is.EqualTo(n + 1));
            Assert.That(d.Foe.Deck.Last().Id, Is.EqualTo(prey.Id)); Assert.That(Ace(d), Is.EqualTo(0)); Assert.That(d.Me.Grave.Any(c => c.Slug == "pipraptor"), Is.True);
            Quiet(d); var m = d.Me.Field[0]; int was = d.Atk(0, m); d.Foe.Field[1] = Mon("bun"); d.Attack(0, 1); Assert.That(d.Atk(0, m), Is.EqualTo(was + Book.Effects["regnath"].N));
        }

        // ---- the sums

        [Test(Description = "Racer: a three leads, a four follows, no other sum will do; the ace comes to the place of the leader and strikes in the same battle")]
        public void Racer_sum()
        {
            var d = Set("Racer"); d.Me.Field = Places(Mon("behemotor"), Mon("endurion"), Mon("driftara")); d.Foe.Life = 99999; Assert.That(d.Calls()[0].Ok, Is.True); d.Attack(0); d.Attack(2);
            Assert.That(Who(d.Calls()[0].Of), Is.EqualTo("z2, z0"), "whoever has attacked goes first"); Go(d); Assert.That(Ace(d), Is.EqualTo(2)); Assert.That(d.CanAttack(2), Is.True);
            d.Foe.Field[0] = Mon("bun", "def"); int life = d.Foe.Life; d.Attack(2, 0); Assert.That(life - d.Foe.Life, Is.EqualTo(2900 - d.Cards["bun"].Defense), "what is more than the shield is lost as life");
            Assert.That(d.Me.Grave.Count(c => c.Slug != null), Is.EqualTo(2));
            foreach (var l in new[] { L("driftara", "kartouche"), L("behemotor", "endurion", "quartermane"), L("driftara") })
            {
                var e = Set("Racer"); e.Me.Field = Places(l.Select(slug => Mon(slug)).ToArray()); Assert.That(e.Calls()[0].Missing.Count, Is.EqualTo(1), string.Join(",", l));
            }
        }

        [Test(Description = "Sports: the goalkeeper on the table and two players, one of them perhaps from the hand; as the captain comes another player runs on beside him")]
        public void Sports_line_up()
        {
            var d = Set("Sports"); d.Me.Field[0] = null; d.Me.Hand.Add(InHand("holdfast")); Assert.That(d.Calls()[0].Missing, Is.EqualTo(new[] { "holdfast" }), "he has to stand there");
            d.Me.Field[0] = Mon("holdfast"); d.Me.Field[1] = null; d.Me.Hand.Add(InHand("hardknock")); Assert.That(d.Calls()[0].Ok, Is.False, "only one from the hand"); d.Me.Field[1] = Mon("skyhook");
            Played(d); int n = d.Me.Deck.Count; var ev = Go(d); Assert.That(Ace(d), Is.EqualTo(0)); Assert.That(ev.Any(e => e.E == "effect" && e.Slug == "overtime"), Is.True);
            Assert.That(d.Me.Deck.Count, Is.EqualTo(n - 1)); Assert.That(Stand(d.Me), Is.EqualTo(2));
            for (int s = 0; s < 12; s++) foreach (var p in new[] { 0, 1 })
            {
                var other = p == 1 ? Bench.Open(Soon, DeckOf("Dragon"), DeckOf("Sports"), s, "Dragon", "Sports") : Bench.Open(Soon, DeckOf("Sports"), DeckOf("Dragon"), s, "Sports", "Dragon");
                Assert.That(other.Side[p].Hand.Any(c => c.Slug == "holdfast"), Is.True, $"in every first hand: seed {s}, seat {p}");
            }
        }

        [Test(Description = "Substitution: the goalkeeper if he is missing, else the strongest other player, ready to attack")]
        public void Substitution()
        {
            var d = Set("Sports"); Card c = Spell("sign"), e = Spell("sign"); d.Me.Hand = Pile(c, e); d.Me.Field = Places(Mon("kickstar", with: m => m.Attacked = true), Mon("hardknock", with: m => m.Attacked = true));
            d.Me.Deck = Pile(InHand("quickstep"), InHand("holdfast"), InHand("skyhook"), InHand("kickstar"));
            d.Do(ToPlay(c, 0)); Assert.That(d.Me.Field[0].Slug, Is.EqualTo("holdfast")); d.Do(ToPlay(e, 1)); Assert.That(d.Me.Field[1].Slug, Is.EqualTo("skyhook")); Assert.That(d.CanAttack(1), Is.True);
            Assert.That(Names(d.Me.Deck.Skip(d.Me.Deck.Count - 2)), Is.EqualTo(new[] { "kickstar", "hardknock" })); d.Me.Field[2] = Mon("overtime"); Assert.That(d.Aims(new Card { Kind = "sign" }), Is.EqualTo(new[] { 0, 1 }), "the captain stays");
        }

        [Test(Description = "Starship: only the scout has to stand there, the two ships may both come from the hand")]
        public void Starship_scout()
        {
            var d = Set("Starship"); d.Me.Field = Places(null, null, Mon("vigilette", "def", hidden: true)); d.Me.Hand = Pile(InHand("hangarde"), InHand("bombarque"), InHand("corvantis"));
            var x = d.Calls()[0]; Assert.That(x.Ok, Is.True); Assert.That(x.Of.Count(y => y.Id != null), Is.EqualTo(2)); Go(d); Assert.That(Ace(d), Is.EqualTo(2)); Assert.That(d.Me.Hand.Count, Is.EqualTo(1));
            var e = Set("Starship"); e.Me.Field = Places(Mon("hangarde"), Mon("bombarque")); e.Me.Hand = Pile(InHand("corvantis")); Assert.That(e.Calls()[0].Ok, Is.False, "a scout in the hand calls nobody");
        }

        [Test(Description = "Dawnkeel: once a turn her mark lies on an open rival monster; it is weaker for every monster on her side, as long as she stands")]
        public void Dawnkeel_marks()
        {
            var d = Set("Starship"); int n = Book.Effects["dawnkeel"].N; Go(d); int z = Ace(d); Card big = Mon("clubossus"), low = Mon("patty", "def");
            Func<Card, int[]> now = m => new[] { d.Atk(1, m), d.Def(1, m) }; int[] bigWas = now(big), lowWas = now(low);
            for (int i = 0; i < 5; i++) if (i != z) d.Me.Field[i] = null;
            d.Me.Field[4] = Mon("velocyne"); d.Foe.Field = Places(big, low, Mon("bun", "def", hidden: true));
            Assert.That(d.Marks(d.Me.Field[z]), Is.EqualTo(new[] { 0, 1 })); Refused(d, ToPower(z, 2)); var ev = d.Do(ToPower(z, 0)); Assert.That(Kinds(ev), Is.EqualTo(new[] { "effect", "aim" }));
            Assert.That(now(big), Is.EqualTo(bigWas.Select(x => x - 2 * n).ToArray())); Assert.That(now(low), Is.EqualTo(lowWas)); Refused(d, ToPower(z, 1)); Assert.That(d.CanAttack(z), Is.True, "beside the attack");
            d.Me.Field[4] = null; Assert.That(now(big)[0], Is.EqualTo(bigWas[0] - n), "every monster lost is a gun less");
            d.Finish(); Assert.That(d.Atk(1, big), Is.EqualTo(bigWas[0] - n), "also in the rival’s turn"); d.Finish(); Assert.That(d.Marks(d.Me.Field[z]), Is.EqualTo(new[] { 1 }));
            d.Do(ToPower(z, 1)); Assert.That(now(big), Is.EqualTo(bigWas), "there is one mark"); d.Me.Field[z].Hidden = true; Assert.That(now(low), Is.EqualTo(lowWas)); d.Me.Field[z].Hidden = false; Assert.That(now(low), Is.Not.EqualTo(lowWas));
            d.Destroy(0, z, "effect"); Assert.That(d.Me.Mark, Is.Null, "it goes out with her");

            var e = Set("Starship"); Go(e); int q = Ace(e); Played(e); e.Foe.Field = Places(Mon("patty", plus: 1000)); for (int i = 0; i < 20 && e.Player == 0 && e.Winner == null; i++) Step(e);
            Assert.That(e.Side[1].Field[0], Is.Null, "the computer marks the one that stands in the way, and beats it"); Assert.That(e.Side[0].Field[q], Is.Not.Null);
        }

        [Test(Description = "Shadow: only behind the lantern; whoever lies face-down turns over first, from left to right, each with its trick")]
        public void Shadow_parade()
        {
            Func<string, Card> down = slug => Mon(slug, "def", hidden: true); var d = Set("Shadow"); d.Me.Field = Places(Mon("kurohane"), Mon("origamune"), Mon("shizuren")); Assert.That(d.Calls()[0].Missing, Is.EqualTo(new[] { "chochinra" }));
            d.Me.Field = Places(down("sarakappa"), null, down("chochinra"), null, down("shizuren")); d.Foe.Hand = Pile(Spell("mend")); d.Foe.Field[1] = Mon("clubossus");
            int n = d.Me.Deck.Count; var ev = Go(d); Assert.That(ev.Where(e => e.Forced).Select(e => e.Z.Value), Is.EqualTo(new[] { 0, 2, 4 }));
            Assert.That(ev.Where(e => e.E == "effect").Select(e => e.Slug), Is.EqualTo(new[] { "sarakappa", "chochinra", "shizuren" })); Assert.That(Ace(d), Is.EqualTo(2), "where the lantern stood");
            Assert.That(d.Foe.Hand.Count, Is.EqualTo(0)); Assert.That(d.Me.Deck.Count, Is.EqualTo(n - 1)); Assert.That(d.Foe.Field[1].Stuck, Is.GreaterThan(0)); Assert.That(d.Me.Grave.Count(c => c.Slug != null), Is.EqualTo(3));
            var alone = Set("Shadow"); alone.Me.Field = Places(down("shizuren"), down("sarakappa")); int k = alone.Me.Deck.Count; alone.TurnTo(0); Assert.That(alone.Me.Field[1].Hidden, Is.True, "alone only its own trick"); Assert.That(alone.Me.Deck.Count, Is.EqualTo(k - 1));
            var two = Set("Shadow"); two.Me.Field = Places(Mon("chochinra"), Mon("chochinra"), Mon("kurohane")); Assert.That(two.Calls()[0].Ok, Is.True, "a second lantern may follow");
        }

        [Test(Description = "Moonless Arrival: the lantern first if none is on the table, face-down, and it may turn over at once")]
        public void Moonless_Arrival()
        {
            var d = Set("Shadow"); Card c = Spell("sign"), e = Spell("sign"); d.Me.Field = Places(); d.Me.Hand = Pile(c, e); d.Me.Deck = Pile(InHand("shizuren"), InHand("chochinra"), InHand("chochinra"), InHand("kurohane"));
            d.Do(ToPlay(c)); int z = Seat(d.Me); Assert.That(d.Me.Field[z].Slug, Is.EqualTo("chochinra")); Assert.That(d.Me.Field[z].Hidden, Is.True); Assert.That(d.CanTurn(z), Is.True);
            d.Do(ToPlay(e)); Assert.That(Folk(d.Me), Is.EquivalentTo(new[] { "chochinra", "shizuren" }));
        }

        [Test(Description = "Clockwork: once a turn a gear from the hand or the table moves the clock by its level; past twelve it runs on, and at exactly twelve he comes")]
        public void Clockwork_winds()
        {
            var d = Set("Clockwork"); Card three = InHand("tickit"), four = InHand("cuculore"), five = InHand("tintamar"); d.Me.Field = Places(Mon("clepsamir")); d.Me.Hand = Pile(three, four, five); d.Me.Count = 0;
            Assert.That(d.Calls()[0].Missing.Count, Is.EqualTo(3)); Assert.That(new[] { Winds(d, id: three.Id), Winds(d, id: four.Id), Winds(d, id: five.Id), Winds(d, z: 0), Winds(d, z: 1) }, Is.EqualTo(new int?[] { 3, 4, 5, 4, null }));
            var ev = d.Do(ToWind(id: three.Id)); Assert.That(Kinds(ev), Is.EqualTo(new[] { "drop", "count" })); Assert.That(d.Me.Count, Is.EqualTo(3)); Assert.That(d.Me.Grave.Last().Slug, Is.EqualTo("tickit"));
            Assert.That(d.Me.Summoned, Is.False); Refused(d, ToWind(id: four.Id)); Refused(d, ToWind(z: 0)); Action next = () => { Round(d); d.Ask = null; };
            next(); d.Do(ToWind(z: 0)); Assert.That(d.Me.Count, Is.EqualTo(7)); Assert.That(d.Me.Field[0], Is.Null);
            next(); d.Me.Field = Places(); d.Foe.Field = Places(Mon("clubossus"), Mon("bun", "def", hidden: true)); Assert.That(Who(d.Calls()[0].Of), Is.EqualTo($"id{five.Id}"));
            var end = d.Do(ToWind(id: five.Id)); Assert.That(Ace(d), Is.GreaterThanOrEqualTo(0)); Assert.That(d.Me.Count, Is.EqualTo(0)); Assert.That(end.Any(e => e.E == "bell"), Is.True);
            Assert.That(d.Foe.Field[0], Is.Null); Assert.That(d.Foe.Field[1], Is.Not.Null, "what lies face-down hears nothing"); next(); d.Me.Hand = Pile(InHand("tickit")); Assert.That(Winds(d, id: d.Me.Hand[0].Id), Is.Null, "not while he stands");

            var past = Set("Clockwork"); var gear = InHand("cuculore"); past.Me.Count = 10; past.Me.Hand = Pile(gear); Assert.That(past.Calls()[0].Missing.Count, Is.EqualTo(3)); past.Do(ToWind(id: gear.Id)); Assert.That(past.Me.Count, Is.EqualTo(2), "ten and four is two");
            var full = Set("Clockwork"); var last = InHand("tintamar"); full.Me.Field = Five(() => Mon("tickit")); full.Me.Hand = Pile(last); Assert.That(Winds(full, id: last.Id), Is.Null, "no place for him"); full.Me.Barred = true; Assert.That(Winds(full, z: 0), Is.Null);
        }

        // A hand gear costs less than a fresh field gear, but cannot make a place for the ace.
        static Table AtSeven(int p = 0, bool attacked = false)
        {
            var d = p == 1 ? Open("Fish", "Clockwork") : Open("Clockwork", "Fish"); d.Player = p; d.Turn = 5 + p; d.Ask = null; d.Phase = attacked ? "battle" : "main";
            d.Me.Count = 7; d.Me.Pulled = false; d.Me.Hand = Pile(InHand("tintamar"), InHand("tickit"));
            d.Me.Field = Places(Mon("tintamar", with: m => m.Attacked = attacked), Mon("tickit"), Mon("cuculore"), Mon("clepsamir"), Mon("tickit"));
            return d;
        }

        [Test(Description = "Clockwork chooses a gear that frees a zone at twelve, on either seat, before and after an attack")]
        public void Clockwork_frees_a_zone([Values(0, 1)] int p, [Values(false, true)] bool attacked)
        {
            var d = AtSeven(p, attacked); int paid = d.Me.Field[0].Id; var spare = d.Me.Hand[0]; var x = d.Calls()[0];
            Assert.That(d.Free(p), Is.Null); Assert.That(x.Ok, Is.True); Assert.That(Who(x.Of), Is.EqualTo("z0")); Assert.That(Say(d.Hails()), Is.EqualTo(Say(new List<Recipe> { x })));
            Assert.That(Winds(d, z: 0), Is.EqualTo(12)); Assert.That(Winds(d, id: spare.Id), Is.Null);
            var blocked = d.Recipe(x.Card, null, p, Given(FromHand(spare.Id))); Assert.That(blocked.Why, Is.EqualTo("room")); Assert.That(blocked.Ok, Is.False); Assert.That(Who(blocked.Of), Is.EqualTo($"id{spare.Id}"));
            Assert.That(d.Trade(x.Card, x.Of, FromHand(spare.Id)), Is.Null); Refused(d, ToCall(x.Card.Id, ids: Zones(spare.Id), p: p));
            var ev = d.Do(ToCall(x.Card.Id, Zones(0), new List<int>(), p)); Assert.That(ev.Where(e => e.E == "count").Select(e => e.Now), Is.EqualTo(new int?[] { 12, 0 }));
            Assert.That(Ace(d, p), Is.EqualTo(0)); Assert.That(d.Me.Field[0].Id, Is.EqualTo(x.Card.Id)); Assert.That(d.Me.Grave.Last().Id, Is.EqualTo(paid));
            Assert.That(d.Me.Hand[0].Id, Is.EqualTo(spare.Id)); Assert.That(d.Me.Pulled, Is.True);
        }

        [Test(Description = "Clockwork counts a tomb as occupied, allows another matching gear and keeps the real room lock")]
        public void Clockwork_and_a_tomb()
        {
            var d = AtSeven(); int id = d.Me.Hand[0].Id; d.Me.Field[4] = null; d.Me.Tomb[4] = "tickit";
            Assert.That(d.Free(0), Is.Null); var x = d.Hails()[0]; Assert.That(Who(x.Of), Is.EqualTo("z0"));
            d.Me.Field[3] = Mon("tintamar"); Assert.That(Who(d.Trade(x.Card, x.Of, FromTable(3))), Is.EqualTo("z3"));
            d.Me.Field[0] = Mon("tickit"); d.Me.Field[3] = Mon("clepsamir");
            Assert.That(d.Hails(), Is.Empty); Assert.That(d.Calls()[0].Why, Is.EqualTo("room")); Assert.That(Who(d.Calls()[0].Of), Is.EqualTo($"id{id}"));
            Refused(d, ToCall(x.Card.Id));
        }

        [Test(Description = "Clockwork still prefers a spent gear, then a hand gear when there is room")]
        public void Clockwork_prefers_a_spent_gear([Values(false, true)] bool attacked)
        {
            var d = AtSeven(0, attacked); int id = d.Me.Hand[0].Id; d.Me.Field[4] = null;
            var x = d.Hails()[0]; Payer field = FromTable(0), hand = FromHand(id); string z = "z0", i = $"id{id}";
            Assert.That(Who(x.Of), Is.EqualTo(attacked ? z : i));
            Assert.That(Who(d.Trade(x.Card, x.Of, attacked ? hand : field)), Is.EqualTo(attacked ? i : z));
            Assert.That(d.Trade(x.Card, x.Of, FromHand(d.Me.Hand[1].Id)), Is.Null);
            d.Do(ToCall(x.Card.Id)); Assert.That(Ace(d), Is.EqualTo(attacked ? 0 : 4));
            Assert.That(d.Me.Hand.Any(c => c.Id == id), Is.EqualTo(attacked));
        }

        // ---- putting a duel away, and looking ahead

        [Test(Description = "a duel of today that was put away comes back as it was, for every deck")]
        public void Renewed_a_duel_of_today_stays_as_it_was()
        {
            foreach (var style in All.Select(c => c.Deck).Distinct())
            {
                var foe = style == "Fish" ? "Dragon" : "Fish"; var d = Bench.Open(All, Deck.Build(Of(style), style), Deck.Build(Of(foe), foe), 3, style, foe); var was = Say(d.Side);
                Deck.Renew(d); Assert.That(Say(d.Side), Is.EqualTo(was), style);
            }
        }

        // The ace of this deck against such a monster in zone 1; its zone, and the ATK it attacks with.
        static Table Facing(string way, Card foe, out int z, out int atk)
        {
            var d = Set(way); Go(d); Quiet(d); z = Ace(d); d.Foe.Field = Places(null, foe); atk = d.Strike(0, d.Me.Field[z]); return d;
        }

        [Test(Description = "a blow is told beforehand also where an ace has its own way of falling")]
        public void Forecast_of_an_ace()
        {
            var d = Facing("Myth", Mon("clubossus", plus: 4000), out int z, out int atk); var f = d.Forecast(z, 1);
            Assert.That(f.Mine, Is.Empty, "columns carry him: he stays"); Assert.That(f.Theirs, Is.Empty); Assert.That(f.Foe, Is.EqualTo(0)); Assert.That(f.Me, Is.EqualTo(atk - d.Atk(1, d.Foe.Field[1])));
            d.Destroy(0, d.Columns(0)[0], "effect"); d.Destroy(0, d.Columns(0)[0], "effect"); Assert.That(d.Forecast(z, 1).Mine, Is.EqualTo(new[] { z }), "without them he falls");

            d = Facing("Candy", Mon("clubossus", plus: 6000), out z, out atk); Assert.That(d.Forecast(z, 1).Mine, Is.Empty, "the top tier takes the blow"); d.Me.Field[z].Parts = Pile(); Assert.That(d.Forecast(z, 1).Mine, Is.EqualTo(new[] { z }));

            d = Facing("Fish", Mon("clubossus", plus: 4000), out z, out atk); Assert.That(d.Forecast(z, 1).Mine, Is.EqualTo(new[] { z }), "its sharks swim free, it is gone all the same");

            d = Facing("Arcade", Mon("pipraptor"), out z, out atk); var one = Say(d.Forecast(z, 1)); d.Do(ToPower(z)); Assert.That(Say(d.Forecast(z, 1)), Is.EqualTo(one), "who may strike twice is told one blow");
            d.Do(ToAttack(z, 1)); Assert.That(d.CanAttack(z), Is.True); f = d.Forecast(z, null);
            Assert.That(f.Unknown, Is.False); Assert.That(f.Mine, Is.Empty, "and then the next"); Assert.That(f.Theirs, Is.Empty); Assert.That(f.Me, Is.EqualTo(0)); Assert.That(f.Foe, Is.EqualTo(-d.Strike(0, d.Me.Field[z])));
        }
    }
}
