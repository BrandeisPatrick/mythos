// What single monsters and the signature cards do: DO of game/effects.js and SIGN of game/rules.js. When it happens, and with which number, stands in the book.
using System;
using System.Collections.Generic;
using System.Linq;

namespace Mythos.Rules
{
    /// The signature card of a deck. What is null does not concern it.
    public sealed class Signature
    {
        public Func<Duel, bool> Ok;                                  // may it be played
        public Func<Duel, Card, int, bool> Aim;                      // on which of your own monsters (then the zone is needed)
        public Func<Duel, Card, bool> Mark;                          // on which of the rival's (then at is needed)
        public Func<Duel, bool> Answer;                              // may it be opened, once set, against an attacker
        public Func<Duel, int?, Card, int, int?, List<Ev>> Run;      // the duel, the zone, the monster there, the number in its text, at
    }

    public static class Deeds
    {
        static List<Ev> None() => new List<Ev>();
        static List<Ev> One(Ev e) => new List<Ev> { e };

        /// Attack and defence from cards, for as long as it stands.
        public static void Grown(Card m, int atk, int def = 0)
        {
            m.Plus += atk;
            m.Guard += def;
        }

        /// How many servants stand there: pupils, ink creatures.
        public static int Small(Side s) => s.Field.Count(m => m != null && m.Token);

        // ---- the deeds of the monsters
        /// All deeds that are done, and not only stand for something as long as the monster does.
        public static readonly IReadOnlyList<string> Names = new List<string>
        {
            "draw", "burn", "heal", "row", "kill", "return", "call", "raise", "tire", "weaken", "drop", "land", "grow", "avenge", "veil", "hide", "pupil", "token",
            "twice", "past", "feed", "bell", "feud", "spit", "lift", "soar", "mark", "lock", "surge", "guard"
        };

        /// Does a deed. p: whose monster, n: its number, m: the monster, z: its zone, x: the zone of the monster it fought, at: what its owner chose (see Duel.Marks);
        /// without it the strongest face-up monster is hit. Nothing done: an empty list.
        public static List<Ev> Do(string deed, Duel d, int p, int n, Card m, int? z, int? x = null, int? at = null)
        {
            switch (deed)
            {
                case "draw": return Draw(d, p, n);
                case "burn": return d.Hurt(1 - p, n);
                case "heal": return d.Gain(p, n);
                case "row": return d.Blow(1 - p, at == null ? d.Behind(1 - p).Take(n).ToList() : new List<int> { at.Value });
                case "kill": return Kill(d, p, n, at);
                case "return": return Return(d, p, n, at);
                case "call": return d.Bid(p, "deck", n);
                case "raise": return d.Bid(p, "grave", null, m?.Id);
                case "tire": return Tire(d, p, at);
                case "weaken": return Weaken(d, p, n);
                case "drop": return Drop(d, p);
                case "land": return Land(d, p, m, z.Value);
                case "grow": return Grow(p, n, m, z);
                case "feed": return Grow(p, n, m, z); // m: the giant it was given up for
                case "avenge": return x != null && d.Side[1 - p].Field[x.Value] != null ? One(d.Destroy(1 - p, x.Value, "effect")) : None();
                case "veil": return Veil(d, p, at.Value);
                case "hide": return One(d.Veil(p, z.Value));
                case "pupil": return Pupil(d, p, "hand", "deck");
                case "token": return Token(d, p, n);
                case "twice": m.Twice = true; return None();
                case "past": m.Past = true; return None();
                case "bell": return Bell(d, p);
                case "feud": return at == null ? None() : d.Feud(1 - p, at.Value);
                case "spit": return Spit(d, p, m);
                case "lift": return Soar(d, p, m, z.Value);
                case "soar": return Soar(d, p, m, z.Value);
                case "mark": return Mark(d, p, z, at.Value);
                case "lock": return Lock(d, p, m, z, at.Value);
                case "surge": return Surge(d, p, n, m, z);
                case "guard": return Guard(p, m, z);
                default: throw new InvalidOperationException("Nobody knows how to do this: " + deed);
            }
        }

        /// Cards from the deck, but the last one stays in it.
        public static List<Ev> Draw(Duel d, int p, int n)
        {
            var s = d.Side[p];
            var out_ = new List<Ev>();
            foreach (var card in Lists.Cut(s.Deck, 0, Math.Min(n, s.Deck.Count - 1)))
            {
                s.Hand.Add(card);
                out_.Add(new Ev("draw", p) { Card = card });
            }
            return out_;
        }

        static List<Ev> Kill(Duel d, int p, int n, int? at)
        {
            int t = at ?? d.Top(1 - p, n);
            return t < 0 ? None() : One(d.Destroy(1 - p, t, "effect"));
        }

        static List<Ev> Return(Duel d, int p, int n, int? at)
        {
            int t = at ?? d.Top(1 - p, n == 0 ? (int?)null : n);
            return t < 0 ? None() : One(d.Bounce(1 - p, t));
        }

        static List<Ev> Tire(Duel d, int p, int? at)
        {
            int t = at ?? d.Top(1 - p);
            if (t < 0) return None();
            d.Side[1 - p].Field[t].Stuck = p == d.Player ? 1 : 2;
            return One(new Ev("tire", 1 - p, t));
        }

        static List<Ev> Weaken(Duel d, int p, int n)
        {
            bool any = false;
            foreach (var m in d.Side[1 - p].Field)
            {
                if (m == null || m.Hidden) continue;
                m.Plus -= n;
                any = true;
            }
            return any ? One(new Ev("boost", 1 - p) { By = -n }) : None();
        }

        static List<Ev> Drop(Duel d, int p)
        {
            var s = d.Side[1 - p];
            if (s.Hand.Count == 0) return None();
            var card = Lists.Cut(s.Hand, (int)Math.Floor(d.Rnd() * s.Hand.Count));
            s.Grave.Add(card);
            return One(new Ev("drop", 1 - p) { Card = card });
        }

        /// Who rode the dragon lands in zone z.
        public static List<Ev> Land(Duel d, int p, Card m, int z)
        {
            var g = d.Side[p].Grave;
            var needs = d.Info(m).Needs;
            string rider = needs != null && needs.Count > 0 ? needs[0] : null;
            int i = g.FindLastIndex(c => c.Slug == rider);
            if (i < 0 || d.Side[p].Field[z] != null) return None();
            return One(d.Rise(p, Lists.Cut(g, i), "def", "land", z));
        }

        static List<Ev> Grow(int p, int n, Card m, int? z)
        {
            m.Plus += n;
            return One(new Ev("boost", p, z) { By = n });
        }

        /// at: 0 to 4 the rival's monsters, 5 to 9 the own ones.
        public static List<Ev> Veil(Duel d, int p, int at) => One(at > 4 ? d.Veil(p, at - 5) : d.Veil(1 - p, at));

        /// A pupil, from the first of these places where one is.
        public static List<Ev> Pupil(Duel d, int p, params string[] from)
        {
            var x = d.Pupil(p, from);
            if (x == null || d.Free(p) == null) return None();
            var s = d.Side[p];
            var l = x.From == "hand" ? s.Hand : x.From == "deck" ? s.Deck : s.Grave;
            l.Remove(x.Card);
            return One(d.Rise(p, x.Card, "def", x.From));
        }

        /// So many servants rise.
        public static List<Ev> Token(Duel d, int p, int n)
        {
            var out_ = new List<Ev>();
            for (int i = 0; i < n; i++) out_.AddRange(d.Servant(p));
            return out_;
        }

        static List<Ev> Bell(Duel d, int p)
        {
            var out_ = One(new Ev("bell", p));
            out_.AddRange(d.Raze(d.Ranks(1 - p).Select(z => new Spot(1 - p, z)).ToList()));
            return out_;
        }

        /// The strongest of those it has swallowed swims out. It hunts from the next turn on.
        static List<Ev> Spit(Duel d, int p, Card m)
        {
            var c = Lists.Top(m.Parts, x => d.Info(x).Atk);
            m.Parts = m.Parts.Where(x => x != c).ToList();
            var e = d.Rise(p, new Card { Type = "monster", Slug = c.Slug, Id = c.Id }, "atk", "belly");
            d.Side[p].Field[e.Z.Value].Late = d.Turn;
            return One(e);
        }

        /// It comes back in Duel.Begin.
        static List<Ev> Soar(Duel d, int p, Card m, int z)
        {
            var s = d.Side[p];
            s.Field[z] = null;
            s.Sky = new List<Flight>(s.Sky ?? new List<Flight>()) { new Flight { M = m, Z = z } };
            return One(new Ev("soar", p, z) { Slug = m.Slug, Id = m.Id });
        }

        /// See Duel.Marked.
        static List<Ev> Mark(Duel d, int p, int? z, int at)
        {
            int id = d.Side[1 - p].Field[at].Id;
            d.Side[p].Mark = id;
            return One(new Ev("aim", p, z) { T = at, Id = id });
        }

        /// The shot falls in Duel.Upkeep.
        static List<Ev> Lock(Duel d, int p, Card m, int? z, int at)
        {
            var s = d.Side[p];
            int id = d.Side[1 - p].Field[at].Id;
            s.Aims = new List<Aim>(s.Aims ?? new List<Aim>()) { new Aim { Id = id, By = m.Id } };
            return One(new Ev("aim", p, z) { T = at, Id = id });
        }

        static List<Ev> Surge(Duel d, int p, int n, Card m, int? z)
        {
            if (!d.Side[p].Pulled) return None();
            m.Dash += n;
            return One(new Ev("boost", p, z) { By = n });
        }

        static List<Ev> Guard(int p, Card m, int? z)
        {
            if (m.Pos == "def") return None();
            m.Pos = "def";
            m.Turned = true;
            return One(new Ev("position", p, z) { Pos = "def", Slug = m.Slug, Forced = true });
        }

        // ---- the signature cards
        static readonly Dictionary<string, Signature> signs = new Dictionary<string, Signature>
        {
            ["Dragon"] = new Signature { Ok = d => Room(d) && d.Dragon(d.Player) != null, Run = (d, z, m, n, at) => SignDragon(d) },
            ["Magician"] = new Signature { Ok = Room, Run = (d, z, m, n, at) => Token(d, d.Player, 1) }, // and the one it spills, see Duel.Cast
            ["Fish"] = new Signature { Mark = (d, m) => Open(m) && d.Atk(1 - d.Player, m) <= Book.Styles["Fish"].Sign.N, Run = (d, z, m, n, at) => One(d.Bounce(1 - d.Player, at.Value)) },
            ["Tech"] = new Signature { Aim = (d, m, z) => d.Snaps(z) && d.Spare() != null, Run = (d, z, m, n, at) => SignTech(d, z.Value) },
            ["Sports"] = new Signature { Aim = (d, m, z) => d.Bench(z) >= 0, Run = (d, z, m, n, at) => SignSports(d, z.Value) },
            ["Myth"] = new Signature { Ok = d => Room(d) && d.Ruins(d.Player).Count > 0, Run = (d, z, m, n, at) => SignMyth(d) },
            ["Undead"] = new Signature { Ok = d => Room(d) && d.Pupil(d.Player, "grave", "deck") != null, Run = (d, z, m, n, at) => SignUndead(d) },
            ["Garden"] = new Signature { Ok = d => Room(d) && d.Wilted(d.Player).Count > 0, Run = (d, z, m, n, at) => SignGarden(d) },
            ["Dino"] = new Signature { Aim = (d, m, z) => d.CanAttack(z) && !m.Twice, Run = (d, z, m, n, at) => { m.Twice = true; return None(); } },
            ["Shadow"] = new Signature { Ok = d => Room(d) && d.Me.Deck.Any(c => c.Type == "monster" && d.Tier(c) == 0), Run = (d, z, m, n, at) => SignShadow(d) },
            ["Candy"] = new Signature { Ok = d => d.Foe.Field.Any(m => m != null), Run = (d, z, m, n, at) => SignCandy(d, n) },
            ["Clockwork"] = new Signature { Ok = d => !d.Foe.Barred, Run = (d, z, m, n, at) => { d.Foe.Barred = true; return None(); } },
            ["Arcade"] = new Signature { Ok = d => Room(d) && d.Me.Deck.Count > 1 && d.Spare("deck") != null, Run = (d, z, m, n, at) => SignArcade(d) },
            ["Racer"] = new Signature { Aim = (d, m, z) => d.CanAttack(z) && !d.Direct(z), Run = (d, z, m, n, at) => { m.Past = true; return None(); } },
            ["Band"] = new Signature { Ok = d => Mine(d) > 0, Run = (d, z, m, n, at) => SignBand(d, n) },
            ["Western"] = new Signature { Ok = d => d.Top(1 - d.Player) >= 0 && d.Me.Life > Book.Styles["Western"].Sign.N, Run = (d, z, m, n, at) => SignWestern(d, n) },
            ["Topology"] = new Signature { Ok = d => Room(d) && d.Me.Deck.Any(c => Book.LoopsOf(c.Slug) == 1), Run = (d, z, m, n, at) => SignTopology(d) },
            ["Trooper"] = new Signature { Aim = (d, m, z) => d.Foe.Field.Any(Open), Run = (d, z, m, n, at) => SignTrooper(d, z.Value) },
            ["Bird"] = new Signature { Ok = d => !d.Foe.Hushed && d.Foe.Field.Any(Open), Run = (d, z, m, n, at) => SignBird(d) },
            ["Starship"] = new Signature { Ok = d => !d.Me.Shield, Run = (d, z, m, n, at) => { d.Me.Shield = true; return None(); } },
            ["Puppy"] = new Signature { Ok = d => Mine(d) > 0 && d.Me.Deck.Count > 1, Run = (d, z, m, n, at) => Draw(d, d.Player, Math.Min(n, Mine(d))) },
            ["Egypt"] = new Signature { Ok = d => d.Side.Any(s => s.Field.Any(Open)) && (d.Top(d.Player) >= 0 || d.Me.Life > Book.Styles["Egypt"].Sign.N), Run = (d, z, m, n, at) => SignEgypt(d, n) }, // nobody dies of the price
            ["Puppet"] = new Signature { Mark = (d, m) => Open(m), Answer = d => true, Run = (d, z, m, n, at) => d.Feud(1 - d.Player, at.Value) },
            ["Hero"] = new Signature { Ok = d => Room(d) && d.Rookie(d.Player) != null, Answer = d => false, Run = (d, z, m, n, at) => d.Rally(d.Player) }, // set, it answers the fall of the hero, see Duel.After
            ["Kitchen"] = new Signature { Ok = d => d.Lacks().Count > 0, Run = (d, z, m, n, at) => SignKitchen(d) },
            ["Norse"] = new Signature { Ok = d => d.Side.Any(s => s.Field.Any(m => m != null)), Run = (d, z, m, n, at) => SignNorse(d) }
        };

        /// The signature card of a deck, or null.
        public static Signature Sign(string style) => Lists.Get(signs, style);

        static bool Open(Card m) => m != null && !m.Hidden;
        static bool Room(Duel d) => d.Free(d.Player) != null;
        static int Mine(Duel d) => d.Me.Field.Count(m => m != null);

        static List<Ev> SignDragon(Duel d)
        {
            var c = d.Dragon(d.Player);
            d.Me.Deck.Remove(c);
            return One(d.Rise(d.Player, c, "atk", "deck"));
        }

        static List<Ev> SignTech(Duel d, int z)
        {
            var c = d.Spare();
            var l = d.Me.Grave.Contains(c) ? d.Me.Grave : d.Me.Deck;
            l.Remove(c);
            d.Me.Hand.Add(c);
            return d.Snap(c.Id, z);
        }

        static List<Ev> SignSports(Duel d, int z)
        {
            var out_ = d.Swap(z, d.Bench(z), "atk");
            d.Me.Field[z].Late = null;
            return out_;
        }

        static List<Ev> SignMyth(Duel d)
        {
            var out_ = new List<Ev>();
            foreach (var c in d.Ruins(d.Player).Take(2).ToList())
            {
                if (!Room(d)) continue;
                d.Me.Grave.Remove(c);
                out_.Add(d.Rise(d.Player, c, "def", "grave"));
            }
            return out_;
        }

        static List<Ev> SignUndead(Duel d)
        {
            var out_ = Pupil(d, d.Player, "grave", "deck");
            out_.AddRange(Pupil(d, d.Player, "grave", "deck"));
            return out_;
        }

        static List<Ev> SignGarden(Duel d)
        {
            var c = d.Wilted(d.Player)[0];
            d.Me.Grave.Remove(c);
            var e = d.Rise(d.Player, c, "def", "grave");
            d.Me.Field[e.Z.Value].Leaf = 1;
            return One(e);
        }

        /// The lantern first, if none stands there; it comes face-down.
        static List<Ev> SignShadow(Duel d)
        {
            var l = d.Me.Deck;
            Predicate<Card> lamp = x => x.Slug == "chochinra";
            int k = d.Me.Field.Any(x => x != null && lamp(x)) ? -1 : l.FindIndex(lamp);
            var c = Lists.Cut(l, k >= 0 ? k : l.FindIndex(x => x.Type == "monster" && d.Tier(x) == 0));
            var e = d.Rise(d.Player, c, "def", "deck");
            var m = d.Me.Field[e.Z.Value];
            m.Hidden = true;
            m.Turned = false;
            return One(new Ev("summon", e.P, e.Z) { Hidden = true, Slug = e.Slug });
        }

        static List<Ev> SignCandy(Duel d, int n)
        {
            foreach (var x in d.Foe.Field) if (x != null) Grown(x, -n, -n);
            return One(new Ev("boost", 1 - d.Player) { By = -n });
        }

        static List<Ev> SignArcade(Duel d)
        {
            var c = d.Spare("deck");
            d.Me.Deck.Remove(c);
            var e = d.Rise(d.Player, c, "atk", "deck");
            d.Me.Field[e.Z.Value].Late = null;
            return One(e);
        }

        static List<Ev> SignBand(Duel d, int n)
        {
            int by = n * Mine(d);
            foreach (var x in d.Me.Field) if (x != null) x.Dash += by;
            return One(new Ev("boost", d.Player) { By = by });
        }

        static List<Ev> SignWestern(Duel d, int n)
        {
            bool heads = d.Rnd() < 0.5;
            int p = d.Player;
            var out_ = One(new Ev("coin", p) { Heads = heads });
            if (heads) out_.Add(d.Destroy(1 - p, d.Top(1 - p), "spell"));
            else out_.AddRange(d.Hurt(p, n));
            return out_;
        }

        /// Two dragons of one loop come, two different ones if there are.
        static List<Ev> SignTopology(Duel d)
        {
            var out_ = new List<Ev>();
            var l = d.Me.Deck;
            for (int k = 0; k < 2; k++)
            {
                string first = out_.Count > 0 ? out_[0].Slug : null;
                int i = l.FindIndex(c => Book.LoopsOf(c.Slug) == 1 && c.Slug != first);
                if (i < 0) i = l.FindIndex(c => Book.LoopsOf(c.Slug) == 1);
                if (i >= 0 && Room(d)) out_.Add(d.Rise(d.Player, Lists.Cut(l, i), "atk", "deck"));
            }
            return out_;
        }

        static List<Ev> SignTrooper(Duel d, int z)
        {
            int q = 1 - d.Player;
            var two = d.Ranks(q).Take(2).Select(t => new Spot(q, t)).ToList();
            var out_ = One(d.Destroy(d.Player, z, "tribute"));
            out_.AddRange(d.Raze(two));
            return out_;
        }

        static List<Ev> SignBird(Duel d)
        {
            int q = 1 - d.Player;
            var out_ = new List<Ev>();
            d.Foe.Hushed = true;
            for (int z = 0; z < d.Foe.Field.Length; z++)
            {
                var m = d.Foe.Field[z];
                if (!Open(m) || m.Pos != "atk") continue;
                m.Pos = "def";
                out_.Add(new Ev("position", q, z) { Pos = "def", Forced = true, Slug = m.Slug });
            }
            out_.Add(new Ev("hush", q));
            return out_;
        }

        static List<Ev> SignEgypt(Duel d, int n)
        {
            var two = new[] { 1 - d.Player, d.Player }.Select(p => new Spot(p, d.Top(p))).ToList();
            var bare = two.Find(x => x.Z < 0);
            var out_ = d.Raze(two.Where(x => x.Z >= 0).ToList());
            if (bare != null) out_.AddRange(d.Hurt(bare.P, n));
            return out_;
        }

        static List<Ev> SignKitchen(Duel d)
        {
            var out_ = new List<Ev>();
            foreach (string what in d.Lacks())
            {
                var l = d.Me.Deck;
                var card = Lists.Cut(l, l.FindIndex(c => (c.Slug ?? c.Kind) == what));
                d.Me.Hand.Add(card);
                out_.Add(new Ev("draw", d.Player) { Card = card });
            }
            return out_;
        }

        static List<Ev> SignNorse(Duel d)
        {
            var all = new List<Spot>();
            foreach (int p in new[] { 1 - d.Player, d.Player })
            {
                foreach (int z in Lists.Zones) if (d.Side[p].Field[z] != null) all.Add(new Spot(p, z));
            }
            return d.Raze(all);
        }
    }
}
