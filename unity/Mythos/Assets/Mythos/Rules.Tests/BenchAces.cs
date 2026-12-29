// What the tests of the great monsters (Aces, Powers, Makes, Fusion) need beside Bench: moves in short words, who pays, who stands where.
// The names of the rules that unity/notes/PORTING.md leaves open are used here only, so that a change of one of them is a change in one place.
// Only what NUnit 3.5 has may be used here.
using System;
using System.Collections.Generic;
using System.Linq;
using NUnit.Framework;

namespace Mythos.Rules.Tests
{
    using static Mythos.Rules.Tests.Bench;

    public static class BenchAces
    {
        // ---- moves as plain data
        public static Move ToPlay(Card c, int? z = null, int? at = null, int? @as = null, List<int> tributes = null, List<int> ids = null) =>
            new Move { A = "play", Id = c.Id, Z = z, At = at, As = @as, Tributes = tributes, Ids = ids };
        public static Move ToCall(int @as, List<int> tributes = null, List<int> ids = null, int? p = null) => new Move { A = "call", As = @as, Tributes = tributes, Ids = ids, P = p };
        public static Move ToSummon(Card c, bool hidden = false, List<int> tributes = null) => new Move { A = "summon", Id = c.Id, Hidden = hidden, Tributes = tributes };
        public static Move ToPower(int z, int? at = null, int? id = null, List<int> tributes = null) => new Move { A = "power", Z = z, At = at, Id = id, Tributes = tributes };
        public static Move ToAttack(int z, int? t = null) => new Move { A = "attack", Z = z, T = t };
        /// z: the place of the card that is opened, or null to let it happen. id: the card given for it, or whoever is chosen.
        public static Move ToAnswer(int? z, int? id = null, int? p = null) => new Move { A = "answer", Z = z, Id = id, P = p };
        public static Move ToDock(Card c, int z) => new Move { A = "dock", Id = c.Id, Z = z };
        public static Move ToWind(int? z = null, int? id = null) => new Move { A = "wind", Z = z, Id = id };
        public static Move ToSplit(int z) => new Move { A = "split", Z = z };
        public static Move ToSet(Card c) => new Move { A = "set", Id = c.Id };
        /// ids: the cards that are put away.
        public static Move ToFinish(params int[] ids) => new Move { A = "finish", Ids = ids.Length == 0 ? null : ids.ToList() };

        // ---- who pays
        public static Payer FromTable(int z) => new Payer(z, null);
        public static Payer FromHand(int id) => new Payer(null, id);
        public static List<Payer> Given(params Payer[] who) => who.ToList();
        /// As a text to compare with: "z0, id903".
        public static string Who(IEnumerable<Payer> of) => of == null ? "nobody" : string.Join(", ", of.Select(x => (x.Z == null ? "" : $"z{x.Z.Value}") + (x.Id == null ? "" : $"id{x.Id.Value}")));

        // ---- the table
        /// Five zones, the first ones filled with these.
        public static Card[] Places(params Card[] first)
        {
            var l = new Card[5];
            for (int i = 0; i < first.Length; i++) l[i] = first[i];
            return l;
        }
        /// The first zone with such a monster, or with any; -1 if there is none.
        public static int Seat(Side s, Func<Card, bool> ok = null) => Array.FindIndex(s.Field, m => m != null && (ok == null || ok(m)));
        /// The first monster that stands there.
        public static Card One(Side s) => s.Field.First(m => m != null);
        /// The slugs of those who stand there, from left to right.
        public static string[] Folk(Side s) => s.Field.Where(m => m != null).Select(m => m.Slug).ToArray();
        /// The slugs of monsters and the kinds of spells.
        public static string[] Names(IEnumerable<Card> cards) => cards.Select(c => c.Slug ?? c.Kind).ToArray();
        /// The zone of the ace of side p, or -1.
        public static int Ace(Duel d, int p = 0) => Seat(d.Side[p], m => Deck.IsAce(d.Info(m)));
        /// The number of the first card with this slug that waits beside the deck.
        public static int Waiting(Duel d, string slug) => d.Me.Extra.First(c => c.Slug == slug).Id;
        /// How many cards there are, wherever they lie; none of them twice.
        public static int Tally(Duel d)
        {
            var l = Lying(d).Select(c => c.Id).ToList();
            Assert.That(l.Distinct().Count(), Is.EqualTo(l.Count), "no card twice");
            return l.Count;
        }
        /// Both sides let everything happen.
        public static void Quiet(Duel d) => Minds(d, Mindset.Of((x, q) => null), Mindset.Of((x, q) => null));
        /// Both sides are asked.
        public static void Asked(Duel d) => Minds(d, Mindset.Ask, Mindset.Ask);
        /// The computer answers for both sides.
        public static void Played(Duel d) => Minds(d, Mindset.Computer, Mindset.Computer);
        /// A turn of each side passes, and whatever was asked is let be.
        public static void Pass(Duel d) { d.Finish(); d.Finish(); }

        // ---- names that the contract leaves open
        /// Does this way of calling need no card?
        public static bool Free(string call) => Prices.Free(call);
        /// What a monster can do, in a sentence.
        public static string Words(string slug) => Book.Monsters.First(c => c.Slug == slug).Text;
        /// Where the clock would stand if this gear went into it now, or null.
        public static int? Winds(Duel d, int? z = null, int? id = null) => d.Winds(z, id);
    }
}
