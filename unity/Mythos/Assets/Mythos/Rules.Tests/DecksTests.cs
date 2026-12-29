// game/decks.test.js in C#: what the pages of the decks show is what the rules do.
// The pages themselves come with the screens. Until then the class Pages below says what game/decks.js says, so that the rules are asked the same questions; when the game has its own pages, it goes and the tests ask them.
using System;
using System.Collections.Generic;
using System.Linq;
using NUnit.Framework;

namespace Mythos.Rules.Tests
{
    using static Mythos.Rules.Tests.Bench;
    using Info = Mythos.Rules.Monster;

    public sealed class DecksTests
    {
        static readonly List<Info> cards = Knitted(All);
        static readonly Dictionary<string, Info> who = cards.ToDictionary(c => c.Slug);
        static List<string> Walk => Book.Data.Texts("walk");

        [Test(Description = "every deck has its place on the wall and on the road, its line and its frame")] // the paintings (VIEW) belong to the screens, the stories to the documentation
        public void Every_deck_has_its_place()
        {
            var decks = cards.Select(c => c.Deck).Distinct().ToList();
            Assert.That(Walk, Is.EquivalentTo(decks)); Assert.That(Book.Data.Texts("road"), Is.EquivalentTo(decks));
            foreach (var d in Walk) { var look = Book.Data.Map("decks").Map(d); Assert.That(look, Is.Not.Null, d); Assert.That(look.Text("say").Length, Is.GreaterThan(8).And.LessThanOrEqualTo(40), d); }
        }

        [Test(Description = "six to eight monsters, the greatest last")]
        public void Greatest_last()
        {
            foreach (var d in Walk)
            {
                var l = Pages.Six(d, cards); AssertRoster(l, d); Assert.That(Rule.Tributes(l.Last().Level), Is.EqualTo(2), d);
                Assert.That(Enumerable.Range(1, l.Count - 1).All(i => Book.LoopsOf(l[i].Slug) != 0 || Rule.Tributes(l[i - 1].Level) <= Rule.Tributes(l[i].Level)), Is.True, d);
            }
        }

        [Test(Description = "who becomes whom is what the story says")] // here only what the rules say; the comparison with the stories themselves stays in the browser game
        public void Who_becomes_whom()
        {
            foreach (var d in Walk)
            {
                var all = Pages.Joins(d, cards); Assert.That(all, Is.Not.Empty, d); var s = Book.Styles[d];
                if (all.Any(j => j.To.Any(x => Book.Needs.ContainsKey(x) || Book.LoopsOf(x) != 0)))
                {
                    foreach (var j in all)
                    {
                        var to = j.To[0];
                        if (Book.Needs.TryGetValue(to, out var need)) Assert.That(j.From.All(x => need.Contains(x) || Book.Needs.TryGetValue(x, out var own) && own.All(need.Contains)), Is.True, d);
                        else Assert.That(j.From.Sum(Book.LoopsOf), Is.EqualTo(Book.LoopsOf(to)), d);
                    }
                    continue;
                }
                if (s.Ace != null) { Assert.That(all[0].To, Is.EqualTo(new[] { s.Ace }), d); continue; }
                Assert.That(all[0].From.All(who.ContainsKey) && all[0].To.All(who.ContainsKey), Is.True, d);
            }
        }

        [Test(Description = "the row of a deck can be played as it stands there")]
        public void The_row_can_be_played()
        {
            foreach (var d in Walk)
            {
                var row = Pages.Row(d, cards); var s = Book.Styles[d]; Assert.That(row.Count, Is.InRange(3, 9), d); Assert.That(row[row.Count - 2], Is.EqualTo(">"), d);
                var slugs = row.Select(Pages.Plain).Where(who.ContainsKey).ToList(); Assert.That(slugs.All(x => who[x].Deck == d), Is.True, d); Assert.That(row.Contains("make"), Is.EqualTo(s.Make != null), d);
                if (s.Ace != null)
                {
                    int n = row.Count(x => x.Length > 1 && x != "make") - 1; Assert.That(n, Is.EqualTo(Pages.Joins(d, cards)[0].Many), d);
                    if (s.Call == "sum" && s.N == 12) Assert.That(slugs.Take(slugs.Count - 1).Sum(x => who[x].Level), Is.EqualTo(12), d);
                    continue;
                }
                var to = row.Last(); var from = row.Take(row.IndexOf(">")).Where(who.ContainsKey).ToList();
                if (Book.Needs.TryGetValue(to, out var need)) Assert.That(from, Is.EquivalentTo(need), d);
                else if (Book.LoopsOf(to) != 0) Assert.That(from.Sum(Book.LoopsOf), Is.EqualTo(Book.LoopsOf(to)), d);
                else if (who[to].Role != "form" && row.Count(x => x == ">") == 1) Assert.That(from.Count, Is.EqualTo(s.Way == "Parts" || s.Way == "School" ? s.N : Rule.Tributes(who[to].Level)), d);
            }
        }

        [Test(Description = "a card names whom it belongs to")]
        public void A_card_names_its_kin()
        {
            foreach (var d in Walk)
                foreach (var c in Pages.Six(d, cards))
                {
                    var r = Pages.Kin(d, c.Slug, cards); if (r == null) continue;
                    Assert.That(r.Select(Pages.Plain), Does.Contain(c.Slug), $"{d} {c.Slug}");
                    Assert.That(r.All(x => x.Length == 1 || x == "make" || x == "fallen" || who[Pages.Plain(x)].Deck == d), Is.True, c.Slug);
                }
        }

        [Test(Description = "the spells on the page are those in the deck")]
        public void The_spells_are_those_in_the_deck()
        {
            foreach (var d in Walk)
            {
                var l = Pages.Pack(d, cards); var built = Deck.Build(cards.Where(c => c.Deck == d).ToList(), Pages.Same(d)).Where(c => c.Type == "spell").ToList(); bool way = built.Any(c => c.Kind == "way");
                Assert.That(l.Sum(x => x.Many), Is.EqualTo(built.Count), d); Assert.That(l[0].Kind, Is.EqualTo(way ? "way" : Book.Styles[d].Make != null ? "make" : "sign"), d);
                Assert.That(l.Take(way ? 3 : 2).All(x => x.Own), Is.True, d);
            }
        }

        /// game/decks.js, as far as it says something about the rules.
        static class Pages
        {
            public sealed class Join { public List<string> From, To; public int? Many; }
            public sealed class Pack_ { public string Kind; public int Many; public bool Own; }
            sealed class Called { public List<string> Need; public Dictionary<string, List<string>> With = new Dictionary<string, List<string>>(); }

            static int Cost(Info c) => Rule.Tributes(c.Level);
            static bool Made(Info c) => Book.Needs.ContainsKey(c.Slug) || Book.LoopsOf(c.Slug) > 2 || c.Role == "form";
            /// The big list without the small one, or null if it does not hold it.
            static List<string> Less(List<string> big, List<string> small)
            {
                var rest = big.ToList();
                foreach (var x in small) if (!rest.Remove(x)) return null;
                return rest;
            }
            /// A deck that plays by the rules of another one is that one.
            public static string Same(string deck) => Book.Like.TryGetValue(deck, out var other) ? other : deck;
            /// Without the cross that says: it lies in the own graveyard.
            public static string Plain(string x) => x.Replace("†", "");
            static List<string> Plus(IEnumerable<string> l) => l.SelectMany((x, i) => i > 0 ? new[] { "+", x } : new[] { x }).ToList();
            static T At<T>(IList<T> l, int i) where T : class { int k = i < 0 ? l.Count + i : i; return k < 0 || k >= l.Count ? null : l[k]; }

            /// The six of a deck, from the smallest to the greatest.
            public static List<Info> Six(string deck, List<Info> cards) => cards.Where(c => c.Deck == deck).OrderBy(c => Book.LoopsOf(c.Slug)).ThenBy(Cost).ThenBy(c => c.Role == "token" ? 0 : 1).ThenBy(c => c.Extra ? 1 : 0).ThenBy(c => c.Atk).ThenBy(c => c.Defense).ToList();

            /// Decks that live for one ace: the rules are asked on an empty table what its call still lacks, and once more with each monster there.
            static Called Calls(string deck, List<Info> cards)
            {
                if (Book.Styles[deck].Ace == null) return null;
                var kind = Same(deck); var own = cards.Where(c => c.Deck == deck).ToList(); var pile = Deck.Build(own, kind); var folk = own.Where(c => !Deck.IsAce(c)).ToList();
                List<string> Lacks(Info field = null, List<Info> grave = null, List<Info> foe = null)
                {
                    var d = Open(cards, pile, pile, 1, kind, kind); foreach (var s in d.Side) { s.Hand = new List<Card>(); s.Grave = new List<Card>(); }
                    Card Lies(Info c, int id) => new Card { Type = "monster", Slug = c.Slug, Id = id, Extra = c.Extra };
                    if (grave != null) d.Side[0].Grave = grave.Select((c, i) => Lies(c, 800 + i)).ToList();
                    if (foe != null) d.Side[1].Grave = foe.Select((c, i) => Lies(c, 900 + i)).ToList();
                    if (field != null) d.Side[0].Field[0] = Mon(field.Slug, id: 700, token: field.Role == "token", with: m => { m.Turned = true; m.Leaf = 1; });
                    return d.Calls(0)[0].Missing;
                }
                var need = Lacks(); int prey = need.Count - Lacks(foe: folk).Count; bool yard = Lacks(grave: folk).Count < need.Count; var by = own.ToDictionary(c => c.Slug);
                List<string> Tell(List<string> l) => l.Select((s, i) => i >= l.Count - prey ? "fallen" : yard ? $"†{s}" : s).ToList(); // who eats comes first, the prey last
                var one = new Called { Need = Tell(need) };
                foreach (var c in folk)
                {
                    var l = yard ? Lacks(grave: new List<Info> { c }) : Lacks(c); int i = Book.Styles[deck].N == 12 ? need.FindIndex(s => by[s].Level == c.Level) : -1; // the clock counts to twelve over several turns: there a gear of the same level takes the place
                    if (l.Count < need.Count) one.With[c.Slug] = new[] { $"{(yard ? "†" : "")}{c.Slug}" }.Concat(Tell(l)).ToList(); else if (i >= 0) one.With[c.Slug] = need.Select((s, k) => k == i ? c.Slug : s).ToList();
                }
                return one;
            }

            /// Who becomes whom: all of From together lead to each of To. Many: how many of them it takes, where that is not simply one of each.
            public static List<Join> Joins(string deck, List<Info> cards)
            {
                var l = Six(deck, cards); var form = l.Where(c => c.Role == "form").Select(c => c.Slug).ToList(); var joins = new List<Join>(); var one = Calls(deck, cards);
                if (one != null) return new List<Join> { new Join { From = l.Select(c => c.Slug).Where(one.With.ContainsKey).ToList(), To = new List<string> { Book.Styles[deck].Ace }, Many = one.Need.Count } }; // whoever can take part, and the ace
                if (form.Count > 0) return new List<Join> { new Join { From = l.Where(c => c.Role != "form").Select(c => c.Slug).ToList(), To = form } }; // one hero, his forms
                int Loops(Info c) => Book.LoopsOf(c.Slug);
                if (Loops(l[0]) != 0) // two that lie side by side tie into one: their loops add up
                {
                    foreach (var c in l.Where(Made))
                    {
                        var two = l.SelectMany(a => l.Select(b => new[] { a, b })).Where(x => x[0] != x[1] && Loops(x[0]) < Loops(x[1]) && Loops(x[0]) + Loops(x[1]) == Loops(c)).OrderBy(x => Loops(x[1])).FirstOrDefault();
                        if (two != null) joins.Add(new Join { From = two.Select(x => x.Slug).ToList(), To = new List<string> { c.Slug } });
                    }
                    return joins;
                }
                foreach (var c in l) // made of certain ones; the smaller dish that lies in the greater goes in whole
                {
                    if (!Book.Needs.TryGetValue(c.Slug, out var need) || !need.All(x => l.Any(y => y.Slug == x))) continue;
                    var part = l.Where(x => x != c && Book.Needs.ContainsKey(x.Slug) && Less(need, Book.Needs[x.Slug]) != null).OrderByDescending(x => Book.Needs[x.Slug].Count).FirstOrDefault();
                    joins.Add(new Join { From = (part == null ? need : new[] { part.Slug }.Concat(Less(need, Book.Needs[part.Slug]))).Distinct().ToList(), To = new List<string> { c.Slug } });
                }
                if (joins.Count > 0) return joins;
                List<string> small = l.Where(c => Cost(c) == 0 && c.Role != "token").Select(c => c.Slug).ToList(), pupils = l.Where(c => c.Role == "token").Select(c => c.Slug).ToList(), great = l.Where(c => Cost(c) > 0).Select(c => c.Slug).ToList();
                if (pupils.Count > 1) return new List<Join> { new Join { From = pupils, To = great, Many = Book.Styles[deck].N } }; // a school: when enough pupils stand, the headmistress walks in
                return new List<Join> { new Join { From = small, To = great, Many = 2 } }; // small ones are given up for a great one
            }

            /// The idea of a deck as a row of cards: slugs, "+" (together), ">" (become), "make" (the deck's own card that does it).
            public static List<string> Row(string deck, List<Info> cards)
            {
                var by = Six(deck, cards).ToDictionary(c => c.Slug); var all = Joins(deck, cards); var s = Book.Styles[deck]; var call = s.Make != null ? new[] { "+", "make" } : new string[0]; var one = Calls(deck, cards);
                if (one != null) return Plus(one.Need).Concat(call).Concat(new[] { ">", s.Ace }).ToList();
                var j = all.Last(x => x.From.All(y => !Made(by[y]))); if (Made(by[j.To[0]])) return Plus(j.From).Concat(call).Concat(new[] { ">", j.To.Last() }).ToList();
                var last = j.To.Last(x => Cost(by[x]) > 1 && by[x].Role != "fusion"); // the greatest that really asks for two
                if (s.Way == "Growing up" || s.Way == "Growth") return new List<string> { j.From.Last(), ">", j.To[0], ">", last }; // these grow from one size to the next
                int n = s.Way == "Parts" ? s.N : j.Many ?? 0; var from = j.From.Count >= n ? j.From.Skip(j.From.Count - n) : Enumerable.Range(0, n).Select(i => j.From[i % j.From.Count]);
                return Plus(from).Concat(call).Concat(new[] { ">", last }).ToList();
            }

            /// What one card has to do with others, as such a row: how a great one comes, or where a small one leads. null: nothing worth a row.
            public static List<string> Kin(string deck, string slug, List<Info> cards)
            {
                var s = Book.Styles[deck]; var call = s.Make != null ? new[] { "+", "make" } : new string[0]; var one = Calls(deck, cards);
                if (one != null) return slug == s.Ace ? Row(deck, cards) : one.With.TryGetValue(slug, out var row) ? Plus(row).Concat(call).Concat(new[] { ">", s.Ace }).ToList() : null;
                var all = Joins(deck, cards); var by = all.FirstOrDefault(j => j.To.Contains(slug)) ?? all.FirstOrDefault(j => j.From.Contains(slug)); if (by == null) return null;
                var to = by.To.Contains(slug) ? slug : by.From.Count + by.To.Count > 5 || by.To.Count > 1 ? At(by.To, slug == by.From.Last() ? 0 : -1) : by.To[0]; int many = by.Many ?? 0, n = many == 0 ? 0 : Cost(cards.First(x => x.Slug == to)) > 1 || many > 2 ? many : 1;
                var rest = by.From.Where(x => x != slug).ToList();
                var from = n == 0 ? by.From : to == slug ? Enumerable.Range(0, n).Select(i => At(by.From, -n + i) ?? by.From[i % by.From.Count]) : new[] { slug }.Concat(Enumerable.Range(0, n - 1).Select(i => rest.Count == 0 ? slug : At(rest, -1 - i % rest.Count) ?? slug));
                return Plus(from).Concat(call).Concat(new[] { ">", to }).ToList();
            }

            /// Its kinds of spell, its own first, with how many there are of each.
            public static List<Pack_> Pack(string deck, List<Info> cards)
            {
                var own = new List<string> { "way", "make", "sign", "field" }; int First(string kind) => own.Contains(kind) ? own.IndexOf(kind) : 9;
                return Deck.Build(cards.Where(c => c.Deck == deck).ToList(), Same(deck)).Where(c => c.Type == "spell").GroupBy(c => c.Kind).OrderBy(g => First(g.Key)).ThenByDescending(g => g.Count()).Select(g => new Pack_ { Kind = g.Key, Many = g.Count(), Own = own.Contains(g.Key) }).ToList();
            }
        }
    }
}
