// A turn from its start to its end: drawing, what waits for the turn to begin, and what is left to do when everything else is done.
using System;
using System.Collections.Generic;
using System.Linq;

namespace Mythos.Rules
{
    public partial class Duel
    {
        /// The turn of Player begins.
        public List<Ev> Begin()
        {
            var p = Me;
            Turn++;
            Phase = "main";
            p.Summoned = p.Shield = p.Pulled = false;
            Studied = false;
            foreach (var s in Side) s.Called = s.Lost = false;
            foreach (var m in p.Field)
            {
                if (m == null) continue;
                m.Attacked = m.Again = m.Fought = m.Used = m.Calm = m.Turned = false;
                if (p.Style == "Garden" && !Deck.IsAce(Info(m))) m.Leaf = 1; // whoever has stood since the last turn is in bloom
            }
            if (!Stood(Player))
            {
                foreach (var m in p.Field) if (m != null) m.Column = false; // nothing to carry any more
            }
            var out_ = Alight();
            if (p.Deck.Count == 0)
            {
                out_.AddRange(End(1 - Player, "deck"));
                return out_;
            }
            out_.AddRange(DrawForTurn(p));
            // help for whoever has lost the table, but not for the leader and not when the deck runs short
            if (Turn > 2 && p.Deck.Count >= Rule.Spare && p.Life <= Foe.Life && p.Field.All(m => m == null) && Foe.Field.Any(m => m != null))
            {
                var more = Lists.Cut(p.Deck, 0);
                p.Hand.Add(more);
                out_.Add(new Ev("draw", Player) { Card = more, Help = true });
            }
            out_.AddRange(Upkeep());
            if (Winner == null && Ask == null) out_.AddRange(Draft());
            return out_;
        }

        /// The card of the turn. The manager drafts later instead, and the hero draws a change if he holds none.
        List<Ev> DrawForTurn(Side p)
        {
            var out_ = new List<Ev>();
            if (p.Style == "Sports") return out_;
            Predicate<Card> change = c => c.Kind == "make";
            List<Card> mask = null;
            if (Is(Player, "Hero") && p.Field.Any(m => m != null) && !p.Hand.Exists(change))
            {
                mask = p.Grave.Exists(change) ? p.Grave : p.Deck.Exists(change) ? p.Deck : null;
            }
            var card = mask != null ? Lists.Cut(mask, mask.FindIndex(change)) : Lists.Cut(p.Deck, 0);
            p.Hand.Add(card);
            if (mask != null) out_.Add(new Ev("style", Player));
            out_.Add(new Ev("draw", Player) { Card = card });
            return out_;
        }

        /// Sports: instead of drawing, the manager sees the next three different players of the deck. One is taken, the others go under the deck; so they come round again, and the spells stay on top for whatever draws a card.
        public List<Ev> Draft()
        {
            var p = Me;
            if (p.Style != "Sports") return new List<Ev>();
            var l = new List<Card>();
            foreach (var c in p.Deck)
            {
                if (l.Count == Book.Styles["Sports"].Offer) break;
                if (c.Type == "monster" && !l.Any(x => x.Slug == c.Slug)) l.Add(c);
            }
            if (l.Count == 0) l.Add(p.Deck[0]);
            var ids = l.Select(c => c.Id).ToList();
            if (Choice && Minds[Player] == Mindset.Ask && l.Count > 1)
            {
                Ask = new Ask { P = Player, When = "draft", Ids = ids };
                return new List<Ev> { Asked(Ask) };
            }
            return Sign(ids, Mind.Scout(this, l).Id);
        }

        /// One of the players on offer is taken, the others go under the deck.
        public List<Ev> Sign(List<int> ids, int id)
        {
            var p = Me;
            var l = ids.Select(x => Lists.Cut(p.Deck, p.Deck.FindIndex(c => c.Id == x))).ToList();
            var card = l.First(c => c.Id == id);
            p.Deck.AddRange(l.Where(c => c != card));
            p.Hand.Add(card);
            return new List<Ev> { new Ev("draw", Player) { Card = card, Draft = true } };
        }

        /// The same as an event for the screen.
        static Ev Asked(Ask q) => new Ev("ask", q.P, q.Z) { When = q.When, Kind = q.Kind, T = q.T, May = q.May, Ids = q.Ids };

        /// Two birds fly up together and are in the sky as one from now on: at the start of their owner's next turn the ace comes down where the first of them stood. From: the zones they left.
        public List<Ev> TakeOff(Card card, List<Payer> of)
        {
            int n = Player;
            var p = Me;
            var out_ = new List<Ev> { new Ev("style", n) };
            var two = new List<Card>();
            foreach (var x in of)
            {
                int z = x.Z.Value;
                var m = p.Field[z];
                Unmark(n, m);
                p.Field[z] = null;
                out_.Add(new Ev("soar", n, z) { Slug = m.Slug, Id = m.Id });
                two.Add(new Card { Slug = m.Slug, Id = m.Id });
            }
            Lists.Cut(p.Extra, p.Extra.FindIndex(c => c.Id == card.Id));
            var ace = new Card { Id = card.Id, Slug = card.Slug, Pos = "atk", Parts = two };
            p.Sky = new List<Flight>(p.Sky ?? new List<Flight>()) { new Flight { M = ace, Z = of[0].Z.Value, From = of.Select(x => x.Z.Value).ToList() } };
            out_.AddRange(After());
            return out_;
        }

        /// Whoever is in the air comes back at the start of its owner's turn: to its own zone, or to another; who finds none stays up.
        public List<Ev> Alight()
        {
            var p = Me;
            int n = Player;
            var out_ = new List<Ev>();
            if (p.Sky == null || p.Sky.Count == 0) return out_;
            var up = p.Sky;
            p.Sky = new List<Flight>();
            foreach (var x in up)
            {
                int? place = Vacant(n, x.Z) ? x.Z : Free(n);
                if (place == null)
                {
                    p.Sky.Add(x);
                    continue;
                }
                var m = x.M.Clone();
                m.Attacked = m.Fought = m.Used = m.Calm = m.Turned = m.Again = false;
                m.Stuck = 0;
                m.Late = null;
                p.Field[place.Value] = m;
                if (x.From != null) out_.Add(new Ev("summon", n, place) { Slug = m.Slug, Fuse = true, Air = true });
                else out_.Add(new Ev("alight", n, place) { Slug = m.Slug, Id = m.Id });
            }
            return out_;
        }

        /// Aim was taken in the last turn: now the shots fall on those who still stand open, also if the ship itself is lost. Z of the event: the ship, or null.
        public List<Ev> Shots()
        {
            var out_ = new List<Ev>();
            if (Me.Aims == null || Me.Aims.Count == 0) return out_;
            var l = Me.Aims;
            Me.Aims = new List<Aim>();
            foreach (var aim in l)
            {
                int t = Array.FindIndex(Foe.Field, x => x != null && x.Id == aim.Id && !x.Hidden);
                int z = Array.FindIndex(Me.Field, x => x != null && x.Id == aim.By && !x.Hidden);
                if (t < 0) continue;
                out_.Add(new Ev("shot", Player, z < 0 ? (int?)null : z) { T = t, Id = aim.Id, By = aim.By });
                out_.Add(Destroy(1 - Player, t, "effect"));
            }
            return out_;
        }

        /// What the deck's own rule does at the start of the turn, and the effects of monsters that wait for it.
        public List<Ev> Upkeep()
        {
            var out_ = Shots();
            out_.AddRange(Land());
            if (Winner != null) return out_;
            out_.AddRange(Power1());
            for (int z = 0; z < Me.Field.Length; z++)
            {
                var m = Me.Field[z];
                if (m != null && !m.Hidden) out_.AddRange(Fire("turn", Player, m, z));
            }
            out_.AddRange(After()); // whoever fell or came just now has the same rights as in a turn
            return out_;
        }

        /// Trooper: they have held out, and the next one lands.
        public List<Ev> Power1()
        {
            if (Me.Style == "Trooper" && Me.Field.Any(m => m != null) && !Stood(Player)) return Join(Player, "def", true);
            return new List<Ev>();
        }

        /// The turn ends and the other one begins. away: the cards you put away yourself if you hold more than six; what is still too much goes by worth.
        public List<Ev> Finish(List<int> away = null)
        {
            if (Winner != null) return new List<Ev>();
            int over = Me.Hand.Count - Rule.Most;
            var l = (away ?? new List<int>()).Distinct().ToList();
            Need(l.Count == 0 || (l.Count <= over && l.All(id => Me.Hand.Any(c => c.Id == id))), "You cannot put these away.");
            int p = Player;
            var out_ = new List<Ev>();
            for (int i = 0; i < over; i++) out_.Add(Pay(p, i < l.Count ? l[i] : (int?)null));
            foreach (var m in Me.Field)
            {
                if (m == null) continue;
                m.Dash = 0;
                m.Twice = m.Past = false;
                if (m.Stuck != 0) m.Stuck--;
            }
            Me.Hushed = Me.Barred = false;
            Player = 1 - p;
            out_.Add(new Ev("turn", Player));
            out_.AddRange(Begin());
            return out_;
        }

        /// Nobody attacks in the very first turn.
        public bool CanBattle() => Rule.FirstTurnBattle || Turn > 1;

        /// w has won.
        public List<Ev> End(int w, string why)
        {
            Winner = w;
            return new List<Ev> { new Ev("win", w) { Why = why } };
        }

        /// Whatever brought a dragon rider down: the rider lands on his feet where it stood, or on a free place. The sharks in the belly of a fallen one swim free; whoever finds no place is lost.
        public List<Ev> Land()
        {
            var out_ = new List<Ev>();
            for (int p = 0; p < 2; p++)
            {
                var s = Side[p];
                var l = s.Thrown;
                s.Thrown = null;
                if (l == null) continue;
                foreach (var x in l)
                {
                    if (x.C != null)
                    {
                        if (Free(p) != null) out_.Add(Rise(p, x.C, "def", "belly"));
                        else s.Grave.Add(x.C);
                        continue;
                    }
                    int? at = Vacant(p, x.Z) ? x.Z : Free(p);
                    if (at == null) continue;
                    var landed = Deeds.Land(this, p, new Card { Slug = x.Slug }, at.Value);
                    if (landed.Count == 0) continue;
                    out_.Add(new Ev("effect", p, at) { Slug = x.Slug });
                    out_.AddRange(landed);
                }
            }
            return out_;
        }

        /// What still has to happen once everything else is done: riders land, somebody comes whom his owner chooses, and a set Last Stand may bring a destroyed hero back.
        public List<Ev> After()
        {
            if (Winner != null || Ask != null || Chain != null) return new List<Ev>();
            var down = Land();
            if (down.Count > 0)
            {
                down.AddRange(After());
                return down;
            }
            foreach (int p in new[] { 1 - Player, Player })
            {
                while (Side[p].Due.Count > 0)
                {
                    var due = Lists.Cut(Side[p].Due, 0);
                    var l = Comers(p, due.From, due.N, due.Not);
                    if (l.Count == 0) continue;
                    if (l.Count == 1)
                    {
                        var out_ = new List<Ev> { Fetch(p, l[0]) };
                        out_.AddRange(After());
                        return out_;
                    }
                    Ask = new Ask { P = p, When = "pick", Ids = l.Select(c => c.Id).ToList() };
                    return new List<Ev> { Asked(Ask) };
                }
            }
            foreach (int p in new[] { 1 - Player, Player })
            {
                var s = Side[p];
                if (!s.Lost) continue;
                s.Lost = false;
                if (Free(p) == null || Rookie(p) == null || !s.Back.Any(b => b != null && !b.Up && b.Kind == "sign")) continue;
                Chain = new Chain { When = "fall", P = p };
                return Next(p);
            }
            return new List<Ev>();
        }
    }
}
