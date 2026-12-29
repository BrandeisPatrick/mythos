// Why something cannot be done just now: a few words for the place beside the button, which stays where it is and stands dim. This is game/why.js.
// Why.Of(d, x) for whoever plays; x: a card from his hand or one he has set, the zone of one of his monsters, or somebody who waits beside his deck, as Duel.Recipe gives him.
// What is not named in the answer can be done, or is nothing for this card.
using System;
using System.Collections.Generic;
using System.Linq;

namespace Mythos.Rules
{
    public static class Why
    {
        /// Why one thing cannot be done: a sentence, or, where his monsters do not pay for it, how many have to be given up and the slug of the rider beside whom it would be free.
        public sealed class No
        {
            public string Say, Rider;
            public int Cost;

            public No(string say) { Say = say; }
            public No(int cost, string rider = null) { Cost = cost; Rider = rider; }
        }

        /// The buttons that cannot be pressed, each with its reason; null for one that can, or that this card does not have.
        public sealed class Reasons
        {
            public No Summon, Set, Play, Dock, Wind; // for a card
            public No Attack, Turn, Power;           // for a monster on the table; Wind too
            public No Call;                          // for whoever waits beside the deck
            public int? By;                          // the rival's zone that stops the attack
        }

        /// What stands at the foot of an answer: the name of a small picture ("skull", "hand", "heart") and a number.
        public sealed class Sign
        {
            public string Name, Text;

            public Sign(string name, string text) { Name = name; Text = text; }
        }

        /// What one of the set cards would do now. Use: who would fall by it, or that it costs a card. Pass: what it brings to let it happen, the own monster that falls or the life it takes.
        public sealed class Hint
        {
            public string Does;
            public Sign Use, Pass;
        }

        const string Full = "No open zone", Life = "Not enough LP to pay the cost", None = "You need a monster on the field", NoneOpen = "You need a face-up monster", Rival = "No face-up enemy to target",
            Works = "Already active", Late = "Available from your second turn", Once = "Already used this turn", One = "Already on the field", Only = "Only face-down this turn",
            Gone = "Your Extra Deck is empty", Kill = "No target to destroy", Idle = "Attacks are blocked", Held = "Cannot attack this turn", Bears = "Carries the sun",
            Acted = "Effect already used", Attacked = "Has attacked this turn", Nothing = "No valid target";

        // ---- the questions
        /// A card from the hand, or one that he has set.
        public static Reasons Of(Duel d, Card c)
        {
            if (c.Type != "monster") return OfSpell(d, c);
            var no = OfGreat(d, c);
            no.Wind = Gear(d, null, c.Id);
            no.Dock = Part(d, c);
            return no;
        }

        /// The monster in this zone. changed: it has changed its position in this turn; the rules only know that it may not move any more.
        public static Reasons Of(Duel d, int z, bool changed = false)
        {
            var no = OfMonster(d, z, changed);
            no.Wind = Gear(d, z, null);
            return no;
        }

        /// Somebody who waits beside the deck.
        public static Reasons Of(Duel d, Recipe x)
        {
            string say = OfAce(d, x);
            return new Reasons { Call = say == null ? null : new No(say) };
        }

        /// What one of your set cards would do about what is going on just now, in at most five words, and what stands at the foot of the two answers. Asked of the owner of the card (d.Ask).
        public static Hint Brief(Duel d, string kind)
        {
            int p = d.Ask.P, a = d.Player;
            string when = d.Ask.When;
            int? z = d.Ask.Z, t = d.Ask.T;
            var m = when == "fall" ? null : Standing(d, a, z);
            var f = when == "attack" ? d.Forecast(z.Value, t, true) : null;
            bool sure = f != null && !f.Unknown;
            Card x = null; // his own monster that would fall
            if (sure)
            {
                if (t != null && f.Theirs.Contains(t.Value)) x = Standing(d, p, t);
            }
            else if (when == "spell" && d.Chain.Card.Kind == "smite")
            {
                x = Standing(d, p, d.Chain.At);
            }
            var hint = new Hint { Does = Does(d, kind, when, p) };
            if ((kind == "mirror" || kind == "pit") && m != null && !d.Side[a].Shield) hint.Use = new Sign("skull", $"{d.Strike(a, m)}");
            else if (kind == "deny") hint.Use = new Sign("hand", "−1");
            if (x != null) hint.Pass = new Sign("skull", $"{(x.Pos == "def" ? d.Def(p, x) : d.Atk(p, x))}");
            else if (sure && f.Foe < 0) hint.Pass = new Sign("heart", $"−{-f.Foe}");
            return hint;
        }

        static string Does(Duel d, string kind, string when, int p)
        {
            switch (kind)
            {
                case "mirror": return "Destroy the attacker.";
                case "pit": return "Destroy it.";
                case "deny": return "That card does nothing.";
                case "hush": return "The battle ends at once.";
                case "equip": return $"Yours gains {Book.Spells["equip"].N} ATK.";
                case "bolt": return "Destroy that card.";
                case "dusk": return when == "attack" ? "The attacker turns face-down." : "It turns face-down.";
                case "sign":
                    if (d.Side[p].Style == "Puppet") return "It strikes its own side.";
                    return d.Side[p].Style == "Hero" ? "Another hero steps in." : null;
                default: return null;
            }
        }

        // ---- small things
        static Card Standing(Duel d, int p, int? z) => z >= 0 && z < Rule.Zones ? d.Side[p].Field[z.Value] : null;
        static List<Card> Own(Duel d) => d.Me.Field.Where(m => m != null).ToList();
        static bool Open(IEnumerable<Card> l) => l.Any(m => m != null && !m.Hidden);
        static No Because(string say) => new No(say);
        static string ShortName(Monster c) => c.Name.Split(',')[0];

        static readonly string[] Numbers = { "", "One", "Two", "Three", "Four", "Five" };
        static string Number(int n) => n < Numbers.Length ? Numbers[n] : $"{n}";

        // ---- whoever waits beside the deck
        /// What is still missing is told in the deck's own word for those who pay, a certain one by its name.
        static string Some(int n, string one, string many) => n > 1 ? $"{Number(n)} {many} are missing" : $"One {one} is missing";
        static string Named(Monster c) => $"{ShortName(c)} is missing";

        /// l: whoever is missing, so many of them as are missing.
        static string Pays(Duel d, List<Monster> l)
        {
            int n = l.Count;
            switch (d.Me.Style)
            {
                case "Fish": return Some(n, "small shark", "small sharks");
                case "Candy": return Some(n, "small cake", "small cakes");
                case "Tech": return Some(n, "machine", "machines");
                case "Arcade": return Some(n, "small monster", "small monsters");
                case "Puppet": return Some(n, "small puppet", "small puppets");
                case "Trooper": return Some(n, "soldier", "soldiers");
                case "Undead": return Some(n, "pupil", "pupils");
                case "Bird": return Some(n, "small bird", "small birds");
                case "Racer": return l[0].Level == 3 ? "You need a level 3 lead car" : "You need a level 4 chase car";
                case "Sports": return l[0].Slug == Book.Styles["Sports"].First ? Named(l[0]) : Some(n, "player", "players");
                case "Starship": return l[0].Level == 2 ? "The scout is missing" : Some(n, "ship", "ships");
                case "Shadow": return l[0].Slug == "chochinra" ? Named(l[0]) : Some(n, "of level 3", "of level 3");
                case "Clockwork": return d.Me.Pulled ? Once : "Wind the clock to twelve";
                case "Garden": return Own(d).Count > 0 ? "No plant in bloom yet" : "Summon a plant first";
                case "Magician": return Some(n, "ink creature", "ink creatures");
                case "Egypt": return n > 1 ? "You need two fallen insects" : "You need one more fallen insect";
                case "Dino": return Own(d).Any(m => !m.Token) ? "No enemy in the graveyard" : "Summon a dinosaur first";
                case "Norse": return Some(n, "beast", "beasts");
                case "Myth": return Some(n, "statue", "statues");
                default: throw new InvalidOperationException($"No word for who pays in the deck {d.Me.Style}.");
            }
        }

        /// Of a dish, a knot, a rider and his dragon: by their names, as long as that is short.
        static string AllOf(List<Monster> l)
        {
            var names = l.Distinct().ToList();
            string say = $"{string.Join(" and ", names.Select(ShortName))} {(names.Count > 1 ? "are" : "is")} missing";
            return l.Count > names.Count || say.Length > 34 ? $"{Number(l.Count)} are missing" : say;
        }

        /// Does this deck call without a card?
        static bool CallsFreely(string call) => call == "stack" || call == "sum";

        static string OfAce(Duel d, Recipe x)
        {
            var s = d.Me;
            var style = Book.Styles[s.Style];
            var who = d.Info(x.Card);
            if (x.Why == "turn") return Late;
            if (x.Why == "one") return One;
            if (x.Why == "barred") return Only;
            if (!CallsFreely(style.Call) && !s.Hand.Any(c => d.Brings(c.Kind))) return $"No {style.Make.Name} in your hand";
            if (x.Missing.Count > 0)
            {
                var l = x.Missing.Select(slug => d.Facts(slug)).ToList();
                if (Deck.IsAce(who)) return Pays(d, l);
                return who.Role == "form" ? "Summon your hero first" : AllOf(l);
            }
            if (x.Why != null) return Full;
            if (s.Life <= d.Fee(x.Card)) return Life;
            return d.Asks(x.Card) && s.Hand.Count < 2 ? "You need a card to discard" : null;
        }

        // ---- what goes once a turn: a gear into the clock, a machine or a tier onto another
        /// The gear in this zone, or the one of the hand with this id.
        static No Gear(Duel d, int? z, int? id)
        {
            var s = d.Me;
            if (s.Style != "Clockwork" || d.Winds(z, id) != null) return null;
            bool gear = z == null ? s.Hand.Any(c => c.Slug != null && c.Id == id) : !s.Field[z.Value].Token && !Deck.IsAce(d.Info(s.Field[z.Value]));
            if (!gear) return null;
            if (s.Pulled) return Because(Once);
            if (d.Stood(d.Player)) return Because(One);
            if (s.Extra.Count == 0) return Because(Gone);
            if (s.Barred) return Because(Only);
            var given = new List<Payer> { new Payer(z, id) };
            return Because(OfAce(d, d.Recipe(s.Extra[0], null, d.Player, given)) ?? Late);
        }

        /// Tech: nothing can snap onto one of them.
        static string Loose(Duel d)
        {
            if (!Own(d).Any(m => !m.Hidden && !m.Token && !Deck.IsAce(d.Info(m)))) return "You need a face-up machine";
            if (d.Me.Extra.Count == 0) return Gone;
            var x = d.Recipe(d.Me.Extra[0]);
            return OfAce(d, new Recipe { Card = x.Card, Of = x.Of, Why = x.Why, Ok = x.Ok, Stay = x.Stay }) ?? Full; // as if nobody were missing
        }

        static No Part(Duel d, Card c)
        {
            var s = d.Me;
            bool cake = s.Style == "Candy";
            if (!(cake ? s.Field.Any(m => d.Has(m, "tiers")) : s.Style == "Tech") || d.CanDock(c)) return null;
            return Because(s.Pulled ? Once : cake ? "Five tiers at most" : Loose(d));
        }

        // ---- a card
        static Reasons OfGreat(Duel d, Card c)
        {
            if (d.CanSummon(c)) return new Reasons { Summon = d.Openly(c) ? null : Because(Only) };
            int cost = d.Cost(c);
            No no;
            if (d.Me.Summoned) no = Because("You already summoned this turn");
            else if (cost > 0) no = new No(cost, RiderOf(d, c.Slug));
            else no = Because(Full);
            return new Reasons { Summon = no, Set = no };
        }

        /// Dragon: beside whom this one would come without a tribute, or null.
        static string RiderOf(Duel d, string slug)
        {
            if (!d.Is(d.Player, "Dragon")) return null;
            foreach (string great in Book.NeedOrder)
            {
                var needs = Book.Needs[great];
                if (needs[1] == slug && d.Cards.ContainsKey(needs[0])) return needs[0];
            }
            return null;
        }

        static Reasons OfSpell(Duel d, Card c)
        {
            var no = new Reasons();
            if (!Book.Spells[c.Kind].Trap && !d.CanPlay(c)) no.Play = Stops(d, c);
            if (d.Me.Hand.Contains(c) && d.Answers(c) && !d.CanSet(c)) no.Set = Because(Full);
            return no;
        }

        static No Stops(Duel d, Card c)
        {
            var s = d.Me;
            switch (c.Kind)
            {
                case "way": return Because(d.On(d.Player) ? "Already on the field" : Full);
                case "equip": return Because(NoneOpen);
                case "smite": return Because(s.Life <= Book.Spells["smite"].N ? Life : Kill);
                case "dusk": return Because("No face-up target");
                case "bolt": return Because("No card to destroy");
                case "gale": return Because("No card to destroy");
                case "draw": return Because("Too few cards in your deck");
                case "revive": return Because(d.Free(d.Player) == null ? Full : "No monster in your graveyard");
                case "make": return Because(Unmade(d) ?? "Check your Extra Deck materials");
                case "sign": return Signed(d);
            }
            bool room = s.Back.Contains(c) || s.Back.Any(b => b == null);
            return Because(room ? Nothing : Full);
        }

        /// Why the card that calls brings nobody now, or null.
        static string Unmade(Duel d)
        {
            if (d.Me.Extra.Count == 0) return Gone;
            var calls = d.Calls();
            if (Book.Styles[d.Me.Style].Ace != null) return OfAce(d, calls[0]);
            return calls.OrderBy(x => x.Missing.Count).Select(x => OfAce(d, x)).FirstOrDefault(say => say != null);
        }

        static readonly string[] NeedRoom = { "Dragon", "Magician", "Myth", "Undead", "Garden", "Shadow", "Arcade", "Topology", "Hero" };

        /// The signature cards, each with what it cannot do without.
        static No Signed(Duel d)
        {
            string style = d.Me.Style != null && Book.Like.TryGetValue(d.Me.Style, out string other) ? other : d.Me.Style;
            if (NeedRoom.Contains(style) && d.Free(d.Player) == null) return Because(Full);
            if (style == "Trooper" && Own(d).Count == 0) return new No(1);
            return Because(Unsigned(d, style));
        }

        static string Unsigned(Duel d, string style)
        {
            var l = Own(d);
            switch (style)
            {
                case "Dragon": return l.Any(m => !m.Hidden && Book.Needs.Values.Any(x => x[0] == m.Slug)) ? "No matching dragon left" : "You need a face-up rider";
                case "Fish": return "Needs a target at "+Book.Styles["Fish"].Sign.N+" ATK or less";
                case "Tech": return d.Spare() != null ? Loose(d) : "No machine left";
                case "Sports": return l.Count > 0 ? "No other player in your deck" : None;
                case "Myth": return "No statue in your graveyard";
                case "Undead": return "No pupil left";
                case "Garden": return "No plant in your graveyard";
                case "Dino": return Idle;
                case "Shadow": return "No small one in your deck";
                case "Candy": return "No enemy monster to target";
                case "Clockwork": return Works;
                case "Arcade": return "No small one in your deck";
                case "Racer": return Lists.Zones.Any(z => d.Me.Field[z] != null && d.CanAttack(z)) ? "The path is already clear" : Idle;
                case "Band": return None;
                case "Western": return d.Me.Life <= Book.Styles[style].Sign.N ? "Not enough LP" : Rival;
                case "Topology": return "No small one in your deck";
                case "Trooper": return Kill;
                case "Bird": return d.Foe.Hushed ? Works : Rival;
                case "Starship": return Works;
                case "Puppy": return l.Count > 0 ? "Too few cards in your deck" : None;
                case "Egypt": return Open(d.Foe.Field) ? "Not enough LP" : Kill;
                case "Puppet": return Rival;
                case "Norse": return Kill;
                case "Hero": return "No hero is left";
                case "Kitchen": return "Your deck has nothing you lack";
                default: return Nothing;
            }
        }

        // ---- a monster on the table
        static Reasons OfMonster(Duel d, int z, bool changed)
        {
            var m = d.Me.Field[z];
            var no = new Reasons();
            if (d.EffectOf(m.Slug)?.When == "main" && !d.CanStart(z)) no.Power = Unstarted(d, z, m);
            if (m.Column)
            {
                no.Attack = Because(Bears);
                no.Turn = Because(Bears);
                return no;
            }
            if (m.Pos == "atk" && !d.CanAttack(z))
            {
                string say = Tired(d, m);
                no.Attack = Because(say);
                if (say == Held && d.Faced(d.Player, z)) no.By = Rule.Zones - 1 - z;
            }
            if (!d.CanTurn(z)) no.Turn = Because(m.Calm ? Acted : m.Attacked || m.Fought ? Attacked : changed ? "Has changed its position" : "Has just arrived");
            return no;
        }

        static string Tired(Duel d, Card m)
        {
            if (!d.CanBattle()) return "No attack in the first turn";
            if (m.Attacked) return Attacked;
            if (m.Calm) return Acted;
            return m.Late == d.Turn && m.Stuck == 0 && !d.Me.Hushed ? "Wait until your next turn" : Held;
        }

        /// The fuel of an ace is used up. null for everybody else.
        static string Spent(string slug)
        {
            switch (slug)
            {
                case "draxelor": return "No cube left";
                case "maestrigon": return "No string left";
                case "bastigon": return "No soldier left on board";
                case "obsequia": return "No pupil left with it";
                case "kondorath": return "No bird left with it";
                case "polarion": return "No part left on it";
                case "repulsar": return "No part left on it";
                default: return null;
            }
        }

        static No Unstarted(Duel d, int z, Card m)
        {
            var f = d.EffectOf(m.Slug);
            if (m.Hidden) return Because("Only while it stands open");
            if (m.Used) return Because(Acted);
            if (f.Cost == "rest" && (!d.Able(m) || m.Fought)) return Because(m.Fought ? Attacked : Tired(d, m));
            return Unpaid(d, z, m, f) ?? Because(Aimless(d, m, f));
        }

        /// Its price cannot be paid; null if it can.
        static No Unpaid(Duel d, int z, Card m, Effect f)
        {
            var p = d.Me;
            switch (f.Cost)
            {
                case "card": return p.Hand.Count == 0 ? Because("No card in your hand") : null;
                case "life": return p.Life <= f.Pay ? Because(Life) : null;
                case "give":
                    if (d.Gives(z).Count > 0) return null;
                    return f.Pay == 0 ? new No(1) : Because($"No {(f.Pay == 1 ? "pupil" : "ink creature")} of yours");
                case "part":
                    string spent = Spent(m.Slug);
                    return (m.Parts?.Count ?? 0) < f.Pay && spent != null ? Because(spent) : null;
                default: return null;
            }
        }

        /// Its price could be paid, but there is nothing for it to do.
        static string Aimless(Duel d, Card m, Effect f)
        {
            if (f.Deed == "twice") return m.Twice ? "Attacks twice already" : m.Pos == "atk" ? Tired(d, m) : "Only in attack";
            if (f.Deed == "spit" && (m.Parts?.Count ?? 0) == 0) return "No shark left inside";
            if ((f.Deed == "raise" || f.Deed == "token" || f.Deed == "spit") && d.Free(d.Player) == null) return Full;
            if (f.Deed == "raise") return "No small fallen monster";
            if (f.Deed == "drop") return "The rival’s hand is empty";
            if (d.Marks(m) == null) return Nothing;
            switch (f.Deed)
            {
                case "kill": return Kill;
                case "row": return "No card to destroy";
                case "return": return "No enemy monster to target";
                case "tire": return Rival;
                case "lock": return Rival;
                case "mark": return Open(d.Foe.Field) ? "It is marked already" : Rival;
                case "feud": return Rival;
                case "veil": return "No other face-up monster";
                default: return Nothing;
            }
        }
    }
}
