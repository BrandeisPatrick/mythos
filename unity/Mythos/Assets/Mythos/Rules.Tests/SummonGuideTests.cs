using System.Linq;
using NUnit.Framework;

namespace Mythos.Rules.Tests
{
    public sealed class SummonGuideTests
    {
        [Test]
        public void Every_extra_card_names_its_spell_and_matches_the_opening_turn_rule()
        {
            foreach (var family in Book.Data.Texts("walk"))
            {
                var d = new Session(family, "Kitchen", 97).Game;
                var style = Book.StyleOf(family);
                Assert.That(SummonGuide.Action(family), Is.Not.Empty, family);
                foreach (var entry in new DeckList(family).Cards)
                {
                    var card = entry.Card;
                    string cost = SummonGuide.Cost(family, card);
                    if (!card.Extra)
                    {
                        Assert.That(cost, Is.Empty, entry.Name);
                        continue;
                    }
                    var target = d.Me.Extra.First(c => c.Slug == card.Slug);
                    Assert.That(cost, Is.Not.Empty, entry.Name);
                    Assert.That(SummonGuide.FromSecondTurn(family, card),
                        Is.EqualTo(d.Recipe(target).Why == "turn"), entry.Name);
                    if (!Prices.Free(style.Call)) Assert.That(cost, Does.Contain(style.Make.Name), entry.Name);
                    if (Book.Needs.TryGetValue(card.Slug, out var needs))
                        foreach (var group in needs.GroupBy(s => s))
                        {
                            string name = d.Facts(group.Key).Name.Split(',')[0];
                            string count = group.Count() > 1 ? group.Count() + "× " : "";
                            Assert.That(cost, Does.Contain(count + name), entry.Name);
                        }
                    int loops = Book.LoopsOf(card.Slug);
                    if (loops > 0) Assert.That(cost, Does.Contain(loops + " loops"), entry.Name);
                    if (d.Asks(target)) Assert.That(cost, Does.Contain("Discard 1"), entry.Name);
                }
            }
        }

        [Test]
        public void Clockwork_and_Norse_show_the_actual_thresholds()
        {
            var clock = new Session("Clockwork", "Kitchen", 97).Game;
            string winding = SummonGuide.Cost("Clockwork", clock.Me.Extra[0]);
            Assert.That(winding, Does.Contain("Wind once per turn"));
            Assert.That(winding, Does.Contain("Spend a monster from hand or field"));
            Assert.That(winding, Does.Contain("exactly " + Book.Styles["Clockwork"].N));
            var ship = new Session("Norse", "Kitchen", 97).Game;
            int life = Book.Styles["Norse"].N;
            string offer = SummonGuide.Cost("Norse", ship.Me.Extra[0]);
            ship.Me.Life = life + 1;
            Assert.That(offer, Does.Contain(Prices.Offer(ship, ship.Player, null).Seats.Count + " beasts"));
            ship.Me.Life = life;
            Assert.That(offer, Does.Contain(Prices.Offer(ship, ship.Player, null).Seats.Count + " at " + life + " LP"));
        }
    }
}
