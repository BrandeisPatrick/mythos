using System.Collections.Generic;
using System.Linq;
using NUnit.Framework;

namespace Mythos.Rules.Tests
{
    public sealed class FusionMenuTests
    {
        [Test]
        public void A_set_ingredient_goes_under_the_dish_instead_of_to_the_graveyard()
        {
            var s=Practice.Open("Kitchen");
            var p=s.Game.Me;
            var spell=Practice.Starter(s);
            var bun=p.Hand.Single(c=>c.Slug=="bun");
            s.DisplayStep(s.Options(bun).Single(o=>o.Move.Hidden).Move);
            int zone=System.Array.FindIndex(p.Field,c=>c?.Id==bun.Id && c.Hidden);
            Assert.That(zone,Is.GreaterThanOrEqualTo(0));
            var plan=new Fusion(s.Game,spell);
            plan.Choose(plan.Targets.Single(c=>c.Slug=="clubossus"));
            plan.PreviewRequiredSet();
            Assert.That(plan.Chosen.Count,Is.EqualTo(5));
            var events=s.DisplayStep(plan.Confirm());
            Assert.That(events.Single(e=>e.E=="destroy" && e.Z==zone).Kept,Is.True);
            var dish=p.Field.Single(c=>c?.Slug=="clubossus");
            Assert.That(dish.Of.Count,Is.EqualTo(5));
            Assert.That(dish.Of.Any(c=>c.Id==bun.Id),Is.True);
            Assert.That(p.Grave.Any(c=>c.Id==bun.Id),Is.False);
        }

        [Test]
        public void Picking_a_loose_bun_replaces_the_suggested_burger_recipe()
        {
            var s=Practice.Open("Kitchen");
            var p=s.Game.Me;
            var burger=p.Extra.First(c=>c.Slug=="burger");
            p.Extra.Remove(burger);
            burger.Of=new List<Card>{p.Field[2],p.Deck.First(c=>c.Slug=="bun")};
            p.Deck.Remove(burger.Of[1]);
            burger.Pos="atk";
            p.Field[2]=burger;
            var plan=new Fusion(s.Game,Practice.Starter(s));
            plan.Choose(plan.Targets.First(c=>c.Slug=="cheeseburger"));
            Assert.That(plan.Missing().Select(c=>c.Slug),Is.EquivalentTo(new[]{"burger","cheddar"}));
            var before=s.Game.Check();
            var bun=p.Hand.Single(c=>c.Slug=="bun");
            plan.Toggle(bun);
            var next=plan.Missing();
            Assert.That(next.Select(c=>c.Slug),Is.EquivalentTo(new[]{"patty","cheddar"}));
            Assert.That(plan.Fits(burger),Is.False);
            foreach(var card in next)plan.Toggle(card);
            Assert.That(plan.Missing(),Is.Empty);
            Assert.That(plan.Confirm().Tributes,Is.Empty);
            Assert.That(plan.Chosen,Does.Contain(bun));
            Assert.That(s.Game.Check(),Is.EqualTo(before));
        }

        [TestCase("Dragon",false)]
        [TestCase("Kitchen",false)]
        [TestCase("Topology",false)]
        [TestCase("Hero",true)]
        public void Rehearse_the_first_result_with_the_visible_practice_hand(string deck,bool forced)
        {
            var s=Practice.Open(deck);
            var spell=Practice.Starter(s);
            var before=s.Game.Check();
            var plan=new Fusion(s.Game,spell);
            plan.Choose(plan.Targets.First());
            plan.PreviewRequiredSet();
            Assert.That(plan.Full,Is.EqualTo(forced));
            if(plan.Full)
            {
                var chosen=plan.Chosen.First();
                plan.Toggle(chosen);
                Assert.Throws<Refused>(()=>plan.Confirm());
                plan.Toggle(chosen);
                Assert.That(plan.Confirm().As,Is.EqualTo(plan.Target.Id));
            }
            Assert.That(s.Game.Check(),Is.EqualTo(before));
        }

        [Test]
        public void Tie_can_combine_three_dragons_but_must_match_an_extra_deck_loop_total()
        {
            var s=Practice.Open("Topology");
            var d=s.Game;
            var spell=Practice.Starter(s);
            var p=d.Me;
            p.Hand.Clear();
            p.Hand.Add(spell);
            System.Array.Clear(p.Field,0,Rule.Zones);
            foreach(var slug in new[]{"torulon","torulon","trefyrn","torulon"})
                p.Hand.Add(new Card{Id=++d.Ids,Type="monster",Slug=slug});
            var plan=new Fusion(d,spell);
            Assert.That(plan.Targets.Any(c=>Book.LoopsOf(c.Slug)==6),Is.False);
            plan.Choose(plan.Targets.First(c=>Book.LoopsOf(c.Slug)==5));
            plan.PreviewRequiredSet();
            Assert.That(plan.Chosen,Is.Empty);
            foreach(var c in p.Hand.Skip(1).Take(3))plan.Toggle(c);
            Assert.That(plan.Confirm().Ids.Count,Is.EqualTo(3));
        }

        [TestCase(false)]
        [TestCase(true)]
        public void Only_preview_a_forced_group_without_spending(bool extraCopy)
        {
            var d = new Session("Topology","Kitchen",104).Game;
            d.Turn = 3;
            var p = d.Me;
            var draw = p.Hand.Concat(p.Deck).ToList();
            var spell = draw.First(c => c.Kind=="make");
            p.Deck.Clear();
            p.Hand.Clear();
            p.Hand.Add(spell);
            p.Hand.AddRange(draw.Where(c=>Book.LoopsOf(c.Slug)==1).Take(extraCopy?6:5));
            p.Field[2]=new Card{ Slug="catenyx",Pos="atk" };
            var before=d.Check();
            var plan=new Fusion(d,spell);
            plan.Choose(plan.Targets.Single(c=>c.Slug=="nodurath"));
            plan.PreviewRequiredSet();
            Assert.That(plan.Full,Is.EqualTo(!extraCopy));
            Assert.That(plan.Chosen.Count,Is.EqualTo(extraCopy?0:6));
            if(!extraCopy)
            {
                var first=plan.Chosen.First();
                plan.Toggle(first);
                Assert.That(plan.Remaining,Is.EqualTo(1));
                Assert.Throws<Refused>(()=>plan.Confirm());
                plan.Toggle(first);
                Assert.That(plan.Confirm().Ids.Count,Is.EqualTo(5));
                Assert.That(plan.Confirm().Tributes.Single(),Is.EqualTo(2));
            }
            Assert.That(d.Check(),Is.EqualTo(before));
        }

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
                    if (!plan.Fits(choice)) continue;
                    plan.Toggle(choice);
                    var suggested=plan.Missing();
                    Assert.That(suggested.Count,Is.EqualTo(plan.Remaining));
                    Assert.That(suggested.All(c=>plan.Fits(c) && !plan.Chosen.Contains(c)),Is.True);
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
