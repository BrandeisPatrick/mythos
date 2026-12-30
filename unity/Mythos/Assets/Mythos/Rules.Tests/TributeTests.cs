using System.Linq;
using NUnit.Framework;

namespace Mythos.Rules.Tests
{
    public sealed class TributeTests
    {
        [Test]
        public void Practice_has_a_real_choice_of_fusion_materials_then_a_tribute_and_a_save()
        {
            var s=Practice.Open("Dragon");
            var d=s.Game;
            var hand=d.Me.Hand;
            var fusion=new Fusion(d,Practice.Starter(s));
            fusion.Choose(fusion.Targets.First(c=>c.Slug=="ashkarion"));
            fusion.PreviewRequiredSet();
            Assert.That(fusion.Chosen,Is.Empty);
            Assert.That(hand[1].Slug,Is.EqualTo("cindermaw"));
            Assert.That(hand[5].Slug,Is.EqualTo("cindermaw"));
            Assert.That(hand[6].Slug,Is.EqualTo("dravenna"));
            fusion.Toggle(hand[6]);
            fusion.Toggle(hand[1]);
            s.DisplayStep(fusion.Confirm());
            Assert.That(d.Me.Field[2].Slug,Is.EqualTo("ashkarion"));
            Assert.That(hand.Count,Is.EqualTo(5));
            var card=hand[4];
            Assert.That(card.Slug,Is.EqualTo("frostvane"));
            var old=s.Save();
            var plan=new Tribute(s,card,new Move { A="summon",Id=card.Id });
            plan.Toggle(2);
            plan.Toggle(2);
            Assert.That(plan.Full,Is.False);
            Assert.That(s.Save(),Is.EqualTo(old));
            plan.Toggle(2);
            s.DisplayStep(plan.Confirm());
            Assert.That(d.Me.Field[2].Slug,Is.EqualTo("frostvane"));
            Assert.That(Session.Load(s.Save()).Save(),Is.EqualTo(s.Save()));
        }

        static (Session session,Card card) Prepare(string slug)
        {
            var s=Practice.Open("Dragon");
            var d=s.Game;
            var card=d.Me.Hand.Concat(d.Me.Deck).First(c=>c.Slug==slug);
            if(d.Me.Deck.Remove(card))d.Me.Hand.Add(card);
            d.Me.Field[0]=new Card { Id=++d.Ids,Slug="ashkarion",Pos="atk" };
            d.Me.Field[1]=new Card { Id=++d.Ids,Slug="ovember",Token=true,Pos="def" };
            d.Me.Field[2]=new Card { Id=++d.Ids,Slug="dravenna",Pos="atk" };
            d.Me.Tomb[3]="khepharon";
            d.Me.Field[4]=new Card { Id=++d.Ids,Slug="ovember",Token=true,Pos="def" };
            d.Foe.Back=new Card[Rule.Zones];
            return (s,card);
        }

        [TestCase(false)]
        [TestCase(true)]
        public void Picking_the_egg_on_a_full_field_spares_the_ace(bool hidden)
        {
            var (s,card)=Prepare("frostvane");
            var d=s.Game;
            var first=s.Options(card).First(o=>o.Move.A=="summon" && o.Move.Hidden==hidden).Move;
            var before=d.Check();
            var plan=new Tribute(s,card,first);
            Assert.That(plan.Chosen,Is.Empty);
            Assert.That(plan.Offered(3),Is.False);
            Assert.Throws<Refused>(()=>plan.Confirm());
            plan.Toggle(4);
            plan.Toggle(1);
            Assert.That(plan.Confirm().Tributes,Is.EqualTo(new[]{1}));
            plan.Toggle(1);
            Assert.That(plan.Full,Is.False);
            plan.Toggle(1);
            var move=plan.Confirm();
            Assert.That(d.Check(),Is.EqualTo(before));
            s.Step(move);
            Assert.That(d.Me.Field[0].Slug,Is.EqualTo("ashkarion"));
            Assert.That(d.Me.Field[1].Slug,Is.EqualTo("frostvane"));
            Assert.That(d.Me.Field[1].Hidden,Is.EqualTo(hidden));
            Assert.That(d.Me.Field[4].Slug,Is.EqualTo("ovember"));
        }

        [Test]
        public void A_two_tribute_set_keeps_the_drop_zone_and_corrected_cost()
        {
            var (s,card)=Prepare("cindermaw");
            var d=s.Game;
            d.Me.Tomb[3]=null;
            d.Me.Barred=true;
            var choice=new Move { A="summon",Id=card.Id,To=3 };
            Assert.Throws<Refused>(()=>new Tribute(s,card,choice));
            choice.Hidden=true;
            var plan=new Tribute(s,card,choice);
            plan.Toggle(0);
            Assert.Throws<Refused>(()=>plan.Confirm());
            plan.Toggle(4);
            plan.Toggle(1);
            var move=plan.Confirm();
            Assert.That(move.Tributes,Is.EqualTo(new[]{1,4}));
            s.Step(move);
            Assert.That(d.Me.Field[0].Slug,Is.EqualTo("ashkarion"));
            Assert.That(d.Me.Field[3].Slug,Is.EqualTo("cindermaw"));
            Assert.That(d.Me.Field[3].Hidden,Is.True);
            Assert.That(d.Me.Field[1],Is.Null);
            Assert.That(d.Me.Field[4],Is.Null);
        }

        [Test]
        public void Double_weight_can_replace_two_singles_but_never_wastes_another_monster()
        {
            var (s,card)=Prepare("cindermaw");
            var d=s.Game;
            d.Cards["pyrelle"]=Bench.Known("pyrelle");
            d.Me.Field[2].Slug="pyrelle";
            var plan=new Tribute(s,card,new Move { A="summon",Id=card.Id });
            plan.Toggle(0);
            plan.Toggle(1);
            plan.Toggle(2);
            Assert.That(plan.Confirm().Tributes,Is.EqualTo(new[]{2}));
            plan.Toggle(4);
            Assert.That(plan.Full,Is.False);
            plan.Toggle(1);
            Assert.That(plan.Confirm().Tributes,Is.EqualTo(new[]{1,4}));
        }

        [Test]
        public void An_occupied_destination_must_be_freed_and_a_blocked_zone_cannot_be_used()
        {
            var (s,card)=Prepare("frostvane");
            var move=new Move { A="summon",Id=card.Id,To=3 };
            Assert.Throws<Refused>(()=>new Tribute(s,card,move));
            move.To=1;
            var plan=new Tribute(s,card,move);
            Assert.That(plan.Offered(0),Is.False);
            plan.Toggle(1);
            Assert.That(plan.Confirm().To,Is.EqualTo(1));
        }
    }
}
