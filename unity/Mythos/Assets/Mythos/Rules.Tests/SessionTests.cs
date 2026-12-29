using System;
using System.Collections.Generic;
using System.Linq;
using NUnit.Framework;

namespace Mythos.Rules.Tests
{
    public class SessionTests
    {
        [Test]
        public void Existing_duels_keep_their_original_skills_and_replay_hash()
        {
            var file=Bench.Find("Rules.Tests/Golden/legacy.json");
            var sessions=(List<object>)Json.Read(System.IO.File.ReadAllText(file));
            Assert.That(sessions.Count,Is.EqualTo(23));
            foreach(string save in sessions)
            {
                var replay=Session.Load(save);
                Assert.That(replay.Game.LegacySkills,Is.True);
                Assert.That(replay.Save(),Is.EqualTo(save),replay.Decks[0]);
            }
        }

        [Test]
        public void Responses_name_the_cast_spell_but_never_a_set_card()
        {
            var s=new Session("Fish","Hero",40);
            var d=s.Game;
            d.Ask=new Ask{P=0,When="spell",Kind="burn"};
            var shown=s.Incoming();
            Assert.That(shown.title,Does.EndWith(Book.Spells["burn"].Name));
            Assert.That(shown.detail,Does.Contain(Book.Spells["burn"].N.ToString()));
            d.Ask.When="set";
            var secret=s.Incoming();
            Assert.That(secret.title,Is.EqualTo("Card set"));
            Assert.That(secret.detail,Does.Not.Contain(shown.title));
        }

        [Test]
        public void A_stopped_spell_never_plays_its_work_animation()
        {
            var s=new Session("Candy","Trooper",32);
            var d=s.Game;
            d.Minds[1]=Mindset.Of((_,q)=>q.May.First());
            d.Foe.Back[0]=new Card{Id=9001,Type="spell",Kind="deny"};
            d.Me.Hand.Add(new Card{Id=9002,Type="spell",Kind="draw"});
            int size=d.Me.Deck.Count;
            var events=s.DisplayStep(new Move{A="play",Id=9002});
            Assert.That(events.Any(e=>e.E=="spell" && e.Kind=="draw"),Is.False);
            Assert.That(events.Any(e=>e.E=="stopped" && e.Kind=="draw"),Is.True);
            Assert.That(d.Me.Deck.Count,Is.EqualTo(size));
        }

        [TestCase(true)]
        [TestCase(false)]
        public void The_last_response_decides_which_card_is_shown(bool answer)
        {
            var s=new Session("Candy","Trooper",34);
            var d=s.Game;
            d.Minds[1]=Mindset.Of((_,q)=>q.May.First());
            d.Foe.Back[0]=new Card{Id=9001,Type="spell",Kind="deny"};
            d.Me.Back[0]=new Card{Id=9002,Type="spell",Kind="deny"};
            d.Me.Hand.Add(new Card{Id=9003,Type="spell",Kind="draw"});
            var first=s.DisplayStep(new Move{A="play",Id=9003});
            Assert.That(first.Any(e=>e.E=="spell" || e.E=="snare"),Is.False);
            Assert.That(s.Incoming().title,Does.Contain("Severed Word"));
            var last=s.DisplayStep(s.Answers().First(o=>o.Move.Z.HasValue==answer).Move);
            Assert.That(last.Count(e=>e.E=="spell" && e.Kind=="draw"),Is.EqualTo(answer?1:0));
            Assert.That(last.Count(e=>e.E=="draw"),Is.EqualTo(answer?2:0));
            Assert.That(last.Single(e=>e.E=="snare").P,Is.EqualTo(answer?0:1));
            Assert.That(last.Single(e=>e.E=="stopped").Kind,Is.EqualTo(answer?"deny":"draw"));
        }

        [Test]
        public void Cake_can_add_a_tier_from_either_card_with_the_same_cost()
        {
            var s=Practice.Open("Candy");
            s.Step(s.Options(Practice.Starter(s)).First(o=>o.Move.As.HasValue).Move);
            var cake=s.Game.Me.Field.First(c=>c?.Slug==Book.Styles["Candy"].Ace);
            var part=new Card{Type="monster",Slug="slicerath",Id=9001};
            s.Game.Me.Hand.Add(part);
            var fromHand=s.Options(part).Single(o=>o.Move.A=="dock");
            var choice=s.Options(cake).First(o=>o.Move.A=="dock" && o.Detail.Contains("Slicerath"));
            Assert.That(choice.Title,Is.EqualTo("Add a tier"));
            Assert.That(choice.Detail,Does.Contain("+300"));
            Assert.That(fromHand.Move.Z,Is.EqualTo(choice.Move.Z));
            int previous=s.Game.Atk(0,cake);
            s.DisplayStep(choice.Move);
            Assert.That(s.Game.Atk(0,cake),Is.EqualTo(previous+300));
            Assert.That(s.Options(cake).Any(o=>o.Move.A=="dock"),Is.False);
        }

        [Test]
        public void Large_kitchen_recipes_show_the_count_of_each_ingredient()
        {
            var s=Practice.Open("Kitchen");
            var costs=s.Game.Me.Hand.Concat(s.Game.Me.Extra).SelectMany(s.Options).Select(o=>o.Detail);
            Assert.That(costs,Does.Contain("Golden Bun + 2× Flame Patty + 2× Aged Cheddar"));
        }

        [Test]
        public void Duplicate_equipment_choices_are_distinguished_by_zone()
        {
            var s=new Session("Fish","Hero",42);
            var row=s.Game.Me;
            var blade=new Card{Id=9001,Kind="equip",Type="spell"};
            row.Hand.Add(blade);
            row.Field[1]=new Card{Id=9002,Slug="rhincora",Pos="atk"};
            row.Field[3]=new Card{Id=9003,Slug="rhincora",Pos="atk"};
            var picks=s.Options(blade).Where(o=>o.Move.A=="play").Select(o=>o.Detail).ToList();
            Assert.That(picks.Count,Is.EqualTo(2));
            Assert.That(picks.Any(x=>x.Contains("Zone 2")),Is.True);
            Assert.That(picks.Any(x=>x.Contains("Zone 4")),Is.True);
        }

        [Test]
        public void Missing_fusion_materials_are_identified_before_the_move()
        {
            var s=Practice.Open("Dragon");
            var p=s.Game.Me;
            var bond=p.Hand.First(x=>x.Kind=="make");
            Assert.That(s.MissingMaterials(bond),Is.Null);
            p.Hand.RemoveAll(x=>x.Slug=="dravenna" || x.Slug=="rimelda");
            var say=s.MissingMaterials(bond);
            Assert.That(say,Does.Contain("hand or on the field"));
            Assert.That(say.Contains("Dravenna") || say.Contains("Rimelda"),Is.True);
        }

        [Test]
        public void Every_deck_can_play_and_resume_through_the_same_controls()
        {
            var names = Book.Data.Texts("walk");
            var actions = new HashSet<string>();
            foreach (string deck in names)
            {
                var rng = new Random(101 + names.IndexOf(deck));
                var s = new Session(deck, names[(names.IndexOf(deck) + 7) % names.Count], rng.Next());
                for (int step = 0; s.Game.Winner == null && step < 400; step++)
                {
                    var d = s.Game;
                    if (step == 3 || step == 20 || d.Ask!=null)
                    {
                        var restored = Session.Load(s.Save());
                        Assert.That(restored.Save(), Is.EqualTo(s.Save()));
                        Assert.That(restored.Human, Is.EqualTo(s.Human));
                        Assert.That(restored.Incoming(),Is.EqualTo(s.Incoming()));
                        s = restored; d = s.Game;
                    }
                    if (!s.Human) { s.DisplayStep(null); continue; }
                    var side = d.Me;
                    var options = d.Ask != null ? s.Answers().ToList() :
                        side.Hand.Concat(side.Back).Concat(side.Field).Concat(side.Extra).SelectMany(s.Options).ToList();
                    if (d.Ask != null)
                    {
                        Assert.That(options, Is.Not.Empty);
                        if(d.Ask.Ids==null)Assert.That(s.Incoming().title,Is.Not.Empty);
                    }
                    var chosen = options.Count == 0 || (d.Ask == null && rng.Next(10) == 0)
                        ? new Move { A = "finish" } : options[rng.Next(options.Count)].Move;
                    actions.Add(chosen.A);
                    try { s.DisplayStep(chosen); }
                    catch (Exception e) { Assert.Fail(deck + " step " + step + " " + MoveText.Write(chosen) + " " + e); }
                }
                Assert.That(s.Game.Winner, Is.Not.Null, deck);
            }
            Assert.That(actions, Is.SupersetOf(new[] { "summon", "play", "attack", "answer", "finish", "set", "power", "turn" }));
        }
    }
}
