using System.Collections.Generic;
using System.Linq;
using NUnit.Framework;

namespace Mythos.Rules.Tests
{
    public class EffectTextTests
    {
        // Use the same saved positions as the frame-by-frame player review.
        // The final state alone cannot distinguish a stopped spell from a miss.
        static IEnumerable<TestCaseData> Replays()
        {
            var path=Bench.Find("Rules.Tests/Golden/effects.json");
            var rows=(List<object>)Json.Read(System.IO.File.ReadAllText(path));
            foreach(JsonMap row in rows)
                yield return new TestCaseData(row.Text("name"),row.Text("save"),
                    MoveText.Write(MoveText.ReadMove(row.Map("move"))),row.Text("events"),row.Text("check"));
        }

        [TestCaseSource(nameof(Replays))]
        public void A_saved_move_has_the_reviewed_targets_and_result(string name,string save,
            string move,string expected,string check)
        {
            var s=Session.Load(save);
            Assert.That(s.Human,Is.True,name);
            var events=s.DisplayStep(MoveText.ReadMove(move));
            string Cue(Ev e)
            {
                var kind=e.Kind??e.Why??(e.E=="effect"?e.Slug:null);
                var location=(e.P.HasValue?"@"+e.P:"")+(e.Z.HasValue?"/"+e.Z:"");
                var target=e.Target??e.T??e.At;
                var to=e.AtList!=null?">"+string.Join(",",e.AtList):target.HasValue?">"+target:"";
                return e.E+(kind==null?"":"("+kind+")")+location+to+(e.By.HasValue?"["+e.By+"]":"");
            }
            Assert.That(string.Join(" ",events.Select(Cue)),Is.EqualTo(expected),name);
            Assert.That(s.Game.Check(),Is.EqualTo(check),name);
            Assert.That(Session.Load(s.Save()).Save(),Is.EqualTo(s.Save()),name);
        }

        [Test]
        public void An_unanswered_spell_uses_the_selected_copy_in_the_original_hand()
        {
            var s=new Session("Fish","Kitchen",3);
            var hand=s.Game.Me.Hand;
            var copy=new Card{Id=++s.Game.Ids,Type="spell",Kind="draw"};
            hand.Add(copy);
            int count=hand.Count;
            var events=s.DisplayStep(new Move{A="play",Id=copy.Id});
            Assert.That(events.Select(e=>e.E),Is.EqualTo(new[]{"spell","draw","draw"}));
            var spell=events[0];
            Assert.That(spell.FromHandId,Is.EqualTo(copy.Id));
            Assert.That(spell.FromHandIndex,Is.EqualTo(count-1));
            Assert.That(spell.FromHandCount,Is.EqualTo(count));
            Assert.That(spell.FromZone,Is.Null);
            Assert.That(hand.Any(c=>c.Kind=="draw" && c.Id!=copy.Id),Is.True);
        }

        [TestCase(false,false)]
        [TestCase(true,false)]
        [TestCase(true,true)]
        public void A_pending_rival_field_spell_keeps_its_slot_until_the_answer(bool reload,bool stop)
        {
            var s=new Session("Trooper","Magician",1);
            s.DisplayStep(new Move{A="set",Id=26});
            s.DisplayStep(new Move{A="finish"});
            var hand=s.Game.Side[1].Hand.Select(c=>c.Id).ToList();
            var pending=s.DisplayStep(null);
            Assert.That(s.Game.Ask.When,Is.EqualTo("spell"));
            Assert.That(pending.Any(e=>e.E is "spell" or "snare" || e.FromHandId.HasValue),Is.False);
            int id=s.Game.Chain.Card.Id;
            int index=hand.IndexOf(id);
            Assert.That(index,Is.GreaterThanOrEqualTo(0));
            if(reload)s=Session.Load(s.Save());
            var answer=stop?new Move{A="answer",Z=0,Id=13}:new Move{A="answer"};
            var events=s.DisplayStep(answer);
            if(stop)
            {
                Assert.That(events.Select(e=>e.E),Is.EqualTo(new[]{"snare","drop","stopped"}));
                Assert.That(events.Last().Kind,Is.EqualTo("field"));
                Assert.That(events.Any(e=>e.FromHandId.HasValue),Is.False);
                Assert.That(s.Game.Side[1].Ground,Is.Null);
            }
            else
            {
                var spell=events.Single(e=>e.E=="spell");
                Assert.That(spell.Kind,Is.EqualTo("field"));
                Assert.That(spell.FromHandId,Is.EqualTo(id));
                Assert.That(spell.FromHandIndex,Is.EqualTo(index));
                Assert.That(spell.FromHandCount,Is.EqualTo(hand.Count));
                Assert.That(spell.FromZone,Is.Null);
                Assert.That(events.IndexOf(spell),Is.LessThan(events.FindIndex(e=>e.E=="land")));
                Assert.That(s.Game.Side[1].Ground.Id,Is.EqualTo(id));
            }
            Assert.That(Session.Load(s.Save()).Save(),Is.EqualTo(s.Save()));
        }

        [TestCase(false)]
        [TestCase(true)]
        public void A_counter_to_a_counter_finishes_before_the_original_spell(bool fromBack)
        {
            var s=new Session("Candy","Trooper",34);
            var d=s.Game;
            Card Spell(string kind)=>new Card{Id=++d.Ids,Type="spell",Kind=kind};
            d.Minds[1]=Mindset.Of((_,q)=>q.May.First());
            d.Foe.Back[0]=Spell("deny");
            d.Me.Back[0]=Spell("deny");
            var cast=Spell("hush");
            var payment=Spell("hush");
            d.Me.Hand.Add(payment);
            if(fromBack)d.Me.Back[3]=cast;
            else d.Me.Hand.Add(cast);
            int count=d.Me.Hand.Count;
            var opening=s.DisplayStep(new Move{A="play",Id=cast.Id});
            Assert.That(opening.Any(e=>e.E is "snare" or "spell"),Is.False);
            var events=s.DisplayStep(new Move{A="answer",Z=0,Id=payment.Id});
            Assert.That(events.Select(e=>e.E),Is.EqualTo(new[]{"snare","drop","stopped","spell","hush"}));
            Assert.That(events[1].Card.Id,Is.EqualTo(payment.Id));
            Assert.That(events[2].Kind,Is.EqualTo("deny"));
            var spell=events[3];
            Assert.That(spell.FromZone,Is.EqualTo(fromBack?3:(int?)null));
            Assert.That(spell.FromHandId,Is.EqualTo(fromBack?(int?)null:cast.Id));
            Assert.That(spell.FromHandIndex,Is.EqualTo(fromBack?(int?)null:count-1));
            Assert.That(spell.FromHandCount,Is.EqualTo(fromBack?(int?)null:count));
            Assert.That(d.Foe.Hushed,Is.True);
        }

        [TestCase(false)]
        [TestCase(true)]
        public void A_saved_Mirror_waits_for_the_last_answer(bool cancel)
        {
            var s=new Session("Hero","Fish",20);
            s.Step(new Move{A="set",Id=20});
            s.Step(new Move{A="finish"});
            for(int i=0;i<20 && !s.Human;i++)s.Step();
            s.Step(new Move{A="summon",Id=1,To=0});
            var opening=s.DisplayStep(new Move{A="attack",Z=0,T=2});
            Assert.That(opening.Any(e=>e.E=="snare" && e.Kind=="mirror"),Is.False);
            Assert.That(s.Game.Ask.When,Is.EqualTo("open"));
            s=Session.Load(s.Save());
            var answer=cancel?new Move{A="answer",Z=0,Id=11}:new Move{A="answer"};
            var resolved=s.DisplayStep(answer);
            if(cancel)
            {
                Assert.That(resolved.Any(e=>e.E=="snare" && e.Kind=="mirror"),Is.False);
                Assert.That(resolved.Count(e=>e.E=="stopped" && e.Kind=="mirror"),Is.EqualTo(1));
                Assert.That(resolved.Count(e=>e.E=="battle"),Is.EqualTo(1));
            }
            else
            {
                var trap=resolved.Single(e=>e.E=="snare" && e.Kind=="mirror");
                Assert.That(trap.Z,Is.Not.Null);
                Assert.That(trap.Target,Is.EqualTo(0));
                Assert.That(resolved.Single(e=>e.E=="destroy").Z,Is.EqualTo(trap.Target));
                Assert.That(resolved.Any(e=>e.E=="battle"),Is.False);
            }
            Assert.That(Session.Load(s.Save()).Save(),Is.EqualTo(s.Save()));
        }

        [Test]
        public void A_delayed_shot_hits_the_shield_in_the_marked_zone_even_if_the_ship_is_gone()
        {
            var s=new Session("Starship","Starship",2);
            var d=s.Game;
            var target=d.Me.Field[4]=new Card{Id=++d.Ids,Slug="dawnkeel",Pos="atk"};
            d.Me.Shield=true;
            d.Foe.Aims=new List<Aim>{new Aim{Id=target.Id,By=++d.Ids}};
            var events=s.DisplayStep(new Move{A="finish"});
            var shot=events.Single(e=>e.E=="shot");
            var shield=events.Single(e=>e.E=="style" && e.Kind=="sign");
            Assert.That(shot.Z,Is.Null);
            Assert.That(shot.T,Is.EqualTo(4));
            Assert.That(shield.P,Is.EqualTo(0));
            Assert.That(shield.Z,Is.EqualTo(shot.T));
            Assert.That(events.IndexOf(shield),Is.EqualTo(events.IndexOf(shot)+1));
            Assert.That(d.Side[0].Field[4],Is.SameAs(target));
        }

        [Test]
        public void Mirror_hits_the_shielded_attacker_before_the_attack_continues()
        {
            var s=new Session("Undead","Starship",2);
            s.Step(new Move{A="summon",Id=4,To=4});
            s.Step(new Move{A="set",Id=21});
            s.Step(new Move{A="finish"});
            for(int i=0;i<20 && !s.Human;i++)s.Step();
            s=Session.Load(s.Save());
            var choice=s.Answers().Single(o=>o.Move.Z==0);
            var pass=s.Answers().Last();
            Assert.That(pass.Detail,Is.EqualTo("Lose Taperling and 1900 LP"));
            Assert.That(choice.Detail,Is.EqualTo(pass.Detail));
            Assert.That(s.Incoming().detail,Does.Contain("lose Taperling and 1900 LP"));
            Assert.That(EffectText.ShieldedTrap("mirror"),Does.Contain("attacker is shielded")
                .And.Contain("attack continues").And.Contain("you spend Mirror"));
            Assert.That(EffectText.Spell(s,new Ev("snare",0){Kind="mirror"},null,"You"),
                Is.EqualTo("The attacker is shielded. The attack continues."));
            Assert.That(s.Game.Side[0].Life,Is.EqualTo(8000));
            var passed=Session.Load(s.Save());
            passed.Step(pass.Move);
            Assert.That(passed.Game.Side[0].Back[0].Kind,Is.EqualTo("mirror"));
            var events=s.DisplayStep(choice.Move);
            var trap=events.Single(e=>e.E=="snare" && e.Kind=="mirror");
            var shield=events.Single(e=>e.E=="style" && e.Kind=="sign");
            var attack=events.Single(e=>e.E=="battle");
            Assert.That(trap.Target,Is.EqualTo(2));
            Assert.That(shield.Z,Is.EqualTo(attack.Z));
            Assert.That(events.IndexOf(trap),Is.LessThan(events.IndexOf(shield)));
            Assert.That(events.IndexOf(shield),Is.LessThan(events.IndexOf(attack)));
            Assert.That(s.Game.Side[0].Grave.Any(c=>c.Kind=="mirror"),Is.True);
            foreach(var result in new[]{passed,s})
            {
                Assert.That(result.Game.Side[0].Field[4],Is.Null);
                Assert.That(result.Game.Side[0].Life,Is.EqualTo(6100));
                Assert.That(result.Game.Side[1].Shield,Is.True);
            }
            Assert.That(events.Any(e=>e.E=="destroy" && e.Why=="trap"),Is.False);
        }

        [Test]
        public void Dino_double_attack_restores_the_riders_loss_when_the_hatchling_falls()
        {
            var s=new Session("Dragon","Dino",22);
            var rider=s.Game.Me.Hand.First(c=>c.Slug=="dravenna");
            s.DisplayStep(s.Options(rider).First(o=>o.Move.A=="summon" && !o.Move.Hidden).Move);
            s.DisplayStep(new Move{A="finish"});
            var messages=new List<string>();
            var changes=new List<int>();
            for(int step=0;step<20 && !s.Human;step++)
            {
                var visible=s.Game.Side[1].Field.Select(c=>c?.Clone()).ToArray();
                var events=s.DisplayStep(null);
                for(int i=0;i<events.Count;i++)
                {
                    var e=events[i];
                    if(e.E=="spell" && EffectText.Spell(s,e,visible,"Dino") is string spell)messages.Add(spell);
                    if(i+1<events.Count && LogLine.Recovery(events,i,"You").text is string gain)messages.Add(gain);
                    if(e.E=="life" && e.P==0)changes.Add(e.By.Value);
                }
            }
            Assert.That(s.Game.Turn,Is.EqualTo(3));
            Assert.That(changes,Is.EqualTo(new[]{-500,500}));
            Assert.That(s.Game.Side[0].Life,Is.EqualTo(8000));
            Assert.That(messages,Is.EqualTo(new[]{
                "Dino field bonus   ·   +300 ATK and DEF.",
                "Tricerion can attack twice this turn.",
                "Warm Embers   ·   You recover 500 LP."
            }));
            Assert.That(Session.Load(s.Save()).Game.Check(),Is.EqualTo(s.Game.Check()));
        }

        [Test]
        public void Two_covered_Tricerions_give_one_400_point_change_and_both_sources()
        {
            var s=new Session("Dragon","Dino",22);
            var guard=s.Game.Side[1];
            guard.Back[4]=new Card{Id=++s.Game.Ids,Type="spell",Kind="pit"};
            foreach(int z in new[]{1,3})
                guard.Field[z]=new Card{Id=++s.Game.Ids,Slug="tricerion",Pos="atk"};
            int before=guard.Life;
            var events=s.DisplayStep(new Move{A="finish"});
            int first=events.FindIndex(e=>e.E=="effect" && e.Slug=="tricerion");
            Assert.That(first,Is.GreaterThanOrEqualTo(0));
            var batch=LogLine.Recovery(events,first,"Dino");
            Assert.That(batch.count,Is.EqualTo(2));
            Assert.That(batch.amount,Is.EqualTo(400));
            Assert.That(batch.text,Is.EqualTo("2 effects   ·   Dino recovers 400 LP."));
            Assert.That(guard.Life,Is.EqualTo(before+400));
            Assert.That(events.Count(e=>e.E=="life" && e.Src?.Slug=="tricerion"),Is.EqualTo(2));
        }

        [Test]
        public void A_recovery_caption_needs_the_same_source_and_side()
        {
            var effect=new Ev("effect",0,1){Slug="kindrake"};
            var heal=new Ev("life",0){By=500,Src=new Source{P=0,Slug=effect.Slug}};
            var pair=new[]{effect,heal};
            Assert.That(LogLine.Recovery(pair,0,"You").text,Is.EqualTo("Warm Embers   ·   You recover 500 LP."));
            heal.Src.P=1;
            Assert.That(LogLine.Recovery(pair,0,"You").count,Is.Zero);
            effect.P=heal.P=1;
            Assert.That(LogLine.Recovery(pair,0,"Rival").text,Does.Contain("Rival recovers 500 LP."));
            var opposite=new[]{effect,heal,new Ev("effect",0,1){Slug="kindrake"},
                new Ev("life",0){By=500,Src=new Source{P=0,Slug="kindrake"}}};
            Assert.That(LogLine.Recovery(opposite,0,"Rival").count,Is.EqualTo(1));
            heal.By=-500;
            Assert.That(LogLine.Recovery(pair,0,"Rival").count,Is.Zero);
            heal.By=500;
            heal.Src.Slug="different";
            Assert.That(LogLine.Recovery(pair,0,"Rival").count,Is.Zero);
        }

        [Test]
        public void Resolved_spells_name_the_owner_and_only_the_visible_recipient()
        {
            var source=new Session("Dragon","Dino",42);
            var spell=new Ev("spell",1){Kind="field"};
            var visible=new Card[Rule.Zones];
            Assert.That(EffectText.Spell(source,spell,visible,"Dino"),Is.EqualTo("Dino field bonus   ·   +300 ATK and DEF."));
            spell.Kind="sign";
            spell.Z=2;
            visible[2]=new Card{Slug="tricerion",Pos="atk"};
            Assert.That(EffectText.Spell(source,spell,visible,"Dino"),Is.EqualTo("Tricerion can attack twice this turn."));
            visible[2].Hidden=true;
            Assert.That(EffectText.Spell(source,spell,visible,"Dino"),Does.Not.Contain("Tricerion"));
            spell.Kind="equip";
            Assert.That(EffectText.Spell(source,spell,null,"Dino"),Is.EqualTo("A rival monster gains 700 ATK."));
            spell.Kind="burn";
            Assert.That(EffectText.Spell(source,spell,null,"Dino"),Is.EqualTo("You lose 800 LP."));
            spell.P=0;
            Assert.That(EffectText.Spell(source,spell,null,"You"),Is.EqualTo("Your rival loses 800 LP."));
            spell.E="stopped";
            Assert.That(EffectText.Spell(source,spell,null,"You"),Is.Null);
        }

        [Test]
        public void Prompts_describe_the_players_actual_risk_before_they_respond()
        {
            var source=new Session("Dragon","Starship",22);
            var game=source.Game;
            game.Player=1;
            game.Ask=new Ask{P=0,When="spell",Kind="burn"};
            Assert.That(source.Incoming().detail,Is.EqualTo("If unanswered   ·   You lose 800 LP."));
            game.Ask.When="attack";
            game.Me.Shield=true;
            var trap=new Card{Type="spell",Kind="mirror"};
            Assert.That(source.ResponseDetail(trap),Is.EqualTo("Attack continues"));
            game.Ask.When="summon";
            trap.Kind="pit";
            Assert.That(source.ResponseDetail(trap),Is.EqualTo("Monster stays in play"));
            Assert.That(EffectText.ShieldedTrap("pit"),Does.Contain("summoned monster is shielded"));
            game.Me.Shield=false;
            Assert.That(source.ResponseDetail(trap),Is.EqualTo("Destroy summon"));
        }

        [Test]
        public void Opening_a_set_card_uses_its_response_effect_and_keeps_the_rear_slot_private()
        {
            var source=new Session("Dragon","Tech",23);
            var hand=new Ev("spell",1){Kind="hush"};
            var reply=new Ev("snare",1,3){Kind="hush"};
            Assert.That(EffectText.Spell(source,hand,null,"Tech"),Is.EqualTo("You cannot attack next turn."));
            Assert.That(EffectText.Spell(source,reply,null,"Tech"),Is.EqualTo("You cannot attack again this turn."));
            reply.Kind="equip";
            var visible=new Card[Rule.Zones];
            visible[3]=new Card{Slug="tricerion",Pos="atk"};
            Assert.That(EffectText.Spell(source,reply,visible,"Tech"),Does.Not.Contain("Tricerion"));
            reply.Kind="hush";
            reply.P=0;
            Assert.That(EffectText.Spell(source,reply,null,"You"),Is.EqualTo("Your rival cannot attack again this turn."));
        }

        [Test]
        public void An_equipped_defender_has_a_public_value_before_the_battle_result()
        {
            var s=new Session("Dragon","Dino",22);
            var d=s.Game;
            d.Player=1;
            d.Turn=4;
            d.Me.Field[2]=new Card{Id=++d.Ids,Slug="regnath",Pos="atk"};
            d.Foe.Field[0]=new Card{Id=++d.Ids,Slug="kindrake",Pos="atk"};
            d.Foe.Back[3]=new Card{Id=++d.Ids,Type="spell",Kind="equip"};
            int attack=d.Atk(0,d.Foe.Field[0])+Book.Spells["equip"].N;
            d.Attack(2,0);
            var events=s.DisplayStep(new Move{A="answer",Z=3});
            var blade=events.Single(e=>e.E=="snare");
            Assert.That(blade.Z,Is.EqualTo(3));
            Assert.That(blade.Target,Is.EqualTo(0));
            Assert.That(blade.Against,Is.EqualTo(attack));
            Assert.That(d.Foe.Field[0],Is.Null);
            Assert.That(EffectText.Spell(s,blade,d.Foe.Field,"You"),Is.EqualTo("Kindrake gains 700 ATK."));
        }

        [Test]
        public void Blade_names_the_form_it_equipped_even_after_the_hero_returns()
        {
            var s=new Session("Hero","Dino",22);
            var d=s.Game;
            d.Player=1;
            d.Turn=4;
            d.Me.Field[2]=new Card{Id=++d.Ids,Slug="regnath",Pos="atk"};
            d.Foe.Field[0]=new Card{Id=++d.Ids,Slug="galerin",Pos="atk",
                Under=new Card{Id=++d.Ids,Type="monster",Slug="masquerin"}};
            d.Foe.Back[3]=new Card{Id=++d.Ids,Type="spell",Kind="equip"};
            var visible=d.Foe.Field.Select(c=>c?.Clone()).ToArray();
            d.Attack(2,0);
            var blade=s.DisplayStep(new Move{A="answer",Z=3}).Single(e=>e.E=="snare");
            Assert.That(d.Foe.Field[0].Slug,Is.EqualTo("masquerin"));
            Assert.That(d.Foe.Field[0].Plus,Is.Zero);
            Assert.That(EffectText.Spell(s,blade,visible,"You"),Is.EqualTo("Galerin gains 700 ATK."));
            Assert.That(EffectText.Spell(s,blade,d.Foe.Field,"You"),Is.EqualTo("Galerin gains 700 ATK."));
        }

        [TestCase(0,0)]
        [TestCase(1,0)]
        [TestCase(2,1)]
        public void Sacred_Spring_reports_the_actual_draw_before_and_after_a_response(int left,int drawn)
        {
            var s=new Session("Hero","Starship",12);
            var d=s.Game;
            d.Player=1;
            d.Me.Deck=d.Me.Deck.Take(left).ToList();
            var spring=new Card{Id=++d.Ids,Type="spell",Kind="mend"};
            d.Me.Hand.Add(spring);
            d.Foe.Back[3]=new Card{Id=++d.Ids,Type="spell",Kind="deny"};
            d.Play(spring.Id);
            string detail="Your rival recovers 1000 LP"+(drawn==1?" and draws a card.":". No card drawn.");
            Assert.That(s.Incoming().detail,Is.EqualTo("If unanswered   ·   "+detail));
            var events=s.DisplayStep(new Move{A="answer"});
            Assert.That(events.Count(e=>e.E=="draw"),Is.EqualTo(drawn));
            Assert.That(d.Me.Deck.Count,Is.EqualTo(left-drawn));
            var spell=events.Single(e=>e.E=="spell");
            Assert.That(EffectText.Spell(s,spell,d.Me.Field,"Starship"),Is.EqualTo(detail));
        }

        [TestCase(0,"your dragon","your normal summon.")]
        [TestCase(1,"a rival dragon","their normal summon.")]
        public void Wyrmblood_waives_tribute_and_keeps_the_summon_limit(int seat,string dragon,string limit)
        {
            var s=new Session("Dragon","Dragon",22);
            var cast=new Ev("spell",seat){Kind="way"};
            var text=EffectText.Spell(s,cast,null,seat==0?"You":"Rival");
            Assert.That(text,Does.Contain("rider face up").And.Contain(dragon+" needs no tribute").And.EndWith(limit));
            cast.E="stopped";
            Assert.That(EffectText.Spell(s,cast,null,"Rival"),Is.Null);
        }

        [TestCase("clubossus",1,1,false,"You lose a back-row card.")]
        [TestCase("clubossus",0,2,true,"Your rival loses 2 back-row cards and their field spell.")]
        [TestCase("clubossus",1,5,true,"You lose 5 back-row cards.")]
        [TestCase("aurorin",1,0,true,"You lose your field spell.")]
        [TestCase("aurorin",0,1,true,"Your rival loses a back-row card and their field spell.")]
        [TestCase("quadrixel",1,2,true,"Line Clear   ·   You lose a back-row card.")]
        [TestCase("tintamar",0,0,true,"Bellows   ·   Your rival loses their field spell.")]
        [TestCase("solenake",1,1,false,"Short Circuit   ·   You lose a back-row card.")]
        [TestCase("slicerath",0,1,false,"Last Slice   ·   Your rival loses a back-row card.")]
        public void Row_effects_report_only_the_cards_destroyed(string slug,int seat,int back,bool field,string detail)
        {
            string family=Book.Monsters.First(m=>m.Slug==slug && !m.Old).Deck;
            var s=new Session(family,family,22);
            var d=s.Game;
            var owner=d.Side[seat];
            var victim=d.Side[1-seat];
            Card Spell(string kind)=>new Card{Id=++d.Ids,Type="spell",Kind=kind};
            var unit=owner.Field[0]=new Card{Id=++d.Ids,Slug=slug,Pos="atk"};
            owner.Field[1]=new Card{Id=++d.Ids,Slug=slug,Pos="atk"};
            owner.Back[0]=Spell("mirror");
            owner.Hand.Clear();
            for(int i=0;i<back;i++)victim.Back[i]=Spell("pit");
            if(field)victim.Ground=Spell("field");
            var events=d.Fire(d.Fx(unit).When,seat,unit,0);
            var trigger=events.Single(e=>e.E=="effect");
            var cleared=events.Single(e=>e.E=="gale");
            Assert.That(EffectText.Triggered(s,trigger,cleared),Is.EqualTo(detail));
            Assert.That(victim.Ground!=null,Is.EqualTo(field && back>=d.Fx(unit).N));
        }

        [Test]
        public void Clubossus_reports_the_same_losses_after_reload()
        {
            var s=Practice.Open("Kitchen");
            int id=s.Game.Me.Extra.Single(c=>c.Slug=="clubossus").Id;
            var move=s.Options(Practice.Starter(s)).Single(o=>o.Move.As==id).Move;
            var events=s.DisplayStep(move);
            var trigger=events.Single(e=>e.E=="effect" && e.Slug=="clubossus");
            var cleared=events.Single(e=>e.E=="gale");
            string live=EffectText.Triggered(s,trigger,cleared);
            string restored=null;
            var replay=Session.Load(s.Save(),(source,who,back,e)=>{
                if(e.E!="effect" || e.Slug!="clubossus" || e.P!=0)return;
                Assert.That(e.N,Is.EqualTo(cleared.N));
                Assert.That(e.Ground,Is.EqualTo(cleared.Ground));
                restored=EffectText.Triggered(source,e);
            });
            Assert.That(live,Does.StartWith("Your rival loses "));
            Assert.That(restored,Is.EqualTo(live));
            Assert.That(replay.Save(),Is.EqualTo(s.Save()));
        }

        [Test]
        public void Row_text_never_claims_a_clear_from_an_unrelated_event()
        {
            var s=new Session("Dragon","Kitchen",22);
            var effect=new Ev("effect",1){Slug="clubossus"};
            var other=new Ev("gale",1){N=5,Ground=true};
            Assert.That(EffectText.Triggered(s,effect,other),Is.EqualTo("Targets your back row or field spell."));
            effect.P=0;
            Assert.That(EffectText.Triggered(s,effect),Is.EqualTo("Targets your rival’s back row or field spell."));
            effect.E="stopped";
            Assert.That(EffectText.Triggered(s,effect,other),Is.Null);
        }

        [Test]
        public void A_countered_Cook_never_announces_a_row_clear()
        {
            var s=Practice.Open("Kitchen");
            var d=s.Game;
            d.Foe.Back[4]=new Card{Id=++d.Ids,Type="spell",Kind="deny"};
            d.Foe.Hand.Add(new Card{Id=++d.Ids,Type="spell",Kind="draw"});
            d.Minds[1]=Mindset.Of((_,q)=>q.May.First());
            int id=d.Me.Extra.Single(c=>c.Slug=="clubossus").Id;
            var events=s.DisplayStep(s.Options(Practice.Starter(s)).Single(o=>o.Move.As==id).Move);
            Assert.That(events.Any(e=>e.E=="stopped" && e.Kind=="make"),Is.True);
            Assert.That(events.Any(e=>e.E=="gale" || e.Slug=="clubossus"),Is.False);
        }

        [TestCase(false,"Your face-up monsters lose 200 ATK.")]
        [TestCase(true,"Your rival’s face-up monsters lose 200 ATK.")]
        public void Black_Feather_names_the_affected_side_in_play_and_in_the_log(bool mine,string detail)
        {
            var s=mine?new Session("Shadow","Dragon",13):new Session("Dragon","Shadow",13);
            var d=s.Game;
            d.Turn=3;
            var caster=mine?d.Me:d.Foe;
            var target=mine?d.Foe:d.Me;
            caster.Field[0]=new Card{Id=++d.Ids,Slug="kurohane",Pos="def",Hidden=true};
            target.Field[2]=new Card{Id=++d.Ids,Slug="rimelda",Pos="atk"};
            var events=s.DisplayStep(mine?new Move{A="turn",Z=0}:new Move{A="attack",Z=2,T=0});
            var effect=events.Single(e=>e.E=="effect");
            var change=events.Single(e=>e.E=="boost");
            Assert.That(target.Field[2].Plus,Is.EqualTo(-200));
            Assert.That(EffectText.Triggered(s,effect,change),Is.EqualTo(detail));
            Assert.That(EffectText.Triggered(s,effect),Is.EqualTo(detail));
        }

        [Test]
        public void Two_forced_attacks_explain_the_target_on_each_cast()
        {
            var s=new Session("Dragon","Puppet",123);
            var d=s.Game;
            d.Side[0].Field[0]=new Card{Id=++d.Ids,Slug="kindrake",Pos="def",Token=true};
            d.Side[0].Field[2]=new Card{Id=++d.Ids,Slug="dravenna",Pos="atk"};
            d.Side[0].Field[3]=new Card{Id=++d.Ids,Slug="glacendra",Hidden=true,Pos="def"};
            var first=d.Feud(0,0).First();
            var second=d.Feud(0,2).First();
            Assert.That(EffectText.ForcedAttack(s,first),Is.EqualTo("Kindrake is forced to attack Dravenna."));
            Assert.That(EffectText.ForcedAttack(s,second),Is.EqualTo("Dravenna is forced to attack you."));
            Assert.That(EffectText.ForcedAttack(s,second,past:true),Is.EqualTo("Dravenna was forced to attack you."));
            Assert.That(d.Side[0].Field[3].Hidden,Is.True);
        }

        [Test]
        public void Each_signature_has_a_short_caption_for_each_seat()
        {
            var decks=Book.Data.Texts("walk");
            Assert.That(decks.Count,Is.EqualTo(23));
            foreach(string deck in decks)
            {
                var source=new Session(deck,deck,26);
                var before=source.Game.Check();
                foreach(int p in new[]{0,1})
                {
                    var spell=new Ev("spell",p){Kind="sign"};
                    string line=EffectText.Spell(source,spell,null,p==0?"You":"Rival");
                    Assert.That(line,Is.Not.Null.And.Not.Empty,deck);
                    Assert.That(line.Length,Is.LessThanOrEqualTo(90),deck);
                }
                Assert.That(source.Game.Check(),Is.EqualTo(before));
            }
        }

        [Test]
        public void A_face_down_bird_leaves_without_giving_away_its_name()
        {
            var s=new Session("Dragon","Bird",29);
            var game=s.Game;
            game.Player=1;
            game.Me.Field[1]=new Card{Id=++game.Ids,Slug="corvantis",Hidden=true,Pos="def"};
            game.Me.Field[2]=new Card{Id=++game.Ids,Slug="vigilette",Pos="atk"};
            var events=game.TakeOff(game.Me.Extra.First(),new List<Payer>{new(1,null),new(2,null)});
            var covered=events.First(e=>e.E=="soar");
            string safe=LogLine.Flight(s,covered,true);
            Assert.That(safe,Is.EqualTo("A face-down rival bird took flight."));
            covered.Slug=null;
            covered.Hidden=true;
            Assert.That(LogLine.Flight(s,covered,false),Is.EqualTo(safe));
            Assert.That(LogLine.Flight(s,events.Last(e=>e.E=="soar"),false),Does.Contain("Vigilette"));
        }

        [Test]
        public void A_called_token_does_not_go_to_the_hand_or_graveyard()
        {
            var s=new Session("Dragon","Fish",22);
            var game=s.Game;
            var origin=game.Servant(0).Single();
            string introduction=EffectText.Triggered(s,new Ev("effect",0){Slug="dravenna"},origin);
            Assert.That(introduction,Does.Contain("(token)"));
            Assert.That(game.Side[0].Field[origin.Z.Value].Pos,Is.EqualTo("def"));
            Assert.That(introduction,Does.EndWith("in defense."));
            int cards=game.Side[0].Hand.Count,grave=game.Side[0].Grave.Count;
            var raised=game.Bounce(0,origin.Z.Value);
            string explanation=EffectText.Triggered(s,new Ev("effect",1){Slug="rhincora"},raised);
            Assert.That(explanation,Does.Contain("token leaves play"));
            Assert.That(game.Side[0].Field[origin.Z.Value],Is.Null);
            Assert.That(game.Side[0].Hand.Count,Is.EqualTo(cards));
            Assert.That(game.Side[0].Grave.Count,Is.EqualTo(grave));
        }

        [Test]
        public void Triggered_damage_names_the_affected_side_without_predicting_a_later_hit()
        {
            var source=new Session("Dragon","Dino",25);
            var trigger=new Ev("effect",1,2){Slug="stegorin"};
            var loss=new Ev("life",0){By=-200,Src=new Source{P=1,Slug="stegorin"}};
            Assert.That(EffectText.Triggered(source,trigger,loss),Is.EqualTo("You lose 200 LP."));
            loss.P=1;
            Assert.That(EffectText.Triggered(source,trigger,loss),Is.Null);
            loss.P=0;
            loss.Blow=true;
            Assert.That(EffectText.Triggered(source,trigger,loss),Is.Null);
            var flip=new Ev("summon",1,1){Hidden=true,Slug="kindrake"};
            Assert.That(EffectText.Triggered(source,trigger,flip),Is.Null);
        }
    }
}
