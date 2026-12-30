using System;
using System.Linq;
using NUnit.Framework;

namespace Mythos.Rules.Tests
{
    public class DeckListTests
    {
        [Test]
        public void Each_starter_and_its_unedited_copy_deal_identical_cards()
        {
            foreach(var family in Book.Data.Texts("walk"))
            {
                var list=new DeckList(family);
                Assert.That(list.Main,Is.EqualTo(32),family);
                Assert.That(list.Problem,Is.Null,family);
                Assert.That(list.Extra,Is.EqualTo(list.ExtraSize),family);
                Assert.That(list.Cards.All(c=>c.Count<=c.Limit));
                var saved=list.Save();
                Assert.That(DeckList.Open(family,saved).Save(),Is.EqualTo(saved));
                var custom=new Session(family,"Kitchen",9944,playerList:saved);
                var regular=new Session(family,"Kitchen",9944);
                Assert.That(custom.Game.Check(),Is.EqualTo(regular.Game.Check()),family);
                Assert.That(regular.Save(),Does.StartWith("2\n"));
                Assert.That(Session.Load(regular.Save()).Save(),Is.EqualTo(regular.Save()));
            }
        }

        [Test]
        public void Every_alternate_list_is_legal_undoable_and_playable()
        {
            foreach(var family in Book.Data.Texts("walk"))
            {
                var list=new DeckList(family);
                var starter=list.Save();
                Assert.That(list.BuildName.Length,Is.InRange(1,18),family);
                Assert.That(list.Plan.Length,Is.InRange(1,90),family);
                list.TryBuild();
                Assert.That(list.Suggested && !list.Original,family);
                Assert.That(list.Problem,Is.Null,family);
                Assert.That(list.Cards.All(e=>e.Count>=0 && e.Count<=e.Limit),family);
                Assert.That(list.Cards.Where(e=>e.Card.Extra).All(e=>e.Count==e.Initial));
                string alternate=list.Save();
                list.TryBuild();
                Assert.That(list.Undo() && !list.CanUndo,family);
                Assert.That(list.Save(),Is.EqualTo(starter));
                Assert.That(list.Redo() && list.Suggested);
                Assert.That(list.Save(),Is.EqualTo(alternate));
                Assert.That(DeckList.Open(family,alternate).Suggested);
                var session=new Session(family,"Hero",19271,playerList:alternate);
                if(session.Game.Ask!=null)session.Step(session.Answers().First().Move);
                var play=session.Game.Side[0].Hand.SelectMany(c=>session.Options(c)).First(o=>o.Move.A=="summon");
                session.Step(play.Move);
                Assert.That(Session.Load(session.Save()).PlayerList,Is.EqualTo(alternate),family);
            }
        }

        [Test]
        public void A_saved_game_keeps_its_card_list_when_the_player_edits_again()
        {
            foreach(var family in Book.Data.Texts("walk"))
            {
                var list=new DeckList(family);
                var from=list.Cards.First(c=>c.Card.Kind=="sign");
                var to=list.Cards.First(c=>c.Card.Kind!=null && c.Count==0);
                Assert.That(list.Change(from,-1));
                Assert.That(list.Change(to,1));
                Assert.That(list.Change(list.Cards.First(c=>c.Card.Extra),-1));
                string cards=list.Save();
                var s=new Session(family,"Hero",102314,playerList:cards);
                var mine=s.Game.Side[0];
                Assert.That(mine.Hand.Concat(mine.Deck).Count(c=>c.Kind==to.Card.Kind),Is.EqualTo(1));
                Assert.That(mine.Extra.Count,Is.EqualTo(list.ExtraSize-1));
                if(s.Game.Ask!=null)s.Step(s.Answers().First().Move);
                var play=mine.Hand.SelectMany(c=>s.Options(c)).First(o=>o.Move.A=="summon");
                s.Step(play.Move);
                string before=s.Save();
                Assert.That(before,Does.StartWith("3\n"));
                list.Reset();
                Assert.That(list.Save(),Is.Not.EqualTo(cards));
                var resumed=Session.Load(before);
                Assert.That(resumed.PlayerList,Is.EqualTo(cards));
                Assert.That(resumed.Save(),Is.EqualTo(before));
                Assert.That(resumed.Game.Check(),Is.EqualTo(s.Game.Check()));
            }
        }

        [Test]
        public void An_invalid_list_can_be_edited_but_never_equipped()
        {
            var deck=new DeckList("Kitchen");
            var bun=deck.Cards.Single(e=>e.Card.Slug=="bun");
            Assert.That(bun.Limit,Is.EqualTo(6));
            Assert.That(!deck.Change(bun,1));
            Assert.That(deck.Change(bun,-1));
            Assert.That(deck.Problem,Does.Contain("Add 1"));
            Assert.Throws<InvalidOperationException>(()=>deck.Save());
            Assert.That(deck.Undo() && deck.Original);
            Assert.That(deck.Redo() && !deck.Original);
            deck.Reset();
            Assert.That(deck.Original && deck.Undo() && !deck.Original);
            Assert.That(deck.Change(bun,1) && !deck.CanRedo);
            var extra=deck.Cards.First(x=>x.Card.Extra);
            Assert.That(deck.Change(extra,1));
            Assert.That(deck.Problem,Does.Contain("Extra"));
            Assert.That(deck.Change(extra,-1));
            Assert.That(deck.Change(deck.Cards.First(x=>x.Count==0),1));
            Assert.That(deck.Problem,Does.Contain("Remove 1"));
        }

        [Test]
        public void A_custom_hand_still_requires_a_free_monster()
        {
            var deck=new DeckList("Hero");
            foreach(var e in deck.Cards.Where(c=>c.Starter))
                while(e.Count>0)deck.Change(e,-1);
            while(deck.Main<32)deck.Change(deck.Cards.First(e=>e.Card.Kind!=null && e.Count<e.Limit),1);
            Assert.That(deck.Problem,Does.Contain("tribute"));
        }

        [Test]
        public void Reject_missing_over_limit_foreign_and_unknown_cards()
        {
            var deck=new DeckList("Hero");
            var original=deck.Save();
            Assert.That(deck.Cards.Single(e=>e.Card.Slug=="masquerin").Limit,Is.EqualTo(7));
            foreach(var invalid in new[]{"",original+" s.draw",original.Replace("m.masquerin","s.mend"),
                original.Replace("m.masquerin","m.patty"),original.Replace("m.masquerin","m.unknown"),
                original.Replace("m.masquerin","x.masquerin"),original.Replace("m.masquerin","m.kindrake")})
                Assert.Throws<FormatException>(()=>DeckList.Open("Hero",invalid));
            var top=new DeckList("Topology");
            Assert.That(top.Cards.Count(x=>x.Card.Slug=="catenyx"),Is.EqualTo(2));
            Assert.That(top.Cards.Select(x=>x.Key).Distinct().Count(),Is.EqualTo(top.Cards.Count));
        }
    }
}
