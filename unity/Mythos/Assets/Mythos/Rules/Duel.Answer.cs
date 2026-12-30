// Answers. Something happens that the other side may answer with a card it has set; that card may be answered in its turn, and so on. Then the last one works first.
using System;
using System.Collections.Generic;
using System.Linq;

namespace Mythos.Rules
{
    public partial class Duel
    {
        /// Something happens. Chain.When: "summon" Z, who arrived; "attack" Z, who attacks the zone T (null: the player); "spell" Card, Z, At as in Play; "set" Z, where the card lies now.
        List<Ev> Moment(Chain what)
        {
            Chain = what;
            return Next(1 - Player);
        }

        /// The zones of those of p's set cards that fit now.
        List<int> Replies(int p)
        {
            var s = Side[p];
            return Lists.Zones.Where(i => s.Back[i] != null && !s.Back[i].Up && Fits(p, s.Back[i].Kind)).ToList();
        }

        bool Fits(int p, string kind)
        {
            var c = Chain;
            var s = Side[p];
            bool deny = kind == "deny" && s.Hand.Count > 0;
            if (c.Links.Count > 0) return deny;
            switch (c.When)
            {
                case "fall": return kind == "sign";
                case "spell": return deny || (kind == "bolt" && (c.Card.Kind == "field" || Book.SpellOf(c.Card.Kind, Me.Style).Stay));
                case "set": return kind == "bolt";
                case "summon": return kind == "dusk" || (kind == "pit" && Atk(Player, Me.Field[c.Z.Value]) >= Book.Spells["pit"].N);
            }
            if (kind == "equip")
            {
                var x = c.T == null ? null : s.Field[c.T.Value];
                return Open(x) && x.Pos == "atk";
            }
            if (kind == "sign")
            {
                var answer = Deeds.Sign(s.Style)?.Answer;
                return answer != null && answer(this);
            }
            return kind == "dusk" || kind == "mirror" || kind == "hush";
        }

        /// Now p may answer. Minds[p]: how. A function decides at once (the computer), Mindset.Ask stops the duel until the move "answer" comes (a person);
        /// without one, the first trap that fits goes off by itself.
        List<Ev> Next(int p)
        {
            var may = Replies(p);
            if (may.Count == 0) return Reply(p, null);
            var mind = Minds[p];
            var c = Chain;
            string last = c.Links.Count > 0 ? c.Links[c.Links.Count - 1].Kind : null;
            var q = new Ask { P = p, When = last != null ? "open" : c.When, Z = c.Z, T = c.T, May = may, Kind = last ?? (c.When == "spell" ? c.Card.Kind : null) };
            if (mind == Mindset.Ask)
            {
                Ask = q;
                return new List<Ev> { Asked(q) };
            }
            int? i = mind?.Reply != null ? mind.Reply(this, q) : Lists.First(may, y => Book.IsTrap(Side[p].Back[y].Kind));
            return Reply(p, i != null && may.Contains(i.Value) ? i : null);
        }

        /// The answer of the player who is asked: the zone of a set card or null. id: the card given for it, or the one that is chosen.
        public List<Ev> Answer(int? i, int? id = null)
        {
            var q = Ask;
            if (q.When == "draft")
            {
                Need(id != null && q.Ids.Contains(id.Value), "Choose one of the three.");
                Ask = null;
                return Sign(q.Ids, id.Value);
            }
            if (q.When == "pick")
            {
                var c = id != null && q.Ids.Contains(id.Value) ? Side[q.P].Deck.Concat(Side[q.P].Grave).FirstOrDefault(x => x.Id == id) : null;
                Need(c != null, "Choose who comes.");
                Ask = null;
                var out_ = new List<Ev> { Fetch(q.P, c) };
                out_.AddRange(After());
                return out_;
            }
            Need(i == null || q.May.Contains(i.Value), "That card cannot answer this.");
            Need(id == null || Side[q.P].Hand.Any(c => c.Id == id), "You do not hold that card.");
            Ask = null;
            return Reply(q.P, i, id);
        }

        /// p opens the set card in zone i, or lets it be (null).
        List<Ev> Reply(int p, int? i, int? id = null)
        {
            if (i == null) return Settle();
            var s = Side[p];
            var c = Chain;
            string kind = s.Back[i.Value].Kind;
            s.Grave.Add(s.Back[i.Value]);
            s.Back[i.Value] = null;
            var e = new Ev("snare", p, i) { Kind = kind };
            if (c.When == "attack" && c.Links.Count == 0) e.Attacker = new Attacker { P = Player, Z = c.Z, Slug = Me.Field[c.Z.Value].Slug };
            var out_ = new List<Ev> { e };
            if (kind == "deny") out_.Add(Pay(p, id));
            c.Links.Add(new Link { P = p, Kind = kind, FromZone = i });
            out_.AddRange(Next(1 - p));
            return out_;
        }

        /// Nobody answers any more. Every second card from the end is stopped; if the first one is not, it does its work, and what was going on goes on if that lets it.
        List<Ev> Settle()
        {
            var out_ = Settled();
            out_.AddRange(After());
            return out_;
        }

        List<Ev> Settled()
        {
            var c = Chain;
            int a = Player;
            int p = c.When == "fall" ? c.P.Value : 1 - a;
            var s = Side[p];
            var out_ = new List<Ev>();
            Chain = null;
            for (int i = c.Links.Count - 2; i >= 0; i -= 2) out_.Add(new Ev("stopped", c.Links[i].P) { Kind = c.Links[i].Kind });
            string kind = c.Links.Count % 2 == 1 ? c.Links[0].Kind : null;
            if (kind != null && s.Style == "Magician" && !Book.IsTrap(kind)) out_.AddRange(Deeds.Token(this, p, 1));
            switch (c.When)
            {
                case "spell":
                    if (kind == null)
                    {
                        out_.AddRange(Cast(c.Card, c.Z, c.At, c.As, c.Given));
                        return out_;
                    }
                    Me.Grave.Add(c.Card);
                    out_.Add(new Ev("stopped", a) { Kind = c.Card.Kind, CardStopped = true });
                    return out_;
                case "fall":
                    if (kind != null) out_.AddRange(Rally(p));
                    return out_;
                case "set":
                    if (kind != null) out_.AddRange(Blow(a, new List<int> { c.Z.Value }));
                    return out_;
            }
            int z = c.Z.Value;
            switch (kind)
            {
                case "mirror":
                case "pit":
                    out_.Add(Destroy(a, z, "trap"));
                    if (Me.Field[z] == null) return out_; // under a shield it goes on
                    break;
                case "dusk":
                    out_.Add(Veil(a, z));
                    return out_;
                case "sign":
                    out_.AddRange(Owe(Feud(a, z), new Source { P = p, Kind = kind }));
                    return out_;
                case "hush":
                    Me.Hushed = true;
                    out_.Add(new Ev("hush", a));
                    return out_;
                case "equip":
                    int by = Book.Spells["equip"].N;
                    s.Field[c.T.Value].Plus += by;
                    out_.Add(new Ev("boost", p, c.T) { By = by });
                    break;
            }
            out_.AddRange(c.When == "summon" ? Come(z) : Clash(z, c.T));
            return out_;
        }

        /// Nobody has stopped the one who was summoned: its effect works, and in the pack a friend runs along.
        List<Ev> Come(int z)
        {
            int p = Player;
            var s = Me;
            var out_ = Fire("come", p, s.Field[z], z);
            bool small = s.Field[z] != null && Tier(s.Field[z]) == 0;
            if (Is(p, "Puppy") && small && Winner == null) out_.AddRange(Join(p, "def"));
            return out_;
        }
    }
}
