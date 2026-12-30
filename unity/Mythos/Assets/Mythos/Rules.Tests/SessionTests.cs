using System;
using System.Collections.Generic;
using System.Linq;
using NUnit.Framework;

namespace Mythos.Rules.Tests
{
    public class SessionTests
    {
        [TestCase("Kitchen","burger","bun","patty")]
        [TestCase("Topology","trefyrn","torulon","catenyx")]
        public void Split_from_the_active_spell_or_the_monster_even_during_battle(
            string deck,string joined,string first,string second)
        {
            var s=Practice.Open(deck);
            var d=s.Game;
            var p=d.Me;
            p.Hand.Clear();
            System.Array.Clear(p.Field,0,Rule.Zones);
            System.Array.Clear(p.Back,0,Rule.Zones);
            d.Phase="battle";
            p.Pulled=false;
            var card=p.Field[2]=new Card { Id=++d.Ids,Slug=joined,Pos="atk",Attacked=true,
                Of=new List<Card>{ new Card{Id=++d.Ids,Slug=first},new Card{Id=++d.Ids,Slug=second} } };
            var way=p.Back[1]=new Card{Id=++d.Ids,Kind="way",Up=true};
            var other=new Card{Kind="way",Up=true};
            var before=d.Check();
            var spell=s.Options(way).Single();
            var unit=s.Options(card).Single(o=>o.Move.A=="split");
            Assert.That(spell.Move.A,Is.EqualTo("split"));
            Assert.That(spell.Move.Z,Is.EqualTo(unit.Move.Z));
            Assert.That(spell.Detail,Does.Contain("Zone 3"));
            Assert.That(s.Options(other),Is.Empty);
            Assert.That(d.Check(),Is.EqualTo(before));
            s.Step(spell.Move);
            Assert.That(p.Pulled,Is.True);
            Assert.That(p.Field.Where(c=>c!=null).Select(c=>c.Slug),Is.EquivalentTo(new[]{ first, second }));
            Assert.That(s.Options(way),Is.Empty);
        }

        [Test]
        public void Split_on_a_crowded_row_returns_overflow_from_the_dish()
        {
            var s=Practice.Open("Kitchen");
            var d=s.Game;
            var p=d.Me;
            p.Hand.Clear();
            Array.Clear(p.Field,0,Rule.Zones);
            Array.Clear(p.Back,0,Rule.Zones);
            d.Phase="battle";
            p.Pulled=false;
            Card Ingredient(string slug)=>new(){Id=++d.Ids,Slug=slug,Pos="atk",Type="monster"};
            var dish=Ingredient("cheeseburger");
            dish.Of=new List<Card>{Ingredient("patty"),Ingredient("bun"),Ingredient("cheddar")};
            p.Field[0]=dish;
            for(int z=1;z<=3;z++)p.Field[z]=Ingredient("tomato");
            var way=p.Back[0]=new Card{Id=++d.Ids,Kind="way",Up=true};
            int count=p.Deck.Count;
            var events=s.DisplayStep(s.Options(way).Single().Move);
            Assert.That(events.Select(e=>e.E),Is.EqualTo(new[]{"destroy","rise","rise","draw"}));
            Assert.That(events.Where(e=>e.From=="split").Select(e=>e.Z),Is.EqualTo(new[]{0,4}));
            Assert.That(events.Last().FromZone,Is.EqualTo(0));
            Assert.That(events.Last().Card.Id,Is.EqualTo(p.Hand.Single().Id));
            Assert.That(p.Deck.Count,Is.EqualTo(count));
            Assert.That(d.CanAttack(0) || d.CanAttack(4),Is.False);
        }

        [TestCase(1)]
        [TestCase(2)]
        [TestCase(3)]
        public void Restored_log_follows_the_original_moves_and_turns(int version)
        {
            var list=version==3?new DeckList("Dragon").Save():null;
            var s=new Session("Dragon","Kitchen",2,legacy:version==1,playerList:list);
            var live=new List<string>();
            string Stamp(Session state,int before,Card[] back,Ev e) =>
                $"{state.Steps}/{state.Game.Turn}/{before}/{e.P}/{e.E}/{e.Z}/"+string.Join(",",back.Select(c=>c?.Kind));
            for(int i=0;i<60 && s.Game.Turn<4 && s.Game.Winner==null;i++)
            {
                int who=s.Game.Player;
                var side=s.Game.Side[0];
                var back=side.Back.Append(side.Ground).ToArray();
                var move=!s.Human?null:s.Game.Ask!=null?s.Answers().Last().Move:new Move{A="finish"};
                foreach(var e in s.DisplayStep(move))live.Add(Stamp(s,who,back,e));
            }
            Assert.That(live,Is.Not.Empty);
            string save=s.Save();
            var log=new List<string>();
            var loaded=Session.Load(save,(source,before,back,e)=>{
                log.Add(Stamp(source,before,back,e));
                if(e.P==1 && e.E=="draw")Assert.That(e.Card,Is.Null);
            });
            Assert.That(log,Is.EqualTo(live));
            Assert.That(loaded.Save(),Is.EqualTo(save));
            Assert.That(Session.Load(save).Save(),Is.EqualTo(save));
        }

        [Test]
        public void Restored_log_hides_a_defender_until_the_battle_that_reveals_it()
        {
            var s=Practice.Open("Norse");
            int zone=Array.FindIndex(s.Game.Foe.Field,c=>c?.Hidden==true);
            Assert.That(zone,Is.GreaterThanOrEqualTo(0));
            string name=s.Game.Foe.Field[zone].Slug;
            s.DisplayStep(s.Options(Practice.Starter(s)).First(o=>o.Move.As.HasValue).Move);
            var attack=s.Game.Me.Field.Where(c=>c!=null).SelectMany(s.Options)
                .First(o=>o.Move.A=="attack" && o.Move.T==zone);
            s.DisplayStep(attack.Move);
            var log=new List<Ev>();
            var loaded=Session.Load(s.Save(),(source,before,back,e)=>log.Add(e));
            var hidden=log.First(e=>e.P==1 && e.Hidden && e.Z==zone);
            Assert.That(hidden.Slug,Is.Null);
            var revealed=log.First(e=>e.E=="battle" && e.Target==zone && e.Flipped);
            Assert.That(revealed.Foe,Is.EqualTo(name));
            Assert.That(log.IndexOf(hidden),Is.LessThan(log.IndexOf(revealed)));
            Assert.That(loaded.Save(),Is.EqualTo(s.Save()));
        }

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
        public void Attack_preview_compares_using_a_set_blade_with_passing_without_spending_it()
        {
            var s=new Session("Dragon","Kitchen",2030);
            var d=s.Game;
            d.Turn=4;
            d.Player=1;
            d.Me.Field[0]=new Card{Type="monster",Slug="patty",Pos="atk",Id=5000};
            d.Foe.Field[3]=new Card{Type="monster",Slug="dravenna",Pos="atk",Id=5001};
            var blade=new Card{Type="spell",Kind="equip",Id=5002};
            d.Foe.Back[2]=blade;
            d.Ask=new Ask{When="attack",P=0,Z=0,T=3,May=new List<int>{2}};
            var before=d.Check();
            var choices=s.Answers().ToList();
            Assert.That(s.Incoming().title,Does.Contain("Dravenna"));
            Assert.That(choices.First().Detail,Does.Contain("Deal 500"));
            Assert.That(choices.Last().Detail,Does.Contain("Lose 200 LP"));
            Assert.That(choices.Last().Detail,Does.Contain("Unit falls"));
            Assert.That(d.Check(),Is.EqualTo(before));
            Assert.That(d.Foe.Field[3].Plus,Is.Zero);
            Assert.That(d.Foe.Back[2],Is.SameAs(blade));
        }

        [Test]
        public void A_hidden_defender_cannot_be_identified_from_a_target_or_damage_preview()
        {
            var s=new Session("Dragon","Kitchen",2030);
            var d=s.Game;
            d.Turn=4;
            d.Player=0;
            var attacker=new Card{Id=5330,Type="monster",Slug="dravenna",Pos="atk"};
            d.Me.Field[2]=attacker;
            d.Foe.Field[0]=new Card{Type="monster",Slug="patty",Id=5331,Pos="def",Hidden=true};
            var hit=s.Options(attacker).Single(o=>o.Move.A=="attack" && o.Move.T==0);
            Assert.That(hit.Title,Does.Not.Contain("Patty"));
            Assert.That(hit.Detail,Does.Contain("Zone 5"));
            Assert.That(hit.Detail,Does.Contain("unknown"));
            Assert.That(hit.Detail,Does.Not.Contain("1100"));
            Assert.That(d.Foe.Field[0].Hidden,Is.True);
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
            var picks=s.Options(blade).Where(o=>o.Move.A=="play").ToList();
            Assert.That(picks.Select(o=>s.TargetOf(blade,o.Move)),Is.EquivalentTo(new[]{6,8}));
            Assert.That(picks.Any(x=>x.Detail.Contains("Zone 2")),Is.True);
            Assert.That(picks.Any(x=>x.Detail.Contains("Zone 4")),Is.True);
        }

        [Test]
        public void Preview_of_a_held_weapon_matches_the_field_after_play()
        {
            var s=Practice.Open("Fish");
            var d=s.Game;
            var gear=d.Me.Hand.First(c=>c.Kind=="equip");
            var target=d.Me.Field[1];
            var option=s.Options(gear).First(o=>o.Move.A=="play" && o.Move.Z==1);
            Assert.That(option.Detail,Does.Contain("1400 to 2100 ATK"));
            Assert.That(d.Atk(0,target),Is.EqualTo(1400));
            s.Step(option.Move);
            Assert.That(d.Atk(0,target),Is.EqualTo(2100));
            Assert.That(d.Atk(0,d.Me.Field[2]),Is.EqualTo(1500));
        }

        [Test]
        public void Ally_signatures_and_mixed_targets_keep_both_sides_of_the_same_zone_distinct()
        {
            var s=new Session("Dino","Starship",42);
            var d=s.Game;
            d.Turn=4;
            d.Me.Field[0]=new Card{Id=++d.Ids,Slug="pipraptor",Pos="atk"};
            d.Me.Field[4]=new Card{Id=++d.Ids,Slug="stegorin",Pos="atk"};
            d.Foe.Field[0]=new Card{Id=++d.Ids,Slug="vigilette",Pos="atk"};
            var sign=new Card{Id=++d.Ids,Type="spell",Kind="sign"};
            var dusk=new Card{Id=++d.Ids,Type="spell",Kind="dusk"};
            d.Me.Hand.Clear();
            d.Me.Hand.Add(sign);
            d.Me.Hand.Add(dusk);
            IEnumerable<int?> Targets(Card c,string action) =>
                s.Options(c).Where(o=>o.Move.A==action).Select(o=>s.TargetOf(c,o.Move));
            Assert.That(Targets(sign,"play"),Is.EquivalentTo(new[]{5,9}));
            Assert.That(Targets(dusk,"play"),Is.EquivalentTo(new[]{0,5,9}));
            Assert.That(Targets(d.Me.Field[4],"attack"),Is.EquivalentTo(new[]{0}));

            var caster=d.Me.Field[2]=new Card{Id=++d.Ids,Slug="kernelith",Pos="atk"};
            d.Me.Hand.Remove(sign);
            Assert.That(Targets(caster,"power"),Is.EquivalentTo(new[]{0,5,9}));
        }

        [Test]
        public void Rear_row_and_ground_share_numbers_with_monsters_but_never_target_them()
        {
            var s=new Session("Dragon","Starship",42);
            var d=s.Game;
            var bolt=new Card{Id=++d.Ids,Type="spell",Kind="bolt"};
            d.Me.Hand.Add(bolt);
            d.Foe.Back[0]=new Card{Id=++d.Ids,Type="spell",Kind="deny"};
            d.Foe.Ground=new Card{Id=++d.Ids,Type="spell",Kind="field"};
            var choices=s.Options(bolt).Where(o=>o.Move.A=="play").ToList();
            Assert.That(choices.Select(o=>o.Move.At),Is.EquivalentTo(new[]{0,5}));
            foreach(var o in choices)Assert.That(s.TargetOf(bolt,o.Move),Is.Null);
            Assert.That(s.TargetOf(new Card{Kind="make"},new Move{A="play",Z=1,As=2}),Is.Null);
            Assert.That(s.TargetOf(new Card{Slug="cindermaw"},new Move{A="attack",Z=1}),Is.Null);
        }

        [TestCase(false)]
        [TestCase(true)]
        public void Star_of_ruin_warns_before_paying_into_shields_from_hand_or_back_row(bool fromBack)
        {
            var s=new Session("Dragon","Starship",42);
            var d=s.Game;
            var spell=new Card{Id=++d.Ids,Type="spell",Kind="smite"};
            // Exercise an existing back-row card without making this spell settable.
            if(fromBack)d.Me.Back[2]=spell;
            else d.Me.Hand.Add(spell);
            d.Foe.Field[0]=new Card{Id=++d.Ids,Slug="vigilette",Pos="atk"};
            var hidden=d.Foe.Field[3]=new Card{Id=++d.Ids,Slug="corvantis",Pos="def",Hidden=true};
            Assert.That(s.SpellWarning(spell),Is.Null);
            var before=s.Options(spell).ToList();
            Assert.That(before.All(o=>o.Title=="Activate spell"),Is.True);
            d.Foe.Shield=true;
            Assert.That(s.SpellWarning(new Card{Kind="dusk"}),Is.Null);
            Assert.That(s.SpellWarning(spell),Is.EqualTo("Shield blocks destruction · Pay 1000 LP"));
            var choices=s.Options(spell).ToList();
            Assert.That(choices.Select(o=>o.Detail),Is.EqualTo(before.Select(o=>o.Detail)));
            Assert.That(choices.Select(o=>s.TargetOf(spell,o.Move)),Is.EquivalentTo(new[]{0,3}));
            Assert.That(choices.All(o=>o.Move.A=="play" && o.Title==s.SpellWarning(spell)),Is.True);
            var pick=choices.Single(o=>o.Move.At==3);
            Assert.That(pick.Detail,Does.Contain("Hidden monster"));
            int life=d.Me.Life;
            s.Step(pick.Move);
            Assert.That(d.Me.Life,Is.EqualTo(life-Book.Spells["smite"].N));
            Assert.That(d.Foe.Field[3],Is.SameAs(hidden));
            Assert.That(hidden.Hidden,Is.True);
        }

        [TestCase("Tech","fluxara","Discard",2)]
        [TestCase("Norse","drakhavn","Pay 1000 LP",1)]
        [TestCase("Trooper","bastigon","Use 1 part",1)]
        [TestCase("Dragon","cindermaw","Skip attack",1)]
        public void Shield_warning_preserves_the_target_and_the_actual_payment(string deck,string slug,string cost,int count)
        {
            var s=new Session(deck,"Starship",42);
            var d=s.Game;
            d.Turn=4;
            var source=d.Me.Field[1]=new Card{Id=++d.Ids,Slug=slug,Pos="atk"};
            if(slug=="bastigon")source.Parts=new List<Card>{new Card{Id=++d.Ids,Slug="skirrow"}};
            d.Me.Hand.Clear();
            d.Me.Hand.Add(new Card{Id=++d.Ids,Type="spell",Kind="equip"});
            d.Me.Hand.Add(new Card{Id=++d.Ids,Type="spell",Kind="draw"});
            var target=d.Foe.Field[3]=new Card{Id=++d.Ids,Slug="vigilette",Pos="atk"};
            List<Session.Option> Powers()=>s.Options(source).Where(o=>o.Move.A=="power").ToList();
            var unshielded=Powers();
            d.Foe.Shield=true;
            var choices=Powers();
            Assert.That(choices.Select(o=>o.Detail),Is.EqualTo(unshielded.Select(o=>o.Detail)));
            Assert.That(choices.Select(o=>o.Detail).Distinct().Count(),Is.EqualTo(count));
            foreach(var o in choices)
            {
                Assert.That(o.Title,Is.EqualTo("Shield blocks destruction"));
                Assert.That(o.Detail,Does.Contain("Zone 2"));
                Assert.That(o.Detail,Does.Contain(cost));
                Assert.That(s.TargetOf(source,o.Move),Is.EqualTo(3));
            }
            var pick=choices.Last().Move;
            int life=d.Me.Life;
            s.Step(pick);
            Assert.That(d.Foe.Field[3],Is.SameAs(target));
            if(slug=="fluxara")Assert.That(d.Me.Grave.Last().Id,Is.EqualTo(pick.Id));
            if(slug=="drakhavn")Assert.That(d.Me.Life,Is.EqualTo(life-1000));
            if(slug=="bastigon")Assert.That(source.Parts,Is.Empty);
            if(slug=="cindermaw")Assert.That(source.Calm,Is.True);
        }

        [Test]
        public void Identical_tribute_choices_name_the_paid_zone_without_aiming_at_the_caster()
        {
            var s=new Session("Magician","Starship",42);
            var d=s.Game;
            var source=d.Me.Field[2]=new Card{Id=++d.Ids,Slug="folianix",Pos="atk"};
            foreach(int z in new[]{0,4})d.Me.Field[z]=new Card{Id=++d.Ids,Slug="blottle",Token=true,Pos="def"};
            var choices=s.Options(source).Where(o=>o.Move.A=="power").ToList();
            Assert.That(choices.Select(o=>o.Move.Tributes.Single()),Is.EquivalentTo(new[]{0,4}));
            foreach(var o in choices)
            {
                Assert.That(o.Detail,Does.Contain("Tribute"));
                Assert.That(o.Detail,Does.Contain("Zone "+(o.Move.Tributes.Single()+1)));
                Assert.That(s.TargetOf(source,o.Move),Is.Null);
            }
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
        public void A_lethal_blow_reports_full_damage_while_life_stops_at_zero()
        {
            var s=new Session("Dragon","Kitchen",2030);
            var d=s.Game;
            d.Turn=13;
            d.Player=0;
            d.Foe.Life=2300;
            var attacker=new Card{Id=6150,Type="monster",Slug="glacendra",Pos="atk"};
            d.Me.Field[2]=attacker;
            Assert.That(d.Atk(0,attacker),Is.EqualTo(3100));
            var option=s.Options(attacker).First(o=>o.Move.A=="attack");
            Assert.That(option.Detail,Does.Contain("3100 damage · Lethal"));
            Assert.That(d.Forecast(2).Foe,Is.EqualTo(-2300));
            Assert.That(d.Foe.Life,Is.EqualTo(2300));
            var hit=s.DisplayStep(option.Move).First(o=>o.E=="life");
            Assert.That(hit.By,Is.EqualTo(-3100));
            Assert.That(hit.Now,Is.EqualTo(0));
        }

        [Test]
        public void Summon_previews_use_legal_materials_without_spending_a_card()
        {
            foreach(string deck in Book.Data.Texts("walk"))
            {
                var s=Practice.Open(deck);
                var d=s.Game;
                string before=s.Save();
                var choices=s.Options(Practice.Starter(s)).Where(x=>x.Move.As.HasValue).ToArray();
                Assert.That(choices,Is.Not.Empty,deck);
                foreach(var option in choices)
                {
                    var recipe=option.Payment;
                    Assert.That(recipe,Is.Not.Null,deck);
                    Assert.That(recipe.Ok,Is.True,deck);
                    Assert.That(recipe.Card.Id,Is.EqualTo(option.Move.As),deck);
                    Assert.That(recipe.Of,Is.Not.Empty,deck);
                    Assert.That(option.Detail,Is.Not.Empty,deck);
                    Assert.That(option.Detail,Does.Not.Contain("Empty"),deck);
                    if(deck=="Dino")Assert.That(option.Detail,Does.Contain("Bury"));
                    if(deck=="Egypt")Assert.That(option.Detail,Does.StartWith("Return"));
                    if(deck=="Myth")Assert.That(option.Detail,Does.StartWith("Keep as pillars"));
                    if(deck=="Clockwork")Assert.That(option.Detail,Does.StartWith("Strike twelve"));
                    else if(Book.Styles[deck].Call=="sum")Assert.That(option.Detail,Does.StartWith("Combine LV"));
                    if(Book.Styles[deck].Call=="stack")Assert.That(option.Detail,Does.StartWith("Stack"));
                }
                Assert.That(s.Save(),Is.EqualTo(before),deck);
            }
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
