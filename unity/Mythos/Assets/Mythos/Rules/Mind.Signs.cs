// The computer player, third part: when it plays the signature card of its deck, and when the power of a monster is worth its price.
using System;
using System.Collections.Generic;
using System.Linq;

namespace Mythos.Rules
{
    public static partial class Mind
    {
        const int Yes = -1; // play it, there is no zone to choose

        /// The signature card, if this is the time for it. c: the card, or null if it cannot be played.
        static Func<List<Ev>> PlaySign(Duel d, View s, Card c)
        {
            if (c == null) return null;
            int? z = When(d, s);
            var aims = d.Aims(c);
            if (aims != null)
            {
                if (z == null || !aims.Contains(z.Value)) return null;
                return () => d.Play(c.Id, z);
            }
            if (z == Yes) return () => d.Play(c.Id);
            var marks = z == null ? null : d.Marks(c);
            if (marks == null || !marks.Contains(z.Value)) return null;
            return () => d.Play(c.Id, null, z);
        }

        /// The zone it is meant for (for Fish and Puppet: the rival's), Yes, or null: not now.
        static int? When(Duel d, View s)
        {
            var me = d.Me;
            var foe = d.Foe;
            int own = s.Mine.Count;
            var strongest = s.Mine.LastOrDefault();
            var weakest = s.Mine.FirstOrDefault();
            int? If(bool yes) => yes ? Yes : (int?)null;
            int? Only(int? z, bool yes) => yes ? z : null;
            double All(int p) => d.Side[p].Field.Aggregate(0.0, (n, m) => n + (m != null ? Dear(d, p, m) : 0));
            switch (me.Style)
            {
                case "Dragon":
                case "Kitchen":
                case "Shadow":
                case "Arcade":
                    return Yes;
                case "Magician":
                    return If(own < 5 && (d.Stood(s.P) ? Deeds.Small(me) < 1 : Deeds.Small(me) < 2 || me.Hand.Count > 5));
                case "Fish": // where it opens the way
                    int prey = d.Top(s.Q, Book.Styles["Fish"].Sign.N);
                    return Only(prey, prey >= 0 && Spree(d, c => Deeds.Sign("Fish").Run(c, null, null, 0, prey)) - Spree(d) > 0.9);
                case "Tech":
                    return Lists.TopZone(SignAims(d), z => 1e4 * (me.Field[z].Parts?.Count ?? 0) + d.Atk(s.P, me.Field[z]));
                case "Sports": // the keeper who is missing, or another blow
                    double now = Outlook(d);
                    double After(int z) => Outlook(d, t => Deeds.Sign("Sports").Run(t, z, null, 0, null));
                    int? change = Lists.TopZone(SignAims(d), After);
                    return Only(change, change != null && After(change.Value) > now + 0.3);
                case "Myth":
                    return If(d.Ruins(s.P).Count > 1 || own < 2);
                case "Undead":
                    return If(!d.Stood(s.P) && d.Recipe(me.Extra.FirstOrDefault() ?? new Card { Slug = Book.Styles["Undead"].Ace }).Missing.Count > 0);
                case "Garden":
                    return If(!s.Mine.Any(x => x.M.Leaf != 0) || own < 3);
                case "Dino":
                    return Only(strongest?.Z, strongest != null && d.CanAttack(strongest.Z) && (s.Seen.Count == 0 || s.Seen.Any(m => m.Hidden || d.Power(s.Q, m) < d.Strike(s.P, strongest.M))));
                case "Candy":
                    return If(s.Seen.Count > 1 || s.Wall >= s.Best);
                case "Clockwork":
                    return If(own > 0);
                case "Racer":
                    return s.Mine.LastOrDefault(x => d.CanAttack(x.Z))?.Z;
                case "Band": // when it wins a battle that would be lost, or many or free attackers profit
                    bool go = d.CanBattle() && !me.Hushed && s.Mine.Any(x => d.CanAttack(x.Z) || (x.M.Pos == "def" && d.CanTurn(x.Z)));
                    return If(go && s.Best + Book.Styles["Band"].Sign.N * own > s.Wall && (s.Seen.Count == 0 || s.Best <= s.Wall || own > 1));
                case "Western":
                    return If(s.Wall >= 2000 && me.Life > 2500);
                case "Topology":
                    return If(own < 4);
                case "Trooper":
                    double two = 0;
                    foreach (int z in d.Ranks(s.Q).Take(2)) two += Dear(d, s.Q, foe.Field[z]);
                    return Only(weakest?.Z, !foe.Shield && weakest != null && two > Dear(d, s.P, weakest.M) + 1.6);
                case "Bird":
                    return If(own > 0 && !foe.Hushed && Spree(d, c => Deeds.Sign("Bird").Run(c, null, null, 0, null)) - Spree(d) + 0.7 * s.Open.Count(m => m.Stuck == 0) > 0.6);
                case "Starship":
                    return If(own > 0 && s.Seen.Count > 0);
                case "Puppy":
                    return If(own >= Book.Styles["Puppy"].Sign.N);
                case "Egypt": // an insect that falls is not lost
                    int a = d.Top(s.P), b = d.Top(s.Q);
                    if (b < 0 || foe.Shield) return null;
                    double theirs = Dear(d, s.Q, foe.Field[b]);
                    if (a < 0) return If(theirs > 2 && me.Life > 2500);
                    return If(theirs - Dear(d, s.P, me.Field[a]) > (d.Stood(s.P) || d.Offer(s.P).Missing.Count == 0 ? 0.8 : 0));
                case "Puppet":
                    int? fighter = Lists.TopZone(d.Marks(new Card { Kind = "sign" }) ?? new List<int>(), z => Quarrel(d, s.Q, z));
                    return Only(fighter, fighter != null && Quarrel(d, s.Q, fighter.Value) >= 1.5);
                case "Norse":
                    return If(!foe.Shield && All(s.Q) - All(s.P) > 2.2);
                case "Hero":
                    return If(own == 0);
                default:
                    return null;
            }
        }

        static List<int> SignAims(Duel d) => d.Aims(new Card { Kind = "sign" });

        // ---- the powers of its own monsters
        /// What a power would bring. At: whom it is aimed at.
        sealed class Gain
        {
            public double Up;
            public int? At;
            public bool Nobody;     // it has to be aimed, and there is nobody worth it
        }

        /// Is the power of one of its monsters worth its price just now?
        static Func<List<Ev>> Powers(Duel d, View s)
        {
            var me = d.Me;
            Func<List<Ev>> got = null;
            double most = 0.25;
            foreach (var own in s.Mine)
            {
                int z = own.Z;
                if (!d.CanStart(z)) continue;
                var f = d.EffectOf(own.M.Slug);
                var gives = f.Cost == "give" ? d.Gives(z) : new List<int>();
                var give = s.Mine.Find(x => gives.Contains(x.Z)); // the weakest of them
                double cost = CostOf(d, s, own, f, give);
                var gain = GainOf(d, s, own, f, give?.Z);
                if (gain.Nobody || !(gain.Up - cost > most)) continue;
                most = gain.Up - cost;
                got = () => d.Start(z, null, give?.Z, gain.At);
            }
            return got;
        }

        /// What the price is worth.
        static double CostOf(Duel d, View s, View.Own own, Effect f, View.Own give)
        {
            var me = d.Me;
            switch (f.Cost)
            {
                case "card": return me.Hand.Count > 3 ? 0.7 : me.Hand.Count > 1 ? 1.1 : 1.5;
                case "life": return me.Life - f.Pay < 1500 ? 9 : f.Pay / (me.Life > 5000 ? 1500.0 : 1000.0);
                case "give": return give != null ? Dear(d, s.P, give.M) : 9;
                case "rest": return Instead(d, s, own);
                case "part": return 0.8;
                case "free": return 0;
                default: return double.NaN;
            }
        }

        /// What the monster would do instead: strike freely, or beat something.
        static double Instead(Duel d, View s, View.Own own)
        {
            int force = d.Strike(s.P, own.M);
            if (!d.CanAttack(own.Z)) return 0;
            if (d.Direct(own.Z)) return force / 900.0;
            return Lists.Most(s.Seen.Where(x => Plain(x) && d.Power(s.Q, x) < force).Select(x => 0.4 + Dear(d, s.Q, x)));
        }

        static Gain GainOf(Duel d, View s, View.Own own, Effect f, int? give)
        {
            int p = s.P, q = s.Q, z = own.Z;
            var m = own.M;
            var me = d.Me;
            var foe = d.Foe;
            var l = d.Marks(m);
            int force = d.Strike(p, m);
            double n = f.N;
            Gain Just(double up) => new Gain { Up = up };
            Gain On(int? at, Func<Card, double> worth) => at == null ? new Gain { Nobody = true } : new Gain { At = at, Up = worth(foe.Field[at.Value]) };
            int Threat() => Lists.Most(s.Open.Select(x => d.Atk(q, x)));
            switch (f.Deed)
            {
                case "kill":
                    if (foe.Shield) return Just(0);
                    return On(Target(d, s, l), x => d.Power(q, x) < s.Strike ? 0.6 * Dear(d, q, x) : Dear(d, q, x) + 0.3);
                case "return":
                    return On(Target(d, s, l), x => Plain(x) && d.Power(q, x) < s.Strike ? 0.5 * Dear(d, q, x) : 0.9 * Dear(d, q, x));
                case "tire":
                    return On(Target(d, s, l), x => d.Atk(q, x) >= s.Best ? 0.5 * Dear(d, q, x) : 0.4);
                case "row":
                    int? rear = RearOf(d, l);
                    return rear == null ? new Gain { Nobody = true } : new Gain { At = rear, Up = BehindWorth(d, rear.Value) };
                case "veil":
                    return On(Blind(d, s, l), x => 0.4 + Dear(d, q, x));
                case "burn":
                    return Just(n / 1000 * (foe.Life <= 3000 ? 1.6 : 1));
                case "heal":
                    return Just(n / (me.Life < 3000 ? 900 : 1600));
                case "draw":
                    return Just(n);
                case "drop":
                    return Just(1.1);
                case "raise":
                case "call":
                    return Just(1.4);
                case "weaken":
                    return Just(n / 1000 * s.Open.Count + (force <= s.Wall && force + f.N > s.Wall ? 1 : 0));
                case "token":
                    return Just(0.7 * Math.Min(f.N, Rule.Zones - s.Mine.Count));
                case "hide":
                    return Just(Threat() < force ? 0 : Threat() < d.Def(p, m) ? 1.5 : 0.4);
                case "mark": // it costs nothing
                    double now = Outlook(d);
                    double Up(int t) => Outlook(d, c => c.Start(z, null, give, t));
                    int? marked = Lists.TopZone(l, Up);
                    return marked == null ? new Gain { Nobody = true } : new Gain { At = marked, Up = Up(marked.Value) - now + 0.3 };
                case "lock":
                    return On(Target(d, s, l), x => 0.7 * Dear(d, q, x) - (foe.Life < 1500 ? 0.4 : 0));
                case "lift":
                    int hit = Danger(d, s.Mine.Count - 1);
                    if (d.CanAttack(z) || hit >= me.Life - 1000) return Just(0);
                    return Just((Threat() >= force ? 0.6 * Dear(d, p, m) : 0.4) - hit / 2500.0);
                case "spit":
                    return Just(1.2);
                case "feud":
                    int? fighter = Lists.TopZone(l, x => Quarrel(d, q, x));
                    return fighter == null ? new Gain { Nobody = true } : new Gain { At = fighter, Up = Quarrel(d, q, fighter.Value) };
                case "grow":
                    return Just((force < s.Wall && force + f.N > s.Wall ? 1.9 : 0.9) * (n / 800));
                case "twice":
                    return Just(Twice(d, s, m, force));
                default:
                    return Just(0.8); // a deed that nobody has valued yet
            }
        }

        /// What a second blow brings.
        static double Twice(Duel d, View s, Card m, int force)
        {
            if (s.Seen.Count == 0) return force / 900.0;
            if (s.Seen.Count(x => Plain(x) && d.Power(s.Q, x) < force) > (d.Has(m, "hard") ? 0 : 1)) return 1.8;
            return s.Seen.Count == 1 && s.Open.Any(x => d.Power(s.Q, x) < force) ? force / 1000.0 : 0;
        }
    }
}
