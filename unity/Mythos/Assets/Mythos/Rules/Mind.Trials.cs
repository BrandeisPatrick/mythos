// The computer player, second part: what it tries out on copies of the duel, and how it weighs what comes of it.
// Everything is weighed on one scale, that of Dear: 1.8 is a good small monster, 4 a boss, 1 a thousand life points.
using System;
using System.Collections.Generic;
using System.Linq;

namespace Mythos.Rules
{
    /// An attack: from which zone, and on which. T null: on the rival himself.
    sealed class Hit
    {
        public int Z;
        public int? T;
        public Hit(int z, int? t) { Z = z; T = t; }
    }

    /// A great one that a card can call, and how much better its owner stands then. X: what comes, Z: the hero for it.
    sealed class Great
    {
        public Card X;
        public int? Z;
        public double Up;
    }

    public static partial class Mind
    {
        const double Wish = 1.6; // what an ace is worth while its pieces are being collected

        // ---- what a monster is worth
        /// What a monster on the table is worth, roughly.
        static double Dear(Duel d, int p, Card m)
        {
            if (m.Hidden && !m.Known) return 1.5;
            var i = d.Info(m);
            return d.Atk(p, m) / 1000.0 + 0.6 * d.Tier(m) + (i.Extra ? 0.6 : 0) + 0.4 * (Deck.IsAce(i) ? m.Parts?.Count ?? 0 : 0);
        }

        /// What it costs to give it up.
        static double PriceOf(Duel d, Card m) => d.Info(m).Atk + (d.Info(m).Extra ? 500 : 0) + m.Plus;

        /// The cheapest of your own monsters that pay for a big one. Empty: it costs nothing. Null: nobody can pay.
        public static List<int> Gifts(Duel d, Card c)
        {
            int n = d.Cost(c);
            if (n == 0) return new List<int>();
            var f = d.Me.Field;
            var l = Lists.Zones.Where(z => f[z] != null).ToList();
            // a giant likes whoever strengthens him; and one that a shot is meant for is lost anyway
            double Sum(List<int> give) => give.Sum(z => PriceOf(d, f[z]) - (d.Tier(c) == 2 && d.Fx(f[z])?.When == "given" ? 900 : 0) - (d.Foe.Aims != null && d.Foe.Aims.Any(x => x.Id == f[z].Id) ? 900 : 0));
            var sets = l.Select(z => new List<int> { z }).ToList();
            if (n > 1)
            {
                foreach (int a in l)
                {
                    foreach (int b in l.Where(x => x > a)) sets.Add(new List<int> { a, b });
                }
            }
            return Lists.Sorted(sets.Where(g => d.Pays(c, g)), (a, b) => Sum(a) - Sum(b)).FirstOrDefault();
        }

        // ---- attacks
        /// The next attack of the computer, or null. sure: only against what is known, for trying out.
        static Hit NextBlow(Duel d, bool sure)
        {
            var me = d.Me;
            var foe = d.Foe;
            int p = d.Player, q = 1 - p;
            if (!d.CanBattle() || me.Hushed) return null;
            var ready = Lists.Sorted(Lists.Zones.Where(d.CanAttack), (a, b) => d.Atk(p, me.Field[a]) - d.Atk(p, me.Field[b]));
            // nobody should be able to count on the weakest going first into a trap
            if (!sure && foe.Back.Any(b => b != null && !b.Up) && (d.Turn * 7 + d.Rolls + (me.Life + foe.Life) / 100) % 3 == 0) ready.Reverse();
            bool bold = !sure && (me.Life + 2500 < foe.Life || me.Life < 2000); // the clock runs, or it is behind: then it dares more
            int probe = (bold ? 1000 : 1700) + (foe.Style == "Myth" ? 600 : 0); // how strong a monster has to be to try a face-down one
            int? first = Lists.TopZone(ready, z => d.Strike(p, me.Field[z])); // the strongest: only he tries what lies face-down
            foreach (int z in ready)
            {
                var m = me.Field[z];
                int force = d.Strike(p, m);
                bool pierce = d.Pierces(p, m);
                if (d.Direct(z)) return new Hit(z, null);
                bool Beats(Card x)
                {
                    if (x == null || (foe.Shield && !pierce && x.Pos != "atk")) return false;
                    return Plain(x) ? d.Power(q, x) < force : !sure && z == first && force >= probe;
                }
                bool wraps = d.Has(m, "wrap") && foe.Tomb.Count(x => x != null) < Book.Styles["Egypt"].Most;
                double Worth(Card x) => (wraps && Plain(x) && !x.Token ? 0.5 * d.Info(x).Atk : 0) + (Plain(x) ? d.Power(q, x) : 1);
                // Beat the strongest thing it can; probe face-down cards only with something solid.
                int? t = Lists.TopZone(Lists.Zones.Where(i => Beats(foe.Field[i])), i => Worth(foe.Field[i]));
                if (t != null) return new Hit(z, t);
            }
            return null;
        }

        /// All attacks of this turn, one after the other, on a copy.
        static void Fight(Duel c)
        {
            for (int i = 0; i < 10 && c.Winner == null; i++)
            {
                var b = NextBlow(c, true);
                if (b == null) break;
                c.Attack(b.Z, b.T);
            }
        }

        /// What the attacks of this turn would bring: whoever falls on either side, and the life. first: what is played before them.
        static double Spree(Duel d, Action<Duel> first = null)
        {
            var c = d.Twin();
            int p = c.Player;
            var life = c.Side.Select(s => s.Life).ToArray();
            var had = c.Side.Select((s, x) => s.Field.Where(m => m != null).Select(m => new KeyValuePair<int, double>(m.Id, Dear(c, x, m))).ToList()).ToArray();
            first?.Invoke(c);
            Fight(c);
            double Lost(int x)
            {
                double n = (life[x] - c.Side[x].Life) / 1000.0;
                foreach (var one in had[x]) n += c.Side[x].Field.Any(m => m?.Id == one.Key) ? 0 : one.Value;
                return n;
            }
            return c.Winner == p ? 99 : Lost(1 - p) - Lost(p);
        }

        /// What side q would lose if its monster in zone z struck a comrade.
        static double Quarrel(Duel d, int q, int z)
        {
            var c = d.Twin();
            int was = c.Side[q].Life;
            var l = c.Side[q].Field.Select(m => m != null ? Dear(c, q, m) : 0).ToArray();
            c.Feud(q, z);
            double n = (was - c.Side[q].Life) / 1000.0;
            for (int i = 0; i < l.Length; i++) n += c.Side[q].Field[i] != null ? 0 : l[i];
            return n;
        }

        /// How both sides stand once the attacks of this turn are done, seen by the player whose turn it is. first: what is played before them.
        static double Outlook(Duel d, Action<Duel> first = null)
        {
            var c = d.Twin();
            int p = c.Player, q = 1 - p;
            first?.Invoke(c);
            Fight(c);
            if (c.Winner != null) return c.Winner == p ? 99 : -99;
            int threat = Lists.Most(c.Side[q].Field.Where(Open).Select(m => c.Atk(q, m)));
            double Sum(int x)
            {
                double n = c.Side[x].Life / 1000.0;
                foreach (var m in c.Side[x].Field) n += m != null ? Dear(c, x, m) : 0;
                return n;
            }
            double care = Trails(d) ? 0.2 : 0.4;
            double risk = 0;
            foreach (var m in c.Side[p].Field)
            {
                risk += m != null && c.Power(p, m) < threat ? care * Dear(c, p, m) + (m.Pos == "atk" ? (threat - c.Atk(p, m)) / 1500.0 : 0) : 0;
            }
            return Sum(p) - Sum(q) - risk + 0.6 * c.Side[p].Hand.Count + Nears(c, p);
        }

        /// How near p is to its ace: the pieces that have come together are worth more than each by itself, so they are saved and not thrown into a lost fight.
        static double Nears(Duel d, int p)
        {
            var s = d.Side[p];
            var style = Book.StyleOf(s.Style);
            if (style?.Ace == null || s.Extra.Count == 0 || d.Stood(p)) return 0;
            if (s.Style == "Clockwork") return Hours(d, p);
            var x = d.Recipe(s.Extra[0], null, p);
            // the card that calls is a piece of it
            int have = style.Make != null && s.Hand.Any(c => c.Kind == "make") ? 1 : 0;
            int need = style.Make != null ? 1 : 0;
            return Wish * (x.Of.Count + have) / (x.Of.Count + x.Missing.Count + need);
        }

        /// How near the clock is to twelve, in gears, and whether the next ones are there.
        static double Hours(Duel d, int p)
        {
            var s = d.Side[p];
            var need = Prices.Rounds(Book.Styles["Clockwork"].N - s.Count);
            var have = s.Hand.Concat(s.Field).Where(c => c?.Slug != null && !Deck.IsAce(d.Info(c))).Select(c => d.Info(c).Level).ToList();
            bool there = need.Count < 3 && need.All(n => have.Remove(n));
            return 2.2 * (3 - need.Count) + (there ? 0.5 : 0);
        }

        // ---- the great ones
        /// The ace is called as soon as its price is there: now, or, if that leaves its owner better off, after those who pay for it have struck. Null: not now.
        static Func<List<Ev>> Hail(Duel d)
        {
            var me = d.Me;
            var c = Book.StyleOf(me.Style)?.Ace != null ? me.Hand.Find(y => d.Brings(y.Kind)) : null;
            Recipe First(Duel t) => (c != null ? t.Calls().Where(y => y.Ok) : t.Hails()).FirstOrDefault();
            var x = First(d);
            if (x == null) return null;
            if (me.Style == "Bird")
            {
                // first whoever can strikes and a new guard is set; then the two go up, if their owner lives through the turn without them
                int left = Count(me.Field) - 2;
                if (NextBlow(d, true) != null || me.Hand.Any(d.CanSummon) || Danger(d, left) >= me.Life - 1000) return null;
                return () => d.Call(x.Card.Id);
            }
            void Go(Duel t)
            {
                var y = First(t);
                if (y == null) return;
                if (c != null) t.Play(c.Id, null, null, y.Card.Id);
                else t.Call(y.Card.Id);
            }
            double up = Outlook(d, Go);
            if (up < Outlook(d) - 1.5) return null;
            bool wait = d.Phase == "main" && d.CanBattle() && Outlook(d, t =>
            {
                Fight(t);
                if (t.Winner == null) Go(t);
            }) > up;
            if (wait) return null;
            if (c != null) return () => d.Play(c.Id, null, null, x.Card.Id);
            return () => d.Call(x.Card.Id);
        }

        /// What lies beside the deck and helps most, brought by this card, or null. Compared is how both sides stand once the attacks of this turn are done.
        static Great Bring(Duel d, Card c, double least = 0.2)
        {
            var me = d.Me;
            var great = Book.StyleOf(me.Style).Great;
            bool Best(Card x) => great != null && great.Contains(x.Slug);
            double now = Outlook(d);
            var l = new List<Great>();
            foreach (var x in d.Makes(c.Kind))
            {
                if (d.Info(x).Role != "form") l.Add(new Great { X = x });
                else l.AddRange(Lists.Zones.Where(z => d.CanMake(x, c.Kind, z)).Select(z => new Great { X = x, Z = z }));
            }
            foreach (var one in l)
            {
                one.Up = Outlook(d, t => t.Play(c.Id, one.Z, null, one.X.Id)) - now + (Best(one.X) ? 5 : 0)
                    + (d.Dish(one.X) ? 0.6 * d.Recipe(one.X).Of.Count(y => y.Id != null) : 0); // what went in from the hand is not lost: it is still in there
            }
            var o = Lists.Top(l, y => y.Up);
            if (o == null) return null;
            // The only one of these cards waits for a much greater one of which a single piece is missing, as long as nothing presses and it would only stand there.
            int own = d.Info(o.X).Atk;
            bool single = me.Hand.Count(y => y.Kind == c.Kind) == 1;
            bool near = d.Calls().Any(y => !y.Ok && y.Missing.Count == 1 && d.Info(y.Card).Atk >= own + 700);
            bool calm = me.Life > 4000 && !d.Foe.Field.Any(m => Open(m) && d.Atk(1 - d.Player, m) >= own);
            // A deck with one great one saves up for it once a single piece is missing, as long as nothing presses.
            bool early = great?.Count == 1 && (d.Info(o.X).Role != "form" || (d.Turn < 3 && o.X.Slug != "murarin")) && !Best(o.X) && me.Extra.Any(y => Best(y) && d.Recipe(y).Missing.Count < 2);
            return !(early && me.Life > 3000) && o.Up > least + (single && near && calm ? 3 : 0) ? o : null;
        }

        /// By how much the flagship could weaken another one with its mark now.
        static int Pinch(Duel d)
        {
            var f = d.Me.Field;
            int z = Array.FindIndex(f, m => d.Has(m, "mark"));
            return z >= 0 && d.CanStart(z) ? d.Fx(f[z]).N * Count(f) : 0;
        }

        // ---- looking for the win
        /// The attacks that win from here, one after the other, or null. Who can fly past does so at once.
        static List<Move> Storm(Duel d)
        {
            var c = d.Twin();
            int p = c.Player, q = 1 - p;
            var list = new List<Move>();
            int Force(int z) => c.Strike(p, c.Me.Field[z]);
            while (c.Winner == null)
            {
                var ready = Lists.Sorted(Lists.Zones.Where(c.CanAttack), (a, b) => Force(a) - Force(b));
                var foes = Lists.Sorted(Lists.Zones.Where(t => c.Foe.Field[t] != null && Plain(c.Foe.Field[t])), (a, b) => c.Power(q, c.Foe.Field[b]) - c.Power(q, c.Foe.Field[a]));
                var free = ready.Where(c.Direct).ToList();
                var hit = free.Count > 0 ? new Hit(free[free.Count - 1], null) : null;
                if (hit == null)
                {
                    foreach (int t in foes)
                    {
                        foreach (int z in ready)
                        {
                            var m = c.Foe.Field[t];
                            int over = Force(z) - c.Power(q, m);
                            if (over <= 0) continue;
                            bool wins = (m.Pos == "atk" || c.Pierces(p, c.Me.Field[z])) && over >= c.Foe.Life;
                            if (hit == null || wins) hit = new Hit(z, t);
                        }
                    }
                }
                if (hit == null) return null;
                c.Attack(hit.Z, hit.T);
                list.Add(new Move { A = "attack", Z = hit.Z, T = hit.T });
            }
            return c.Winner == p ? list : null;
        }

        static readonly HashSet<string> TriedSpells = new HashSet<string> { "burn", "sign", "smite", "equip", "field", "way", "dusk", "make" };
        static readonly HashSet<string> TriedPowers = new HashSet<string> { "burn", "heal", "kill", "return", "grow", "twice", "veil", "weaken", "feud", "mark" };

        /// What could still hurt the rival in this turn, before the first attack. know: what this thinker has learnt.
        static List<Move> Tries(Duel d, Func<string, bool> know)
        {
            var me = d.Me;
            int p = d.Player;
            var moves = new List<Move>();
            var had = new HashSet<string>();
            var own = Lists.Zones.Where(z => me.Field[z] != null).ToList();
            // What it may be aimed at, but nobody of its own; a single null if there is nothing to choose.
            List<int?> At(Card x)
            {
                var l = d.Marks(x);
                return l == null ? new List<int?> { null } : l.Where(y => y <= 4).Select(y => (int?)y).ToList();
            }
            foreach (var c in me.Hand.Concat(me.Back.Where(b => b != null && !b.Up)))
            {
                if (!had.Add(c.Slug ?? c.Kind)) continue;
                if (c.Type == "monster")
                {
                    var g = d.CanSummon(c) && d.Openly(c) ? Gifts(d, c) : null;
                    if (g != null) moves.Add(new Move { A = "summon", Id = c.Id, Tributes = g });
                    continue;
                }
                if (!TriedSpells.Contains(c.Kind) || !know(c.Kind) || !d.CanPlay(c)) continue;
                var aims = d.Aims(c);
                if (d.Brings(c.Kind)) moves.AddRange(d.Makes(c.Kind).Select(x => new Move { A = "play", Id = c.Id, As = x.Id }));
                else if (aims != null) moves.AddRange(aims.Select(z => new Move { A = "play", Id = c.Id, Z = z }));
                else moves.AddRange(At(c).Select(at => new Move { A = "play", Id = c.Id, At = at }));
            }
            if (know("power"))
            {
                foreach (int z in own.Where(d.CanStart))
                {
                    var f = d.EffectOf(me.Field[z].Slug);
                    if (!TriedPowers.Contains(f.Deed)) continue;
                    var give = f.Cost == "give" ? Lists.Sorted(d.Gives(z), (a, b) => d.Atk(p, me.Field[a]) - d.Atk(p, me.Field[b])).Take(1).ToList() : null;
                    moves.AddRange(At(me.Field[z]).Select(at => new Move { A = "power", Z = z, At = at, Tributes = give }));
                }
            }
            moves.AddRange(own.Where(z => me.Field[z].Pos == "def" && d.CanTurn(z)).Select(z => new Move { A = "turn", Z = z }));
            moves.AddRange(d.Hails().Select(x => new Move { A = "call", As = x.Card.Id }));
            if (!know("power")) return moves;
            moves.AddRange(own.Where(z => d.CanSplit(z) && !me.Field[z].Attacked).Select(z => new Move { A = "split", Z = z }));
            foreach (var c in me.Hand)
            {
                if (!d.CanDock(c) || !had.Add($"{c.Slug} docked")) continue;
                moves.AddRange(d.Docks().Where(z => d.Adds(p) != 0 && d.CanAttack(z)).Select(z => new Move { A = "dock", Id = c.Id, Z = z }));
            }
            return moves;
        }

        /// How many of the rival's monsters the signature card of a deck takes out of the way.
        static int Clears(string style)
        {
            switch (style)
            {
                case "Fish":
                case "Egypt":
                case "Puppet": return 1;
                case "Trooper": return 2;
                case "Norse": return 5;
                default: return 0;
            }
        }

        /// The most that this turn can bring, roughly and rather too much: without it nothing is tried out.
        static int Hope(Duel d, Func<string, bool> know)
        {
            var me = d.Me;
            int p = d.Player;
            var own = me.Field.Where(m => m != null).ToList();
            var kinds = me.Hand.Concat(me.Back).Where(c => c?.Kind != null && know(c.Kind)).Select(c => c.Kind).ToList();
            int Many(string kind) => kinds.Count(x => x == kind);
            int sign = Many("sign");
            int Burns(Card c)
            {
                var f = d.EffectOf(c.Slug);
                return f?.Deed == "burn" && f.When != "fall" && f.When != "turn" ? f.N : 0;
            }
            var fresh = me.Hand.Where(c => c.Type == "monster" && d.CanSummon(c) && d.Openly(c)).ToList();
            int foes = Count(d.Foe.Field);
            int sum = Many("burn") * Book.Spells["burn"].N + own.Sum(Burns) + Lists.Most(fresh.Select(Burns));
            if (sign > 0 && me.Style == "Egypt") sum += sign * Book.StyleOf(me.Style).Sign.N;
            if (!d.CanBattle() || me.Hushed) return sum;

            var hits = own.Where(m => !m.Attacked && m.Stuck == 0 && !m.Calm).Select(m => d.Strike(p, m)).ToList();
            if (fresh.Count > 0) hits.Add(fresh.Max(c => d.Info(c).Atk + d.Bonus(me) + d.Lift(p, null, 2)));
            var forms = kinds.Where(d.Brings).Distinct().SelectMany(k => d.Makes(k)).Concat(d.Hails().Select(x => x.Card)).ToList();
            bool Can(string deed) => forms.Any(c => DeedOf(d, c) == deed);
            if (forms.Count > 0) hits.Add(forms.Max(c => d.Info(c).Atk) + d.Bonus(me) + Lists.Most(own.Select(m => m.Plus)));
            hits = Lists.Sorted(hits, (a, b) => b - a);
            int best = hits.Count > 0 ? hits[0] : 0;
            int more = (Can("twice") ? best : 0) + Many("equip") * Book.Spells["equip"].N + (me.Ground != null || me.Home != 0 ? 0 : Many("field") * Book.Spells["field"].N * hits.Count)
                + (sign > 0 && me.Style == "Dino" ? best : 0) + (own.Any(m => DeedOf(d, m) == "twice") ? best : 0);
            int clear = (Can("past") ? 5 : forms.Count > 0 ? 1 : 0) + Many("smite") + Many("dusk") + sign * Clears(me.Style) + own.Count(m => WhenOf(d, m) == "main");
            int low = Weakest(d, own);
            if (hits.Count > 0 && d.Docks().Count > 0) sum += Lists.Most(me.Hand.Where(d.CanDock).Select(c => d.Adds(p)));
            if (hits.Count == 0) return sum;
            int through = Math.Max(0, foes - clear);
            return sum + more + hits.Take(Math.Max(0, hits.Count - through)).Sum() + (through > 0 ? Math.Max(0, best - low) : 0);
        }

        /// What the weakest of the rival's monsters holds against an attack that would cost him life.
        static int Weakest(Duel d, List<Card> own)
        {
            int q = 1 - d.Player;
            int low = 100000;
            int pinch = Pinch(d);
            bool pierce = own.Any(x => d.Has(x, "pierce"));
            foreach (var m in d.Foe.Field)
            {
                if (m == null || !Plain(m)) continue;
                if (m.Id != d.Me.Mark && m.Pos == "atk" && pinch != 0) low = Math.Min(low, d.Power(q, m) - pinch);
                else if (m.Pos == "atk" || pierce) low = Math.Min(low, d.Power(q, m));
            }
            return low;
        }

        /// A win that lies on the table: spells, powers, a summon and the attacks after them, counted together. Gives its first move. Set cards may still spoil it.
        static Move Deadly(Duel d, Func<string, bool> know)
        {
            if (Hope(d, know) < d.Foe.Life) return null;
            int p = d.Player;
            var now = Storm(d);
            if (now != null) return now[0];
            int left = 90; // so many moves are tried at most
            Move Search(Duel c, int deep)
            {
                foreach (var m in Tries(c, know))
                {
                    if (left-- <= 0) return null;
                    var n = c.Twin();
                    var happened = n.Do(m);
                    if (n.Winner == p) return m;
                    if (n.Winner != null || happened.Any(e => e.E == "draw")) continue; // nobody knows what he will draw
                    if (Hope(n, know) < n.Foe.Life) continue;
                    if (Storm(n) != null || (deep > 0 && Search(n, deep - 1) != null)) return m;
                }
                return null;
            }
            return Search(d, 3);
        }

        /// What the rival could take with his next attacks if only so many of yours stood guard, in life points.
        static int Danger(Duel d, int guards)
        {
            if (d.Foe.Hushed || d.Me.Shield) return 0;
            var l = Lists.Sorted(d.Foe.Field.Where(Open).Select(m => d.Atk(1 - d.Player, m)), (a, b) => b - a);
            if (guards < 0) guards = Math.Max(0, l.Count + guards); // the browser's slice counts from the end then
            return l.Skip(guards).Sum();
        }

        // ---- whom it wants
        /// How much sooner or later an effect works, by when it does.
        static double Soon(string when)
        {
            switch (when)
            {
                case "light": return 0.5;
                case "come": return 1;
                case "flip": return 0.6;
                case "fall": return 0.5;
                case "hurt": return 0.4;
                case "main": return 0.6;
                case "turn": return 0.8;
                case "stand": return 0.4;
                case "win": return 0.3;
                case "stack": return 0.2;
                case "given": return 0.2;
                case "leave": return 0;
                case "hold": return 0.6;
                default: return double.NaN; // the browser game has no value for it either, and compares with that
            }
        }

        /// What the effect of a monster in the hand is worth just now, in attack: a small one that draws goes before a plain one that strikes a little harder.
        static double Lure(Duel d, Card c, int wall)
        {
            var me = d.Me;
            if (d.Is(d.Player, "Dragon") && me.Hand.Any(x => x.Slug != null && d.Bonded(c.Slug, x.Slug))) return 1500; // the rider first: his dragon waits in the hand
            var f = d.EffectOf(c.Slug);
            if (f == null || (f.Deed == "surge" && !me.Summoned)) return 0;
            int q = 1 - d.Player;
            bool open = d.Foe.Field.Any(Open);
            bool now = f.When == "come" || f.When == "flip";
            bool beaten = d.Info(c).Atk + d.Bonus(me) < wall;
            double Value()
            {
                switch (f.Deed)
                {
                    case "draw": return 700 * Math.Min(2, f.N);
                    case "burn": return f.N;
                    case "heal": return f.N * 0.5;
                    case "kill": return !now || d.Top(q, f.N) >= 0 ? 1500 : 0;
                    case "return": return open ? 1000 : 0;
                    case "tire": return open ? 600 : 0;
                    case "weaken": return open ? f.N : 0;
                    case "row": return d.Behind(q).Count > 0 ? 800 : 0;
                    case "drop": return d.Foe.Hand.Count > 0 ? 700 : 0;
                    case "token": return 500 * f.N;
                    case "raise": return !now || me.Grave.Any(x => x.Type == "monster" && d.Tier(x) == 0) ? 1200 : 0;
                    case "call": return 1200;
                    case "pupil": return 1200;
                    case "grow": return f.N;
                    case "hard": return beaten ? 1500 : 500;
                    case "surge": return 2 * f.N;
                    case "face": return open ? 1000 : 300;
                    case "unused": return 1000;
                    case "recall": return me.Count > 1 ? 1000 : 0;
                    case "aura": return f.N * 2 * Count(me.Field);
                    case "lord": return f.N * 4;
                    default: return 500;
                }
            }
            return Value() * Soon(f.When);
        }

        /// Would this one fill a place that is still empty in the sum? Then it goes before one that strikes a little harder.
        static double Wanted(Duel d, Card c)
        {
            var me = d.Me;
            var style = Book.StyleOf(me.Style);
            if (style?.Ace == null || style.Call != "sum" || me.Style == "Clockwork" || me.Extra.Count == 0 || d.Stood(d.Player)) return 0;
            var need = d.Recipe(me.Extra[0]).Missing.Select(d.Facts).Where(x => x != null);
            int level = d.Info(c).Level;
            return need.Any(x => x.Slug == c.Slug || (x.Level == level && !(me.Style == "Shadow" && x.Slug == "chochinra"))) ? 900 : 0;
        }

        /// Whom the computer drafts: who is still missing for the captain, else the strongest.
        public static Card Scout(Duel d, List<Card> l)
        {
            return Lists.Top(l, c => c.Kind != null ? 0 : Wanted(d, c) + d.Info(c).Atk + 0.4 * d.Info(c).Defense - (d.Me.Hand.Any(x => x.Slug == c.Slug) ? 200 : 0));
        }

        /// Where one that bars its opposite should stand: across from the strongest that can be barred, best beside its own. Null: nowhere.
        static int? Across(Duel d, Card c)
        {
            int p = d.Player;
            var give = Gifts(d, c) ?? new List<int>();
            return Lists.TopZone(Lists.Zones.Where(z => give.Contains(z) || d.Vacant(p, z)), z =>
            {
                var x = d.Foe.Field[Rule.Zones - 1 - z];
                return (Open(x) ? Dear(d, 1 - p, x) : 0) + 0.1 * d.Beside(p, z);
            });
        }

        // ---- the clock, the machines and what can be taken apart
        /// Which gear goes into the clock: whoever helps most, once a guard stands on the table.
        static Func<List<Ev>> Winding(Duel d)
        {
            var l = d.Me.Hand.Where(c => c.Slug != null).Select(c => new Payer(null, c.Id)).Concat(Lists.Zones.Select(z => new Payer(z, null))).Where(x =>
            {
                int? now = d.Winds(x.Z, x.Id);
                return now != null && now != Book.Styles["Clockwork"].N;
            }).ToList();
            if (l.Count == 0) return null;
            double Up(Payer x) => Outlook(d, t => t.Wind(x));
            var best = Lists.Top(l, Up);
            if (!(Up(best) > Outlook(d) - 1)) return null;
            return () => d.Do(new Move { A = "wind", Z = best.Z, Id = best.Id });
        }

        /// Which card of the hand goes onto which: the weakest that is not needed for the next summon, onto the one that has most parts already, or else onto the strongest.
        static Func<List<Ev>> Docking(Duel d)
        {
            var f = d.Me.Field;
            var l = d.Me.Hand.Where(d.CanDock).ToList();
            if (l.Count == 0 || (!d.Me.Summoned && l.Count < 2 && !d.Stood(d.Player))) return null;
            int? z = Lists.TopZone(d.Docks(), q => d.Atk(d.Player, f[q]) + 1e4 * (f[q].Parts?.Count ?? 0) - (f[q].Stuck != 0 ? 900 : 0));
            var c = Lists.Top(l, x => -d.Info(x).Atk);
            return () => d.Dock(c.Id, z.Value);
        }

        /// Is it good to take a dish or a knot apart now? By how both sides stand after the attacks of this turn.
        static Func<List<Ev>> Undo(Duel d)
        {
            var l = Lists.Zones.Where(d.CanSplit).ToList();
            if (l.Count == 0) return null;
            double now = Outlook(d);
            var up = l.ToDictionary(z => z, z => Outlook(d, t => t.Split(z)) - now - 0.4);
            int best = Lists.TopZone(l, z => up[z]).Value;
            return up[best] > 0.1 ? () => d.Split(best) : (Func<List<Ev>>)null;
        }
    }
}
