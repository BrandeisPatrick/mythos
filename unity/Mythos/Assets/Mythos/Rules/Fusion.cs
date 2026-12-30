using System;
using System.Collections.Generic;
using System.Linq;

namespace Mythos.Rules
{
    // A choice is a plan until the player confirms. The same rules validate every proposed set.
    public sealed class Fusion
    {
        public readonly Card Spell;
        public readonly List<Card> Targets;
        public readonly List<Card> Materials = new List<Card>();
        public readonly List<Card> Chosen = new List<Card>();
        public Card Target { get; private set; }
        readonly Duel d;
        readonly List<List<Card>> combinations = new List<List<Card>>();

        public Fusion(Duel game, Card spell)
        {
            d = game;
            Spell = spell;
            if (Book.StyleOf(d.Me.Style).Call != "fusion" || spell?.Kind != "make")
                throw new Refused("Choose a fusion spell.");
            Targets = d.Makes();
        }

        public void Choose(Card target)
        {
            if (!Targets.Contains(target)) throw new Refused("That monster cannot be summoned.");
            Target = target;
            Materials.Clear();
            Chosen.Clear();
            combinations.Clear();
            var hand = d.Me.Hand.Where(c => c != Spell);
            if (d.Info(target).Role == "form")
            {
                for (int z = 0; z < Rule.Zones; z++)
                {
                    if (!d.Recipe(target,z).Ok) continue;
                    if (d.Asks(target))
                        foreach (var card in hand) combinations.Add(new List<Card> { d.Me.Field[z], card });
                    else combinations.Add(new List<Card> { d.Me.Field[z] });
                }
            }
            else
            {
                var need = d.Info(target).Needs;
                var loops = Book.LoopsOf(target.Slug);
                int Count(Card c) => loops > 0 ? Book.LoopsOf(c.Slug) : c.Of?.Count ?? 1;
                var pool = d.Me.Field.Concat(hand).Where(c => c?.Slug != null && !c.Token && (loops > 0 ?
                    Count(c) > 0 && Count(c) < loops : need.Contains(c.Slug) || c.Of != null)).ToList();
                var set = new List<Card>();
                void Add(int start, int remaining)
                {
                    if (remaining == 0)
                    {
                        if (d.Recipe(target, given: set.Select(Payment).ToList()).Ok)
                            combinations.Add(set.ToList());
                        return;
                    }
                    for (int i = start; i < pool.Count; i++)
                    {
                        var count = Count(pool[i]);
                        if (count <= 0 || count > remaining) continue;
                        set.Add(pool[i]);
                        Add(i+1, remaining-count);
                        set.RemoveAt(set.Count-1);
                    }
                }
                Add(0, loops > 0 ? loops : need.Count);
            }
            Materials.AddRange(combinations.SelectMany(x => x).Distinct());
            if (Materials.Count == 0) throw new Refused("No matching materials.");
        }

        Payer Payment(Card c)
        {
            int z = Array.IndexOf(d.Me.Field, c);
            return z < 0 ? new Payer(null,c.Id) : new Payer(z,null);
        }

        public bool Field(Card c) => d.Me.Field.Contains(c);
        public void PreviewRequiredSet()
        {
            // A second copy, even of the same creature, is a real choice.
            if(Chosen.Count==0 && combinations.Count==1)
                Chosen.AddRange(combinations[0]);
        }
        public bool Full => combinations.Any(list => list.Count == Chosen.Count && Chosen.All(list.Contains));
        public bool Fits(Card c) => combinations.Any(list => list.Contains(c) && Chosen.All(list.Contains));
        // A field dish and loose ingredients can satisfy the same recipe.
        // Every hint must describe one plan that keeps the player's choices.
        List<Card> Completion() => combinations.Where(list=>Chosen.All(list.Contains))
            .OrderBy(list=>list.Count).First();
        public int Remaining => Completion().Count-Chosen.Count;
        public List<Card> Missing() => Completion().Where(c=>!Chosen.Contains(c)).ToList();
        public void Toggle(Card c)
        {
            if (!Materials.Contains(c) || Chosen.Remove(c)) return;
            var best = combinations.Where(list => list.Contains(c)).OrderByDescending(list => Chosen.Count(list.Contains)).First();
            Chosen.RemoveAll(x => !best.Contains(x));
            Chosen.Add(c);
        }

        public Move Confirm()
        {
            if (!Full) throw new Refused("Choose all materials first.");
            var pay = Chosen.Select(Payment).ToList();
            var zones = pay.Where(q => q.Z.HasValue).Select(q => q.Z.Value).ToList();
            bool form = d.Info(Target).Role == "form";
            return new Move { A = "play", As = Target.Id, Id = Spell.Id,
                Z = form ? zones[0] : (int?)null, Tributes = form ? null : zones,
                Ids = pay.Where(q => q.Id.HasValue).Select(q => q.Id.Value).ToList() };
        }
    }
}
