// What the great ones cost, and the ways to call them: CALL, OFFER and RITE of game/rules.js.
using System;
using System.Collections.Generic;
using System.Linq;

namespace Mythos.Rules
{
    /// One seat in a price: who may pay here. Fits gets the facts of the card and, if it stands on the table, the monster itself. Yard: the seat is for a card out of a graveyard.
    public sealed class Seat
    {
        public Func<Monster, Card, bool> Fits;
        public bool Yard;
    }

    /// The price of an ace: one seat for each that pays. The first seat is always one of the table, and the ace comes to its place.
    public sealed class Price
    {
        public List<Seat> Seats;
        public int Hand;                                // so many of them may come from the hand
        public bool Tokens;                             // servants may pay too
        public int? Yard;                               // whose graveyard pays
        public Func<Duel, Candidate, double> First;     // who is taken first, the lowest before all others; without it whoever has attacked, then the weakest
        public bool Stay;                               // nobody leaves the table for it, so the ace needs a place of its own
        public List<Payer> Of;                          // for a price that finds who pays by itself: these, and what is missing. Then there are no seats.
        public List<string> Missing;
    }

    /// Somebody who could pay.
    public sealed class Candidate
    {
        public int? Z, Id, Yard;
        public Card M;
        public string Slug;
        public double Cost;
        public List<Card> Of;

        /// Only who it is, by its zone or else by its id.
        public Payer Plainly() => Z == null ? new Payer(null, Id) : new Payer(Z, null);
        public bool Is(Payer x) => x.Z == Z && x.Id == Id;
    }

    public static class Prices
    {
        // ---- the ways to call a great monster; a deck has at most one of them (Style.Call)
        /// Does this way need no card: is one touch on the great one enough?
        public static bool Free(string call) => call == "stack" || call == "sum";

        /// Whom it could call for p.
        public static List<Card> Who(Duel d, int p, string call) => call == "fusion" ? d.Side[p].Extra.ToList() : d.Side[p].Extra.Take(1).ToList();

        /// What that takes now: who pays, and what is missing. given: who is to pay, if the player has chosen them himself.
        public static Recipe From(Duel d, string call, Card card, int p, int? z, List<Payer> given)
        {
            if (call != "fusion") return d.Offer(p, given);
            if (d.Info(card).Role == "form") return d.Mask(card, p, z);
            return Book.LoopsOf(card.Slug) > 0 ? d.Ties(card, p, given) : d.Joins(card, p, given);
        }

        /// Does it, with exactly those.
        public static List<Ev> Run(Duel d, string call, Card card, List<Payer> of, List<Payer> given = null)
        {
            string style = d.Me.Style;
            switch (call)
            {
                case "fusion":
                    return d.Info(card).Role == "form" ? d.Change(card, of[0].Z.Value, given?.Find(x => x.Id.HasValue)?.Id) : d.Merge(card, of);
                case "stack":
                    if (style == "Bird") return d.TakeOff(card, of);
                    if (style == "Tech") d.Me.Pulled = true;
                    return d.Become(card, of, true);
                case "sum":
                    if (style == "Shadow") return d.Parade(card, of);
                    return style == "Clockwork" ? d.Strikes(card, of) : d.Become(card, of);
                default:
                    return Rite(d, style, card, of);
            }
        }

        // ---- the seats
        static readonly Seat Any = new Seat { Fits = (c, m) => true };
        static Seat Level(int n) => new Seat { Fits = (c, m) => c.Level == n };
        static Seat Fallen(Func<Monster, bool> fits) => new Seat { Fits = (c, m) => fits(c), Yard = true };
        static List<Seat> Seats(params Seat[] seats) => seats.ToList();

        /// The price of the ace of p's deck just now.
        public static Price Offer(Duel d, int p, List<Payer> given)
        {
            string style = d.Side[p].Style;
            switch (style)
            {
                case "Fish":
                case "Candy":
                case "Puppet":
                case "Bird":
                    return new Price { Seats = Seats(Any, Any) };
                case "Tech":
                    return OfferTech(d, p, given);
                case "Arcade":
                    return new Price { Seats = Seats(Any, Any, Any), Hand = 1 };
                case "Trooper":
                    return new Price { Seats = Seats(Any, Any, Any) };
                case "Undead":
                    return new Price { Seats = Seats(Level(1), Level(1), Level(1)) }; // pupils
                // The sums: one leads, the others follow, and their levels add up exactly.
                case "Racer":
                    return new Price { Seats = Seats(Level(3), Level(4)) };
                case "Sports":
                    return new Price { Seats = Seats(Level(3), Level(4), Level(4)), Hand = 1 };
                case "Starship":
                    return new Price { Seats = Seats(Level(2), Level(3), Level(3)), Hand = 2 };
                case "Shadow":
                    return new Price { Seats = Seats(new Seat { Fits = (c, m) => c.Slug == "chochinra" }, Level(3), Level(3)) };
                case "Clockwork":
                    return OfferClockwork(d, p, given);
                // The offerings of the rituals: a card and one kind of offering for each deck, never from the hand.
                case "Garden": // it stood there already when the turn began
                    return new Price { Seats = Seats(new Seat { Fits = (c, m) => m == null || m.Leaf != 0 }) };
                case "Magician": // only ink
                    var ink = new Seat { Fits = (c, m) => c.Role == "token" };
                    return new Price { Seats = Seats(ink, ink), Tokens = true };
                case "Egypt": // out of the own graveyard
                    return new Price { Seats = Seats(Fallen(c => true), Fallen(c => true)), Yard = p, Stay = true };
                case "Dino": // one who eats, and the prey out of the rival's
                    return new Price { Seats = Seats(Any, Fallen(c => !c.Extra)), Yard = 1 - p };
                case "Norse":
                    return new Price { Seats = d.Side[p].Life <= Book.Styles["Norse"].N ? Seats(Any) : Seats(Any, Any) };
                case "Myth":
                    var statue = new Seat { Fits = (c, m) => m == null || !m.Column };
                    return new Price { Seats = Seats(statue, statue), First = (x, y) => -x.Facts(y.Slug).Defense, Stay = true };
                default:
                    throw new InvalidOperationException("This deck has no ace.");
            }
        }

        /// May a machine snap onto this one: open, small, and no servant?
        public static bool SnapBase(Duel d, Card m) => m != null && !m.Hidden && !m.Token && d.Tier(m) == 0;

        /// On one body: the machine that has most parts already, and the last one from the hand, if one may still snap on this turn. What is missing is counted in machines.
        static Price OfferTech(Duel d, int p, List<Payer> given)
        {
            var s = d.Side[p];
            int n = Book.Styles["Tech"].N;
            var bases = Lists.Zones.Where(q => (given == null || given.Any(x => x.Z == q)) && SnapBase(d, s.Field[q]));
            int? z = Lists.TopZone(bases, q => 1e4 * (s.Field[q].Parts?.Count ?? 0) + d.Atk(p, s.Field[q]));
            int left = n - (z == null ? 0 : 1 + (s.Field[z.Value].Parts?.Count ?? 0));
            var hand = s.Pulled ? new List<Card>() : Lists.Sorted(s.Hand.Where(c => c.Slug != null && (given == null || given.Any(x => x.Id == c.Id))), (a, b) => d.Info(a).Atk - d.Info(b).Atk);
            var of = new List<Payer>();
            if (z != null) of.Add(new Payer(z, null));
            if (left == 1 && hand.Count > 0 && (given == null || given.Count == 2))
            {
                of.Add(new Payer(null, hand[0].Id));
                return new Price { Of = of, Missing = new List<string>() };
            }
            var kin = d.Known().Where(c => c.Deck == "Tech" && !Deck.IsAce(c)).Select(c => c.Slug);
            return new Price { Of = of, Missing = kin.Take(left).ToList() };
        }

        /// Saved up over several turns, see Duel.Wind: the last gear, who brings the hand to exactly twelve. What is missing is told by the gears that would do it, the fewest that can.
        static Price OfferClockwork(Duel d, int p, List<Payer> given)
        {
            var s = d.Side[p];
            int left = Book.Styles["Clockwork"].N - s.Count;
            var gears = new List<Candidate>();
            for (int z = 0; z < s.Field.Length; z++)
            {
                var m = s.Field[z];
                if (m == null || m.Token || Deck.IsAce(d.Info(m))) continue;
                gears.Add(new Candidate { Z = z, Slug = m.Slug, Cost = (m.Attacked ? 0 : 1e5) + d.Atk(p, m) });
            }
            foreach (var c in s.Hand)
            {
                if (c.Slug != null) gears.Add(new Candidate { Id = c.Id, Slug = c.Slug, Cost = 5e4 + d.Info(c).Atk });
            }
            gears = Lists.Sorted(gears, (a, b) => a.Cost - b.Cost);
            var l = s.Pulled ? new List<Candidate>() : gears.Where(x => d.Facts(x.Slug).Level == left && (given == null || given.Any(x.Is))).ToList();
            // At twelve a hand gear needs a free zone. Keep an explicit choice and let Recipe explain a blocked one.
            var gear = l.FirstOrDefault();
            if (given == null && gear != null && gear.Id != null && d.Free(p) == null) gear = l.Find(x => x.Z != null) ?? gear;
            if (gear != null && !(given != null && given.Count > 1)) return new Price { Of = new List<Payer> { gear.Plainly() }, Missing = new List<string>() };
            string Kin(int n) => d.Known().FirstOrDefault(c => c.Deck == "Clockwork" && !Deck.IsAce(c) && c.Level == n)?.Slug;
            return new Price { Of = new List<Payer>(), Missing = Rounds(left).Select(Kin).ToList() };
        }

        /// The fewest gears of level three to five that bring the hand from here to twelve, or once round if it is too close.
        public static List<int> Rounds(int left)
        {
            int rest = left < 3 ? left + Book.Styles["Clockwork"].N : left;
            var gears = new List<int>();
            for (int i = (rest + 4) / 5; i > 0; i--)
            {
                int gear = Math.Min(5, rest - 3 * (i - 1));
                gears.Add(gear);
                rest -= gear;
            }
            return gears;
        }

        // ---- what the offering does where it is not simply given away
        static List<Ev> Rite(Duel d, string style, Card card, List<Payer> of)
        {
            int n = d.Player;
            var out_ = new List<Ev>();
            switch (style)
            {
                case "Egypt": // the fallen go under the deck
                    foreach (var x in of) out_.Add(d.Unearth(n, x.Id.Value));
                    out_.AddRange(d.Become(card, new List<Payer>()));
                    return out_;
                case "Dino": // the prey is gone: it lies under its owner's deck; whoever has eaten it grows
                    foreach (var x in of) if (x.Id != null) out_.Add(d.Unearth(1 - n, x.Id.Value));
                    out_.AddRange(d.Become(card, of.Where(x => x.Z != null).ToList()));
                    return out_;
                case "Myth": // they turn open to defence and carry him from now on: Column. As their owner's turn begins without him they are statues again.
                    foreach (var x in of)
                    {
                        var m = d.Me.Field[x.Z.Value];
                        m.Column = m.Turned = true;
                        m.Pos = "def";
                        m.Hidden = m.Known = false;
                        out_.Add(new Ev("offer", n, x.Z) { Slug = m.Slug, Stay = true });
                    }
                    out_.AddRange(d.Become(card, new List<Payer>()));
                    return out_;
                default:
                    return d.Become(card, of);
            }
        }
    }
}
