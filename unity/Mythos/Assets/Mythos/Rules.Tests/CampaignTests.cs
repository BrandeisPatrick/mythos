using System.Linq;
using NUnit.Framework;

namespace Mythos.Rules.Tests
{
    public class CampaignTests
    {
        [TestCase(null)]
        [TestCase("")]
        public void A_saved_island_can_start_a_starter_duel(string missingList)
        {
            var c=Campaign.New("Dragon",23);
            c.PlayerList=missingList;
            c.Encounter=c.Rivals[0];
            c.DuelSave="";
            c.UpgradeMap();
            Assert.That(c.PlayerList,Is.Null);
            Assert.That(c.Encounter,Is.Null);
            Assert.That(c.DuelSave,Is.Null);
            c.Challenge(c.Rivals[0]);
            var duel=new Session(c.Player,c.Encounter,312,playerList:c.PlayerList);
            Assert.That(c.Matches(duel));
            Assert.That(duel.Save(),Does.StartWith("2\n"));
        }

        [Test]
        public void A_resumed_encounter_uses_the_island_decks_and_list()
        {
            var c=Campaign.New("Dragon",24);
            var deck=new DeckList(c.Player);
            deck.TryBuild();
            c.PlayerList=deck.Save();
            c.Challenge(c.Rivals[0]);
            c.DuelSave=new Session(c.Player,c.Encounter,42,playerList:c.PlayerList).Save();
            c.UpgradeMap();
            var resumed=Session.Load(c.DuelSave);
            Assert.That(c.Matches(resumed));
            Assert.That(resumed.PlayerList,Is.EqualTo(deck.Save()));
            Assert.That(c.Matches(new Session(c.Player,c.Encounter,42)),Is.False);
            Assert.That(c.Matches(new Session(c.Player,c.Rivals[1],42,playerList:c.PlayerList)),Is.False);
        }

        [Test]
        public void Night_report_names_each_duel_and_skips_the_bye()
        {
            var c = new Campaign { Seed=123, Rivals={ "Kitchen", "Magician", "Undead", "Tech", "Bird", "Fish", "Norse" } };
            c.Advance(75);
            Assert.That(c.NightDuels.Select(d=>(d.Winner,d.Loser)), Is.EqualTo(new[] {
                ("Kitchen", "Norse"), ("Magician", "Undead"), ("Bird", "Fish")
            }));
            Assert.That(c.Rivals, Is.EqualTo(new[] { "Kitchen", "Magician", "Tech", "Bird" }));
            c.Advance(75);
            Assert.That(c.NightDuels.Select(d=>(d.Winner,d.Loser)), Is.EqualTo(new[] { ("Kitchen", "Bird"), ("Tech", "Magician") }));
            Assert.That(c.Rivals, Is.EqualTo(new[] { "Kitchen", "Tech" }));
            c.Challenge("Tech");
            c.Settle(true);
            Assert.That(c.NightDuels, Is.Empty);
            Assert.That(c.Rivals, Is.EqualTo(new[] { "Kitchen" }));
        }

        [Test]
        public void Last_survivor_must_win_a_duel()
        {
            var c=Campaign.New("Dragon",123);
            Assert.That(c.Rivals.Distinct().Count(),Is.EqualTo(7));
            Assert.That(c.Rivals.Contains("Dragon"),Is.False);
            c.Z=0;
            for(int i=0;i<5;i++)
            {
                float old=c.Radius;
                c.Advance(76); c.Advance(6);
                Assert.That(c.Radius,Is.LessThanOrEqualTo(old));
                Assert.That(c.Over,Is.False);
            }
            Assert.That(c.Rivals.Count,Is.EqualTo(1));
            c.Challenge(c.Rivals[0]); c.Settle(true);
            Assert.That(c.Over && !c.Lost,Is.True);
        }

        [Test]
        public void Battle_pauses_storm_and_eliminates_exactly_once()
        {
            var c=Campaign.New("Fish",13);
            c.Challenge(c.Rivals[0]);
            c.Advance(100);
            Assert.That(c.Day,Is.EqualTo(1));
            c.Settle(true);
            Assert.That(c.Rivals.Count,Is.EqualTo(3));
            Assert.Throws<Refused>(()=>c.Settle(true));
            c.Z=42; c.Advance(5);
            Assert.That(c.Grace,Is.LessThan(12));
            c.Z=0; c.Advance(5);
            Assert.That(c.Grace,Is.EqualTo(12));
            c.Z=42; c.Advance(13);
            Assert.That(c.Lost,Is.True);
        }

        [TestCase(1,22f,43f)]
        [TestCase(2,17.5f,33.5f)]
        [TestCase(3,13f,24f)]
        [TestCase(4,8.5f,14.5f)]
        [TestCase(5,4f,5f)]
        public void Original_shores_upgrade_once(int day,float previous,float expanded)
        {
            var run=new Campaign { Day=day, Radius=previous, X=2, Z=-8, TimeLeft=19 };
            run.UpgradeMap();
            run.UpgradeMap();
            Assert.That(run.Radius,Is.EqualTo(expanded).Within(.001));
            Assert.That(run.Safe,Is.EqualTo(expanded).Within(.001));
            Assert.That(run.TimeLeft,Is.EqualTo(19));
            Assert.That(run.Z,Is.EqualTo(-8));
            for(int i=0;i<7;i++) Assert.That(run.CampDistance(i),Is.LessThan(run.Safe));
        }
    }
}
