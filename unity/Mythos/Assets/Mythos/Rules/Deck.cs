// How a deck is put together out of its monsters and spells: the free functions of game/rules.js.
using System;
using System.Collections.Generic;
using System.Linq;

namespace Mythos.Rules
{
    public static class Deck
    {
        // A deck without a style of its own, as invented monsters play it in the tests. The browser game keeps these numbers to itself (PLAIN), so they are not in the data file.
        static readonly int[] PlainMix = { 9, 3, 4 };
        static readonly string[] PlainKinds = { "field", "equip", "smite", "mend", "burn", "mirror" };
        static readonly int[] PlainCopies = { 2, 2, 1, 1, 1, 1 };

        /// Is this the one great monster its deck lives for?
        public static bool IsAce(Monster c) => c.Slug != null && Book.StyleOf(c.Deck)?.Ace == c.Slug;

        /// The same monster with what follows from the whole list: an ace waits beside the deck, and whoever is made of certain ones knows them if they all are in the list.
        public static Monster Knit(Monster c, List<Monster> list)
        {
            if (IsAce(c))
            {
                var ace = c.Clone();
                ace.Extra = true;
                return ace;
            }
            var needs = Lists.Get(Book.Needs, c.Slug);
            if (needs == null || !needs.All(slug => list.Any(x => x.Slug == slug))) return c;
            var great = c.Clone();
            great.Needs = needs;
            return great;
        }

        static Card NewMonster(string slug, bool extra = false) => new Card { Type = "monster", Slug = slug, Extra = extra };
        static Card NewSpell(string kind) => new Card { Type = "spell", Kind = kind };

        /// By level, those of one level by their slug.
        static List<Monster> ByLevel(IEnumerable<Monster> monsters) => Lists.Sorted(monsters, (a, b) => a.Level != b.Level ? a.Level - b.Level : string.CompareOrdinal(a.Slug, b.Slug));

        /// 30 cards in the mix of the deck's style and two copies of the spell that carries its power; whoever waits beside the deck comes after them, marked Extra.
        /// Every monster of a size turns up equally often. A style may be null.
        public static List<Card> Build(List<Monster> monsters, string style)
        {
            var s = Book.StyleOf(style);
            if (s?.Ace != null && monsters.Any(m => m.Slug == s.Ace)) return LineUp(monsters, s);
            int Knots(Monster m) => style == "Topology" ? Book.LoopsOf(m.Slug) : 0;
            var by = ByLevel(monsters.Where(m => !m.Extra && m.Role != "token" && Knots(m) < 4));
            var mix = s != null ? s.Mix : PlainMix.ToList();
            var tiers = new List<List<Monster>>();
            for (int t = 0; t < mix.Count; t++)
            {
                var size = by.Where(m => Rule.Tributes(m.Level) == t).ToList();
                tiers.Add(size.Count > 0 ? size : by);
            }
            // Six kinds, three of each. A deck whose fusions or pupils wait beside it has fewer kinds and more of each. What is too much goes to the next size.
            var want = mix.ToList();
            if (by.Count >= 6)
            {
                for (int t = 0; t < want.Count; t++)
                {
                    int over = Math.Max(0, want[t] - Rule.Copies * tiers[t].Count);
                    if (over == 0) continue;
                    want[t] -= over;
                    int next = t < want.Count - 1 ? t + 1 : t - 1;
                    if (next >= 0) want[next] += over;
                }
            }
            var deck = new List<Card>();
            for (int t = 0; t < want.Count; t++)
            {
                for (int i = 0; i < want[t]; i++) deck.Add(NewMonster(tiers[t][i % tiers[t].Count].Slug));
            }
            if (s == null)
            {
                for (int k = 0; k < PlainKinds.Length; k++) AddSpells(deck, PlainKinds[k], PlainCopies[k]);
            }
            else
            {
                if (s.Ace == null) AddSpells(deck, "way", 2);
                foreach (string kind in s.SpellOrder) AddSpells(deck, kind, s.Spells[kind]);
            }
            foreach (var m in monsters)
            {
                if (m.Extra || Knots(m) > 1) deck.Add(NewMonster(m.Slug, true));
            }
            return deck;
        }

        static void AddSpells(List<Card> deck, string kind, int n)
        {
            for (int i = 0; i < n; i++) deck.Add(NewSpell(kind));
        }

        /// A deck that lives for its ace: 32 cards, and two aces beside them.
        static List<Card> LineUp(List<Monster> monsters, Style s)
        {
            int n = s.Mix[0];
            var small = ByLevel(monsters.Where(m => m.Slug != s.Ace && m.Role != "token"));
            var deck = new List<Card>();
            for (int i = 0; i < n; i++) deck.Add(NewMonster(small[i * small.Count / n].Slug)); // whole numbers: rounded down
            foreach (string kind in s.SpellOrder) AddSpells(deck, kind, s.Spells[kind]);
            for (int i = 0; i < 2; i++) deck.Add(NewMonster(s.Ace, true));
            return deck;
        }

        /// A duel that was saved before its deck lived for an ace is not repaired: it would be another deck. side: as it was kept.
        public static bool Outdated(Side side)
        {
            string style = side.Style != null && Book.Like.TryGetValue(side.Style, out string other) ? other : side.Style;
            if (Book.StyleOf(style)?.Ace == null) return false;
            return side.Deck.Concat(side.Hand).Concat(side.Back).Concat(side.Grave).Any(c => c?.Kind == "way");
        }

        /// A duel that was saved before its deck had a card to call with gets one, and whoever no longer waits beside the deck goes into it.
        public static void Renew(Duel d)
        {
            foreach (var s in d.Side)
            {
                if (Book.StyleOf(s.Style)?.Make != null && !s.Deck.Concat(s.Hand).Concat(s.Grave).Any(c => c.Kind == "make"))
                {
                    s.Hand.Add(new Card { Type = "spell", Kind = "make", Id = ++d.Ids });
                }
                bool Waits(Card c) => d.Info(c).Extra || Book.LoopsOf(c.Slug) > 1;
                foreach (var c in s.Extra.Where(x => !Waits(x)))
                {
                    var plain = c.Clone();
                    plain.Extra = false;
                    s.Deck.Add(plain);
                }
                s.Extra = s.Extra.Where(Waits).ToList();
            }
        }
    }
}
