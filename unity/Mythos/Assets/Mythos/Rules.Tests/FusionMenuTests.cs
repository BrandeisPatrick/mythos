using System.Collections.Generic;
using System.Linq;
using NUnit.Framework;

namespace Mythos.Rules.Tests
{
    public sealed class FusionMenuTests
    {
        [TestCase("Dragon")]
        [TestCase("Kitchen")]
        [TestCase("Topology")]
        [TestCase("Hero")]
        public void Choose_and_cancel_before_committing(string deck)
        {
            var s = new Session(deck,"Kitchen",104);
            var d = s.Game;
            var p = d.Me;
            p.Hand.AddRange(p.Deck);
            p.Deck.Clear();
            d.Turn = 3;
            if (deck == "Hero")
            {
                var hero = p.Hand.First(c => c.Slug != null);
                d.Summon(hero.Id);
            }
            var spell = p.Hand.First(c => c.Kind == "make");
            var before = d.Check();
            var plan = new Fusion(d, spell);
            Assert.That(plan.Targets, Is.Not.Empty);
            foreach (var target in plan.Targets)
            {
                plan.Choose(target);
                Assert.That(plan.Full, Is.False);
                int need=plan.Remaining;
                Assert.That(need, Is.Positive);
                Assert.Throws<Refused>(() => plan.Confirm());
                var first = plan.Materials.First();
                plan.Toggle(first);
                plan.Toggle(first);
                Assert.That(plan.Chosen, Is.Empty);
                Assert.That(plan.Remaining, Is.EqualTo(need));
                foreach (var choice in plan.Materials)
                {
                    if (plan.Full) break;
                    if (plan.Fits(choice)) plan.Toggle(choice);
                }
                Assert.That(plan.Full, Is.True, target.Slug);
                Assert.That(plan.Remaining, Is.Zero);
                Assert.That(d.Check(), Is.EqualTo(before), "Preview must not spend anything");
            }
            var move = plan.Confirm();
            var paid = plan.Chosen.Where(c => !plan.Field(c)).Select(c => c.Id).ToList();
            d.Do(move);
            Assert.That(p.Field.Any(m => m?.Slug == plan.Target.Slug), Is.True);
            Assert.That(p.Hand.Contains(spell), Is.False);
            Assert.That(p.Hand.Any(c => paid.Contains(c.Id)), Is.False);
        }
    }
}
