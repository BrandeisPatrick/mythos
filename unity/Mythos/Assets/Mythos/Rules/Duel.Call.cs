// Calling the great ones, and taking them apart. Everything the screen and the computer want to know about it is in Recipe.
using System;
using System.Collections.Generic;
using System.Linq;

namespace Mythos.Rules
{
    public partial class Duel
    {
        /// Is this the card that calls a great one?
        public bool Brings(string kind) => kind == "make";

        /// The way in which the deck of p calls, or null.
        string Way(int p) => Book.StyleOf(Side[p].Style)?.Call;

        /// What this one is made of just now. Of: zones of p's table and cards of the hand; Missing: the slugs of what is not there; Ok: can it be called.
        /// Why: what else is in the way: "turn" (an ace comes from its owner's second turn on), "one" (it stands there already), "barred", "room".
        /// z: the hero for it. given: who is to pay, if the player has chosen them himself.
        public Recipe Recipe(Card card, int? z = null, int? p = null, List<Payer> given = null)
        {
            int who = p ?? Player;
            var s = Side[who];
            var x = Prices.From(this, Way(who), card, who, z, given);
            bool room = (!x.Stay && x.Of.Any(y => y.Z != null)) || Free(who) != null;
            bool ace = Deck.IsAce(Info(card));
            var great = Book.StyleOf(s.Style).Great;
            x.Card = card;
            if (Turn < 3 && (ace || (great != null && great.Contains(card.Slug)))) x.Why = "turn";
            else if (ace && Stood(who)) x.Why = "one";
            else if (s.Barred) x.Why = "barred";
            else if (x.Missing.Count == 0 && !room) x.Why = "room";
            x.Ok = x.Missing.Count == 0 && x.Why == null && Winner == null && s.Life > Fee(card) && (!Asks(card) || s.Hand.Count > 1);
            return x;
        }

        /// Does the ace of p stand there, or fly? There is never more than one on a side.
        public bool Stood(int p)
        {
            var s = Side[p];
            return s.Field.Any(m => m != null && Deck.IsAce(Info(m))) || (s.Sky != null && s.Sky.Any(x => Deck.IsAce(Info(x.M))));
        }

        /// Whoever waits beside the deck of p, with what it takes now.
        public List<Recipe> Calls(int? p = null)
        {
            int who = p ?? Player;
            string way = Way(who);
            return way == null ? new List<Recipe>() : Prices.Who(this, who, way).Select(c => Recipe(c, null, who)).ToList();
        }

        /// The aces that can be called now without a card.
        public List<Recipe> Hails() => Prices.Free(Way(Player)) ? Calls().Where(x => x.Ok).ToList() : new List<Recipe>();

        /// And that move itself. given: zones and cards of the hand that pay, or by itself, see Offer.
        public virtual List<Ev> Call(int @as, List<Payer> given = null)
        {
            string way = Way(Player);
            var card = Prices.Free(way) ? Me.Extra.Find(c => c.Id == @as) : null;
            Need(card != null, "Nobody of that kind waits there.");
            var x = Recipe(card, null, Player, given);
            Need(x.Ok, "You cannot call it now.");
            return Prices.Run(this, way, card, x.Of);
        }

        /// Can this one be called with a card of this kind? z: the hero for it.
        public bool CanMake(Card card, string kind = "make", int? z = null) => Brings(kind) && Way(Player) != null && Recipe(card, z).Ok;
        /// Whom a card of this kind can call now.
        public List<Card> Makes(string kind = "make") => Brings(kind) ? Calls().Where(x => x.Ok).Select(x => x.Card).ToList() : new List<Card>();

        /// What it needs may have gone while the spell was being answered: then nothing happens.
        List<Ev> Make(Card card, int? z, List<Payer> given)
        {
            var x = Recipe(card, z, Player, given);
            return x.Missing.Count > 0 || x.Why != null ? new List<Ev>() : Prices.Run(this, Way(Player), card, x.Of, given);
        }

        // ---- who pays
        /// Who pays for the ace of p: whoever has attacked first, then from the hand, then the weakest. given: only these, and all of them.
        public Recipe Offer(int p, List<Payer> given = null)
        {
            var price = Prices.Offer(this, p, given);
            if (price.Seats == null) return new Recipe { Of = price.Of, Missing = price.Missing, Stay = price.Stay };
            var l = Candidates(p, price);
            l = Lists.Sorted(l.Where(x => given == null || given.Any(x.Is)), (a, b) => a.Cost - b.Cost);

            var of = new List<Candidate>();
            var missing = new List<Seat>();
            int left = price.Hand;
            for (int i = 0; i < price.Seats.Count; i++)
            {
                var seat = price.Seats[i];
                bool hand = i > 0 && left > 0;
                int k = l.FindIndex(y => (seat.Yard ? y.Yard != null : y.Yard == null && (y.Z != null || hand)) && seat.Fits(Facts(y.Slug), y.M));
                if (k < 0)
                {
                    missing.Add(seat);
                    continue;
                }
                var x = Lists.Cut(l, k);
                if (x.Id != null && x.Yard == null) left--;
                of.Add(x);
            }
            // An empty zone, a repeat or an absent card never entered the list of candidates. Count every selection.
            bool unused = given != null && (l.Count > 0 || given.Count != of.Count);
            // what is missing is told by those of the deck that would fill it
            var had = of.Select(x => x.Slug).ToList();
            var names = new List<string>();
            foreach (var seat in unused ? price.Seats : missing)
            {
                var kin = Folk(seat.Yard ? price.Yard.Value : p).Where(c => seat.Fits(c, null)).ToList();
                string slug = (kin.Find(c => !had.Contains(c.Slug)) ?? kin.FirstOrDefault())?.Slug;
                had.Add(slug);
                names.Add(slug);
            }
            return new Recipe { Of = unused ? new List<Payer>() : of.Select(x => x.Plainly()).ToList(), Missing = names, Stay = price.Stay };
        }

        /// Everybody who could pay this price, from the table, the hand and a graveyard, with what it would cost p to give him.
        List<Candidate> Candidates(int p, Price price)
        {
            var s = Side[p];
            var l = new List<Candidate>();
            foreach (int z in Lists.Zones)
            {
                var m = s.Field[z];
                if (m == null || (m.Token && !price.Tokens) || Deck.IsAce(Info(m))) continue;
                l.Add(new Candidate { Z = z, M = m, Slug = m.Slug, Cost = (m.Attacked ? 0 : 1e5) + Atk(p, m) });
            }
            if (price.Hand > 0)
            {
                foreach (var c in s.Hand.Where(c => c.Slug != null)) l.Add(new Candidate { Id = c.Id, Slug = c.Slug, Cost = 5e4 + Info(c).Atk });
            }
            if (price.Yard != null)
            {
                foreach (var c in Side[price.Yard.Value].Grave.Where(c => c.Slug != null && !Deck.IsAce(Info(c)))) l.Add(new Candidate { Id = c.Id, Slug = c.Slug, Yard = price.Yard, Cost = Info(c).Atk });
            }
            if (price.First != null)
            {
                foreach (var x in l) x.Cost = price.First(this, x);
            }
            return l;
        }

        /// Everybody in the deck of q but the ace.
        List<Monster> Folk(int q)
        {
            string style = Side[q].Style == "Arcade" ? "Pixel" : Side[q].Style;
            return Known().Where(c => style != null && c.Deck == style && !Deck.IsAce(c)).ToList();
        }

        /// Another one pays instead: x takes the place of the last of them for whom that is right. Null: he cannot pay.
        public List<Payer> Trade(Card card, List<Payer> of, Payer x)
        {
            if (Way(Player) == "fusion") return null; // only offers accept individual swaps; a fixed fusion recipe always picks its own copies
            for (int i = of.Count - 1; i >= 0; i--)
            {
                var given = new List<Payer>(of);
                given[i] = x;
                if (Recipe(card, null, Player, given).Ok) return given;
            }
            return null;
        }

        /// What can go into something greater, in the order in which it is taken: the table before the hand, but nobody who could still strike in this battle; of equals the plainest.
        List<Candidate> Stuff(int p, List<Payer> given)
        {
            var s = Side[p];
            bool late = p == Player && Phase == "battle";
            var l = new List<Candidate>();
            foreach (int z in Lists.Zones)
            {
                var m = s.Field[z];
                if (m != null && !m.Token) l.Add(new Candidate { Z = z, Slug = m.Slug, Of = m.Of, Cost = (late && !m.Attacked ? 2000 : 0) + Info(m).Atk / 10.0 });
            }
            foreach (var c in s.Hand)
            {
                if (c.Slug != null) l.Add(new Candidate { Id = c.Id, Slug = c.Slug, Cost = 1000 + Info(c).Atk / 10.0 });
            }
            if (given != null) l.RemoveAll(x => !given.Exists(x.Is));
            return Lists.Sorted(l, (a, b) => a.Cost - b.Cost);
        }

        /// Certain ones (Book.Needs). A smaller dish that is part of the greater goes in whole.
        public Recipe Joins(Card card, int p, List<Payer> given = null)
        {
            var all = Info(card).Needs;
            var need = new List<string>(all);
            var of = new List<Candidate>();
            var l = Stuff(p, given);
            bool Take(IEnumerable<string> slugs)
            {
                var rest = new List<string>(need);
                foreach (string slug in slugs)
                {
                    if (!rest.Remove(slug)) return false;
                }
                need = rest;
                return true;
            }
            foreach (var x in Lists.Sorted(l.Where(y => y.Of != null), (a, b) => b.Of.Count - a.Of.Count))
            {
                if (x.Of.Count < all.Count && Take(x.Of.Select(c => c.Slug))) of.Add(x);
            }
            foreach (var x in l)
            {
                if (x.Of == null && Take(new[] { x.Slug })) of.Add(x);
            }
            // During battle a fresh monster usually stays. On a full table its copy in the hand can stay instead.
            if (need.Count == 0 && of.All(x => x.Z == null) && Free(p) == null)
            {
                var field = l.Find(x => x.Z != null && x.Of == null && all.Contains(x.Slug));
                if (field != null) of[of.FindIndex(x => x.Slug == field.Slug)] = field;
            }
            if (given != null && of.Count != given.Count) return new Recipe { Missing = all.ToList() };
            int At(Candidate x) => all.IndexOf(x.Of != null ? x.Of[0].Slug : x.Slug);
            return new Recipe { Of = Lists.Sorted(of, (a, b) => At(a) - At(b)).Select(x => x.Plainly()).ToList(), Missing = need };
        }

        /// A way to reach a sum of loops.
        sealed class Knot
        {
            public double Cost;
            public List<Candidate> Of = new List<Candidate>();
        }

        /// Any whose loops add up to his (Book.Loops): as few as possible. What is missing is told by the plainest dragons that would fill it.
        public Recipe Ties(Card card, int p, List<Payer> given = null)
        {
            int n = Book.LoopsOf(card.Slug);
            var best = new Knot[n + 1];
            best[0] = new Knot();
            // On a full table also keep the cheapest way to reach each sum using at least one field card.
            var field = Lists.Zones.All(z => !Vacant(p, z)) ? new Knot[n + 1] : null;
            void Add(Knot[] list, int sum, Knot b, Candidate x)
            {
                if (b == null) return;
                double cost = b.Cost + 1e4 + x.Cost;
                if (list[sum] != null && list[sum].Cost <= cost) return;
                list[sum] = new Knot { Cost = cost, Of = new List<Candidate>(b.Of) { x } };
            }
            foreach (var x in Stuff(p, given))
            {
                int v = Book.LoopsOf(x.Slug);
                if (v == 0 || v >= n) continue;
                for (int sum = n; sum >= v; sum--)
                {
                    Add(best, sum, best[sum - v], x);
                    if (field != null) Add(field, sum, (x.Z == null ? field : best)[sum - v], x);
                }
            }
            if (field?[n] != null && best[n].Of.All(x => x.Z == null)) best[n] = field[n];
            int has = n;
            while (best[has] == null) has--;
            var missing = new List<string>();
            int gap = n - has;
            while (gap > 0)
            {
                int most = gap;
                string slug = Book.LoopOrder.Last(k => Cards.ContainsKey(k) && Book.Loops[k] <= most && Book.Loops[k] < n && Book.Loops[k] < 4);
                missing.Add(slug);
                gap -= Book.Loops[slug];
            }
            if (given != null && missing.Count == 0 && best[has].Of.Count != given.Count)
                return new Recipe { Missing = new List<string> { Book.LoopOrder[0] } };
            var of = Lists.Sorted(best[has].Of, (a, b) => Book.LoopsOf(b.Slug) - Book.LoopsOf(a.Slug));
            return new Recipe { Of = of.Select(x => x.Plainly()).ToList(), Missing = missing };
        }

        /// The hero who takes this form: the one in zone z, or by itself one who can still strike.
        public Recipe Mask(Card card, int p, int? z = null)
        {
            string deck = Info(card).Deck;
            var field = Side[p].Field;
            var l = Lists.Zones.Where(x => field[x] != null && Info(field[x]).Deck == deck && (z == null || x == z));
            var q = Lists.Sorted(l, (a, b) => (field[a].Attacked ? 1 : 0) - (field[b].Attacked ? 1 : 0));
            if (q.Count > 0) return new Recipe { Of = new List<Payer> { new Payer(q[0], null) } };
            return new Recipe { Missing = new List<string> { Known().First(c => c.Deck == deck && !c.Extra).Slug } };
        }

        // ---- the great one comes
        /// They pay, and the ace stands where the first of them stood. keep: they are its fuel from now on (Card.Parts), otherwise they lie in the graveyard.
        public List<Ev> Become(Card card, List<Payer> of, bool keep = false)
        {
            int n = Player;
            var p = Me;
            int z = (of.Find(x => x.Z != null)?.Z ?? Free(n)).Value;
            var out_ = new List<Ev>();
            var fuel = new List<Card>();
            Lists.Cut(p.Extra, p.Extra.FindIndex(c => c.Id == card.Id));
            foreach (var x in of)
            {
                int k = p.Grave.Count;
                Ev e;
                if (x.Z == null)
                {
                    e = Pay(n, x.Id);
                    e.Part = true;
                }
                else
                {
                    e = Destroy(n, x.Z.Value, "fuse");
                }
                out_.Add(e);
                if (!keep) continue;
                foreach (var c in Lists.Cut(p.Grave, k, p.Grave.Count)) fuel.Add(new Card { Slug = c.Slug, Id = c.Id });
                e.Kept = true;
            }
            var ace = Fresh(card, "atk");
            if (Book.StyleOf(p.Style).Quick) ace.Late = null;
            if (keep)
            {
                ace.Parts = fuel;
                int by = Adds(n) * fuel.Count;
                Deeds.Grown(ace, by, by);
            }
            p.Field[z] = ace;
            out_.Add(new Ev("summon", n, z) { Slug = card.Slug, Fuse = true });
            out_.AddRange(Moment(new Chain { When = "summon", Z = z }));
            return out_;
        }

        /// Does it hold what it is made of (Card.Of) until it falls or is taken apart?
        public bool Dish(Card x) => Book.LoopsOf(x.Slug) > 1 || (Info(x).Deck == "Kitchen" && Info(x).Needs != null);

        /// The same card as it waits beside the deck.
        static Card Waiting(Card c)
        {
            var great = c.Clone();
            great.Extra = true;
            return great;
        }

        /// They become one, from the table and from the hand. It stands where one of them stood.
        public List<Ev> Merge(Card card, List<Payer> of)
        {
            int n = Player;
            var p = Me;
            var was = (Card[])p.Field.Clone();
            bool keep = Dish(card);
            bool knot = Book.LoopsOf(card.Slug) > 0;
            var own = of.Where(x => x.Z != null).Select(x => x.Z.Value).ToList();
            var fed = Feeds(own, card);
            var out_ = new List<Ev>();
            var parts = new List<Card>();
            Lists.Cut(p.Extra, p.Extra.FindIndex(c => c.Id == card.Id));
            foreach (var x in of)
            {
                if (x.Z == null)
                {
                    var paid = Pay(n, x.Id);
                    paid.Part = true;
                    paid.Kept = keep;
                    out_.Add(paid);
                    if (keep) parts.Add(Lists.Cut(p.Grave, -1));
                    continue;
                }
                int k = p.Grave.Count;
                var m = was[x.Z.Value];
                var e = Destroy(n, x.Z.Value, "fuse");
                e.Kept = keep;
                out_.Add(e);
                if (!keep) continue;
                var self = Lists.Cut(p.Grave, k, p.Grave.Count).Last();
                if (m.Of == null)
                {
                    parts.Add(self);
                }
                else if (knot)
                {
                    var tied = Waiting(self);
                    tied.Of = m.Of;
                    parts.Add(tied);
                }
                else
                {
                    p.Extra.Add(Waiting(self));
                    parts.AddRange(m.Of);
                }
            }
            own = Lists.Sorted(own, (a, b) => knot && Beside(n, a) != Beside(n, b) ? Beside(n, b) - Beside(n, a) : a - b);
            int z = own.Count > 0 ? own[0] : Free(n).Value;
            var one = Fresh(card, "atk");
            if (keep) one.Of = parts;
            p.Field[z] = one;
            out_.Add(new Ev("summon", n, z) { Slug = card.Slug, Fuse = true });
            out_.AddRange(Feast(fed, z));
            out_.AddRange(Moment(new Chain { When = "summon", Z = z }));
            return out_;
        }

        // ---- another shape of the hero (role "form")
        /// Does this form cost a card of the hand, the one that is missed least?
        public bool Asks(Card card)
        {
            var f = EffectOf(card.Slug);
            return f?.Cost == "card" && f.When != "main";
        }

        /// The life it costs to bring it.
        public int Fee(Card card)
        {
            var f = EffectOf(card.Slug);
            return f?.Cost == "life" && f.When != "main" ? f.Pay : 0;
        }

        /// The hero in zone q takes this form. The same hero: his strength from cards, his position and what he has done stay with him.
        public List<Ev> Change(Card card, int q, int? id = null)
        {
            int n = Player;
            var p = Me;
            int fee = Fee(card);
            var out_ = fee > 0 ? Owe(Hurt(n, fee), new Source { P = n, Slug = card.Slug }) : new List<Ev>();
            if (Asks(card) && p.Hand.Count > 0) out_.Add(Pay(n, p.Hand.Any(c => c.Id == id) ? id : null));
            p.Extra.Remove(card);
            var m = p.Field[q];
            var left = Fx(m)?.When == "leave" ? m.Clone() : null;
            var was = new Card { Type = "monster", Slug = m.Slug, Id = m.Id };
            if (Info(m).Extra) p.Extra.Add(Waiting(was));
            else m.Under = was;
            Unmark(n, m);
            m.Id = card.Id;
            m.Slug = card.Slug;
            m.Hidden = m.Known = false;
            out_.Add(new Ev("summon", n, q) { Slug = card.Slug, Form = was.Slug });
            if (left != null) out_.AddRange(Fire("leave", n, left, q));
            out_.AddRange(Moment(new Chain { When = "summon", Z = q }));
            return out_;
        }

        // ---- taking apart
        /// Can the dish or the knot in this zone be taken apart now?
        public bool CanSplit(int z)
        {
            var m = Me.Field[z];
            return (Is(Player, "Kitchen") || (Is(Player, "Topology") && Free(Player) != null)) && !Me.Pulled && Winner == null && Open(m) && m.Of != null;
        }

        /// On its own place and the free ones; who finds none goes to the hand, a smaller knot among them to its own place and its dragons to the hand.
        public virtual List<Ev> Split(int z)
        {
            Need(CanSplit(z), "You cannot take that apart now.");
            int n = Player;
            var p = Me;
            string pos = p.Field[z].Pos;
            var of = p.Field[z].Of;
            int k = p.Grave.Count;
            var gone = Destroy(n, z, "split");
            gone.Kept = true;
            var out_ = new List<Ev> { gone };
            p.Pulled = true;
            void Home(Card x)
            {
                var c = x.Clone();
                c.Of = null;
                if (x.Of != null)
                {
                    p.Extra.Add(Waiting(c));
                    foreach (var y in x.Of) Home(y);
                    return;
                }
                Stow(n, "hand", c);
                if (p.Hand.Contains(c)) out_.Add(new Ev("draw", n) { Card = c });
            }
            p.Extra.Add(Waiting(Lists.Cut(p.Grave, k, p.Grave.Count).Last()));
            foreach (var c in of)
            {
                int? to = z;
                if (p.Field[z] != null) to = Lists.First(new[] { z - 1, z + 1 }, q => q >= 0 && q < Rule.Zones && Vacant(n, q)) ?? Free(n);
                if (to == null)
                {
                    Home(c);
                    continue;
                }
                out_.Add(Rise(n, c, pos, "split", to));
                if (c.Of != null) p.Field[to.Value].Of = c.Of;
            }
            return out_;
        }

        /// What brings the cook closest to the next dish, out of the deck: the card that cooks, if he holds none; then what the best dish within reach still lacks, then whatever he has none of.
        public List<string> Lacks()
        {
            int n = Book.Styles["Kitchen"].Sign.N;
            var p = Me;
            var left = p.Deck.Where(c => c.Slug != null).Select(c => c.Slug).ToList();
            var had = p.Hand.Select(c => c.Slug).ToList();
            foreach (var m in p.Field)
            {
                if (m == null) continue;
                if (m.Of != null) had.AddRange(m.Of.Select(c => c.Slug));
                else had.Add(m.Slug);
            }
            var out_ = new List<string>();
            if (!p.Hand.Any(c => c.Kind == "make") && p.Deck.Any(c => c.Kind == "make")) out_.Add("make");
            void Want(string slug)
            {
                int i = left.IndexOf(slug);
                if (i < 0 || out_.Count >= n) return;
                left.RemoveAt(i);
                out_.Add(slug);
            }
            List<string> Short(List<string> needs)
            {
                var h = new List<string>(had);
                return needs.Where(slug => !h.Remove(slug)).ToList();
            }
            List<string> near = null;
            int most = 0;
            foreach (var c in p.Extra)
            {
                if (!Dish(c)) continue;
                var l = Short(Info(c).Needs);
                if (l.Count == 0 || l.Count > n - out_.Count || !l.All(left.Contains)) continue;
                if (near != null && Info(c).Atk <= most) continue;
                near = l;
                most = Info(c).Atk;
            }
            if (near != null) near.ForEach(Want);
            var dishes = Lists.Sorted(Book.NeedOrder.Where(slug => Book.Needs[slug][0] == "bun"), (a, b) => Book.Needs[b].Count - Book.Needs[a].Count);
            string great = dishes.Find(slug => p.Extra.Any(c => c.Slug == slug));
            had.AddRange(out_);
            if (great != null) Short(Book.Needs[great]).ForEach(Want);
            foreach (string slug in left.Distinct().ToList())
            {
                if (!had.Contains(slug) && !out_.Contains(slug)) Want(slug);
            }
            left.ToList().ForEach(Want);
            return out_;
        }
    }
}
