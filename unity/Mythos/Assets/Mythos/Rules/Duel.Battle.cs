// The battle: who may strike, the blow itself and what follows from it, and what a blow would bring.
using System;
using System.Collections.Generic;
using System.Linq;

namespace Mythos.Rules
{
    /// What a blow would bring. Mine, Theirs: the zones of those who fall; Me, Foe: how the life of the attacker's and of the other side changes.
    /// Unknown: the target has not been seen, or a throw of the coin decides.
    public sealed class Forecast
    {
        public bool Unknown;
        public List<int> Mine = new List<int>(), Theirs = new List<int>();
        public int Me, Foe;

        internal bool Same(Forecast x) => Mine.SequenceEqual(x.Mine) && Theirs.SequenceEqual(x.Theirs) && Me == x.Me && Foe == x.Foe;
    }

    public partial class Duel
    {
        /// Could it strike, or do something instead of it? Calm: it has done something else.
        public bool Able(Card m) => CanBattle() && !Me.Hushed && !m.Attacked && !m.Calm && !m.Column && m.Stuck == 0 && m.Late != Turn && Winner == null;

        /// May the monster in this zone attack?
        public bool CanAttack(int z)
        {
            var m = Me.Field[z];
            return m != null && m.Pos == "atk" && Able(m) && !Faced(Player, z);
        }

        /// The knots of Topology: whoever stands right across from one of them cannot attack. Zones count from each player's left.
        public bool Faced(int p, int z) => Has(Side[1 - p].Field[Rule.Zones - 1 - z], "face");
        /// Does it cost life when it beats a defender?
        public bool Pierces(int p, Card m) => Has(m, "pierce");
        /// May this monster strike the rival directly? Always when no monster is in the way.
        public bool Direct(int z) => !Foe.Field.Any(m => m != null) || (Me.Field[z] != null && Me.Field[z].Past);

        /// The monster in zone z attacks the one in zone target, or without it the rival.
        public virtual List<Ev> Attack(int z, int? target = null)
        {
            Need(CanAttack(z), "That monster cannot attack now.");
            var m = Me.Field[z];
            if (target == null) Need(Direct(z), "A monster is in the way.");
            else Need(Foe.Field[target.Value] != null, "There is no monster there.");
            Phase = "battle";
            m.Attacked = m.Fought = true;
            return Moment(new Chain { When = "attack", Z = z, T = target });
        }

        /// This life was lost in the fight itself, not by an effect.
        List<Ev> Struck(int p, int n)
        {
            var l = Hurt(p, n);
            l[0].Blow = true;
            return l;
        }

        /// The blow itself, once nothing stops it any more.
        public virtual List<Ev> Clash(int z, int? target)
        {
            int a = Player, d = 1 - a;
            var m = Me.Field[z];
            var t = target == null ? null : Foe.Field[target.Value];
            var out_ = new List<Ev>();
            bool flipped = t != null && t.Hidden;
            if (flipped)
            {
                var struck = Reveal(d, t);
                if (struck.Count > 0)
                {
                    out_.Add(new Ev("position", d, target) { Pos = t.Pos });
                    out_.AddRange(struck);
                }
                if (Winner != null || Me.Field[z] == null) return out_; // the ambush ended the duel, or took the attacker
            }
            bool coin = Is(a, "Western");
            bool heads = coin && Rnd() < 0.5;
            int force = Strike(a, m) + (heads ? N(a) : 0);
            if (coin) out_.Add(new Ev("coin", a) { Heads = heads });
            if (t == null)
            {
                out_.Add(new Ev("battle", a, z) { Slug = m.Slug, Direct = true, Atk = force, Loss = force });
                out_.AddRange(Struck(d, force));
                out_.AddRange(Fire("hurt", a, m, z));
            }
            else
            {
                Meet(out_, z, target.Value, m, t, force, flipped);
            }
            if (m.Twice && Me.Field[z] == m && Winner == null) m.Twice = m.Attacked = false;
            return out_;
        }

        /// Two monsters meet: m from zone z with this attack, and t in the zone target.
        void Meet(List<Ev> out_, int z, int target, Card m, Card t, int force, bool flipped)
        {
            int a = Player, d = 1 - a;
            string pos = t.Pos;
            int against = Power(d, t);
            int from = out_.Count;
            string result = force > against ? "win" : force < against ? "lose" : "tie";
            out_.Add(new Ev("battle", a, z) { Target = target, Slug = m.Slug, Foe = t.Slug, Pos = pos, Flipped = flipped, Atk = force, Against = against, Result = result });
            if (pos == "atk")
            {
                if (force >= against) Fell(out_, d, target);
                if (force <= against) Fell(out_, a, z);
                if (force != against) out_.AddRange(Struck(force > against ? d : a, Math.Abs(force - against)));
            }
            else if (force > against)
            {
                Fell(out_, d, target);
                if (Pierces(a, m)) out_.AddRange(Struck(d, force - against));
            }
            else if (force < against)
            {
                out_.AddRange(Struck(a, against - force));
            }
            // who still stands
            var mine = Side[a].Field[z] == m ? m : null;
            var theirs = Side[d].Field[target] == t ? t : null;
            bool loss = out_.Skip(from).Any(e => e.E == "life" && e.P == d);
            if (theirs == null) out_.AddRange(Fire("fall", d, t, target, mine != null ? z : (int?)null));
            if (mine == null) out_.AddRange(Fire("fall", a, m, z, theirs != null ? target : (int?)null));
            if (mine != null && Side[a].Field[z] == m)
            {
                if (theirs == null) out_.AddRange(Fire("win", a, m, z));
                if (loss) out_.AddRange(Fire("hurt", a, m, z));
            }
            if (theirs != null && Side[d].Field[target] == t) out_.AddRange(Fire("hold", d, t, target));
            if (theirs != null && mine == null && Side[d].Field[target] == t) out_.AddRange(Fire("win", d, t, target));
            if (Is(a, "Band") && mine != null && theirs == null && !m.Again && Winner == null)
            {
                m.Again = true;
                if (pos == "atk") m.Attacked = false;
                m.Plus += N(a);
                out_.Add(new Ev("style", a));
            }
            foreach (var x in out_.Skip(from).Where(e => e.E == "destroy" && e.Why == "battle").ToList())
            {
                if (Winner != null) break;
                out_.AddRange(Mourn(x, x.P == d ? mine : theirs));
                if (x.Token) out_.AddRange(Toll(x.P.Value));
            }
        }

        /// The one in this zone has lost. An extra life is used up first.
        void Fell(List<Ev> out_, int p, int q)
        {
            var x = Side[p].Field[q];
            if (!Side[p].Shield)
            {
                if (Has(x, "hard") && x.Held != Turn)
                {
                    x.Held = Turn;
                    out_.Add(new Ev("effect", p, q) { Slug = x.Slug });
                    return;
                }
                if (Has(x, "columns") && Columns(p).Count > 0) // they carry him
                {
                    out_.Add(new Ev("effect", p, q) { Slug = x.Slug });
                    return;
                }
                if (Has(x, "tiers") && x.Parts != null && x.Parts.Count > 0) // the top tier takes the blow
                {
                    out_.Add(new Ev("style", p));
                    out_.Add(Shed(p, x, q));
                    return;
                }
            }
            out_.Add(Destroy(p, q, "battle"));
        }

        /// One of the monsters has fallen in battle, as the event x says: another takes its place, or it rises among those who beat it. by: who has beaten it and still stands.
        List<Ev> Mourn(Ev x, Card by)
        {
            int p = x.P.Value;
            int z = x.Z.Value;
            if (x.Under != null) // the form is broken, the hero is not
            {
                var g = Side[p].Grave;
                return new List<Ev> { Rise(p, Lists.Cut(g, g.FindIndex(c => c.Id == x.Under)), "def", "form", z) };
            }
            return x.Token || !Has(by, "wrap") ? new List<Ev>() : Wrap(p, x.Slug, z);
        }

        /// Egypt: whoever the pharaoh has beaten lies wrapped in its own place and blocks it. The card itself is in its owner's graveyard.
        List<Ev> Wrap(int p, string slug, int z)
        {
            int q = 1 - p;
            var tomb = Side[p].Tomb;
            if (!Vacant(p, z) || tomb.Count(x => x != null) >= Book.Styles["Egypt"].Most) return new List<Ev>();
            tomb[z] = slug;
            int at = Array.FindIndex(Side[q].Field, m => Has(m, "wrap"));
            if (at < 0) return new List<Ev>();
            return new List<Ev> { new Ev("effect", q, at) { Slug = Side[q].Field[at].Slug }, new Ev("wrap", p, z) { Slug = slug } };
        }

        /// A servant of p's has fallen in battle: whoever mourns it takes life for it.
        List<Ev> Toll(int p)
        {
            var out_ = new List<Ev>();
            for (int z = 0; z < Side[p].Field.Length; z++)
            {
                var m = Side[p].Field[z];
                if (Winner != null || !Has(m, "toll")) continue;
                out_.Add(new Ev("effect", p, z) { Slug = m.Slug });
                out_.AddRange(Owe(Hurt(1 - p, Fx(m).N), new Source { P = p, Slug = m.Slug }));
            }
            return out_;
        }

        /// One of p's open monsters strikes the strongest other one on its own side, and if nobody else stands open there, its own player.
        /// It is the work of a card: no effect answers it, and whatever life it costs is p's.
        public List<Ev> Feud(int p, int z)
        {
            var f = Side[p].Field;
            var m = f[z];
            int? target = Lists.First(Ranks(p), q => q != z);
            int force = Atk(p, m);
            if (target == null)
            {
                var alone = new List<Ev> { new Ev("feud", p, z) { Slug = m.Slug, Atk = force, Against = 0 } };
                alone.AddRange(Hurt(p, force));
                return alone;
            }
            var t = f[target.Value];
            int against = Power(p, t);
            bool up = t.Pos == "atk";
            var fall = new List<Spot>();
            if (force > against || (up && force == against)) fall.Add(new Spot(p, target.Value));
            if (up && force <= against) fall.Add(new Spot(p, z));
            int loss = up ? Math.Abs(force - against) : Math.Max(0, against - force);
            var out_ = new List<Ev> { new Ev("feud", p, z) { Target = target, Slug = m.Slug, Foe = t.Slug, Pos = t.Pos, Atk = force, Against = against } };
            out_.AddRange(Raze(fall));
            if (loss > 0) out_.AddRange(Hurt(p, loss));
            return out_;
        }

        /// What this blow would bring if nobody answers it, tried out on a copy. Null: there is no such blow.
        /// seen: whoever asks knows the target although it lies face-down, because it is his own.
        public Forecast Forecast(int z, int? target = null, bool seen = false) => PreviewBlow(z,target,seen,out _);

        // The forecast records the LP change. Give the player the full blow separately.
        internal Forecast PreviewBlow(int z,int? target,bool seen,out int finishingHit)
        {
            finishingHit=0;
            var t = target == null ? null : Foe.Field[target.Value];
            if (Me.Field[z] == null || (target == null ? !Direct(z) : t == null)) return null;
            if (t != null && t.Hidden && !t.Known && !seen) return new Forecast { Unknown = true };
            var low=TryBlow(z,target,0,out int first);
            var high=TryBlow(z,target,.999,out int second);
            if(!low.Same(high))return new Forecast { Unknown=true };
            finishingHit=first==second?first:-1;
            return low;
        }

        /// The same with a certain throw of the coin.
        Forecast TryBlow(int z,int? target,double dice,out int final)
        {
            var c = Twin();
            var m = c.Me.Field[z];
            c.Rnd = () => dice;
            c.Phase = "battle";
            m.Attacked = m.Fought = true;
            var events=c.Clash(z,target);
            var gone=events.Where(e=>e.E=="destroy" && e.Why!="tribute").ToList();
            List<int> Fallen(int p) => gone.Where(e => e.P == p && Side[p].Field[e.Z.Value] != null).Select(e => e.Z.Value).OrderBy(q => q).ToList();
            int a = Player;
            final=0;
            if(c.Side[1-a].Life==0)
                // A skill can deal the last few points after a much larger hit.
                // Keep overkill from the events and count the whole exchange.
                final=-events.Where(e=>e.E=="life" && e.P==1-a).Sum(e=>e.By??0);
            return new Forecast { Mine=Fallen(a), Theirs=Fallen(1-a), Me=c.Side[a].Life-Side[a].Life,
                Foe=c.Side[1-a].Life-Side[1-a].Life };
        }
    }
}
