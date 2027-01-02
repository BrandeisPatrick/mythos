// The duel itself: early-style rules, no screen code. Every action returns a list of events for the screen to show. The class Duel of game/rules.js, in several files:
// Duel.cs the state, the numbers of a monster and moves as plain data; Duel.Turn.cs a turn from its start to its end; Duel.Cards.cs cards and life;
// Duel.Play.cs summoning, spells and powers; Duel.Call.cs the great ones; Duel.Answer.cs set cards that answer; Duel.Battle.cs attacks.
using System;
using System.Collections.Generic;
using System.Linq;

namespace Mythos.Rules
{
    /// How one side answers: not at all by itself (then the first trap that fits goes off), a person who is asked, or a function that decides at once.
    public sealed class Mindset
    {
        public static readonly Mindset None = new Mindset(null), Ask = new Mindset(null), Computer = new Mindset((d, q) => Mind.Reply(d, q));

        /// Gives the zone of the set card that is opened, or null.
        public readonly Func<Duel, Ask, int?> Reply;

        Mindset(Func<Duel, Ask, int?> reply)
        {
            Reply = reply;
        }

        public static Mindset Of(Func<Duel, Ask, int?> reply) => new Mindset(reply);
    }

    public partial class Duel
    {
        /// The monsters of this duel by their slugs. For their order see Known().
        public Dictionary<string, Monster> Cards;
        List<string> order;

        public Side[] Side;
        public int Turn, Player;
        public string Phase = "main";       // "main" or "battle"
        public int? Winner;
        public int First;                   // the side that was dealt first and began; 1 on the screen of whoever goes second against a friend
        public Chain Chain;
        public Ask Ask;
        public Mindset[] Minds = { Mindset.None, Mindset.None };
        public bool Choice;                 // set by a screen that can show Ask with When "pick" or "draft"
        public bool Studied;
        public int Ids;                     // the last number given to a card
        public int Rolls;                   // how often chance was asked
        public Func<double> Rnd;

        /// For Twin(): nothing is dealt.
        Duel() { }

        /// styles: the names of both decks. Without a seed the clock gives one. first: who is dealt first and begins. Two devices that seat the same duel
        /// the other way round (the decks swapped, first swapped) get the same cards, numbers and throws.
        public Duel(List<Monster> cards, List<Card> deckA, List<Card> deckB, long? seed = null, string[] styles = null, int first = 0)
        {
            First = Player = first;
            Cards = new Dictionary<string, Monster>();
            order = new List<string>();
            foreach (var c in cards)
            {
                if (!Cards.ContainsKey(c.Slug)) order.Add(c.Slug);
                Cards[c.Slug] = Deck.Knit(c, cards);
            }
            var chance = new Chance(seed ?? DateTimeOffset.UtcNow.ToUnixTimeMilliseconds());
            Rnd = () =>
            {
                Rolls++;
                return chance.Next();
            };
            Side = new Side[2];
            var decks = new[] { deckA, deckB };
            foreach (int i in Seats)
            {
                string style = styles != null && i < styles.Length ? styles[i] : null;
                if (style != null && Book.Like.TryGetValue(style, out string other)) style = other;
                Side[i] = new Side { Style = style, Life = Rule.Life, Field = new Card[Rule.Zones], Back = new Card[Rule.Zones], Tomb = new string[Rule.Zones] };
                Side[i].Deck = Shuffle(Numbered(decks[i].Where(c => !c.Extra)));
                Side[i].Extra = Numbered(decks[i].Where(c => c.Extra)); // fused monsters: open to their owner, never drawn
            }
            foreach (int i in Seats) FirstHand(Side[i], i);
        }

        /// Both sides, whoever began first. Anything that goes through both of them and leaves a trace goes in this order.
        int[] Seats => seats[First];
        static readonly int[][] seats = { new[] { 0, 1 }, new[] { 1, 0 } };

        /// Copies of these cards, each with a number of its own.
        List<Card> Numbered(IEnumerable<Card> cards)
        {
            var l = new List<Card>();
            foreach (var c in cards)
            {
                var card = c.Clone();
                card.Id = ++Ids;
                l.Add(card);
            }
            return l;
        }

        /// The opening hand always holds the deck's own spell; for both players alike a monster that can be summoned at once; and the card that calls the great ones.
        void FirstHand(Side p, int i)
        {
            string first = Book.StyleOf(p.Style)?.First;
            bool star = first != null && p.Deck.Any(c => c.Slug == first);
            var want = new Predicate<Card>[]
            {
                c => c.Kind == "way",
                c => c.Type == "monster" && Tier(c) == 0 && (!star || c.Slug == first),
                c => c.Kind == "make"
            };
            for (int k = 0; k < want.Length; k++)
            {
                var at = want.Select(f => p.Deck.FindIndex(f)).ToList();
                if (at[k] < Rule.Hand) continue;
                int j = new[] { 4, 0, 1, 2, 3 }.First(x => !at.Contains(x));
                var card = p.Deck[at[k]];
                p.Deck[at[k]] = p.Deck[j];
                p.Deck[j] = card;
            }
            p.Hand = Lists.Cut(p.Deck, 0, Rule.Hand + (i != First ? Rule.Second : 0)); // whoever goes second starts with one card more
        }

        /// A copy of the duel to try things out on: nobody answers in it, and the rival's set cards are blank, because the thinker does not know them.
        public Duel Twin()
        {
            var c = new Duel
            {
                LegacySkills=LegacySkills, Cards = Cards, order = order, Turn = Turn, Player = Player, First = First, Phase = Phase, Studied = Studied, Rolls = Rolls, Ids = Ids,
                Minds = new[] { Mindset.Of((d, q) => null), Mindset.Of((d, q) => null) },
                Rnd = () => 0.9,
                Side = new Side[2]
            };
            for (int p = 0; p < 2; p++)
            {
                var s = Side[p].Clone();
                s.Deck = new List<Card>(s.Deck);
                s.Hand = new List<Card>(s.Hand);
                s.Extra = new List<Card>(s.Extra);
                s.Grave = new List<Card>(s.Grave);
                s.Field = s.Field.Select(m => m?.Clone()).ToArray();
                s.Tomb = (string[])s.Tomb.Clone();
                bool own = p == Player;
                s.Back = s.Back.Select(b => own || b == null || b.Up ? b : new Card { Type = "spell", Kind = "blank", Id = b.Id }).ToArray();
                c.Side[p] = s;
            }
            return c;
        }

        /// The same duel with the sides swapped, only to be looked at: the cards and piles are shared, and no move may be made in it.
        public Duel Mirror()
        {
            var c = new Duel
            {
                LegacySkills = LegacySkills, Cards = Cards, order = order, Turn = Turn, Player = 1 - Player, First = 1 - First, Phase = Phase, Studied = Studied, Rolls = Rolls, Ids = Ids,
                Winner = Winner == null ? (int?)null : 1 - Winner, Choice = Choice, Minds = new[] { Minds[1], Minds[0] }, Side = new[] { Side[1], Side[0] }
            };
            if (Ask != null) c.Ask = new Ask { P = 1 - Ask.P, When = Ask.When, Kind = Ask.Kind, Z = Ask.Z, T = Ask.T, May = Ask.May, Ids = Ask.Ids };
            if (Chain != null)
                c.Chain = new Chain
                {
                    When = Chain.When, Z = Chain.Z, T = Chain.T, P = Chain.P == null ? (int?)null : 1 - Chain.P, At = Chain.At, As = Chain.As, Card = Chain.Card, Given = Chain.Given,
                    FromZone = Chain.FromZone, FromHandIndex = Chain.FromHandIndex, FromHandCount = Chain.FromHandCount,
                    Links = Chain.Links.Select(x => new Link { P = 1 - x.P, Kind = x.Kind, FromZone = x.FromZone }).ToList()
                };
            return c;
        }

        /// Mixes the cards of this list.
        public List<Card> Shuffle(List<Card> a)
        {
            for (int i = a.Count - 1; i > 0; i--)
            {
                int j = (int)Math.Floor(Rnd() * (i + 1));
                var card = a[i];
                a[i] = a[j];
                a[j] = card;
            }
            return a;
        }

        // ---- who and what
        /// The side whose turn it is, and the other one.
        public Side Me => Side[Player];
        public Side Foe => Side[1 - Player];

        /// The facts about the monster on this card, or null for a spell.
        public Monster Info(Card m) => Facts(m.Slug);
        /// The facts about the monster with this name, or null.
        public Monster Facts(string slug) => Lists.Get(Cards, slug);

        /// All monsters of this duel in the order in which they were given to it; whoever a test has added comes last.
        public IEnumerable<Monster> Known()
        {
            foreach (string slug in order)
            {
                if (Cards.TryGetValue(slug, out var c)) yield return c;
            }
            foreach (var pair in Cards)
            {
                if (!order.Contains(pair.Key)) yield return pair.Value;
            }
        }

        /// What this monster can do, or null.
        public bool LegacySkills;
        public Effect EffectOf(string slug)
        {
            var effect=Book.EffectOf(slug);
            return LegacySkills && effect?.Skill!=null ? null : effect;
        }
        public Effect Fx(Card m) => EffectOf(m.Slug);
        /// Does it stand open and can do this deed? Nobody stands there: no.
        public bool Has(Card m, string deed) => m != null && !m.Hidden && Fx(m)?.Deed == deed;
        /// The deck's own spell lies open on the table: only then its power works.
        public bool On(int p) => Side[p].Back.Any(b => b != null && b.Up && b.Kind == "way");
        /// Does p play this style, with its spell on the table?
        public bool Is(int p, string style) => Side[p].Style == style && On(p);
        /// The number of p's style.
        public int N(int p) => Book.StyleOf(Side[p].Style).N;
        /// 0 small, 1 middle, 2 boss.
        public int Tier(Card x)
        {
            var c = Info(x);
            if (Book.StyleOf(c.Deck)?.Ace != null) return Deck.IsAce(c) ? 2 : 0;
            return Rule.Tributes(c.Level);
        }

        // ---- attack and defence
        /// What the field spell of a side adds.
        public int Bonus(Side side) => Math.Max(side.Home, side.Ground != null ? Book.Spells["field"].N : 0);
        int AttackTotal(int p, Card m) => Info(m).Atk + m.Plus + m.Dash + Bonus(Side[p]) + Lift(p, m) + Air(p, m) - Marked(p, m);
        /// The attack of a monster of p as it counts now.
        public int Atk(int p, Card m) => Math.Max(0,AttackTotal(p,m));
        // A mark can take the underlying total below zero. Apply equipment before the floor.
        internal int WithEquipment(int p, Card m) => Math.Max(0,AttackTotal(p,m)+Book.Spells["equip"].N);
        /// Its defence.
        public int Def(int p, Card m) => Math.Max(0, Info(m).Defense + m.Guard + Bonus(Side[p]) - Marked(p, m));
        /// The one of both that counts in its position.
        public int Power(int p, Card m) => m.Pos == "atk" ? Atk(p, m) : Def(p, m);
        /// The attack it strikes with.
        public int Strike(int p, Card m) => Atk(p, m);
        /// What the power of a deck adds to its own monsters, in zone z or where it stands. No deck has such a power just now (LIFT is empty in the browser game).
        public int Lift(int p, Card m, int? z = null) => 0;

        /// How many stand right beside this zone.
        public int Beside(int p, int z)
        {
            var f = Side[p].Field;
            if (z < 0) return 0;
            return (z > 0 && f[z - 1] != null ? 1 : 0) + (z + 1 < f.Length && f[z + 1] != null ? 1 : 0);
        }

        /// What open monsters do to the attack of the others, on both sides.
        public int Air(int p, Card m)
        {
            int n = 0;
            for (int q = 0; q < 2; q++)
            {
                foreach (var x in Side[q].Field)
                {
                    if (x == null || x == m || x.Hidden) continue;
                    var f = Fx(x);
                    if (f == null) continue;
                    if (q == p && f.Deed == "aura") n += f.N;
                    else if (q != p && f.Deed == "dread") n -= f.N;
                    else if (q == p && f.Deed == "lord" && m.Token) n += f.N;
                }
            }
            return n;
        }

        /// What the guns of the fleet take from the one the flagship has marked.
        public int Marked(int p, Card m)
        {
            var s = Side[1 - p];
            if (s.Mark != m.Id) return 0;
            var by = s.Field.FirstOrDefault(x => Has(x, "mark"));
            return by == null ? 0 : Fx(by).N * s.Field.Count(x => x != null);
        }

        /// Refuses a move.
        void Need(bool ok, string why)
        {
            if (!ok) throw new Refused(why);
        }

        // ---- the same duel on two screens: plain data in, and a short sum of the whole state to compare
        /// One move of the player whose turn it is; see game/rules.js at do() for what each kind of move holds. With P, the move is refused unless it is that player's turn.
        /// A bad move throws Refused and changes nothing. A number that is needed and missing stands for a card nobody has.
        public virtual List<Ev> Do(Move m)
        {
            if (m == null) throw new Refused("Unknown move.");
            bool Zone(int? q) => q.HasValue && q >= 0 && q < Rule.Zones;
            var tributes = m.Tributes ?? new List<int>();
            bool zones = tributes.All(q => Zone(q));
            List<Payer> Given()
            {
                Need(zones, "There is no such zone.");
                var l = new List<Payer>();
                foreach (int z in tributes) l.Add(new Payer(z, null));
                if (m.Ids != null) foreach (int id in m.Ids) l.Add(new Payer(null, id));
                return l.Count > 0 ? l : null;
            }
            int card = m.Id ?? -1;
            Need(Winner == null, "The duel is over.");
            if (m.A == "answer")
            {
                Need(Ask != null && (m.P == null || m.P == Ask.P), "There is nothing to answer.");
                return Answer(m.Z, m.Id);
            }
            Need(Ask == null, "The rival is asked first.");
            Need(m.P == null || m.P == Player, "It is not your turn.");
            switch (m.A)
            {
                case "set":
                    return m.Rear is int slot ? SetAt(card, slot) : Set(card);
                case "call":
                    return Call(m.As ?? -1, Given());
                case "summon":
                    Need(zones && (m.To == null || Zone(m.To)), "There is no such zone.");
                    return Summon(card, m.Hidden, tributes, m.To);
                case "play":
                    Need(m.Z == null || Zone(m.Z), "There is no such zone.");
                    return Play(card, m.Z, m.At, m.As, Given());
                case "power":
                    Need(Zone(m.Z) && zones, "There is no such zone.");
                    return Start(m.Z.Value, m.Id, tributes.Count > 0 ? tributes[0] : (int?)null, m.At);
                case "attack":
                    Need(Zone(m.Z) && (m.T == null || Zone(m.T)), "There is no such zone.");
                    return Attack(m.Z.Value, m.T);
                case "wind":
                    Need(m.Z == null || Zone(m.Z), "There is no such zone.");
                    return Wind(m.Z == null ? new Payer(null, m.Id) : new Payer(m.Z, null));
                case "split":
                    Need(Zone(m.Z), "There is no such zone.");
                    return Split(m.Z.Value);
                case "dock":
                    Need(Zone(m.Z), "There is no such zone.");
                    return Dock(card, m.Z.Value);
                case "turn":
                    Need(Zone(m.Z), "There is no such zone.");
                    return TurnTo(m.Z.Value);
            }
            Need(m.A == "finish", "Unknown move.");
            return Finish(m.Ids);
        }

        /// The short sum of the whole state. Two devices with this version compare it; the browser game's own check() writes another text and gives another sum.
        public string Check() => Canon.Sum(this);
    }
}
