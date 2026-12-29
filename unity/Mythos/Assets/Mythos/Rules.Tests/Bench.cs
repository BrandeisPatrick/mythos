// What the tests of the rules share: the data file, the card lists of game/cast.js, short ways to put cards on the table, and comparing what happened.
// Only what NUnit 3.5 has may be used here: that is the version inside the Unity Test Framework.
//
// In a test file, write inside the namespace block:   using static Mythos.Rules.Tests.Bench;
// Inside, not above it: there is also a class Mythos.Rules.Refused, and only inside the block the method of this class is found first.
using System;
using System.Collections;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Reflection;
using NUnit.Framework;

namespace Mythos.Rules.Tests
{
    using Info = Mythos.Rules.Monster; // the unchanging facts about a monster: slug, name, deck, role, level, atk, defense, extra

    /// Loads the data before the first test of this folder runs, also for a test that never touches Bench.
    [SetUpFixture]
    public sealed class Opening
    {
        [OneTimeSetUp]
        public void Load() => Assert.That(Bench.All.Count, Is.GreaterThan(0), "the data file holds no monsters");
    }

    public static class Bench
    {
        // ---- the data, and the lists of game/cast.js
        /// All: every monster of the game. Soon: the same with the newest numbers. Old: those that have made way for a better one; the rules are tested with both.
        public static readonly List<Info> All, Soon, Old;

        public static void AssertRoster(List<Info> cards, string name)
        {
            int drawn = cards.Count(c => c.Role != "token");
            Assert.That(drawn < 6 ? cards.Count : drawn, Is.InRange(6, 8), name);
        }

        static Bench()
        {
            Book.Load(File.ReadAllText(Find("Resources/mythos-data.json")));
            All = Book.Monsters.Where(c => !c.Old).ToList();
            Soon = All;
            Old = Book.Monsters.Where(c => c.Old).ToList();
        }

        /// A file below Assets/Mythos, found from the Unity project, from unity/rules-check or from the folder of the built tests: upwards from each of them.
        public static string Find(string name)
        {
            var from = new List<string> { Directory.GetCurrentDirectory(), AppContext.BaseDirectory };
            var own = typeof(Bench).Assembly.Location;
            if (!string.IsNullOrEmpty(own)) from.Add(Path.GetDirectoryName(own));
            foreach (var start in from)
                for (var at = string.IsNullOrEmpty(start) ? null : new DirectoryInfo(start); at != null; at = at.Parent)
                    foreach (var way in new[] { "Assets/Mythos/", "Mythos/Assets/Mythos/", "unity/Mythos/Assets/Mythos/" })
                    {
                        var file = Path.Combine(at.FullName, way + name);
                        if (File.Exists(file)) return file;
                    }
            throw new FileNotFoundException($"Assets/Mythos/{name} was found from none of: {string.Join(", ", from)}");
        }

        /// The monsters of one deck out of a list, in its order.
        public static List<Info> Of(string deck, IEnumerable<Info> list = null) => (list ?? All).Where(c => c.Deck == deck).ToList();

        /// What the data file says about the monster with this name, playing or old.
        public static Info Known(string slug) => Book.Monsters.Last(c => c.Slug == slug);
        /// The list as a duel takes it: aces wait beside the deck, and whoever is made of others knows them (knit in game/rules.js).
        public static List<Info> Knitted(List<Info> list) => list.Select(c => Deck.Knit(c, list)).ToList();
        /// The face of a spell in a deck of this style.
        public static Mythos.Rules.Spell Face(string kind, string style) => Book.SpellOf(kind, style);

        /// An invented monster. Extra: it waits beside the deck.
        public static Info Fact(string slug, int level, int atk, int defense, string deck = null, string role = null, bool extra = false, string name = null) =>
            new Info { Slug = slug, Level = level, Atk = atk, Defense = defense, Deck = deck, Role = role, Extra = extra, Name = name };

        // ---- cards
        static int ids = 1000;
        /// A number that no card has yet.
        public static int Next() => ++ids;

        /// A monster on the table: open, in attack, and it has done nothing yet. More than the common marks: with: m => { m.Leaf = 1; }
        public static Card Mon(string slug, string pos = "atk", bool hidden = false, int plus = 0, bool token = false, int? id = null, Action<Card> with = null)
        {
            var m = new Card { Id = id ?? Next(), Slug = slug, Pos = pos, Hidden = hidden, Plus = plus, Token = token };
            with?.Invoke(m);
            return m;
        }

        /// A monster in a hand, a deck or a graveyard.
        public static Card InHand(string slug) => new Card { Id = Next(), Type = "monster", Slug = slug };
        /// A spell or a trap. up: it lies open behind the monsters.
        public static Card Spell(string kind, bool up = false) => new Card { Id = Next(), Type = "spell", Kind = kind, Up = up };
        /// A spell that lies open behind the monsters.
        public static Card Up(string kind) => Spell(kind, true);

        public static List<Card> Pile(params Card[] cards) => cards.ToList();
        public static List<int> Zones(params int[] z) => z.ToList();
        /// Five zones with the same kind of card in each, every one a card of its own.
        public static Card[] Five(Func<Card> card) => new[] { card(), card(), card(), card(), card() };
        /// How many monsters stand on that side.
        public static int Stand(Side s) => s.Field.Count(m => m != null);

        // ---- a duel
        /// A duel like any other, on which a test can also see the computer's step before it is taken (Sent) and watch each blow (Watch).
        public sealed class Table : Duel
        {
            internal bool Catching;
            internal Move Caught;
            /// Told of every blow of this duel, and does it with the function it is given.
            public Func<int, int?, Func<List<Ev>>, List<Ev>> Watch;

            public Table(List<Info> cards, List<Card> a, List<Card> b, int seed, string[] styles) : base(cards, a, b, seed, styles) { } // the copies that the computer tries things out on are plain duels: they are not watched

            bool Held(Move m) { if (!Catching) return false; Caught = Copy(m); return true; }
            static List<Ev> Nothing => new List<Ev>();

            public override List<Ev> Do(Move m) => Held(m) ? Nothing : base.Do(m);
            public override List<Ev> Summon(int id, bool hidden = false, List<int> tributes = null, int? zone = null) =>
                Held(new Move { A = "summon", Id = id, Hidden = hidden, Tributes = tributes ?? new List<int>(), To = zone }) ? Nothing : base.Summon(id, hidden, tributes, zone);
            public override List<Ev> Play(int id, int? target = null, int? at = null, int? @as = null, List<Payer> given = null) =>
                Held(new Move { A = "play", Id = id, Z = target, At = at, As = @as }) ? Nothing : base.Play(id, target, at, @as, given);
            public override List<Ev> Attack(int z, int? target = null) => Held(new Move { A = "attack", Z = z, T = target }) ? Nothing : base.Attack(z, target);
            public override List<Ev> TurnTo(int z) => Held(new Move { A = "turn", Z = z }) ? Nothing : base.TurnTo(z);
            public override List<Ev> Set(int id) => Held(new Move { A = "set", Id = id }) ? Nothing : base.Set(id);
            public override List<Ev> Start(int z, int? id = null, int? give = null, int? at = null) =>
                Held(new Move { A = "power", Z = z, Id = id, At = at, Tributes = give == null ? null : Zones(give.Value) }) ? Nothing : base.Start(z, id, give, at);
            public override List<Ev> Dock(int id, int z) => Held(new Move { A = "dock", Id = id, Z = z }) ? Nothing : base.Dock(id, z);
            public override List<Ev> Split(int z) => Held(new Move { A = "split", Z = z }) ? Nothing : base.Split(z);
            public override List<Ev> Call(int @as, List<Payer> given = null) => Held(new Move { A = "call", As = @as }) ? Nothing : base.Call(@as, given);
            public override List<Ev> Clash(int z, int? target) => Watch == null ? base.Clash(z, target) : Watch(z, target, () => base.Clash(z, target));
        }

        public static Table Open(List<Info> cards, List<Card> a, List<Card> b, int seed, params string[] styles) => new Table(cards, a, b, seed, styles);

        public static void Minds(Duel d, Mindset first, Mindset second) { d.Minds[0] = first; d.Minds[1] = second; }

        /// One step of the computer (f: what Think returned) as the plain move that a page would send. The duel itself stays as it is.
        public static Move Sent(Table d, Func<List<Ev>> f)
        {
            if (f == null) return new Move { A = "finish" };
            d.Caught = null; d.Catching = true;
            try { f(); } finally { d.Catching = false; }
            return d.Caught;
        }

        /// The computer's next step, taken: or its turn ends.
        public static List<Ev> Step(Duel d, int? tricks = null)
        {
            var f = tricks == null ? Mind.Think(d) : Mind.Think(d, tricks.Value);
            return f != null ? f() : d.Finish();
        }

        /// The rival passes; back to the first player.
        public static List<Ev> Round(Duel d) { d.Finish(); return d.Finish(); }

        /// Adds monsters to those this one duel knows, or changes them.
        public static void Know(Duel d, params Info[] cards) { foreach (var c in cards) d.Cards[c.Slug] = c; }
        public static void Forget(Duel d, string slug) => d.Cards.Remove(slug);

        /// Every card of both sides, wherever it lies: also as fuel under an ace, snapped onto a machine, as a tier of a cake, in a knot or a dish, under a mask, up in the air, or on its way back. Servants are nobody's cards.
        public static List<Card> Lying(Duel d)
        {
            var l = new List<Card>();
            foreach (var s in d.Side)
            {
                l.AddRange(s.Deck); l.AddRange(s.Hand); l.AddRange(s.Back); l.AddRange(s.Grave); l.AddRange(s.Extra); l.Add(s.Ground);
                if (s.Thrown != null) l.AddRange(s.Thrown.Select(x => x.C));
                var up = s.Sky == null ? new List<Card>() : s.Sky.Select(x => x.M).ToList();
                foreach (var m in s.Field.Concat(up).Where(m => m != null && !m.Token))
                {
                    l.Add(m); l.Add(m.Under);
                    if (m.Parts != null) l.AddRange(m.Parts);
                    Inside(m.Of, l);
                }
            }
            if (d.Chain != null) l.Add(d.Chain.Card);
            return l.Where(c => c != null).ToList();
        }
        static void Inside(List<Card> of, List<Card> l) { if (of != null) foreach (var c in of) { l.Add(c); Inside(c.Of, l); } }

        /// None is lost and none doubled: as many as at the start, each of them once.
        public static bool Whole(Duel d, int n)
        {
            var l = Lying(d);
            return l.Count == n && l.Select(c => c.Id).Distinct().Count() == n;
        }

        // ---- comparing
        public static string[] Kinds(IEnumerable<Ev> events) => events.Select(e => e.E).ToArray();
        /// Each of them as one short text, for a list to compare with.
        public static string[] Each<T>(IEnumerable<T> list, Func<T, string> f) => list.Select(f).ToArray();
        /// The slugs in the zones, "-" where nobody stands.
        public static string[] Row(Side s) => s.Field.Select(m => m == null ? "-" : m.Slug).ToArray();

        /// The short sum of the whole state, as two devices compare it.
        public static string Sum(Duel d) => $"{d.Check()}";

        public static string Write(Move move) => MoveText.Write(move);
        public static Move ReadMove(string text) => MoveText.ReadMove(text);
        public static Move ReadMove(JsonMap from) => MoveText.ReadMove(from);

        /// The rules refuse this move, and nothing has changed.
        public static void Refused(Duel d, Move m, string say = null)
        {
            string was = Sum(d), move = $"{say} {Say(m)}";
            Assert.Throws<Mythos.Rules.Refused>(() => d.Do(m), move);
            Assert.That(Sum(d), Is.EqualTo(was), $"{move}: a refused move changes nothing");
        }
        /// The rules refuse this call.
        public static void Refused(TestDelegate call, string say = null) => Assert.Throws<Mythos.Rules.Refused>(call, say);

        /// Exactly these events, with everything that is written in them and nothing more.
        public static void Same(IEnumerable<Ev> got, params Ev[] want) => Assert.That(Say(got), Is.EqualTo(Say(want)));

        /// Whatever a duel is made of, as a text that can be read and compared: every field with its name, in alphabetical order. Nothing is written for null, for false, for a plain number that is 0 (a number that may be absent keeps its 0) and for an empty list.
        public static string Say(object x)
        {
            if (x == null) return "null";
            if (x is string text) return text;
            if (x is bool yes) return yes ? "true" : "false";
            if (x is IEnumerable list) return "[" + string.Join(", ", list.Cast<object>().Select(Say)) + "]";
            var type = x.GetType();
            if (type.IsPrimitive || type.IsEnum) return Convert.ToString(x, CultureInfo.InvariantCulture);
            var parts = new List<string>();
            foreach (var f in type.GetFields(BindingFlags.Public | BindingFlags.Instance).OrderBy(f => f.Name, StringComparer.Ordinal))
            {
                var v = f.GetValue(x);
                if (v == null || v is bool b && !b || f.FieldType == typeof(int) && (int)v == 0 || v is ICollection c && c.Count == 0) continue;
                parts.Add($"{f.Name}: {Say(v)}");
            }
            return "{" + string.Join(", ", parts) + "}";
        }

        /// What a blow would bring, as a text: "none" if there is no such blow, "unknown" if nobody can know, or what Fate writes.
        public static string Foresee(Duel d, int z, int? target)
        {
            var f = Say(d.Forecast(z, target));
            return f == "null" ? "none" : f.Contains("nknown") ? "unknown" : f;
        }
        /// The same text for a blow of which everything is known. mine, theirs: the zones of those who fall; me, foe: how the life of both sides changes.
        public static string Fate(List<int> mine, List<int> theirs, int me, int foe)
        {
            var parts = new List<string>();
            if (foe != 0) parts.Add($"Foe: {foe}");
            if (me != 0) parts.Add($"Me: {me}");
            if (mine.Count > 0) parts.Add($"Mine: {Say(mine)}");
            if (theirs.Count > 0) parts.Add($"Theirs: {Say(theirs)}");
            return "{" + string.Join(", ", parts) + "}";
        }

        /// A copy that shares nothing with the first one.
        public static T Copy<T>(T x) => (T)Deep(x);
        static object Deep(object x)
        {
            if (x == null || x is string || x.GetType().IsPrimitive) return x;
            var type = x.GetType();
            if (x is Array a)
            {
                var b = Array.CreateInstance(type.GetElementType(), a.Length);
                for (int i = 0; i < a.Length; i++) b.SetValue(Deep(a.GetValue(i)), i);
                return b;
            }
            var copy = Activator.CreateInstance(type);
            if (x is IList l) { foreach (var y in l) ((IList)copy).Add(Deep(y)); return copy; }
            foreach (var f in type.GetFields(BindingFlags.Public | BindingFlags.Instance)) f.SetValue(copy, Deep(f.GetValue(x)));
            return copy;
        }
    }
}
