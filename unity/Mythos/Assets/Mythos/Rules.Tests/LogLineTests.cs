using System.Collections.Generic;
using System.Linq;
using NUnit.Framework;

namespace Mythos.Rules.Tests
{
    public sealed class LogLineTests
    {
        [TestCase(true)]
        [TestCase(false)]
        public void Only_summoning_Frostvane_prevents_the_next_attack(bool fromHand)
        {
            var s=new Session("Dragon","Kitchen",9);
            var d=s.Game;
            d.Turn=5;
            d.Me.Hand.Clear();
            d.Me.Deck.Clear();
            d.Me.Field[2]=new Card{Slug="rimelda",Id=++d.Ids,Pos="atk"};
            d.Me.Back[0]=new Card{Type="spell",Kind="way",Up=true,Id=++d.Ids};
            var foe=d.Foe.Field[2]=new Card{Slug="clubossus",Id=++d.Ids,Pos="atk"};
            var dragon=new Card{Type="monster",Slug="frostvane",Id=++d.Ids};
            var spell=new Card{Type="spell",Kind="sign",Id=++d.Ids};
            if(fromHand)d.Me.Hand.Add(dragon);
            else { d.Me.Deck.Add(dragon); d.Me.Hand.Add(spell); }
            var events=s.DisplayStep(new Move{A=fromHand?"summon":"play",Id=fromHand?dragon.Id:spell.Id});
            var arrival=events.Single(e=>e.Slug=="frostvane" && (e.E=="summon" || e.E=="rise"));
            Assert.That(foe.Stuck,Is.EqualTo(fromHand?1:0));
            Assert.That(events.Any(e=>e.E=="tire"),Is.EqualTo(fromHand));
            Assert.That(LogLine.Arrival(d,arrival),Is.EqualTo(fromHand?null:"From deck  ·  No summon effect"));
            arrival.Hidden=true;
            Assert.That(LogLine.Arrival(d,arrival),Is.Null);
        }

        static void Record(List<LogLine> lines,bool live,Session session,int before,Ev e,string text=null)
        {
            int seat=e.P??before;
            string item=LogLine.Material(session,seat,e);
            string actor=seat==0?"You":session.Decks[0]==session.Decks[1]?"Rival":session.Decks[1];
            LogLine.Add(lines,live,session,before,e,actor,text??(item==null?e.E:"Materials"),item);
        }

        [TestCase(true)]
        [TestCase(false)]
        public void Kitchen_losses_and_repeated_draws_stay_readable_in_both_log_orders(bool live)
        {
            var s=new Session("Racer","Kitchen",21);
            s.Game.Turn=4;
            s.Game.Player=1;
            var rows=new List<LogLine>();
            void Show(Ev e,string text)=>Record(rows,live,s,1,e,text);
            Show(new Ev("effect",1){Slug="clubossus",N=2,Ground=true},"Kitchen   /   Clubossus");
            Show(new Ev("gale",0){N=2,Ground=true},"You lost Vengeful Mirror, Hallowed Ground");
            Show(new Ev("spell",1){Kind="sign"},"Kitchen   /   Order Up!");
            for(int i=0;i<3;i++)
                Show(new Ev("draw",1){Card=live?new Card{Slug="patty"}:null},"Kitchen drew a card");
            Show(new Ev("battle",1),"Clubossus attacked Torquebull");
            Show(new Ev("destroy",0){Why="battle"},"You   /   Torquebull   /   destroyed");
            Show(new Ev("life",0){Blow=true,By=-600},"You  -600 LP");
            Show(new Ev("battle",1){Direct=true},"House Burger attacked directly");
            Show(new Ev("life",0){Blow=true,By=-2500},"You  -2500 LP");
            Show(new Ev("life",1){By=400},"Kitchen  +400 LP");
            if(live)rows.Reverse();
            Assert.That(rows.Select(r=>r.Text),Is.EqualTo(new[]{
                "Kitchen   /   Clubossus   /   You lost Vengeful Mirror, Hallowed Ground",
                "Kitchen   /   Order Up!","Kitchen drew 3 cards","Clubossus attacked Torquebull",
                "You   /   Torquebull   /   destroyed   ·   You  -600 LP",
                "House Burger attacked directly   ·   You  -2500 LP","Kitchen  +400 LP"
            }));
            Assert.That(rows.All(r=>r.Turn==4 && r.Player==1),Is.True);
        }

        [Test]
        public void Draws_keep_their_source_owner_and_move()
        {
            var s=new Session("Kitchen","Kitchen",8);
            var rows=new List<LogLine>();
            void Show(Ev e,string text)=>Record(rows,false,s,0,e,text);
            Show(new Ev("draw",0),"You drew Golden Bun");
            Show(new Ev("draw",0),"You drew Flame Patty");
            Show(new Ev("draw",1),"Rival drew a card");
            Show(new Ev("draw",1){Help=true},"Comeback draw");
            Show(new Ev("draw",1){Draft=true},"Draft");
            Show(new Ev("draw",1){FromZone=2},"Rival returned a card to hand");
            Show(new Ev("draw",1),"Rival drew a card");
            s.DisplayStep(new Move{A="summon",Id=9});
            Show(new Ev("draw",1),"Rival drew a card");
            Show(new Ev("draw",1),"Rival drew a card");
            Assert.That(rows.Select(r=>r.Text),Is.EqualTo(new[]{
                "You drew Golden Bun","You drew Flame Patty","Rival drew a card","Comeback draw",
                "Draft","Rival returned a card to hand","Rival drew a card","Rival drew 2 cards"
            }));
        }

        [Test]
        public void Consecutive_public_ingredients_share_one_line_for_that_move_and_seat()
        {
            var s=new Session("Kitchen","Kitchen",8);
            var rows=new List<LogLine>();
            void Pay(int player,string slug) =>
                Record(rows,true,s,0,new Ev("destroy",player){Why="fuse",Slug=slug});
            foreach(string part in new[]{"bun","patty","patty","cheddar","cheddar"})Pay(1,part);
            Assert.That(rows.Single().Text,Is.EqualTo("Materials   /   Golden Bun + 2× Flame Patty + 2× Aged Cheddar"));
            Pay(0,"bun");
            s.DisplayStep(new Move{A="summon",Id=9});
            Pay(0,"bun");
            Assert.That(rows.Count,Is.EqualTo(3));
            Record(rows,true,s,0,new Ev("summon",0));
            Pay(0,"bun");
            Assert.That(rows.Count,Is.EqualTo(5));
        }

        [Test]
        public void Hidden_payments_stay_anonymous_before_and_after_reload()
        {
            var s=new Session("Kitchen","Kitchen",8);
            var hand=new Ev("drop",1){Part=true,Card=new Card{Type="monster",Slug="patty"}};
            Assert.That(LogLine.Material(s,1,hand),Is.EqualTo("Hand card"));
            hand.Card=null;
            Assert.That(LogLine.Material(s,1,hand),Is.EqualTo("Hand card"));
            var field=new Ev("destroy",1){Why="fuse",Slug="bun"};
            Assert.That(LogLine.Material(s,1,field,true),Is.EqualTo("Face-down monster"));
            field.Hidden=true;
            field.Slug=null;
            Assert.That(LogLine.Material(s,1,field),Is.EqualTo("Face-down monster"));
            field.Wind=true;
            Assert.That(LogLine.Material(s,1,field),Is.Null);
        }

        [Test]
        public void End_of_turn_discards_belong_to_the_previous_turn()
        {
            var s=new Session("Kitchen","Kitchen",8);
            var rows=new List<LogLine>();
            s.Game.Turn=6;
            s.Game.Player=1;
            foreach(var e in new[]{new Ev("drop",0),new Ev("drop",0),new Ev("turn",1),new Ev("draw",1)})
                Record(rows,true,s,0,e);
            Assert.That(rows.Select(r=>r.Turn),Is.EqualTo(new[]{6,5,5}));
            Assert.That(rows.Select(r=>r.Player),Is.EqualTo(new[]{1,0,0}));
            Assert.That(rows[0].Text,Is.EqualTo("draw"));
        }

        [Test]
        public void Real_fusion_has_the_same_cost_and_turn_after_reload()
        {
            var s=Practice.Open("Kitchen");
            var live=new List<LogLine>();
            int start=s.Steps,before=s.Game.Player;
            var move=s.Options(Practice.Starter(s)).First(o=>o.Move.As.HasValue).Move;
            foreach(var e in s.DisplayStep(move))Record(live,true,s,before,e);
            Assert.That(live.Count(r=>r.Payment),Is.EqualTo(1));
            var replay=new List<LogLine>();
            Session.Load(s.Save(),(source,who,back,e)=>{
                if(source.Steps>start)Record(replay,false,source,who,e);
            });
            replay.Reverse();
            Assert.That(replay.Select(r=>(r.Turn,r.Player,r.Text)),Is.EqualTo(live.Select(r=>(r.Turn,r.Player,r.Text))));
        }
    }
}
