using System.Linq;
using NUnit.Framework;

namespace Mythos.Rules.Tests
{
    public class PracticeTests
    {
        [Test]
        public void Every_deck_can_practise_its_ace_from_a_normal_draw()
        {
            var all = Book.Data.Texts("walk");
            Assert.That(all.Count, Is.EqualTo(23));
            foreach (var deck in all)
            {
                var s=Practice.Open(deck);
                var d=s.Game;
                var style=Book.StyleOf(deck);
                bool Ace(Card c) => c?.Slug!=null && (style.Ace==c.Slug || style.Great?.Contains(c.Slug)==true);
                Assert.That(s.Human && d.Ask==null && d.Winner==null,Is.True,deck);
                Assert.That(Session.Load(s.Save()).Save(),Is.EqualTo(s.Save()),deck);
                var start=Practice.Starter(s);
                var call=s.Options(start).First(x=>x.Move.As.HasValue && Ace(s.Find(x.Move.As.Value))).Move;
                if (style.Call=="fusion")
                {
                    var plan=new Fusion(d,start);
                    plan.Choose(plan.Targets.First(Ace));
                    foreach (var c in plan.Materials)
                        if (!plan.Full && plan.Fits(c)) plan.Toggle(c);
                    call=plan.Confirm();
                }
                s.Step(call);
                // Two birds arrive together at the beginning of the next turn.
                if(deck=="Bird") s.Step(new Move{A="finish"});
                for(int i=0; i<40 && (!s.Human || d.Ask!=null) && d.Winner==null; i++)
                    s.Step(s.Human?s.Answers().Last().Move:null);
                Assert.That(d.Side[0].Field.Any(Ace),Is.True,deck);
                Assert.That(d.Winner,Is.Null,deck);
                Assert.That(Session.Load(s.Save()).Save(),Is.EqualTo(s.Save()),deck);
                Assert.That(Practice.Open(deck).Steps,Is.LessThan(s.Steps),deck);
            }
        }

        static (Session, Card) SummonAce(string deck)
        {
            var s=Practice.Open(deck);
            var call=s.Options(Practice.Starter(s)).First(o=>o.Move.As.HasValue).Move;
            s.DisplayStep(call);
            return (s,s.Find(call.As.Value));
        }

        [Test]
        public void Puppet_can_spend_a_string_to_make_two_rivals_fight()
        {
            var (s,ace)=SummonAce("Puppet");
            var powers=s.Options(ace).Where(o=>o.Move.A=="power").ToList();
            Assert.That(powers.Select(o=>o.Move.At).Distinct().Count(),Is.EqualTo(2));
            var battle=s.DisplayStep(powers[0].Move).Single(e=>e.E=="feud");
            Assert.That(battle.Target,Is.EqualTo(powers[1].Move.At));
            Assert.That(ace.Parts.Count,Is.EqualTo(1));
            Assert.That(Session.Load(s.Save()).Save(),Is.EqualTo(s.Save()));
        }

        [TestCase("Trooper")]
        [TestCase("Undead")]
        public void A_stacked_ace_can_destroy_a_rival_then_attack(string deck)
        {
            var (s,ace)=SummonAce(deck);
            var power=s.Options(ace).First(o=>o.Move.A=="power").Move;
            int target=power.At.Value;
            Assert.That(s.Game.Foe.Field[target].Hidden,Is.False);
            s.DisplayStep(power);
            Assert.That(s.Game.Foe.Field[target],Is.Null);
            Assert.That(ace.Parts.Count,Is.EqualTo(2));
            Assert.That(s.Options(ace).Any(o=>o.Move.A=="attack"),Is.True);
        }

        [Test]
        public void Starship_can_mark_an_enemy_then_strengthen_the_mark_with_a_second_ship()
        {
            var (s,ace)=SummonAce("Starship");
            var d=s.Game;
            var mark=s.Options(ace).First(o=>o.Move.A=="power").Move;
            var enemy=d.Foe.Field[mark.At.Value];
            s.DisplayStep(mark);
            Assert.That(d.Marked(1,enemy),Is.EqualTo(300));
            var ship=d.Me.Hand.SelectMany(s.Options).First(o=>o.Move.A=="summon" && !o.Move.Hidden);
            s.DisplayStep(ship.Move);
            Assert.That(d.Marked(1,enemy),Is.EqualTo(600));
        }

        [Test]
        public void Pixel_can_spend_a_cube_and_land_both_attacks()
        {
            var (s,ace)=SummonAce("Pixel");
            s.DisplayStep(s.Options(ace).First(o=>o.Move.A=="power").Move);
            Assert.That(ace.Parts.Count,Is.EqualTo(2));
            for(int i=0;i<2;i++)
            {
                var attack=s.Options(ace).First(o=>o.Move.A=="attack").Move;
                Assert.That(s.DisplayStep(attack).Any(e=>e.E=="battle"),Is.True);
            }
        }

        [Test]
        public void Egypt_can_seal_a_zone_on_its_first_attack()
        {
            var (s,ace)=SummonAce("Egypt");
            var attack=s.Options(ace).First(o=>o.Move.A=="attack" && o.Move.T.HasValue).Move;
            s.DisplayStep(attack);
            Assert.That(s.Game.Foe.Tomb[attack.T.Value],Is.Not.Null);
        }

        [Test]
        public void Previewing_a_gear_preserves_the_clock_until_wound()
        {
            var s=Practice.Open("Clockwork");
            var d=s.Game;
            int initial=d.Me.Count;
            var gear=d.Me.Hand.First(c=>c.Slug=="clepsamir");
            var save=s.Save();
            Assert.That(initial,Is.EqualTo(8));
            for (int i=0;i<3;i++)
            {
                Assert.That(d.Winds(id:gear.Id),Is.EqualTo(12));
                Assert.That(s.Save(),Is.EqualTo(save));
                Assert.That(d.Me.Count,Is.EqualTo(8));
            }
            var before=d.Foe.Field.Count(c=>c!=null && !c.Hidden);
            s.Step(s.Options(gear).First(o=>o.Move.A=="wind").Move);
            Assert.That(before,Is.EqualTo(2));
            Assert.That(d.Me.Count,Is.Zero);
            Assert.That(d.Foe.Field.Any(c=>c!=null && !c.Hidden),Is.False);
            Assert.That(d.Me.Field.Any(c=>c?.Slug=="campanorex"),Is.True);
        }

        [TestCase("Dragon","fusion")]
        [TestCase("Racer","sum")]
        [TestCase("Fish","stack")]
        [TestCase("Norse","ritual")]
        public void Legal_openings_reach_each_summon(string deck,string method)
        {
            var s=Practice.Open(deck);
            var d=s.Game;
            Assert.That(Book.StyleOf(deck).Call,Is.EqualTo(method));
            Assert.That(d.Turn,Is.EqualTo(3));
            var card=Practice.Starter(s);
            var move=s.Options(card).First(x=>x.Move.As.HasValue).Move;
            if(method=="fusion")
            {
                var plan=new Fusion(d,card);
                Assert.That(plan.Targets.Count,Is.EqualTo(2));
                plan.Choose(plan.Targets[0]);
                foreach(var m in plan.Materials)
                    if(!plan.Full && plan.Fits(m)) plan.Toggle(m);
                move=plan.Confirm();
            }
            s.Step(move);
            Assert.That(d.Me.Field.Any(m=>m!=null && (Deck.IsAce(d.Info(m))||d.Info(m).Role=="fusion")),Is.True);
            Assert.That(Session.Load(s.Save()).Save(),Is.EqualTo(s.Save()));
        }
    }
}
