// What never changes during a duel: rules, spells, decks, effects and monsters, all read from Data/mythos-data.json.
// That file is written by unity/tools/export-data.mjs out of the browser game. No text, number or list of it is typed again here.
using System;
using System.Collections.Generic;

namespace Mythos.Rules
{
    /// The unchanging facts about a monster. Everything the file says about it, also what only a screen needs, stands in Data.
    public sealed class Monster
    {
        public string Slug, Name, Deck, Role, Attribute, Type, Text;
        public int Level, Atk, Defense;
        public bool Extra;            // it waits beside the deck
        public bool Old;              // it has made way for a better one: only tests still play it
        public List<string> Needs;    // who becomes this one, the rider first; null for most
        public JsonMap Data;

        public Monster Clone() => (Monster)MemberwiseClone();
    }

    /// The face of a spell or a trap. N: the number in its text.
    public sealed class Spell
    {
        public string Kind, Name, Text, Verb;
        public int N;
        public bool Trap, Stay;       // Stay: it remains open on the table

        public Spell Clone() => (Spell)MemberwiseClone();
    }

    /// How a deck plays. See the notes above STYLES in game/rules.js.
    public sealed class Style
    {
        public string Key, Way, Name, Text, Win, Weak;
        public string Call, Ace, First;
        public bool Quick;
        public int N, Most, Offer;
        public List<string> Great;    // null for a deck without
        public Spell Make, Sign;      // Make is null for a deck that needs no card to call
        public List<int> Mix = new List<int>();
        public Dictionary<string, int> Spells = new Dictionary<string, int>();
        public List<string> SpellOrder = new List<string>(); // the kinds in Spells, in the order in which they go into the deck
    }

    /// What a single monster can do: a moment and a deed, and for a power what it costs.
    public sealed class Effect
    {
        public string When, Deed, Cost, Skill, Condition;
        public int N, Pay;
    }

    /// The numbers of the duel (RULES).
    public static class Rule
    {
        public static int Life { get; private set; }
        public static int Hand { get; private set; }
        public static int Second { get; private set; }
        /// So many cards a hand may hold when its turn ends.
        public static int Most { get; private set; }
        public static int Zones { get; private set; }
        public static int Copies { get; private set; }
        /// So many cards the deck has to hold for the extra card of an empty table.
        public static int Spare { get; private set; }
        public static bool FirstTurnBattle { get; private set; }
        static readonly List<List<int>> steps = new List<List<int>>();

        /// How many monsters one of this level costs.
        public static int Tributes(int level)
        {
            int n = 0;
            foreach (var step in steps)
            {
                if (level >= step[0]) n = step[1];
            }
            return n;
        }

        internal static void Load(JsonMap rules)
        {
            Life = rules.Whole("life");
            Hand = rules.Whole("hand");
            Second = rules.Whole("second");
            Most = rules.Whole("most");
            Zones = rules.Whole("zones");
            Copies = rules.Whole("copies");
            Spare = rules.Whole("spare");
            FirstTurnBattle = rules.Yes("firstTurnBattle");
            steps.Clear();
            foreach (var step in rules.List("tributes"))
            {
                var pair = (List<object>)step;
                steps.Add(new List<int> { (int)(double)pair[0], (int)(double)pair[1] });
            }
        }
    }

    public static class Book
    {
        public static readonly Dictionary<string, Style> Styles = new Dictionary<string, Style>();
        public static readonly Dictionary<string, Spell> Spells = new Dictionary<string, Spell>();
        public static readonly Dictionary<string, Effect> Effects = new Dictionary<string, Effect>();
        /// Who becomes whom: the list of those it takes, the rider first. NeedOrder: the same names in the order of the file.
        public static readonly Dictionary<string, List<string>> Needs = new Dictionary<string, List<string>>();
        public static readonly List<string> NeedOrder = new List<string>();
        /// The loops of the knotted dragons, and their names in the order of the file.
        public static readonly Dictionary<string, int> Loops = new Dictionary<string, int>();
        public static readonly List<string> LoopOrder = new List<string>();
        /// A deck that plays by the rules of another one.
        public static readonly Dictionary<string, string> Like = new Dictionary<string, string>();
        /// The cards that can answer in the rival's turn, once they are set.
        public static readonly List<string> Answers = new List<string>();
        /// What a rival may know besides monsters and the power of its deck, in the order in which a tour teaches it.
        public static readonly List<string> Tricks = new List<string>();
        /// All monsters of the game, and after them the old ones that only tests still play.
        public static readonly List<Monster> Monsters = new List<Monster>();
        /// The whole file, for what only the screens need: decks, walk, road, grounds, print.
        public static JsonMap Data { get; private set; }

        /// Reads the file. Calling it again replaces everything.
        public static void Load(string json)
        {
            Data = (JsonMap)Json.Read(json);
            Rule.Load(Data.Map("rules"));
            Answers.Clear();
            Answers.AddRange(Data.Texts("answers"));
            Tricks.Clear();
            Tricks.AddRange(Data.Texts("tricks"));
            LoadSpells(Data.Map("spells"));
            LoadStyles(Data.Map("styles"), Data.Map("like"));
            LoadEffects(Data.Map("effects"));
            LoadKin(Data.Map("needs"), Data.Map("loops"));
            Monsters.Clear();
            foreach (var x in Data.List("monsters")) Monsters.Add(ReadMonster((JsonMap)x));
            foreach (var x in Data.List("old")) Monsters.Add(ReadMonster((JsonMap)x));
        }

        static void LoadSpells(JsonMap spells)
        {
            Spells.Clear();
            foreach (string kind in spells.Names) Spells[kind] = ReadSpell(spells.Map(kind), kind);
        }

        static void LoadStyles(JsonMap styles, JsonMap like)
        {
            Styles.Clear();
            Like.Clear();
            foreach (string name in like.Names) Like[name] = like.Text(name);
            foreach (string key in styles.Names)
            {
                // the same rules under another name: one object for both, as in the browser game
                bool same = Like.TryGetValue(key, out string other) && Styles.ContainsKey(other);
                Styles[key] = same ? Styles[other] : ReadStyle(styles.Map(key), key);
            }
        }

        static void LoadEffects(JsonMap effects)
        {
            Effects.Clear();
            foreach (string slug in effects.Names)
            {
                var x = effects.Map(slug);
                Effects[slug] = new Effect { Skill = x.Text("skill"), Condition=x.Text("condition"), When = x.Text("when"), Deed = x.Text("deed"), N = x.Whole("n"), Cost = x.Text("cost"), Pay = x.Whole("pay") };
            }
        }

        static void LoadKin(JsonMap needs, JsonMap loops)
        {
            Needs.Clear();
            NeedOrder.Clear();
            NeedOrder.AddRange(needs.Names);
            foreach (string slug in needs.Names) Needs[slug] = needs.Texts(slug);
            Loops.Clear();
            LoopOrder.Clear();
            LoopOrder.AddRange(loops.Names);
            foreach (string slug in loops.Names) Loops[slug] = loops.Whole(slug);
        }

        static Spell ReadSpell(JsonMap x, string kind)
        {
            if (x == null) return null;
            return new Spell { Kind = kind, Name = x.Text("name"), Text = x.Text("text"), Verb = x.Text("verb"), N = x.Whole("n"), Trap = x.Yes("trap"), Stay = x.Yes("stay") };
        }

        static Style ReadStyle(JsonMap x, string key)
        {
            var style = new Style
            {
                Key = key,
                Way = x.Text("way"),
                Name = x.Text("name"),
                Text = x.Text("text"),
                Win = x.Text("win"),
                Weak = x.Text("weak"),
                Call = x.Text("call"),
                Ace = x.Text("ace"),
                First = x.Text("first"),
                Quick = x.Yes("quick"),
                N = x.Whole("n"),
                Most = x.Whole("most"),
                Offer = x.Whole("offer"),
                Great = x.Texts("great"),
                Make = ReadSpell(x.Map("make"), "make"),
                Sign = ReadSpell(x.Map("sign"), "sign"),
                Mix = x.Wholes("mix")
            };
            var spells = x.Map("spells");
            foreach (string kind in spells.Names)
            {
                style.Spells[kind] = spells.Whole(kind);
                style.SpellOrder.Add(kind);
            }
            return style;
        }

        static Monster ReadMonster(JsonMap x) => new Monster
        {
            Slug = x.Text("slug"),
            Name = x.Text("name"),
            Deck = x.Text("deck"),
            Role = x.Text("role"),
            Attribute = x.Text("attribute"),
            Type = x.Text("type"),
            Text = x.Text("text"),
            Level = x.Whole("level"),
            Atk = x.Whole("atk"),
            Defense = x.Whole("defense"),
            Extra = x.Yes("extra"),
            Old = x.Yes("old"),
            Needs = x.Texts("needs"),
            Data = x
        };

        /// The rules of a deck, or null for no deck.
        public static Style StyleOf(string style) => Lists.Get(Styles, style);
        /// What a monster can do, or null. The slug may be null, as that of a spell.
        public static Effect EffectOf(string slug) => Lists.Get(Effects, slug);
        /// How many loops a knotted dragon has; 0 for everybody else.
        public static int LoopsOf(string slug) => slug != null && Loops.TryGetValue(slug, out int n) ? n : 0;

        /// The face of a spell: the signature card, the card of the deck's power and the one that calls take their names and texts from the deck.
        public static Spell SpellOf(string kind, string style)
        {
            var s = StyleOf(style);
            if (kind == "sign" && s?.Sign != null) return s.Sign;
            if (kind == "way" && s != null) return new Spell { Kind = kind, Stay = true, N = s.N, Name = s.Name, Text = s.Text };
            if (kind == "make" && s?.Make != null) return s.Make;
            return Lists.Get(Spells, kind);
        }

        /// Is this card a trap, which only answers? It may be a kind that nobody knows.
        internal static bool IsTrap(string kind) => Lists.Get(Spells, kind)?.Trap == true;
    }
}
