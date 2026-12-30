using System.Linq;

namespace Mythos.Rules
{
    // A deck preview has no board. Duel.Recipe remains the authority for a live selection.
    public static class SummonGuide
    {
        public static string Action(string family) => Book.StyleOf(family)?.Call switch
        {
            "fusion" => family == "Hero" ? "Change form" : "Fuse cards",
            "sum" => "Add levels",
            "stack" => "Stack cards",
            "ritual" => "Offer cards",
            _ => ""
        };

        public static bool FromSecondTurn(string family, Card card)
        {
            var style = Book.StyleOf(family);
            return card?.Extra == true && (style?.Ace == card.Slug || style?.Great?.Contains(card.Slug) == true);
        }

        public static string Cost(string family, Card card)
        {
            var style = Book.StyleOf(family);
            if (card?.Extra != true || card.Slug == null || style == null) return "";
            string activate = style.Make == null ? null : "Activate " + style.Make.Name;
            if (style.Call == "fusion")
            {
                if (Book.Needs.TryGetValue(card.Slug, out var need))
                {
                    var names = need.GroupBy(slug => slug).Select(g =>
                    {
                        var name = Book.Monsters.Find(m => !m.Old && m.Slug == g.Key).Name.Split(',')[0];
                        return g.Count() == 1 ? name : g.Count() + "× " + name;
                    });
                    return $"{activate}. Use {string.Join(" + ", names)} from hand or field.";
                }
                int loops = Book.LoopsOf(card.Slug);
                if (loops > 0)
                    return $"{activate}. Fuse smaller dragons from hand or field for exactly {loops} loops.";
                var effect = Book.EffectOf(card.Slug);
                string fee = effect?.When == "main" ? "" : effect?.Cost switch
                {
                    "card" => " Discard 1 other card.",
                    "life" => $" Pay {effect.Pay} LP.",
                    _ => ""
                };
                return $"{activate} on a hero you control." + fee;
            }

            // Prices.Offer has special hand, field and graveyard rules for each family.
            return style.Key switch
            {
                "Clockwork" => $"Wind once per turn. Spend a monster from hand or field. Add its level to hit exactly {style.N}.",
                "Racer" => "Use a Level 3 and a Level 4 racer on your field.",
                "Sports" => "Use Holdfast on your field + two Level 4 players. One player may come from hand.",
                "Starship" => "Use a Level 2 scout on your field + two Level 3 ships from hand or field.",
                "Shadow" => "Use Chochinra + two other Level 3 monsters on your field.",
                "Fish" => "Stack 2 sharks on your field.",
                "Candy" => "Stack 2 cakes on your field.",
                "Puppet" => "Stack 2 puppets on your field.",
                "Bird" => "Stack 2 birds on your field. They land as this monster on your next turn.",
                "Trooper" => "Stack 3 soldiers on your field.",
                "Undead" => "Stack 3 Level 1 pupils on your field.",
                "Arcade" => "Stack 3 monsters. Up to 1 from hand, the rest from your field.",
                "Tech" => $"Dock 1 machine per turn from hand onto a face-up machine. Build a stack of {style.N}.",
                "Garden" => $"{activate}. Offer 1 blooming plant. Plants bloom at the start of your turn.",
                "Magician" => $"{activate}. Offer 2 ink tokens on your field.",
                "Egypt" => $"{activate}. Return 2 insects from your graveyard to the bottom of your deck.",
                "Dino" => $"{activate}. Use a dinosaur you control + an eligible monster in your rival’s graveyard.",
                "Norse" => $"{activate}. Offer 2 beasts on your field, or just 1 at {style.N} LP or less.",
                "Myth" => $"{activate}. Turn 2 statues on your field into columns. Keep 1 zone free.",
                _ => ""
            };
        }
    }
}
