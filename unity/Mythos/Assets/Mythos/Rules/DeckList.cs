using System;
using System.Collections.Generic;
using System.Linq;

namespace Mythos.Rules
{
    // Editing is separate from a live match. A saved match gets its own ordered copy.
    public sealed class DeckList
    {
        public enum Group { Monster, Spell, Trap, Extra }

        public sealed class Entry
        {
            public readonly Card Card;
            public readonly string Key, Name, Text;
            public readonly Group Section;
            public readonly int Initial, Limit, Level;
            public readonly bool Starter;
            public int Count { get; internal set; }

            internal Entry(string family, Card card, int initial, int extraSize)
            {
                Card = card;
                Key = Code(card);
                Initial = Count = initial;
                Limit = card.Extra ? Math.Min(extraSize, Math.Max(Rule.Copies,initial)) : Math.Max(Rule.Copies,initial);
                if (card.Slug != null)
                {
                    var m = Book.Monsters.Find(c => !c.Old && c.Slug == card.Slug);
                    Name = m.Name;
                    Text = m.Text ?? "";
                    Level = m.Level;
                    Starter = !card.Extra && (Book.StyleOf(family).Ace != null ? !Deck.IsAce(m) : Rule.Tributes(Level)==0);
                    Section = card.Extra ? Group.Extra : Group.Monster;
                }
                else
                {
                    var s = Book.SpellOf(card.Kind, family);
                    Name = s.Name;
                    Text = s.Text ?? "";
                    Section = s.Trap ? Group.Trap : Group.Spell;
                }
            }
        }

        public readonly string Family;
        public readonly int MainSize, ExtraSize;
        public readonly IReadOnlyList<Entry> Cards;
        public int Main => Cards.Sum(e=>e.Card.Extra ? 0 : e.Count);
        public int Extra => Total(Group.Extra);
        public int Starters => Cards.Sum(e=>e.Starter ? e.Count : 0);
        public int Total(Group section) => Cards.Sum(e=>e.Section==section ? e.Count : 0);
        public bool Original => Cards.All(e=>e.Initial==e.Count);
        readonly List<Card> baseline;
        readonly int[] suggested;
        public readonly string BuildName, Plan;
        public bool Suggested
        {
            get
            {
                for(int i=0;i<Cards.Count;i++)if(Cards[i].Count!=suggested[i])return false;
                return true;
            }
        }
        readonly Dictionary<string,Entry> byKey;
        readonly Stack<int[]> undo = new(), redo = new();
        public bool CanUndo => undo.Count > 0;
        public bool CanRedo => redo.Count > 0;

        static string Code(Card c) => c.Extra ? "x."+c.Slug : c.Slug!=null ? "m."+c.Slug : "s."+c.Kind;

        public DeckList(string family)
        {
            if (string.IsNullOrEmpty(family) || !Book.Data.Texts("walk").Contains(family))
                throw new ArgumentException("Unknown deck family");
            Family = family;
            baseline = Deck.Build(Book.Monsters.FindAll(m=>!m.Old && m.Deck==family),family);
            ExtraSize = baseline.Count(c=>c.Extra);
            MainSize = baseline.Count-ExtraSize;
            var cards = baseline.GroupBy(Code).Select(g=>new Entry(family,g.First(),g.Count(),ExtraSize)).ToList();
            // Only the family's own way, signature and summon spell use its special rules.
            foreach (var kind in Book.Spells.Keys.OrderBy(k=>k,StringComparer.Ordinal))
                if (kind!="way" && kind!="sign" && kind!="make" && !cards.Any(e=>e.Card.Kind==kind))
                    cards.Add(new Entry(family,new Card { Type="spell", Kind=kind },0,ExtraSize));
            Cards = cards;
            byKey = cards.ToDictionary(e=>e.Key);
            var build=Book.Data.Map("loadouts").Map(family);
            BuildName=build.Text("name");
            Plan=build.Text("plan");
            foreach(var key in build.Texts("out"))byKey[key].Count--;
            foreach(var key in build.Texts("add"))byKey[key].Count++;
            if(Problem!=null || Cards.Any(e=>e.Count<0 || e.Count>e.Limit))
                throw new InvalidOperationException("Check the alternate list for "+family);
            suggested=Snapshot();
            foreach(var e in Cards)e.Count=e.Initial;
        }

        public string Problem
        {
            get
            {
                int missing = MainSize-Main;
                if(missing!=0) return (missing>0 ? "Add " : "Remove ")+Math.Abs(missing)+
                    (Math.Abs(missing)==1 ? " Main card." : " Main cards.");
                if(Starters==0)return "Include a monster that needs no tribute.";
                if(Extra>ExtraSize)return "Remove "+(Extra-ExtraSize)+" from Extra.";
                return null;
            }
        }

        int[] Snapshot() => Cards.Select(e=>e.Count).ToArray();
        void Restore(int[] state)
        {
            for(int i=0;i<state.Length;i++)Cards[i].Count=state[i];
        }
        bool RestoreFrom(Stack<int[]> source, Stack<int[]> dest)
        {
            if(source.Count==0)return false;
            dest.Push(Snapshot());
            Restore(source.Pop());
            return true;
        }

        public bool Undo() => RestoreFrom(undo,redo);
        public bool Redo() => RestoreFrom(redo,undo);
        public bool Change(Entry entry,int delta)
        {
            if(entry==null || (delta!=1 && delta!=-1) || !Cards.Contains(entry) ||
               entry.Count+delta<0 || entry.Count+delta>entry.Limit)return false;
            undo.Push(Snapshot());
            redo.Clear();
            entry.Count+=delta;
            return true;
        }
        public void TryBuild()
        {
            if(Suggested)return;
            undo.Push(Snapshot());
            redo.Clear();
            Restore(suggested);
        }

        public void Reset()
        {
            if(Original)return;
            undo.Push(Snapshot());
            redo.Clear();
            foreach(var e in Cards)e.Count=e.Initial;
        }

        // Preserve the stock order for unmodified cards. This keeps a starter's seeded deal identical.
        public string Save()
        {
            if(Problem is string problem)throw new InvalidOperationException(problem);
            var left=Cards.ToDictionary(e=>e.Key,e=>e.Count);
            var ids=new List<string>();
            foreach(var c in baseline)
            {
                var id=Code(c);
                if(left[id]>0){ids.Add(id);left[id]--;}
            }
            foreach(var e in Cards)
                for(int i=0;i<left[e.Key];i++)ids.Add(e.Key);
            return string.Join(" ",ids);
        }

        public static DeckList Open(string family,string data)
        {
            var list=new DeckList(family);
            list.Unpack(data);
            return list;
        }

        public static List<Card> Deal(string family,string data) => new DeckList(family).Unpack(data);

        List<Card> Unpack(string data)
        {
            if(string.IsNullOrEmpty(data) || data.Length>2048)throw new FormatException("Invalid deck");
            foreach(var e in Cards)e.Count=0;
            var result=new List<Card>();
            foreach(var token in data.Split(' '))
            {
                if(!byKey.TryGetValue(token,out var e) || ++e.Count>e.Limit)throw new FormatException("Invalid card count");
                result.Add(e.Card.Clone());
            }
            if(Problem is string problem)throw new FormatException(problem);
            return result;
        }
    }
}
