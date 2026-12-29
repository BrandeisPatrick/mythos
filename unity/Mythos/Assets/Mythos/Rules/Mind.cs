// The computer player: the second half of game/rules.js. It plays one step at a time, so that the screen can show each.
// It tries things out on copies of the duel (Duel.Twin) and always goes through the same moves as a person. Its thoughts are in numbers with a fraction:
// the order in which they are added up is that of the browser game, because another order would round differently and choose differently.
// Mind.cs: what it does in its turn, and how it answers. Mind.Trials.cs: what it tries out and how it weighs a table. Mind.Signs.cs: when it plays the card of its deck.
using System;
using System.Collections.Generic;
using System.Linq;

namespace Mythos.Rules
{
    /// What the thinker sees of the table.
    sealed class View
    {
        /// One of its own monsters and where it stands.
        public sealed class Own
        {
            public Card M;
            public int Z;
        }

        public int P, Q;                                // itself and the rival
        public List<Own> Mine = new List<Own>();        // its monsters, the weakest first
        public List<Card> Seen = new List<Card>();      // everybody who stands on the other side
        public List<Card> Open = new List<Card>();      // and of these whoever lies open
        public int Wall;                                // what an attack has to beat
        public int Best;                                // the best attack it could make
        public int Strike;                              // the best attack among those who can strike now
    }

    public static partial class Mind
    {
        static bool Open(Card m) => m != null && !m.Hidden;
        /// Do both know what it is?
        static bool Plain(Card m) => !m.Hidden || m.Known;
        static int Count(Card[] l) => l.Count(m => m != null);
        /// Clearly behind: then it dares more and saves nothing.
        static bool Trails(Duel d) => d.Me.Life + 2000 <= d.Foe.Life;
        static string DeedOf(Duel d, Card m) => d.EffectOf(m.Slug)?.Deed;
        static string WhenOf(Duel d, Card m) => d.EffectOf(m.Slug)?.When;

        // ---- its turn
        /// The next step of the player whose turn it is, or null when his turn is over. tricks: how many of Book.Tricks it knows.
        public static Func<List<Ev>> Think(Duel d, int tricks = int.MaxValue)
        {
            if (d.Winner != null) return null;
            bool Knows(string trick) => Book.Tricks.IndexOf(trick) < tricks;
            var kill = Deadly(d, Knows);
            if (kill != null) return () => d.Do(kill); // the win lies on the table
            if (d.Phase == "main")
            {
                var first = Plan(d, Knows, false);
                if (first != null) return first;
            }
            var next = NextBlow(d, false);
            if (next != null) return () => d.Attack(next.Z, next.T);
            if (d.Phase == "battle")
            {
                var last = Plan(d, Knows, true);
                if (last != null) return last;
            }
            return Rest(d);
        }

        static View Look(Duel d)
        {
            int p = d.Player, q = 1 - p;
            var s = new View { P = p, Q = q };
            foreach (int z in Lists.Zones)
            {
                if (d.Me.Field[z] != null) s.Mine.Add(new View.Own { M = d.Me.Field[z], Z = z });
            }
            s.Mine = Lists.Sorted(s.Mine, (a, b) => d.Atk(p, a.M) - d.Atk(p, b.M));
            s.Seen = d.Foe.Field.Where(m => m != null).ToList();
            s.Open = s.Seen.Where(m => !m.Hidden).ToList();
            s.Wall = WallOf(d, s);
            s.Best = Lists.Most(s.Mine.Where(x => x.M.Pos == "atk" || d.CanTurn(x.Z)).Select(x => d.Atk(p, x.M)));
            s.Strike = Lists.Most(s.Mine.Where(x => d.CanAttack(x.Z)).Select(x => d.Strike(p, x.M)));
            return s;
        }

        /// What an attack has to beat; with the mark of the flagship on one of them, where that helps.
        static int WallOf(Duel d, View s)
        {
            var known = s.Seen.Where(Plain).ToList();
            int wall = Lists.Most(known.Select(m => d.Power(s.Q, m)));
            int pinch = Pinch(d);
            if (pinch == 0) return wall;
            foreach (var m in s.Open)
            {
                if (m.Id == d.Me.Mark) continue;
                wall = Math.Min(wall, known.Max(x => d.Power(s.Q, x) - (x == m ? pinch : 0)));
            }
            return Math.Max(0, wall);
        }

        /// What it does with its cards. after: the battle is over, what is left goes to the table.
        static Func<List<Ev>> Plan(Duel d, Func<string, bool> knows, bool after)
        {
            var me = d.Me;
            string way = me.Style;
            var s = Look(d);
            var lies = me.Back.Where(b => b != null && !b.Up).ToList();
            int slots = me.Back.Count(b => b == null);
            Card Has(string k) => knows(k) ? me.Hand.Concat(lies).FirstOrDefault(c => c.Kind == k && d.CanPlay(c)) : null;
            // Kept for the rival's turn.
            Func<List<Ev>> Hold(string k)
            {
                var c = me.Hand.Find(x => x.Kind == k);
                if (c == null || !knows(k) || !knows("set") || slots <= 1 || lies.Any(x => x.Kind == k)) return null;
                return () => d.Set(c.Id);
            }

            var card = Has("way");
            if (card != null) return () => d.Play(card.Id);
            card = Has("field");
            if (me.Ground == null && card != null && ((s.Mine.Count > 0 && me.Home == 0) || way == "Magician")) return () => d.Play(card.Id);
            foreach (string k in new[] { "mirror", "pit", "deny", "draw", "gale" })
            {
                var c = Has(k);
                if (c != null && (k != "deny" || (me.Hand.Count > 2 && !lies.Any(x => x.Kind == k)))) return () => d.Play(c.Id);
            }
            var step = PlanSpells(d, s, Has, Hold, lies);
            if (step != null) return step;

            bool early = way == "Trooper" || way == "Egypt" || way == "Norse" || way == "Puppet"; // these are played before somebody new comes
            step = early ? PlaySign(d, s, Has("sign")) : null;
            if (step != null) return step;
            var make = Book.StyleOf(way)?.Ace == null ? Has("make") : null; // the deck's own card calls a great one
            var great = make != null ? Bring(d, make) : null;
            if (great != null) return () => d.Play(make.Id, great.Z, null, great.X.Id);
            step = Hail(d);
            if (step != null) return step;
            if (!after && knows("power"))
            {
                step = Undo(d);
                if (step != null) return step;
            }

            var next = Pick(d, s);
            if (next != null) return Enter(d, s, next, knows, lies);

            step = knows("power") ? Docking(d) ?? Winding(d) : null;
            if (step != null) return step;
            step = PlaySign(d, s, Has("sign"));
            if (step != null) return step;
            if (way == "Puppet")
            {
                step = Hold("sign");
                if (step != null) return step;
            }
            step = knows("power") ? Powers(d, s) : null;
            if (step != null) return step;
            step = PlanTurns(d, s, after);
            if (step != null) return step;

            var equip = Has("equip");
            var t = equip == null ? null : Lists.Top(s.Mine.Where(x => !x.M.Hidden && x.M.Pos == "atk"), x => d.Atk(s.P, x.M));
            if (t != null)
            {
                int atk = d.Atk(s.P, t.M);
                bool turns = atk <= s.Wall && atk + Book.Spells["equip"].N > s.Wall; // it wins a battle now
                step = turns ? null : Hold("equip");
                if (step != null) return step;
                if (turns || !lies.Contains(equip)) return () => d.Play(equip.Id, t.Z);
            }
            step = PlaySign(d, s, Has("sign"));
            if (step != null) return step;
            // With nothing set, an answer that is of no use just now is laid down: the rival cannot know.
            var bluff = knows("set") && lies.Count == 0 && slots > 2 ? me.Hand.Find(c => c.Type == "spell" && c.Kind != "sign" && d.CanSet(c) && !d.CanPlay(c)) : null;
            if (bluff != null) return () => d.Set(bluff.Id);
            return null;
        }

        /// The spells that go before everything else, one after the other, if they help now.
        static Func<List<Ev>> PlanSpells(Duel d, View s, Func<string, Card> has, Func<string, Func<List<Ev>>> hold, List<Card> lies)
        {
            var me = d.Me;
            var foe = d.Foe;
            string way = me.Style;
            var revive = has("revive");
            if (revive != null && me.Grave.Any(c => c.Type == "monster" && d.Info(c).Atk >= 1700)) return () => d.Play(revive.Id);
            var smite = has("smite");
            if (smite != null && !foe.Shield && (s.Wall >= 2000 || s.Seen.Count > 2))
            {
                int? at = Target(d, s, d.Marks(smite));
                return () => d.Play(smite.Id, null, at);
            }
            var burn = has("burn");
            if (burn != null) return () => d.Play(burn.Id);
            var bolt = has("bolt");
            if (bolt != null)
            {
                int? at = RearOf(d, d.Marks(bolt));
                double worth = BehindWorth(d, at.Value);
                bool ready = s.Mine.Any(x => d.CanAttack(x.Z));
                if (worth > 2 || (worth > 1.5 && ready) || (at == 5 && s.Open.Count > 1)) return () => d.Play(bolt.Id, null, at);
            }
            var dusk = has("dusk");
            if (dusk != null)
            {
                int? at = Blind(d, s, d.Marks(dusk));
                if (at != null) return () => d.Play(dusk.Id, null, at);
            }
            var step = hold("bolt") ?? hold("dusk");
            if (step == null && way == "Hero" && s.Mine.Count > 0) step = hold("sign");
            if (step == null) step = hold("hush");
            if (step != null) return step;
            var hush = has("hush");
            if (hush != null && !lies.Contains(hush) && !foe.Hushed && s.Open.Count > 0 && (me.Life < 5000 || s.Wall > s.Best)) return () => d.Play(hush.Id);
            var mend = has("mend");
            if (mend != null && me.Life < 7000) return () => d.Play(mend.Id);
            var field = has("field");
            if (way == "Magician" && s.Mine.Count < 5 && me.Ground != null && field != null) return () => d.Play(field.Id); // one more ink creature
            return null;
        }

        /// Give up the weakest monsters, only for something clearly stronger, and never the last walls or the last drain.
        static bool Worthy(Duel d, Card c)
        {
            int n = d.Cost(c);
            int p = d.Player;
            var give = Gifts(d, c);
            if (give == null || (n == 0 && d.Free(p) == null)) return false;
            if (n == 0) return true;
            int arrives = d.Info(c).Atk + d.Bonus(d.Me);
            if (d.CanBattle() && d.Foe.Field.Any(m => Open(m) && WhenOf(d, m) == "main" && DeedOf(d, m) == "return" && d.Atk(1 - p, m) >= arrives)) return false; // it would only be sent back again
            return d.Info(c).Atk > give.Max(z => PriceOf(d, d.Me.Field[z]));
        }

        /// Which monster comes next, or null.
        static Card Pick(Duel d, View s)
        {
            var hand = d.Me.Hand;
            var can = hand.Where(c => d.CanSummon(c) && Worthy(d, c)).ToList();
            var free = can.Where(c => d.Cost(c) == 0).ToList();
            // Holding a two-tribute monster with one body on the field: bring a second body first, then the giant.
            bool giant = hand.Any(c => c.Type == "monster" && d.Cost(c) == 2);
            var two = free.Find(c => d.Weight(c) == 2);
            int have = s.Mine.Sum(x => d.Weight(x.M));
            if (giant && two != null && have < 2 && !can.Any(c => d.Tier(c) > 0)) return two; // one that counts as two waits for it
            var from = giant && have == 1 && free.Count > 0 && s.Best >= s.Wall ? free : can;
            return Lists.Top(from, c => d.Info(c).Atk + Lure(d, c, s.Wall) + Wanted(d, c) - 120 * hand.IndexOf(c)); // who has waited longest comes a little sooner
        }

        /// How the monster c comes: open, or set in defence.
        static Func<List<Ev>> Enter(Duel d, View s, Card c, Func<string, bool> knows, List<Card> lies)
        {
            var me = d.Me;
            string way = me.Style;
            double dare = Trails(d) ? 0.3 : 0; // behind, it prefers the open field
            var i = d.Info(c);
            var f = d.EffectOf(c.Slug);
            int n = d.Cost(c);
            int arrives = i.Atk + d.Bonus(me) + d.Lift(s.P, null, d.Free(s.P) ?? 0);
            int threat = Lists.Most(s.Open.Select(m => d.Atk(s.Q, m))); // what may attack a new monster
            bool shows = f?.When == "come" && (n > 0 || f.Deed != "draw" || me.Life > 3000) && Helps(d, s, f); // its effect does something: then it stays open
            bool airy = n == 0 && d.On(s.P) && f?.When != "flip" && (way == "Puppy" || (way == "Hero" && knows("make") && me.Hand.Concat(lies).Any(x => x.Kind == "make"))); // open it calls a friend, or changes
            bool hide;
            if (!d.Openly(c)) hide = true;
            else if (airy || shows) hide = false;
            else hide = f?.When == "flip" || (arrives < s.Wall && (i.Defense >= 1200 || arrives < threat));
            bool face = f?.Deed == "face";
            var give = Gifts(d, c);
            // set only where that leaves it better off than standing open and striking what it can
            if (hide && d.Openly(c) && f?.When != "flip" && way != "Kitchen")
            {
                double As(bool hidden) => Outlook(d, t => t.Summon(c.Id, hidden, give));
                if (As(false) > As(true) - dare)
                {
                    int? across = face ? Across(d, c) : null;
                    return () => d.Summon(c.Id, false, give, across);
                }
            }
            int? to = !hide && face ? Across(d, c) : null;
            return () => d.Summon(c.Id, hide, give, to);
        }

        /// Would its effect do something now?
        static bool Helps(Duel d, View s, Effect f)
        {
            switch (f.Deed)
            {
                case "kill": return d.Top(s.Q, f.N) >= 0;
                case "row": return d.Behind(s.Q).Count > 0;
                case "return":
                case "tire":
                case "weaken": return s.Open.Count > 0;
                case "raise": return d.Me.Grave.Any(x => x.Type == "monster" && d.Tier(x) == 0);
                case "drop": return d.Foe.Hand.Count > 0;
                case "token": return s.Mine.Count < 4;
                case "pupil": return s.Mine.Count < 5;
                case "past": return d.CanBattle() && !d.Me.Hushed && s.Seen.Count > 0;
                default: return true;
            }
        }

        /// Whoever should turn: to attack if it can win, to defence if it is safer there.
        static Func<List<Ev>> PlanTurns(Duel d, View s, bool after)
        {
            var me = d.Me;
            double dare = Trails(d) ? 0.3 : 0;
            // A set monster turns over when it has an effect for it.
            bool Trick(string slug)
            {
                var f = d.EffectOf(slug);
                if (f?.When != "flip") return false;
                return f.Deed == "kill" ? d.Top(s.Q, f.N) >= 0 : f.Deed != "return" || s.Seen.Count > 0;
            }
            foreach (var x in s.Mine)
            {
                var m = x.M;
                int z = x.Z;
                if (!d.CanTurn(z)) continue;
                bool strong = d.Atk(s.P, m) >= s.Wall;
                if (!after && m.Pos == "def")
                {
                    if (strong && !me.Hushed) return () => d.TurnTo(z);
                    if (m.Hidden && !(m.Known && DeedOf(d, m) == "hard") && Trick(m.Slug)) return () => d.TurnTo(z);
                    if (dare > 0 && !strong && me.Style != "Kitchen" && !me.Hushed && d.CanBattle() && Outlook(d, t => t.TurnTo(z)) > Outlook(d) - dare) return () => d.TurnTo(z);
                }
                if (m.Pos == "atk" && !strong && d.Def(s.P, m) > d.Atk(s.P, m)) return () => d.TurnTo(z);
            }
            return null;
        }

        // ---- what to hit
        /// The monster that is worth most.
        static int? Target(Duel d, View s, List<int> l) => Lists.TopZone(l.Where(z => z < 5), z => Dear(d, s.Q, d.Foe.Field[z]));
        /// How much harm the card in this zone behind the rival's monsters does.
        static double BehindWorth(Duel d, int z) => z == 5 ? 1.2 : !d.Foe.Back[z].Up ? 1.6 : 2.6;
        /// The one that does most.
        static int? RearOf(Duel d, List<int> l) => Lists.TopZone(l, z => BehindWorth(d, z));

        /// Turned face-down it can be beaten: the one that stands in the way.
        static int? Blind(Duel d, View s, List<int> l)
        {
            if (!d.CanBattle() || d.Me.Hushed) return null;
            var f = d.Foe.Field;
            return Lists.TopZone(l.Where(z => z < 5 && d.Power(s.Q, f[z]) >= s.Strike && d.Def(s.Q, f[z]) < s.Strike), z => Dear(d, s.Q, f[z]));
        }

        // ---- before the turn ends
        /// Whoever would throw cards away, has done nothing with a full hand, or trails plays what there is, also cards it does not know well.
        static Func<List<Ev>> Rest(Duel d)
        {
            var me = d.Me;
            var foe = d.Foe;
            int p = d.Player, q = 1 - p;
            if (!(me.Hand.Count > Rule.Most || (me.Hand.Count > 3 && !me.Summoned) || (Trails(d) && me.Hand.Count > 2))) return null;
            var own = Lists.Zones.Where(z => me.Field[z] != null).ToList();
            int wall = Lists.Most(foe.Field.Where(m => m != null && Plain(m)).Select(m => d.Atk(q, m)));
            bool Pays(Card c)
            {
                var g = Gifts(d, c);
                return g != null && (g.Count == 0 || d.Info(c).Atk > g.Max(z => d.Info(me.Field[z]).Atk));
            }
            var next = Lists.Top(me.Hand.Where(c => c.Type == "monster" && d.CanSummon(c) && Pays(c)), c => d.Info(c).Atk);
            if (next != null)
            {
                var i = d.Info(next);
                bool hidden = !d.Openly(next) || (i.Atk + d.Bonus(me) < wall && i.Defense >= i.Atk - 600);
                return () => d.Summon(next.Id, hidden, Gifts(d, next));
            }
            foreach (string k in new[] { "draw", "way", "field", "revive", "mend", "burn", "gale", "hush", "smite", "bolt", "equip" })
            {
                var c = me.Hand.Find(x => x.Kind == k && d.CanPlay(x));
                if (c == null) continue;
                if (k == "field" && (me.Ground != null || me.Home != 0 || own.Count == 0)) continue;
                if (k == "smite" && (me.Life < 3000 || foe.Shield)) continue;
                if (k == "hush" && (foe.Hushed || !foe.Field.Any(Open))) continue;
                if (k == "equip")
                {
                    var aims = d.Aims(c);
                    int? z = Lists.TopZone(own.Where(x => aims.Contains(x) && me.Field[x].Pos == "atk"), x => d.Atk(p, me.Field[x]));
                    if (z != null) return () => d.Play(c.Id, z);
                    continue;
                }
                var l = d.Marks(c);
                int? at = l == null ? null : Lists.TopZone(l, z => k == "bolt" ? (z == 5 ? 1 : 2) : Dear(d, q, foe.Field[z]));
                return () => d.Play(c.Id, null, at);
            }
            var sign = Trails(d) && me.Style == "Puppy" && own.Count > 0 ? me.Hand.Find(c => c.Kind == "sign" && d.CanPlay(c)) : null;
            if (sign != null) return () => d.Play(sign.Id);
            var set = me.Hand.Find(d.CanSet);
            if (set != null) return () => d.Set(set.Id);
            return null;
        }

        // ---- how the computer answers. It opens a card when that saves something worth it.
        /// The zone of the set card that it opens, or null.
        public static int? Reply(Duel d, Ask ask)
        {
            int p = ask.P, a = 1 - p;
            var s = d.Side[p];
            var m = ask.Z == null ? null : d.Me.Field[ask.Z.Value];
            double paid = s.Hand.Count > 3 ? 1.5 : s.Hand.Count > 1 ? 2 : 2.4;
            int? At(string kind) => Lists.First(ask.May, i => s.Back[i].Kind == kind);
            switch (ask.When)
            {
                case "fall": return At("sign");
                case "set": return At("bolt");
                case "spell": return At("bolt") ?? (Harm(d, a, ask.Kind) >= paid ? At("deny") : null);
                case "open": return LetsStop(d, ask, m, paid) ? At("deny") : null;
            }
            int force = d.Strike(a, m);
            bool safe = d.Side[a].Shield;
            double strong = d.Atk(a, m) / 1000.0 + 0.6 * d.Tier(m);
            if (ask.When == "summon")
            {
                bool beats = !s.Field.Any(y => Open(y) && d.Power(p, y) >= force);
                if (At("pit") != null && !safe && (force >= 1800 || d.Tier(m) > 0 || beats)) return At("pit");
                string deed = DeedOf(d, m);
                bool hits = WhenOf(d, m) == "come" && (deed == "kill" || deed == "return" || deed == "burn" || deed == "weaken");
                return beats && force >= 2300 && hits && Count(s.Field) > 0 ? At("dusk") : null;
            }
            var x = ask.T == null ? null : s.Field[ask.T.Value];
            int against = x == null ? 0 : d.Power(p, x);
            bool open = Open(x);
            bool strikes = open && x.Pos == "atk";
            bool falls = x != null && !s.Shield && (!open || force >= against);
            int loss = x != null && !strikes ? 0 : Math.Max(0, force - against);
            if (strikes && force >= against && against + Book.Spells["equip"].N >= force && At("equip") != null) return At("equip");
            if (At("sign") != null)
            {
                double v = Quarrel(d, a, ask.Z.Value);
                if (v >= 1.5 || loss >= s.Life || loss >= 1500) return At("sign");
            }
            // more than a small one is at stake
            bool much = falls && (d.Atk(p, x) >= 1800 || d.Tier(x) > 0 || (x.Leaf != 0 && !d.Stood(p)) || (x.Parts?.Count ?? 0) > 1);
            if (At("mirror") != null && !safe && (force >= 1700 || loss >= 1000 || loss >= s.Life || much)) return At("mirror");
            if (!much && loss < 1500 && loss < s.Life) return null;
            return strong >= 2.2 || At("hush") == null ? At("dusk") ?? At("hush") : At("hush");
        }

        /// A card of the other side has just been opened, against a monster of yours or against your own answer. Is it worth stopping? m: the monster it is about.
        static bool LetsStop(Duel d, Ask ask, Card m, double paid)
        {
            var c = d.Chain;
            int p = ask.P;
            bool mine = p == d.Player;
            if (c.When == "fall") return 1.8 >= paid; // for or against a hero who gets up
            if (mine && c.When == "attack")
            {
                var t = c.T == null ? null : d.Foe.Field[c.T.Value];
                int over = d.Strike(d.Player, m) - (t == null ? 0 : d.Power(1 - d.Player, t));
                if (over >= d.Foe.Life && (t == null || t.Pos == "atk")) return true; // this blow wins
            }
            double loss;
            if (c.When == "spell") loss = mine ? Harm(d, p, c.Card.Kind) : 0;
            else if (c.When == "set") loss = 1;
            else if (mine) loss = ask.Kind == "hush" ? 1.2 : Dear(d, p, m);
            else loss = Dear(d, 1 - p, m) - 0.3;
            return loss >= paid;
        }

        /// How much a spell that a plays would hurt the other side, on the scale of Dear.
        static double Harm(Duel d, int a, string kind)
        {
            int p = 1 - a;
            var s = d.Side[p];
            var f = d.Side[a];
            double Mine() => Lists.Most(s.Field.Where(m => m != null).Select(m => Dear(d, p, m)));
            switch (kind)
            {
                case "sign": return HarmOfSign(d, a, Mine());
                case "way": return 3;
                case "make": return 2.4;
                case "field": return 0.6 + 0.5 * Count(f.Field);
                case "smite": return Mine();
                case "gale": return 1 + Count(s.Back);
                case "draw": return 2.2;
                case "revive": return Lists.Most(d.Side.SelectMany(x => x.Grave).Where(c => c.Type == "monster").Select(c => d.Info(c).Atk / 1000.0));
                case "burn": return Book.Spells["burn"].N >= s.Life ? 9 : Book.Spells["burn"].N / 1000.0;
                case "equip": return 1.6;
                case "mend": return 1.2;
                case "hush": return 1.2;
                case "dusk": return 1.6;
                case "bolt": return Count(s.Back) > 1 ? 2 : 1.2;
                default: return 1;
            }
        }

        static double HarmOfSign(Duel d, int a, double mine)
        {
            int p = 1 - a;
            var s = d.Side[p];
            switch (d.Side[a].Style)
            {
                case "Dragon": return 1.5;
                case "Magician": return 1.2;
                case "Fish": return mine - 0.3;
                case "Tech": return 2;
                case "Sports": return 1.4;
                case "Myth": return 1.2 * Math.Min(2, d.Ruins(a).Count);
                case "Undead": return 1.8;
                case "Garden": return 1.8;
                case "Dino": return 2;
                case "Shadow": return 1.2;
                case "Candy": return 0.5 * Count(s.Field);
                case "Clockwork": return 2;
                case "Topology": return 1.6;
                case "Trooper":
                    double two = -1;
                    foreach (int z in d.Ranks(p).Take(2)) two += Dear(d, p, s.Field[z]);
                    return two;
                case "Bird": return 0.8 * Count(s.Field);
                case "Starship": return 1.4;
                case "Puppy": return 1.6;
                case "Egypt": return mine - 0.3;
                case "Puppet": return d.Ranks(p).Count > 1 ? 2 : 0;
                case "Norse":
                    double all = -0.5;
                    foreach (var m in s.Field) all += m == null ? 0 : Dear(d, p, m);
                    return all;
                default: return 1.5;
            }
        }
    }
}
