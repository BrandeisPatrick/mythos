// Cards and life: where a card goes, who comes to the table without being summoned, who leaves it, and what each deck keeps count of.
using System;
using System.Collections.Generic;
using System.Linq;

namespace Mythos.Rules
{
    /// One zone of one side.
    public sealed class Spot
    {
        public int P, Z;
        public Spot(int p, int z) { P = p; Z = z; }
    }

    /// A card and the pile it lies in: "hand", "deck" or "grave".
    public sealed class Found
    {
        public string From;
        public Card Card;
    }

    public partial class Duel
    {
        // ---- places
        /// Nobody stands there, and nobody lies wrapped there.
        public bool Vacant(int p, int z) => Side[p].Field[z] == null && Side[p].Tomb[z] == null;

        /// The free zone somebody comes to by itself: the middle first; those who fight side by side close up. Null if there is none.
        public int? Free(int p)
        {
            var l = new[] { 2, 1, 3, 0, 4 }.Where(q => Vacant(p, q)).ToList();
            if (l.Count == 0) return null;
            return Side[p].Style == "Topology" ? Lists.Sorted(l, (a, b) => Beside(p, b) - Beside(p, a))[0] : l[0];
        }

        /// The pile with this name.
        List<Card> Pile(int p, string name)
        {
            var s = Side[p];
            return name == "hand" ? s.Hand : name == "deck" ? s.Deck : s.Grave;
        }

        /// A monster as it stands when it has just come: it has done nothing, and may not turn. Late: after the first attack it waits until the next turn.
        Card Fresh(Card c, string pos) => new Card { Id = c.Id, Slug = c.Slug, Pos = pos, Turned = true, Late = Late };

        /// The turn, while the battle is on: whoever comes now waits.
        int? Late => Phase == "battle" ? Turn : (int?)null;

        static List<Ev> None() => new List<Ev>();

        // ---- the hand
        /// The place in the hand of the card that p misses least; -1 if none fits.
        public int Worst(int p, Func<Card, bool> ok = null)
        {
            var s = Side[p];
            int big = s.Hand.Count(c => c.Type == "monster" && Tier(c) > 0);
            bool room = s.Field.Any(m => m != null);
            double Worth(Card c, int i)
            {
                int again = s.Hand.FindIndex(x => (x.Slug ?? x.Kind) == (c.Slug ?? c.Kind)) < i ? 15 : 0;
                double worth;
                if (c.Kind == "make") worth = 55;
                else if (c.Type == "monster" && s.Style == "Kitchen") worth = 48;
                else if (c.Type == "monster") worth = Info(c).Atk / 60.0 + (Tier(c) > 0 ? (room ? 12 : 0) - 9 * (big - 1) : 0);
                else if (c.Kind == "way") worth = On(p) ? 0 : 90;
                else if (c.Kind == "field") worth = s.Ground != null ? 2 : 45;
                else if (c.Kind == "sign") worth = 50;
                else if (c.Kind == "draw") worth = 60;
                else if (c.Kind == "mend") worth = 25;
                else if (c.Kind == "burn") worth = 35;
                else worth = 42;
                return worth - again;
            }
            int worst = -1;
            for (int i = 0; i < s.Hand.Count; i++)
            {
                if (ok != null && !ok(s.Hand[i])) continue;
                if (worst < 0 || Worth(s.Hand[i], i) < Worth(s.Hand[worst], worst)) worst = i;
            }
            return worst;
        }

        /// A card from the hand is given for something, or put away: this one, or the one that is missed least.
        public Ev Pay(int p, int? id = null)
        {
            var s = Side[p];
            var card = Lists.Cut(s.Hand, id == null ? Worst(p) : s.Hand.FindIndex(c => c.Id == id));
            s.Grave.Add(card);
            return new Ev("drop", p) { Card = card, Own = true };
        }

        // ---- what a monster costs
        /// How many of your monsters it costs to bring this one. p: who brings it, by itself the player whose turn it is.
        public int Cost(Card card, int? p = null)
        {
            int who = p ?? Player;
            var c = Info(card);
            int n = Book.StyleOf(c.Deck)?.Ace != null ? 0 : Rule.Tributes(c.Level);
            if (n == 0) return 0;
            return Is(who, "Dragon") && Side[who].Field.Any(m => m != null && !m.Hidden && Bonded(m.Slug, card.Slug)) ? 0 : n;
        }

        /// The strongest dragon in p's deck whose rider stands open, or null.
        public Card Dragon(int p)
        {
            var s = Side[p];
            var l = s.Deck.Where(c => c.Slug != null && s.Field.Any(m => m != null && !m.Hidden && Bonded(m.Slug, c.Slug)));
            return Lists.Sorted(l, (a, b) => Info(b).Atk - Info(a).Atk).FirstOrDefault();
        }

        /// Do these two belong together, rider and dragon?
        public bool Bonded(string rider, string dragon) => Book.NeedOrder.Any(slug => Book.Needs[slug][0] == rider && Book.Needs[slug][1] == dragon);
        /// Some small ones count as two.
        public int Weight(Card m) => Fx(m)?.Deed == "double" && !m.Token ? 2 : 1;

        /// Do these monsters of yours pay for it? None of them may be given up in vain.
        public bool Pays(Card card, List<int> zones)
        {
            int n = Cost(card);
            var w = zones.Select(z => Weight(Me.Field[z])).ToList();
            int sum = w.Sum();
            return sum >= n && w.All(x => sum - x < n);
        }

        // ---- somebody comes
        /// A monster comes from the deck or the graveyard without a summon, to zone z or to a free one.
        public Ev Rise(int p, Card c, string pos, string from, int? z = null)
        {
            int at = (z ?? Free(p)).Value;
            Side[p].Field[at] = Fresh(c, pos);
            return new Ev("rise", p, at) { Slug = c.Slug, From = from };
        }

        /// The servants a deck can call (role "token"). As long as a deck has none of its own, the weakest of its small monsters stands in for them, at half its strength.
        public List<Monster> Servants(int p)
        {
            string style = Side[p].Style;
            var own = Known().Where(c => style != null && c.Deck == style).ToList();
            var l = own.Where(c => c.Role == "token").ToList();
            if (l.Count > 0) return l;
            return Lists.Sorted(own.Where(c => !c.Extra && Rule.Tributes(c.Level) == 0), (a, b) => (a.Atk + a.Defense) - (b.Atk + b.Defense)).Take(1).ToList();
        }

        /// One of them rises on a free place, in defence. It is a monster like any other, but belongs to nobody's cards: when it leaves the table it is gone.
        public List<Ev> Servant(int p)
        {
            int? z = Free(p);
            if (z == null) return None();
            var l = Servants(p);
            if (l.Count == 0) return None();
            var c = l[(int)Math.Floor(Rnd() * l.Count)];
            int Half(int n) => c.Role == "token" ? 0 : -Lists.Round(n / 200.0) * 100;
            var m = Fresh(new Card { Id = ++Ids, Slug = c.Slug }, "def");
            m.Plus = Half(c.Atk);
            m.Guard = Half(c.Defense);
            m.Token = true;
            Side[p].Field[z.Value] = m;
            return new List<Ev> { new Ev("summon", p, z) { Slug = c.Slug, Token = true } };
        }

        /// Sports: who in your deck changes places with the one in zone z: the goalkeeper if none stands there, else the strongest other player; or -1. Who is stuck stays.
        public int Bench(int z)
        {
            var deck = Me.Deck;
            var m = Me.Field[z];
            string first = Book.Styles["Sports"].First;
            if (m == null || m.Stuck != 0 || Tier(m) > 0) return -1;
            int k = Me.Field.Any(x => x?.Slug == first) ? -1 : deck.FindIndex(c => c.Slug == first);
            if (k >= 0) return k;
            int best = -1;
            for (int i = 0; i < deck.Count; i++)
            {
                var c = deck[i];
                if (c.Slug == null || c.Slug == m.Slug || c.Slug == first) continue;
                if (best < 0 || Info(c).Atk > Info(deck[best]).Atk) best = i;
            }
            return best;
        }

        /// A monster goes under its owner's deck, card i of the deck takes its place.
        public List<Ev> Swap(int z, int i, string pos, int? n = null)
        {
            int who = n ?? Player;
            var p = Side[who];
            var m = p.Field[z];
            var c = Lists.Cut(p.Deck, i);
            Unmark(who, m);
            p.Field[z] = null;
            Stow(who, "deck", new Card { Type = "monster", Slug = m.Slug, Id = m.Id });
            return new List<Ev> { new Ev("destroy", who, z) { Slug = m.Slug, Why = "return", Hidden = m.Hidden }, Rise(who, c, pos, "deck", z) };
        }

        /// Myth: the fallen statues of p, the best wall first.
        public List<Card> Ruins(int p) => Lists.Sorted(Side[p].Grave.Where(c => c.Type == "monster" && !Deck.IsAce(Info(c))), (a, b) => Info(b).Defense - Info(a).Defense);
        /// Garden: the fallen plants, the strongest first.
        public List<Card> Wilted(int p) => Lists.Sorted(Side[p].Grave.Where(c => c.Type == "monster" && !Deck.IsAce(Info(c))), (a, b) => Info(b).Atk - Info(a).Atk);
        /// Myth: the zones of p's columns.
        public List<int> Columns(int p) => Lists.Zones.Where(z => Side[p].Field[z]?.Column == true).ToList();

        // ---- Clockwork
        /// Where the hand would stand if this gear went into the clock now, by its zone or by its id: 1 to 12, or null if it cannot.
        public int? Winds(int? z = null, int? id = null)
        {
            var s = Me;
            if (s.Style != "Clockwork" || s.Pulled || s.Barred || Winner != null || s.Extra.Count == 0 || Stood(Player)) return null;
            var m = z == null ? s.Hand.Find(c => c.Slug != null && c.Id == id) : s.Field[z.Value];
            if (m == null || m.Token) return null;
            int full = Book.Styles["Clockwork"].N;
            int n = s.Count + Info(m).Level;
            if (n > full) return n - full;
            if (n < full) return n;
            return Recipe(s.Extra[0], null, Player, new List<Payer> { z == null ? new Payer(null, id) : new Payer(z, null) }).Ok ? n : (int?)null;
        }

        /// Once a turn a gear goes into the clock and to the graveyard.
        public List<Ev> Wind(Payer x)
        {
            int? now = Winds(x.Z, x.Id);
            int n = Player;
            var p = Me;
            Need(now != null, "You cannot wind the clock with that now.");
            if (now == Book.Styles["Clockwork"].N) return Call(p.Extra[0].Id, new List<Payer> { x });
            p.Pulled = true;
            p.Count = now.Value;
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
            e.Wind = true;
            var out_ = new List<Ev> { e, new Ev("count", n) { Now = now } };
            out_.AddRange(After());
            return out_;
        }

        /// Twelve o'clock: the last gear goes in, and he stands there. Then the clock begins again.
        public List<Ev> Strikes(Card card, List<Payer> of)
        {
            int p = Player;
            Me.Pulled = true;
            Me.Count = 0;
            var out_ = new List<Ev> { new Ev("count", p) { Now = Book.Styles["Clockwork"].N } };
            out_.AddRange(Become(card, of));
            out_.Add(new Ev("count", p) { Now = 0, Out = true });
            return out_;
        }

        // ---- small ones that wait
        /// Undead: where the next pupil of p comes from, and which card it is; or null. From the deck only as long as another card stays in it.
        public Found Pupil(int p, params string[] from)
        {
            foreach (string k in from)
            {
                var l = Pile(p, k);
                var c = l.Find(x => x.Slug != null && Info(x).Level == 1);
                if (c != null && (k != "deck" || l.Count > 1)) return new Found { From = k, Card = c };
            }
            return null;
        }

        /// The small monster that is taken from the graveyard, or else from the deck: there the strongest, where nothing else is said the weakest. from: "deck", only there.
        public Card Spare(string from = null)
        {
            List<Card> Small(List<Card> l) => Lists.Sorted(l.Where(c => c.Type == "monster" && Tier(c) == 0), (a, b) => Info(a).Atk - Info(b).Atk);
            if (from != null) return Small(Pile(Player, from)).LastOrDefault();
            return Small(Me.Grave).FirstOrDefault() ?? (Me.Deck.Count > 1 ? Small(Me.Deck).FirstOrDefault() : null);
        }

        /// Small monsters that may come to p from the deck (n: up to this attack) or the graveyard (not: who has just fallen), one of each kind, the best first.
        public List<Card> Comers(int p, string from, int? n = null, int? not = null)
        {
            if (Free(p) == null) return new List<Card>();
            bool deck = from == "deck";
            int Worth(Card c) => deck ? Info(c).Atk : Info(c).Defense;
            var l = Pile(p, from).Where(c => c.Type == "monster" && c.Id != not && Tier(c) == 0 && !Info(c).Extra && (!deck || n == null || Info(c).Atk <= n));
            var seen = new HashSet<string>();
            return Lists.Sorted(l, (a, b) => Worth(b) - Worth(a)).Where(c => seen.Add(c.Slug)).ToList();
        }

        /// This one comes to p's side.
        public Ev Fetch(int p, Card c)
        {
            string from = Side[p].Deck.Contains(c) ? "deck" : "grave";
            Pile(p, from).Remove(c);
            return Rise(p, c, "def", from);
        }

        /// Somebody comes from this pile. Where a screen can show the choice (Choice) his owner chooses; without it, and for the computer, the best comes by itself.
        public List<Ev> Bid(int p, string from, int? n = null, int? not = null)
        {
            var l = Comers(p, from, n, not);
            if (l.Count == 0) return None();
            if (Choice && Minds[p] == Mindset.Ask && l.Count > 1)
            {
                Side[p].Due.Add(new Due { From = from, N = from == "deck" ? n : null, Not = not });
                return new List<Ev> { new Ev("choose", p) { From = from } };
            }
            return new List<Ev> { Fetch(p, l[0]) };
        }

        /// The plain hero.
        public bool Novice(Card c) => c.Type == "monster" && !Info(c).Extra;
        /// The pile where the next one waits, or null.
        public List<Card> Rookie(int p)
        {
            var s = Side[p];
            if (s.Grave.Any(Novice)) return s.Grave;
            if (s.Deck.Count > 1 && s.Deck.Any(Novice)) return s.Deck;
            return s.Hand.Any(Novice) ? s.Hand : null;
        }

        /// Last Stand: he comes to p's side, ready to strike in his own turn, on guard in the rival's.
        public List<Ev> Rally(int p)
        {
            var s = Side[p];
            var l = Rookie(p);
            var c = Lists.Cut(l, l.FindIndex(Novice));
            int by = Book.Styles["Hero"].Sign.N * s.Grave.Count(x => x.Type == "monster" && Info(x).Role == "form");
            var e = Rise(p, c, p == Player ? "atk" : "def", l == s.Grave ? "grave" : l == s.Deck ? "deck" : "hand");
            var h = s.Field[e.Z.Value];
            h.Late = null;
            h.Plus += by;
            var out_ = new List<Ev> { e };
            if (by != 0) out_.Add(new Ev("boost", p, e.Z) { By = by });
            return out_;
        }

        /// A small one comes from the deck by itself, once a turn: the weakest, or the strongest.
        public List<Ev> Join(int p, string pos, bool strong = false)
        {
            var s = Side[p];
            if (s.Called || Free(p) == null) return None();
            Card c = null;
            foreach (var x in s.Deck)
            {
                if (x.Type != "monster" || Tier(x) > 0) continue;
                if (c == null || (strong ? Info(x).Atk > Info(c).Atk : Info(x).Atk < Info(c).Atk)) c = x;
            }
            if (c == null) return None();
            s.Called = true;
            s.Deck.Remove(c);
            return new List<Ev> { new Ev("style", p), Rise(p, c, pos, "deck") };
        }

        // ---- open and face-down
        /// A set monster turns over and does its trick.
        public List<Ev> Reveal(int p, Card m)
        {
            if (!m.Hidden) return None();
            m.Hidden = false;
            m.Known = false;
            return Fire("flip", p, m, Array.IndexOf(Side[p].Field, m));
        }

        /// The Night Parade: whoever pays and lies face-down turns over first, from left to right, each with its trick. If that ends the duel, nobody comes.
        public List<Ev> Parade(Card card, List<Payer> of)
        {
            int n = Player;
            var out_ = new List<Ev>();
            foreach (int z in of.Select(x => x.Z.Value).OrderBy(z => z).ToList())
            {
                var m = Me.Field[z];
                if (m.Hidden)
                {
                    out_.Add(new Ev("position", n, z) { Pos = m.Pos, Slug = m.Slug, Forced = true });
                    out_.AddRange(Reveal(n, m));
                }
                if (Winner != null) return out_;
            }
            out_.AddRange(Become(card, of));
            return out_;
        }

        /// It turns face-down in defence, and not back again in this turn. Known: both have seen what it is.
        public Ev Veil(int p, int z)
        {
            var m = Side[p].Field[z];
            m.Hidden = m.Known = m.Turned = true;
            m.Pos = "def";
            return new Ev("position", p, z) { Pos = "def", Hidden = true, Slug = m.Slug };
        }

        /// Zone of the open monster with the highest attack, not above max; -1 if there is none. Nobody but its owner knows what a face-down one is.
        public int Top(int p, int? max = null)
        {
            var f = Side[p].Field;
            int best = -1;
            for (int q = 0; q < f.Length; q++)
            {
                if (f[q] == null || f[q].Hidden || (max != null && Atk(p, f[q]) > max)) continue;
                if (best < 0 || Atk(p, f[q]) > Atk(p, f[best])) best = q;
            }
            return best;
        }

        /// The zones of the open monsters, the one with the highest attack first.
        public List<int> Ranks(int p)
        {
            var f = Side[p].Field;
            return Lists.Sorted(Lists.Zones.Where(z => f[z] != null && !f[z].Hidden), (x, y) => Atk(p, f[y]) - Atk(p, f[x]));
        }

        // ---- cards behind the monsters
        /// Cards behind the monsters are blown away. list: their zones, 5 is the ground. The card it was meant for may have been opened meanwhile.
        public List<Ev> Blow(int p, List<int> list)
        {
            var f = Side[p];
            var l = list.Where(i => (i == 5 ? f.Ground : f.Back[i]) != null).ToList();
            if (l.Count == 0) return None();
            foreach (int i in l)
            {
                var c = (i == 5 ? f.Ground : f.Back[i]).Clone();
                c.Up = false;
                f.Grave.Add(c);
                if (i == 5) f.Ground = null;
                else f.Back[i] = null;
            }
            return new List<Ev> { new Ev("gale", p) { N = l.Count, AtList = l, Ground = l.Contains(5) } };
        }

        /// Where they lie, in the order in which an effect that chooses by itself takes them: set cards, open ones, the ground.
        public List<int> Behind(int p)
        {
            var s = Side[p];
            var l = Lists.Zones.Where(i => s.Back[i] != null).OrderBy(i => s.Back[i].Up ? 1 : 0).ToList();
            if (s.Ground != null) l.Add(5);
            return l;
        }

        // ---- somebody goes
        /// A card goes back to the hand or the deck; a fused monster always to its own place.
        public void Stow(int p, string where, Card c)
        {
            if (c.Type == "monster" && (Info(c).Extra || Book.LoopsOf(c.Slug) > 3))
            {
                var great = c.Clone();
                great.Extra = true;
                Side[p].Extra.Add(great);
                return;
            }
            Pile(p, where).Add(c);
        }

        /// A monster goes back to its owner's hand. A servant is gone.
        public Ev Bounce(int p, int z)
        {
            bool hidden = Side[p].Field[z].Hidden, token = Side[p].Field[z].Token;
            var e = Destroy(p, z, "return");
            var g = Side[p].Grave;
            if (!token)
            {
                var self = Lists.Cut(g, -1);
                var under = e.Under != null ? Lists.Cut(g, -1) : null;
                Stow(p, "hand", self);
                if (under != null) Stow(p, "hand", under);
            }
            if (hidden) e.Hidden = true;
            return e;
        }

        /// Somebody is taken out of p's graveyard and goes back into his deck, underneath.
        public Ev Unearth(int p, int id)
        {
            var g = Side[p].Grave;
            var c = Lists.Cut(g, g.FindIndex(x => x.Id == id));
            Stow(p, "deck", c);
            return new Ev("offer", p) { Id = id, Slug = c.Slug, Yard = true };
        }

        /// What is tied or cooked together, one by one.
        static List<Card> Loose(List<Card> of)
        {
            var l = new List<Card>();
            if (of == null) return l;
            foreach (var x in of)
            {
                l.AddRange(Loose(x.Of));
                var c = x.Clone();
                c.Of = null;
                l.Add(c);
            }
            return l;
        }

        /// A monster leaves the table. why: "battle", "trap", "effect", "spell"; or it is not destroyed at all: "tribute", "fuse", "split", "return".
        /// Token of the event: a servant goes to no graveyard. Under: the hero in this form.
        public Ev Destroy(int p, int z, string why)
        {
            var s = Side[p];
            var m = s.Field[z];
            bool paid = why == "tribute" || why == "fuse" || why == "split";
            bool ruin = !paid && why != "return";
            if (s.Shield && ruin) return new Ev("style", p) { Kind = "sign" }; // the shields hold
            if (s.Style == "Hero" && ruin && !(m.Under != null && why == "battle")) s.Lost = true; // see After()
            if (Fx(m)?.Deed == "land" && ruin) Throw(s, new Thrown { Slug = m.Slug, Z = z }); // see Land()
            bool free = s.Style == "Fish" && !paid && m.Parts != null;
            if (free) foreach (var c in m.Parts) Throw(s, new Thrown { C = new Card { Type = "monster", Slug = c.Slug, Id = c.Id } });
            Unmark(p, m);
            s.Field[z] = null;
            var loose = Loose(m.Of);
            if (!m.Token)
            {
                if (m.Under != null) s.Grave.Add(m.Under);
                s.Grave.AddRange(loose);
                if (!free && m.Parts != null) foreach (var c in m.Parts) s.Grave.Add(new Card { Type = "monster", Slug = c.Slug, Id = c.Id });
                s.Grave.Add(new Card { Type = "monster", Slug = m.Slug, Id = m.Id });
            }
            var e = new Ev("destroy", p, z) { Slug = m.Slug, Why = why, Token = m.Token, Under = m.Under?.Id };
            if ((m.Parts != null && m.Parts.Count > 0) || m.Of != null) e.Parts = m.Parts != null ? m.Parts.Count : loose.Count;
            return e;
        }

        static void Throw(Side s, Thrown x)
        {
            s.Thrown = new List<Thrown>(s.Thrown ?? new List<Thrown>()) { x }; // a new list: a copy of the duel may still hold the old one
        }

        /// The fallen monsters of p that may stand again, the strongest first: no second ace beside the one that stands.
        public List<Card> Lost(int p)
        {
            bool one = Stood(p);
            return Lists.Sorted(Side[p].Grave.Where(c => c.Type == "monster" && !(one && Deck.IsAce(Info(c)))), (a, b) => Info(b).Atk - Info(a).Atk);
        }

        /// Whoever leaves the table or becomes another one is rid of the mark of the ships, also if the same card comes back; and with the flagship it goes out.
        public void Unmark(int p, Card m)
        {
            var s = Side[1 - p];
            if (s.Mark == m.Id) s.Mark = null;
            if (Fx(m)?.Deed == "mark") Side[p].Mark = null;
        }

        /// Several are destroyed by one card. That the shields of a side hold is said once.
        public List<Ev> Raze(List<Spot> list, string why = "spell")
        {
            bool held = false;
            var out_ = new List<Ev>();
            foreach (var x in list)
            {
                var e = Destroy(x.P, x.Z, why);
                if (e.E != "destroy")
                {
                    if (held) continue;
                    held = true;
                }
                out_.Add(e);
            }
            return out_;
        }

        // ---- life
        /// Which card is behind a change of life that is not the blow itself: a monster's effect (Slug), a spell or a deck's power (Kind).
        public List<Ev> Owe(List<Ev> out_, Source src)
        {
            foreach (var e in out_)
            {
                if (e.E == "life" && !e.Blow && e.Src == null) e.Src = src;
            }
            return out_;
        }

        /// p gains life.
        public List<Ev> Gain(int p, int n)
        {
            var s = Side[p];
            s.Life += n;
            return new List<Ev> { new Ev("life", p) { By = n, Now = s.Life } };
        }

        /// p loses life, and with the last of it the duel.
        public List<Ev> Hurt(int p, int n)
        {
            var s = Side[p];
            s.Life = Math.Max(0, s.Life - n);
            var out_ = new List<Ev> { new Ev("life", p) { By = -n, Now = s.Life } };
            if (s.Life == 0) out_.AddRange(End(1 - p, "life"));
            return out_;
        }

        // Conditions use public board state, plus the owner's own hand count.
        bool SkillReady(int p,Card m,string condition)
        {
            if(condition==null)return true;
            var own=Side[p];
            var foe=Side[1-p];
            bool Ally(Card x) => x!=null && x!=m && !x.Hidden;
            return condition switch {
                "wound" => own.Count>=6,
                "alone" => !own.Field.Any(Ally),
                "another" => own.Field.Any(Ally),
                "vacant" => !own.Field.Any(x=>x!=null),
                "company" => foe.Field.Count(x=>x!=null)>=2,
                "pair" => own.Field.Any(x=>Ally(x) && Info(x).Level==Info(m).Level),
                "three" => own.Field.Count(x=>x!=null)>=3,
                "covered" => own.Back.Any(x=>x!=null && !x.Up),
                "back" => foe.Back.Any(x=>x!=null),
                "behind" => own.Life<foe.Life,
                "ahead" => own.Life>foe.Life,
                "critical" => own.Life<=4000,
                "lowHand" => own.Hand.Count<=2,
                "spell" => own.Grave.Any(x=>x.Kind!=null),
                "grave" => own.Grave.Count(x=>x.Slug!=null)>=2,
                "guard" => own.Field.Any(x=>Ally(x) && x.Pos=="def"),
                _ => throw new InvalidOperationException("Unknown skill condition "+condition)
            };
        }

        /// A monster's own effect, if this is its moment. x: the zone of the monster it fought.
        public List<Ev> Fire(string when, int p, Card m, int? z, int? x = null)
        {
            var f = Fx(m);
            if (f?.When != when || Winner != null || !SkillReady(p,m,f.Condition)) return None();
            var done = Owe(Deeds.Do(f.Deed, this, p, f.N, m, z, x), new Source { P = p, Slug = m.Slug });
            if (done.Count == 0) return done;
            var out_ = new List<Ev> { new Ev("effect", p, z) { Slug = m.Slug } };
            out_.AddRange(done);
            return out_;
        }
    }
}
