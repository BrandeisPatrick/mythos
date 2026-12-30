// What a player can do in the main phase: summon, set, play a spell, turn a monster, start its power, snap one onto another.
// Cards are played before the battle and after it; whoever arrives after the first attack waits until the next turn.
using System;
using System.Collections.Generic;
using System.Linq;

namespace Mythos.Rules
{
    public partial class Duel
    {
        static bool Open(Card m) => m != null && !m.Hidden;

        // ---- summoning
        /// Who strengthens the giant he is given up for.
        public List<string> Feeds(List<int> zones, Card card)
        {
            if (Tier(card) < 2) return new List<string>();
            return zones.Select(z => Me.Field[z]).Where(m => Fx(m)?.When == "given").Select(m => m.Slug).ToList();
        }

        /// And there it happens, for the giant in zone z.
        public List<Ev> Feast(List<string> slugs, int z)
        {
            var out_ = new List<Ev>();
            foreach (string slug in slugs)
            {
                var f = EffectOf(slug);
                out_.Add(new Ev("effect", Player, z) { Slug = slug });
                out_.AddRange(Deeds.Do(f.Deed, this, Player, f.N, Me.Field[z], z));
            }
            return out_;
        }

        /// May this card of your hand be summoned now, open or face-down?
        public bool CanSummon(Card card)
        {
            if (card.Type != "monster" || Winner != null || Me.Summoned) return false;
            int cost = Cost(card);
            if (cost == 0) return Free(Player) != null;
            return Me.Field.Where(m => m != null).Sum(m => Weight(m)) >= cost;
        }

        /// May it be summoned face-up, or only set?
        public bool Openly(Card card) => !Me.Barred && !Me.Summoned;

        /// hidden: set face-down in defence; a player who is barred can do nothing else. tributes: zones of your own monsters to give up. zone: where it goes, if you choose.
        public virtual List<Ev> Summon(int id, bool hidden = false, List<int> tributes = null, int? zone = null)
        {
            var p = Me;
            var card = p.Hand.Find(c => c.Id == id);
            Need(card != null && CanSummon(card), "You cannot summon that now.");
            Need(hidden || Openly(card), "You can only set it this turn.");
            int cost = Cost(card);
            var pick = (tributes ?? new List<int>()).Distinct().ToList();
            Need(pick.All(x => p.Field[x] != null) && Pays(card, pick), $"This costs {cost} of your monsters: choose them.");
            Need(zone == null || Vacant(Player, zone.Value) || pick.Contains(zone.Value), "That zone is taken.");
            var fed = Feeds(pick, card);
            var out_ = new List<Ev>();
            foreach (int x in pick) out_.Add(Destroy(Player, x, "tribute"));
            int? place = zone ?? Free(Player);
            Need(place != null && p.Field[place.Value] == null, "That zone is taken.");
            int z = place.Value;
            p.Hand.Remove(card);
            p.Summoned = true;
            var m = Fresh(card, hidden ? "def" : "atk");
            m.Hidden = hidden;
            p.Field[z] = m;
            out_.Add(new Ev("summon", Player, z) { Hidden = hidden, Slug = card.Slug });
            out_.AddRange(Feast(fed, z));
            out_.AddRange(hidden ? After() : Moment(new Chain { When = "summon", Z = z }));
            return out_;
        }

        // ---- what a card may be aimed at
        /// What a card or a monster's own power may be aimed at, if you have to choose: 0 to 4 are the rival's monsters, or for a card that hits what lies behind them its zones there,
        /// with 5 for the ground; 5 to 9 are your own monsters. Null: there is nothing to choose.
        public List<int> Marks(Card x)
        {
            int q = 1 - Player;
            var f = Foe.Field;
            var effect = EffectOf(x.Slug);
            string k = x.Kind ?? effect?.Deed;
            List<int> Foes(Func<Card, bool> ok) => Lists.Zones.Where(z => f[z] != null && ok(f[z])).ToList();
            if (Rear(x)) return Behind(q);
            var mark = k == "sign" ? Deeds.Sign(Me.Style)?.Mark : null;
            if (mark != null) return Foes(m => mark(this, m));
            switch (k)
            {
                case "smite":
                case "return":
                    return Foes(m => true);
                case "kill":
                    return Foes(m => Open(m) && Atk(q, m) <= effect.N);
                case "tire":
                case "feud":
                    return Foes(Open);
                case "lock":
                    return Foes(m => Open(m) && !(Me.Aims != null && Me.Aims.Any(a => a.Id == m.Id)));
                case "mark":
                    return Foes(m => Open(m) && m.Id != Me.Mark);
                case "dusk":
                case "veil":
                    var l = Foes(Open);
                    foreach (int z in Lists.Zones)
                    {
                        if (Open(Me.Field[z]) && Me.Field[z] != x) l.Add(z + 5);
                    }
                    return l;
                default:
                    return null;
            }
        }

        /// Does it hit what lies behind the monsters?
        public bool Rear(Card x)
        {
            string k = x.Kind ?? EffectOf(x.Slug)?.Deed;
            return k == "bolt" || k == "row";
        }

        /// What it is aimed at: at, or without it the strongest open one, else the first. Null if there is nothing to choose.
        int? Aimed(Card x, int? at)
        {
            var l = Marks(x);
            if (l == null) return null;
            if (at == null)
            {
                int top = Rear(x) ? -1 : Top(1 - Player);
                at = l.Contains(top) ? top : l.Count > 0 ? l[0] : (int?)null;
            }
            Need(at != null && l.Contains(at.Value), "Choose what it is meant for.");
            return at;
        }

        /// The zones of your own monsters that a card can be played on, or null for a card that needs no monster chosen.
        public List<int> Aims(Card card)
        {
            Func<Duel, Card, int, bool> ok = null;
            if (card.Kind == "equip") ok = (d, m, z) => !m.Hidden;
            else if (card.Kind == "sign") ok = Deeds.Sign(Me.Style)?.Aim;
            return ok == null ? null : Lists.Zones.Where(z => Me.Field[z] != null && ok(this, Me.Field[z], z)).ToList();
        }

        // ---- the powers: what the owner of a monster starts himself, once a turn, for a price
        /// Whom it may give up for its power.
        public List<int> Gives(int z)
        {
            var l = Me.Field;
            bool only = l[z] != null && Fx(l[z]) != null && Fx(l[z]).Pay != 0; // only a servant
            return Lists.Zones.Where(q => q != z && l[q] != null && (!only || l[q].Token)).ToList();
        }

        /// Can the monster in this zone use its power now?
        public bool CanStart(int z)
        {
            var p = Me;
            var m = p.Field[z];
            var f = Open(m) ? Fx(m) : null;
            if (f?.When != "main" || m.Used || Winner != null || !Affords(z, m, f)) return false;
            switch (f.Deed)
            {
                case "twice": return CanAttack(z) && !m.Twice;
                case "raise": return Free(Player) != null && p.Grave.Any(c => c.Type == "monster" && Tier(c) == 0);
                case "token": return Free(Player) != null;
                case "spit": return m.Parts != null && m.Parts.Count > 0 && Free(Player) != null;
                case "drop": return Foe.Hand.Count > 0;
                default:
                    var marks = Marks(m);
                    return marks == null || marks.Count > 0;
            }
        }

        bool Affords(int z, Card m, Effect f)
        {
            switch (f.Cost)
            {
                case "card": return Me.Hand.Count > 0;
                case "life": return Me.Life > f.Pay;
                case "give": return Gives(z).Count > 0;
                case "part": return (m.Parts?.Count ?? 0) >= f.Pay;
                case "free": return true;
                case "rest": return Able(m) && !m.Fought;
                default: return false;
            }
        }

        /// It uses its power. id: the card given for it; give: the zone of the monster given for it; at: see Marks.
        public virtual List<Ev> Start(int z, int? id = null, int? give = null, int? at = null)
        {
            Need(CanStart(z), "That power cannot be used now.");
            int n = Player;
            var p = Me;
            var m = p.Field[z];
            var f = Fx(m);
            var out_ = new List<Ev> { new Ev("effect", n, z) { Slug = m.Slug, Main = true } };
            at = Aimed(m, at);
            Need(f.Cost != "give" || (give != null && Gives(z).Contains(give.Value)), "This costs one of your other monsters: choose it.");
            Need(f.Cost != "card" || id == null || p.Hand.Any(c => c.Id == id), "You do not hold that card.");
            m.Used = true;
            if (f.Cost == "card") out_.Add(Pay(n, id));
            if (f.Cost == "life") out_.AddRange(Hurt(n, f.Pay));
            if (f.Cost == "give") out_.Add(Destroy(n, give.Value, "tribute"));
            if (f.Cost == "part") out_.Add(Shed(n, m, z));
            if (f.Cost == "rest") m.Calm = true;
            out_.AddRange(Deeds.Do(f.Deed, this, n, f.N, m, z, null, at));
            Owe(out_, new Source { P = n, Slug = m.Slug });
            out_.AddRange(After());
            return out_;
        }

        // ---- turning
        /// Switch between attack and defence once a turn, not on the turn it arrived and not after attacking.
        public bool CanTurn(int z)
        {
            var m = Me.Field[z];
            return m != null && !m.Column && !m.Turned && !m.Attacked && !m.Fought && Winner == null;
        }

        /// The monster in this zone turns.
        public virtual List<Ev> TurnTo(int z)
        {
            Need(CanTurn(z), "That monster cannot change position now.");
            var m = Me.Field[z];
            m.Pos = m.Pos == "atk" ? "def" : "atk";
            m.Turned = true;
            var struck = Reveal(Player, m);
            var out_ = new List<Ev> { new Ev("position", Player, z) { Pos = m.Pos } }; // read after its trick: that may have turned it again
            out_.AddRange(struck);
            out_.AddRange(After());
            return out_;
        }

        // ---- setting
        /// Only what can answer something may lie face-down: Book.Answers, and a signature that says so.
        public bool Answers(Card card) => card.Kind != null && (Book.Answers.Contains(card.Kind) || (card.Kind == "sign" && Deeds.Sign(Me.Style)?.Answer != null));
        /// Can this card of your hand be set now?
        public bool CanSet(Card card) => card?.Type == "spell" && Answers(card) && Winner == null && Me.Hand.Contains(card) && Me.Back.Any(b => b == null);

        /// A tap, an old replay or the computer uses the first open slot.
        public virtual List<Ev> Set(int id) => SetAt(id, Array.IndexOf(Me.Back, null));

        List<Ev> SetAt(int id, int z)
        {
            var p = Me;
            var card = p.Hand.Find(c => c.Id == id);
            Need(CanSet(card), "You cannot set that now.");
            Need(z >= 0 && z < p.Back.Length, "There is no such back-row slot.");
            Need(p.Back[z] == null, "That back-row slot is occupied.");
            p.Hand.Remove(card);
            p.Back[z] = card;
            var out_ = new List<Ev> { new Ev("set", Player, z) };
            out_.AddRange(Moment(new Chain { When = "set", Z = z }));
            return out_;
        }

        // ---- spells
        /// Can this spell of your hand, or one that you have set, be played now?
        public bool CanPlay(Card card)
        {
            var sign = Deeds.Sign(Me.Style);
            if (card.Type != "spell" || Winner != null || (card.Kind == "sign" && sign == null)) return false;
            var aims = Aims(card);
            if (aims != null) return aims.Count > 0;
            if (Brings(card.Kind)) return Makes(card.Kind).Count > 0;
            if (card.Kind == "smite" && Me.Life <= Book.Spells["smite"].N) return false;
            var marks = Marks(card);
            if (marks != null) return marks.Count > 0;
            bool lies = Me.Back.Contains(card);
            bool room = lies || Me.Back.Any(b => b == null); // a set card needs no further place
            if (card.Kind == "way") return !On(Player) && room;
            if (card.Kind == "sign") return sign.Ok(this);
            if (Book.IsTrap(card.Kind)) return !lies && room;
            if (card.Kind == "draw") return Me.Deck.Count >= 2;
            if (card.Kind == "gale") return Behind(1 - Player).Count > 0;
            if (card.Kind == "revive") return Free(Player) != null && Lost(Player).Count > 0;
            return true;
        }

        /// target: your own monster for it. at: see Marks. as: the card beside the deck that it calls. given: who is to pay for that one, see Offer.
        public virtual List<Ev> Play(int id, int? target = null, int? at = null, int? @as = null, List<Payer> given = null)
        {
            var p = Me;
            var held = p.Hand.Find(c => c.Id == id);
            int from = held != null ? -1 : Array.FindIndex(p.Back, c => c != null && c.Id == id && !c.Up);
            var card = held ?? (from >= 0 ? p.Back[from] : null);
            Need(card != null && CanPlay(card), "You cannot play that now.");
            if (Book.IsTrap(card.Kind)) return Set(id);
            var aims = Aims(card);
            Need(aims == null || (target != null && aims.Contains(target.Value)), "Choose one of your monsters for it.");
            at = Aimed(card, at);
            Card great = null;
            if (Brings(card.Kind))
            {
                great = Calls().Find(x => x.Card.Id == @as)?.Card;
                Need(great != null && Recipe(great, target, Player, given).Ok, "Choose what it brings.");
            }
            var cast = new Ev("spell", Player, target) { Kind = card.Kind, At = at, Make = great?.Slug };
            if (held == null)
            {
                cast.FromZone = from;
                p.Back[from] = null;
            }
            else
            {
                cast.FromHandIndex = p.Hand.IndexOf(held);
                cast.FromHandCount = p.Hand.Count;
                cast.FromHandId = held.Id;
                p.Hand.Remove(held);
            }
            var out_ = new List<Ev> { cast };
            out_.AddRange(Moment(new Chain { When = "spell", Card = card, Z = target, At = at, As = great != null ? @as : null,
                FromZone = cast.FromZone, FromHandIndex = cast.FromHandIndex, FromHandCount = cast.FromHandCount,
                Given = great != null ? given : null }));
            return out_;
        }

        /// Nobody has stopped the spell: it does what it says.
        List<Ev> Cast(Card card, int? target, int? at, int? @as, List<Payer> given)
        {
            int n = Player;
            bool ink = Me.Style == "Magician" && card.Kind != "make";
            var out_ = Owe(Work(card, target, at, @as, given), new Source { P = n, Kind = card.Kind });
            if (ink && Winner == null) out_.AddRange(Deeds.Token(this, n, 1)); // the ink comes last: a spell that brings somebody back needs the place first
            return out_;
        }

        List<Ev> Work(Card card, int? target, int? at, int? @as, List<Payer> given)
        {
            int n = Player;
            var p = Me;
            string k = card.Kind;
            bool stay = Book.SpellOf(k, p.Style)?.Stay == true;
            var out_ = new List<Ev>();
            if (k == "field" || stay) out_.Add(new Ev("land", n) { Kind = k });
            if (k == "field")
            {
                if (p.Ground != null) p.Grave.Add(p.Ground);
                p.Ground = card;
                return out_;
            }
            if (k == "revive")
            {
                var back = Lost(n)[0];
                p.Grave.Remove(back);
                out_.Add(Rise(n, back, "def", "grave"));
            }
            if (stay)
            {
                var up = card.Clone();
                up.Up = true;
                p.Back[Array.IndexOf(p.Back, null)] = up;
            }
            else
            {
                p.Grave.Add(card);
            }
            if (@as != null)
            {
                var great = Calls().Find(x => x.Card.Id == @as)?.Card;
                if (great != null) out_.AddRange(Make(great, target, given));
                return out_;
            }
            switch (k)
            {
                case "sign":
                    out_.AddRange(Deeds.Sign(p.Style).Run(this, target, target == null ? null : p.Field[target.Value], Book.StyleOf(p.Style).Sign.N, at));
                    break;
                case "draw":
                    foreach (var c in Lists.Cut(p.Deck, 0, 2))
                    {
                        p.Hand.Add(c);
                        out_.Add(new Ev("draw", n) { Card = c });
                    }
                    break;
                case "hush":
                    Foe.Hushed = true;
                    out_.Add(new Ev("hush", 1 - n));
                    break;
                case "gale":
                    out_.AddRange(Blow(1 - n, Behind(1 - n)));
                    break;
                case "bolt":
                    out_.AddRange(Blow(1 - n, new List<int> { at.Value }));
                    break;
                case "dusk":
                    out_.AddRange(Deeds.Veil(this, n, at.Value));
                    break;
                case "equip":
                    p.Field[target.Value].Plus += Book.Spells["equip"].N;
                    break;
                case "mend":
                    out_.AddRange(Gain(n, Book.Spells["mend"].N));
                    if (Winner == null) out_.AddRange(Deeds.Draw(this, n, 1));
                    break;
                case "burn":
                    out_.AddRange(Hurt(1 - n, Book.Spells["burn"].N));
                    break;
                case "smite":
                    out_.AddRange(Hurt(n, Book.Spells["smite"].N));
                    out_.Add(Destroy(1 - n, at.Value, "spell"));
                    break;
            }
            return out_;
        }

        // ---- Tech: once a turn a machine of the hand snaps onto one that stands there; the third one makes the dragon of them.
        // Cake: once a turn a small one becomes the top tier of the ace, five at most. Card.Parts: who hangs on it; they fall with it.
        /// The zones onto which a card of the hand can go now.
        public List<int> Docks()
        {
            var s = Me;
            if (Winner != null || s.Pulled) return new List<int>();
            if (s.Style == "Tech") return Lists.Zones.Where(Snaps).ToList();
            if (s.Style == "Candy") return Lists.Zones.Where(z => Has(s.Field[z], "tiers") && (s.Field[z].Parts?.Count ?? 0) < Book.Styles["Candy"].Most).ToList();
            return new List<int>();
        }

        /// Can this card of your hand go onto one of them?
        public bool CanDock(Card card) => card?.Type == "monster" && !Info(card).Extra && Me.Hand.Contains(card) && Docks().Count > 0;
        /// What a part or a tier of p's brings, in attack and in defence.
        public int Adds(int p) => Side[p].Style == "Candy" ? N(p) : 0;

        /// May another machine snap onto the one in zone z? The last one only if the ace may come.
        public bool Snaps(int z)
        {
            var m = Me.Field[z];
            if (!Prices.SnapBase(this, m)) return false;
            return (m.Parts?.Count ?? 0) + 2 < Book.Styles["Tech"].N || (Me.Extra.Count > 0 && Recipe(Me.Extra[0]).Why == null);
        }

        /// It goes on; the last one makes the ace of them.
        public List<Ev> Snap(int id, int z)
        {
            var m = Me.Field[z];
            if (Me.Style == "Tech" && (m.Parts?.Count ?? 0) + 2 >= Book.Styles["Tech"].N)
            {
                return Become(Me.Extra[0], new List<Payer> { new Payer(z, null), new Payer(null, id) }, true);
            }
            var c = Lists.Cut(Me.Hand, Me.Hand.FindIndex(x => x.Id == id));
            m.Parts = new List<Card>(m.Parts ?? new List<Card>()) { new Card { Slug = c.Slug, Id = c.Id } };
            int by = Adds(Player);
            Deeds.Grown(m, by, by);
            return new List<Ev> { new Ev("dock", Player, z) { Slug = c.Slug, Id = c.Id, By = by } };
        }

        /// This card of the hand goes onto the monster in zone z.
        public virtual List<Ev> Dock(int id, int z)
        {
            var card = Me.Hand.Find(c => c.Id == id);
            Need(CanDock(card), "You cannot dock that now.");
            Need(Docks().Contains(z), "Choose the one it goes onto.");
            Me.Pulled = true;
            var out_ = Snap(id, z);
            out_.AddRange(After());
            return out_;
        }

        /// The part docked last is thrown off again, as the price of a power; the top tier, as the price of a lost battle.
        public Ev Shed(int n, Card m, int z)
        {
            var c = m.Parts[m.Parts.Count - 1];
            int by = Adds(n);
            m.Parts = m.Parts.Take(m.Parts.Count - 1).ToList();
            Deeds.Grown(m, -by, -by);
            Side[n].Grave.Add(new Card { Type = "monster", Slug = c.Slug, Id = c.Id });
            return new Ev("shed", n, z) { Slug = c.Slug, Id = c.Id, By = -by };
        }
    }
}
