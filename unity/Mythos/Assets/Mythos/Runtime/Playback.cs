using System;
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using Mythos.Rules;
using UnityEngine;

namespace Mythos
{
    public sealed partial class MythosGame
    {
        // The rules resolve atomically. Present the old hand, casualties and totals until the
        // corresponding action reaches the table, even when an entire chain has already resolved.
        sealed class View
        {
            public readonly Card[] Field=new Card[Rule.Zones];
            public readonly int[] Attack=new int[Rule.Zones], Defense=new int[Rule.Zones];
            public readonly List<Card> Hand;
            public readonly Card[] Back;
            public readonly Dictionary<int,int> Carried;
            public SideStatus Status;
            public int Deck, Grave, Flying=-1;
            public int[] Previous;
            public readonly List<(int id,Rect rect,float angle)> Paid=new();
            public readonly Dictionary<int,Rect> Offered=new();
            public readonly HashSet<int> Committed=new();
            public int Leaving=-1;
            public float LeftAt;
            public float Changed;

            public View(Duel d,int p)
            {
                var side=d.Side[p];
                Status=new SideStatus(side);
                Deck=side.Deck.Count;
                Grave=side.Grave.Count;
                Hand=new List<Card>(side.Hand);
                Back=side.Back.Append(side.Ground).ToArray();
                for(int z=0;z<Rule.Zones;z++)Read(d,p,z,side.Field[z]);
                if(side.Style=="Fish")
                {
                    Carried=new Dictionary<int,int>();
                    for(int z=0;z<Rule.Zones;z++)
                        if(side.Field[z]?.Parts is { } parts)
                            foreach(var part in parts)Carried[part.Id]=z;
                }
            }

            public void Read(Duel d,int p,int z,Card card)
            {
                Field[z]=card?.Clone();
                if(card==null || (p==1 && card.Hidden))return;
                Attack[z]=d.Atk(p,card);
                Defense[z]=d.Def(p,card);
            }

            public void Reflow(float delay=0)
            {
                if(Previous==null || Time.time>=Changed)Previous=Hand.Select(c=>c.Id).ToArray();
                Changed=Time.time+delay;
            }
        }
        View[] shown;
        int? held;
        int? inspectNext;
        float fanStart,answerAt=-1;

        // The top of each print is the resting hit area. The chosen card rises
        // until the bottom edge clears the screen, independent of the fan size.
        const float VisibleHand=.56f;
        float HandRaise(Rect box) => extra ? 14 : Mathf.Max(0,box.yMax-h+12);
        float SelectedLift(Rect box)
        {
            float t=Mathf.Clamp01((Time.unscaledTime-selectedAt)/.158f);
            return HandRaise(box)*(1-(1-t)*(1-t)*(1-t));
        }

        // Shared geometry for hand rendering, card travel and reflow.
        (Rect box,float angle) HandSlot(int p,int count,int index,bool previewCost=false)
        {
            if(p==1)
            {
                float pitch=Mathf.Min(34,(w-528)/Mathf.Max(1,count));
                // Ease the backs out of the way of the defender's final pose.
                float backTop=-23-23*(1-board.CombatLabel);
                return (new Rect(w*.5f+(index-count*.5f)*pitch-5,backTop,47,69),0);
            }
            float span=w-543;
            float size=Mathf.Clamp(span/(count*.875f+.46f),89,115);
            float spacing=Mathf.Min(size*.875f,(span-size*1.23f)/Mathf.Max(1,count-1));
            float end=(count-1)*.5f, offset=index-end;
            float curve=Mathf.Min(7,end*end*.65f);
            float y=h-(extra && !previewCost?size*1.458f+22:Mathf.Max(68,size*1.458f*VisibleHand))
                -curve+Mathf.Min(7,offset*offset*.65f);
            return (new Rect(w*.5f+offset*spacing-size*.5f,y,size,size*1.458f),Mathf.Clamp(offset*2,-6,6));
        }

        (Rect box,float angle) HandPlace(int p,List<Card> hand,int index)
        {
            var end=HandSlot(p,hand.Count,index);
            if(shown?[p].Offered.TryGetValue(hand[index].Id,out var origin)==true)return (origin,0);
            // Response panels displace both hands. Restore them from the
            // same screen edges as the panels clear, including on a pass.
            float sinceAnswer=Time.unscaledTime-answerAt;
            if(sinceAnswer<.20f)
                end.box.y=Mathf.Lerp(p==0?h+12:-end.box.height-6,end.box.y,Motion.Ease(sinceAnswer,0,.20f));
            // Stagger the first paint of each face and cutout. Use the same moving slot
            // for drawing, hit testing and taking a card before the fan has settled.
            float sinceDeal=Time.unscaledTime-fanStart;
            if(p==0 && !extra && sinceDeal<.76f)
            {
                float delay=.025f+.039f*Mathf.Min(index,9);
                end.box.y=Mathf.Lerp(h+72,end.box.y,Motion.Ease(sinceDeal,delay,delay+.36f));
            }
            var view=shown?[p];
            if(view?.Previous==null || Time.time-view.Changed>=.44f)return end;
            int old=Array.IndexOf(view.Previous,hand[index].Id);
            if(old<0)return end;
            var start=HandSlot(p,view.Previous.Length,old);
            float f=Motion.Ease(Time.time-view.Changed,0,.44f);
            return (new Rect(Vector2.Lerp(start.box.position,end.box.position,f),Vector2.Lerp(start.box.size,end.box.size,f)),
                Mathf.Lerp(start.angle,end.angle,f));
        }

        Board.CardPose Front(Rect rect,float tilt=0,float raise=0)
        {
            var center=new Vector2(rect.center.x,rect.yMax);
            Vector2 offset=Quaternion.Euler(0,0,tilt)*new Vector3(0,-rect.height*.5f-raise,0);
            center+=offset;
            return board.ScreenCard(new Vector2(area.x+center.x*unit,area.yMax-center.y*unit),rect.width*unit,rect.height*unit,tilt);
        }

        Board.CardPose Take(int p,int i)
        {
            var view=shown[p];
            var slot=HandPlace(p,view.Hand,i);
            bool raised=p==0 && held==view.Hand[i].Id;
            view.Reflow(p==0?.14f:.11f);
            view.Hand.RemoveAt(i);
            if(raised && heldZone is int zone){heldZone=null;return Front(DropPrint(zone));}
            return Front(slot.box,slot.angle,raised && !view.Offered.ContainsKey(held.Value)?SelectedLift(slot.box):0);
        }

        int Spent(int p,Card card)
        {
            var hand=shown[p].Hand;
            int index=hand.FindIndex(c=>c.Id==card.Id);
            if(index>=0)return index;
            return hand.FindIndex(c=>c.Slug==card.Slug && c.Kind==card.Kind && D.Side[p].Hand.All(remains=>remains.Id!=c.Id));
        }

        float comebackUntil;
        bool drawing;
        IEnumerator Deal(Ev e,int p)
        {
            var view=shown[p];
            int returnedFrom=e.FromZone??-1;
            var card=e.Card;
            if(card==null || view.Hand.Any(c=>c.Id==card.Id))yield break;
            view.Reflow();
            view.Hand.Add(card);
            view.Flying=card.Id;
            drawing=returnedFrom<0;
            if(e.Help)comebackUntil=Time.time+1.55f;
            if(returnedFrom<0)view.Deck=Math.Max(D.Side[p].Deck.Count,view.Deck-1);
            var to=HandSlot(p,view.Hand.Count,view.Hand.Count-1);
            Sound(returnedFrom<0?"draw":"card_pick");
            var source=returnedFrom<0?board.DeckTop(p):board.Slot(p,returnedFrom);
            if(returnedFrom<0)board.SetPile(p,0,view.Deck);
            yield return board.Travel(card,p,source,Front(to.box,to.angle),returnedFrom<0 || p==1,p==1,.46f);
            view.Flying=-1;
            drawing=false;
        }

        IEnumerator Enter(Ev e,int p,Card[] paid,bool callsToken)
        {
            int z=e.Z.Value;
            var side=D.Side[p];
            var card=side.Field[z];
            if(card==null || card.Slug!=e.Slug)
                card=new Card{Slug=e.Slug,Id=-100-p*Rule.Zones-z,Hidden=e.Hidden,Token=e.Token,
                    Pos=e.Pos??(e.Hidden || e.Token?"def":"atk")};
            // Rules may already have put the summoned card face down in a later reaction.
            if(card.Hidden!=e.Hidden)
            {
                card=card.Clone();
                card.Hidden=e.Hidden;
                card.Pos=e.Pos??(e.Hidden?"def":"atk");
            }
            if(e.Form!=null && shown[p].Field[z] is Card old)
            {
                // A form change mutates the old field card in place. Its previous
                // identity is still visible to the player at the start of this event.
                paid=new[]{p==1 && old.Hidden?new Card{Id=old.Id,Hidden=true}:old};
                shown[p].Field[z]=null;
                // The set tile remains in its lane until the seal takes it in Arrival.
                if(!old.Hidden)yield return board.Leave(new Ev("destroy",p,z){Slug=old.Slug,Why="return"});
            }
            bool great=e.Fuse || e.Form!=null;
            if(!e.Hidden)board.Pieces.Prepare("monsters/"+e.Slug);
            var to=board.Slot(p,z,sideways:card.Pos=="def");
            if(great && !e.Hidden)
            {
                Sound(Method(match.Decks[p])[0] switch {
                    'S'=>"sync_call", 'X'=>"stack_call", 'R'=>"ritual_call", _=>"fuse"
                });
                yield return Arrival(e,paid);
                yield return board.Travel(card,p,Front(Portrait),to,false,false,.43f,true,land:Sound);
            }
            else if(!e.Token && e.E!="alight")
            {
                int index=e.From is null or "hand"?Spent(p,card):-1;
                bool fromGrave=e.From is "land" or "grave";
                var from=index>=0?Take(p,index):fromGrave?Board.Yard(p):board.DeckTop(p);
                if(e.From is "form" or "belly")
                {
                    int at=e.From=="belly" && shown[p].Carried!=null &&
                        shown[p].Carried.TryGetValue(card.Id,out int host)?host:z;
                    var pose=board.Slot(p,at);
                    from=new Board.CardPose(pose.Point+Vector3.up*.82f,pose.Scale*.64f,pose.Rotation);
                }
                if(fromGrave)shown[p].Grave=Math.Max(0,shown[p].Grave-1);
                else if(e.From=="deck")
                {
                    shown[p].Deck=Math.Max(0,shown[p].Deck-1);
                    board.SetPile(p,0,shown[p].Deck);
                }
                Sound("draw");
                bool back=e.Hidden || e.From=="deck" || p==1 && (e.From is "hand" or null);
                yield return board.Travel(card,p,from,to,back,e.Hidden,Motion.PlaceCard,true,land:Sound);
            }
            shown[p].Read(D,p,z,card);
            yield return board.LandMonster(p,z,card,true,Sound,callsToken);
        }

        IEnumerator BackRow(Ev e,int p)
        {
            int z=e.Z.Value;
            var card=D.Side[p].Back[z] ?? shown[p].Hand.Find(c=>c.Kind!=null && D.Side[p].Hand.All(t=>t.Id!=c.Id));
            if(card==null)yield break;
            int i=Spent(p,card);
            if(i<0)yield break;
            Sound("draw");
            yield return board.Travel(card,p,Take(p,i),board.Slot(p,z,true),p==1,true,Motion.PlaceCard,land:Sound);
            board.LandSpell(p,z,card);
        }

        IEnumerator Cast(Ev e,int p,bool defer,int? revived)
        {
            int? rear=e.E=="snare"?e.Z:e.FromZone;
            var view=shown[p];
            var side=D.Side[p];
            var card=rear.HasValue?view.Back[rear.Value]:null;
            card??=new Card{Type="spell",Kind=e.Kind,Id=e.FromHandId??-1};
            int i=rear.HasValue?-1:e.FromHandId is int id?view.Hand.FindIndex(c=>c.Id==id):Spent(p,card);
            bool field=e.Kind=="field";
            int stay=field?Rule.Zones:Array.FindIndex(side.Back,c=>c!=null && c.Up && c.Kind==e.Kind &&
                !view.Back.Any(b=>b!=null && b.Up && b.Id==c.Id));
            var to=field?board.FieldSlot(p):stay>=0?board.Slot(p,stay,true):
                new Board.CardPose(new Vector3(0,.92f,0),new Vector3(2.14f,3.12f,1),Quaternion.Euler(58,0,0));
            if(rear.HasValue)board.Lift(p,rear.Value,true);
            var from=rear.HasValue?board.Slot(p,rear.Value,true):i>=0?Take(p,i):board.DeckTop(p);
            bool replayed=false;
            if(i<0 && !rear.HasValue && e.FromHandIndex is int index && e.FromHandCount is int count)
            {
                // A response can outlive its original turn of the hand or a reload.
                var slot=HandSlot(p,count,index);
                from=Front(slot.box,slot.angle);
                replayed=true;
            }
            // A rear-row card must clear the caption before the effect begins.
            float flight=stay>=0?.49f:.58f;
            board.WarmSpell(p,e.Kind,flight);
            if(rear.HasValue) {
                effectStart=Time.time+flight;
                effectUntil=effectStart+2.1f;
            }
            if(rear.HasValue || i>=0 || replayed)
            {
                Sound(rear.HasValue?"turn":"draw");
                yield return board.Travel(card,p,from,to,p==1 || rear.HasValue,false,flight,consume:stay<0);
            }
            if(stay>=0)
            {
                var landed=field?side.Ground:side.Back[stay];
                board.LandSpell(p,stay,landed);
                view.Back[stay]=landed;
            }
            if(defer)yield break;
            Sound(e.E=="snare"?"trap":"spell");
            int? lane=e.Kind=="revive"?revived:e.E=="snare"?e.Target:e.Z;
            void Apply()
            {
                if(e.E=="snare" && e.Kind=="equip")
                {
                    if(e.Target is int slot && e.Against is int attack)view.Attack[slot]=attack;
                    return;
                }
                if(!field && e.Kind!="equip" && !(e.Kind=="sign" && side.Style=="Dino"))return;
                for(int z=0;z<Rule.Zones;z++)
                    if(view.Field[z] is Card seen && !seen.Hidden && side.Field[z] is Card now &&
                        now.Id==seen.Id && !now.Hidden && now.Slug==seen.Slug)
                        view.Read(D,p,z,now);
            }
            if(field || e.Kind=="way")
            {
                int visible=0;
                for(int z=0;z<Rule.Zones;z++)if(view.Field[z] is {Hidden:false})visible|=1<<z;
                var origin=field?Board.GroundSlot(p):Board.Spot(p,Mathf.Max(0,stay),true);
                board.StartCoroutine(board.EnchantField(p,origin,visible,field));
            }
            if(e.Kind=="sign")
            {
                if(lane is int chosen)board.Inspire(p,chosen,true);
                else if(side.Style=="Starship")
                {
                    for(int z=0;z<Rule.Zones;z++)
                        if(view.Field[z] is {Hidden:false})board.StartCoroutine(board.ShieldHit(p,z));
                }
                else if(side.Style=="Clockwork")board.StartCoroutine(board.Toll(p));
            }
            yield return board.Spell(e,lane,Apply);
        }

        IEnumerator Clash(List<Ev> events,int i,int before)
        {
            var e=events[i];
            int p=e.P.Value, other=e.E=="feud"?p:1-p;
            // A flip ability has its own position event before combat.
            if(e.Flipped && e.Target is int q && shown[other].Field[q]?.Hidden==true)
            {
                void FaceUp()
                {
                    Uncover(other,q);
                    RevealCaption(e);
                }
                Sound("turn");
                yield return board.Reveal(other,q,FaceUp);
            }
            Record(e,before,shown[0].Back);
            var results=events.Skip(i+1).TakeWhile(next=>next.E is not ("battle" or "feud" or "summon" or "rise" or "turn")).ToArray();
            var hit=results.FirstOrDefault(x=>x.E=="life" && (x.Blow || e.E=="feud"));
            bool Fell(int who,int? z)=>z.HasValue && results.Any(x=>x.E=="destroy" && x.Z==z && x.P==who &&
                (x.Why=="battle" || e.E=="feud" && x.Why=="spell"));
            bool lost=Fell(p,e.Z),down=Fell(other,e.Target);
            var cue=DuelAudio.Strike(D.Facts(e.Slug),e.Target.HasValue && !lost && !down);
            // Read the same public matchup as the attacker draws back and as the hit lands.
            bool compared=false;
            void Compare(float seconds)
            {
                if(e.E!="battle" || e.Flipped || e.Foe==null || e.Target is not int lane ||
                    shown[other].Field[lane]?.Hidden!=false)return;
                if(!compared && (Time.time<revealUntil || Time.time<effectUntil || effects.Count>0))return;
                revealLine=RevealedStats(e);
                revealUntil=Time.time+seconds;
                compared=true;
            }
            Compare(2.35f);
            yield return board.Battle(e,point=>{
                Sound(cue.impact);
                if(cue.fire && down)Sound("fire");
                if(hit!=null)
                {
                    // A loss on the rebound travels back from the attacker's own lane.
                    LifeChange(hit,hit.P==p && e.Z is int launch ? Board.Spot(p,launch) : point);
                    Compare(Travel+CountTime);
                }
                else if(down && e.E=="battle" && e.Pos=="def")
                {
                    revealLine=Short(D.Facts(e.Foe).Name)+" fell in defense  ·  0 battle damage";
                    revealUntil=Time.time+2.72f;
                }
                if(down)shown[other].Field[e.Target.Value]=null;
                if(lost)shown[p].Field[e.Z.Value]=null;
            },lost,down,()=>Sound(cue.launch),()=>Sound("scatter"),()=>Sound(cue.windup));
        }

        void Uncover(int p,int z)
        {
            var old=shown[p].Field[z];
            if(old==null)return;
            old.Hidden=false;
            var after=D.Side[p].Field[z];
            shown[p].Read(D,p,z,after?.Id==old.Id && after.Slug==old.Slug && !after.Hidden?after:old);
        }

        Ev pendingTrap;
        IEnumerator RemoveFromField(Ev e,int seat,View view,bool swallowed=false)
        {
            var recalled=e.Why=="return" && !e.Token && e.Z is int from?view.Field[from]:null;
            yield return board.Leave(e,swallowed,recalled);
            if(e.Why=="return" && !e.Token && e.Z is int zone && view.Field[zone] is Card original)
            {
                var side=D.Side[seat];
                // Some aces return to their own pile. An unseen rival card
                // must show its back through the whole trip.
                if(side.Extra.Exists(c=>c.Id==original.Id))
                {
                    yield return board.Travel(original,seat,board.Slot(seat,zone),board.DeckTop(seat,true),
                        seat==1,seat==1,.46f);
                    board.RefreshExtra(seat);
                }
                else if(side.Deck.Exists(c=>c.Id==original.Id))
                {
                    yield return board.Travel(original,seat,board.Slot(seat,zone),board.DeckTop(seat),
                        seat==1,true,.46f);
                    board.SetPile(seat,0,++view.Deck);
                }
                else
                {
                    foreach(var c in side.Hand.Where(c=>c.Id==original.Id || c.Id==e.Under))
                        yield return Deal(new Ev("draw",seat){FromZone=zone,Card=c},seat);
                }
            }
            if(!e.Kept && !e.Token && e.Why!="return")
                view.Grave=Math.Min(view.Grave+1,D.Side[seat].Grave.Count);
        }

        IEnumerator ShowMove(List<Ev> events,int before,Card[] paid)
        {
            var ingredients=new List<Card>();
            var leaving=new List<Coroutine>();
            int splitOrigin=-1;
            int announced=-1,earlyBoost=-1;
            Ev source=null;
            // Choose the caption position before the caster moves. Keep the
            // rival's hand, back row and target clear for the entire sequence.
            sideCaption=events.Any(x=>x.P==1 && (x.E is "gale" or "destroy" or "position" ||
                x.E=="drop" && !x.Part || x.E=="life" && x.By<0 || x.E=="style" && x.Kind=="sign"));
            for(int i=0;i<events.Count;i++)
            {
                var e=events[i];
                int p=e.P??before;
                var view=shown[p];
                if(e.E is "spell" or "snare" or "effect" or "feud" or "battle" or "bell")source=e;
                Vector3? originPoint=source is {E:"effect",P:int casterSeat,Z:int casterZone} &&
                    casterZone>=0 && casterZone<Rule.Zones?
                    Board.Spot(casterSeat,casterZone)+Vector3.up*1.12f:null;
                if(e.E is "feud" or "battle")
                {
                    yield return Clash(events,i,before);
                    continue;
                }
                // Keep the first total visible before a skill starts a second
                // change on the same counter. Other animations keep running.
                var delta=e.E=="effect" && i+1<events.Count?events[i+1]:e;
                if(delta.E=="life" && delta.P is int seatWithChange && delta.Now!=targetLife[seatWithChange] &&
                    blow[seatWithChange]!=0)
                {
                    float left=lifeAt[seatWithChange]+CountTime+.10f-Time.time;
                    if(left>0)yield return new WaitForSeconds(left);
                }
                if(e.E=="effect")
                {
                    var actor=LogActor(match,p);
                    var heal=LogLine.Recovery(events,i,actor);
                    if(heal.count>0)
                    {
                        int last=i+2*heal.count-1;
                        for(int j=i;j<=last;j++)Record(events[j],before,shown[0].Back,announce:false);
                        string name=heal.count>1?"Recovery":Short(D.Facts(e.Slug).Name);
                        if(Time.time<revealUntil && D.EffectOf(e.Slug)?.When=="fall")
                        {
                            // The guard has fallen. Explain the new total on the same line.
                            revealLine=name+"   ·   "+heal.text;
                            revealUntil=Time.time+Travel+CountTime+.08f;
                        }
                        else QueueEffect(actor+"   /   "+name,heal.text);
                        board.Replenish(p,originPoint);
                        LifeChange(events[last],e.Z is int zone?Board.Spot(p,zone):null,heal.amount);
                        i=last;
                        continue;
                    }
                }
                string result=null;
                if(p==0 && e.E=="spell" && e.Kind=="make" && paid is {Length:>0})
                {
                    var arrival=events.Find(x=>x.E=="summon" && !x.Hidden && x.Fuse && (x.P??before)==p);
                    if(arrival?.Slug!=null)
                    {
                        var names=paid.Select(c=>CardName(c,mine)).GroupBy(name=>name)
                            .Select(g=>g.Count()==1?g.Key:g.Count()+"× "+g.Key);
                        result=string.Join(" + ",names)+"   /   "+Short(D.Facts(arrival.Slug).Name);
                    }
                }
                else if(e.E is "spell" or "snare" && e.Kind=="sign" && D.Side[p].Style=="Puppet")
                {
                    var forced=events.Skip(i+1).FirstOrDefault(x=>x.E=="feud" && x.P!=p);
                    if(forced!=null)result=EffectText.ForcedAttack(match,forced);
                }
                else if(e.E=="effect" && i+1<events.Count)
                {
                    var after=events[i+1];
                    result=EffectText.Triggered(match,e,after);
                    // Explain a back-row loss with the monster that caused it.
                    // Preserve both log entries, but don't repeat it over the next hit.
                    if(after.E=="gale" && after.P==1-p && D.EffectOf(e.Slug) is {Deed:"row"} row && result!=null)
                    {
                        if(after.P==0 && after.N==1 && after.AtList is {Count:1} slots &&
                            shown[0].Back[slots[0]] is Card lost)
                        {
                            string skill=row.Skill==null?"":row.Skill+"   ·   ";
                            result=skill+"You lose "+CardName(lost,match.Decks[0])+".";
                        }
                        announced=i+1;
                    }
                }
                else if(e.E=="life" && e.Now==0)result=LogLine.FinishingSkill(events,i);
                Record(e,before,shown[0].Back,outcome:result,announce:i!=announced);
                if(e.E=="stopped" && pendingTrap?.Kind==e.Kind)pendingTrap=null;
                switch(e.E)
                {
                    case "stopped":
                        Sound("ricochet");
                        yield return board.Counterseal(p,e.Kind);
                        break;
                    case "gale" when e.AtList is {Count:>0} slots:
                        bool sweep=source?.Kind=="gale" || slots.Count>1;
                        yield return board.BreakRow(p,slots,sweep,originPoint??Vector3.up*.88f,Sound);
                        foreach(int victim in slots)view.Back[victim]=null;
                        view.Grave=Math.Min(view.Grave+slots.Count,D.Side[p].Grave.Count);
                        break;
                    case "tire" when e.Z is int bound:
                        Sound("latch");
                        yield return board.Bind(p,bound,false,originPoint);
                        break;
                    case "aim" when e.T is int mark:
                        Sound("latch");
                        yield return board.Bind(1-p,mark,true,originPoint);
                        break;
                    case "bell":
                        Sound("unfold");
                        yield return board.Toll(p);
                        break;
                    case "wrap" when e.Z is int tomb:
                        yield return board.Bind(p,tomb,false,originPoint);
                        break;
                    case "boost":
                        if(source?.Kind=="equip")break;
                        for(int slot=0;slot<Rule.Zones;slot++)
                        {
                            if(e.Z!=null && slot!=e.Z || view.Field[slot] is not {Hidden:false} body)continue;
                            if(i!=earlyBoost)board.Inspire(p,slot,e.By>0,!e.Z.HasValue);
                            var current=D.Side[p].Field[slot];
                            if(current!=null && current.Id==body.Id && !current.Hidden)view.Read(D,p,slot,current);
                        }
                        break;
                    case "shed" when e.Z is int host:
                        board.Inspire(p,host,false,true);
                        Sound("latch");
                        break;
                    case "offer" when e.Yard:
                        board.Replenish(p,Board.Grave(p));
                        break;
                    case "offer" when e.Stay && e.Z is int raised:
                        board.Inspire(p,raised,true,true);
                        break;
                    case "position" when e.Z is int z:
                        if(e.Hidden)
                        {
                            var curtain=pendingTrap?.Kind=="dusk"?pendingTrap:null;
                            if(curtain!=null)
                            {
                                var spell=Book.SpellOf(curtain.Kind,D.Side[curtain.P.Value].Style);
                                string caster=curtain.P==0?"You":"Rival";
                                string target=p==0?"Your monster":"Rival’s monster";
                                effect=(caster+"   /   "+spell.Name,target+" in Zone "+(p==0?z+1:5-z)+" turned face down.");
                                effectStart=Time.time;
                                effectUntil=effectStart+2.1f;
                                Sound("trap");
                            }
                            yield return board.Cover(p,z,curtain,()=> {
                                var prior=view.Field[z];
                                if(prior!=null){prior.Hidden=true;prior.Pos="def";}
                            });
                            if(curtain!=null)pendingTrap=null;
                        }
                        else
                        {
                            var strike=events.Skip(i+1).FirstOrDefault(x=>x.E=="battle" && x.P==1-p && x.Flipped && x.Target==z);
                            if(view.Field[z]?.Hidden==true)Sound("turn");
                            yield return board.Reveal(p,z,()=>
                            {
                                Uncover(p,z);
                                string reason=null;
                                if(i+1<events.Count && events[i+1] is { E:"effect", By:int by } flip && by<0 &&
                                    flip.P==p && D.EffectOf(flip.Slug)?.Deed=="weaken")
                                {
                                    var attackers=shown[1-p];
                                    if(strike!=null && i+2<events.Count && events[i+2] is { E:"boost", Z:null } boost &&
                                        boost.P==1-p && boost.By==by)
                                    {
                                        reason=EffectText.Triggered(match,flip,boost);
                                        if(D.EffectOf(flip.Slug).Skill is string skill)reason=skill+"   ·   "+reason;
                                        announced=i+1;
                                        earlyBoost=i+2;
                                    }
                                    for(int slot=0;slot<Rule.Zones;slot++)
                                        if(attackers.Field[slot] is { Hidden:false })
                                        {
                                            attackers.Attack[slot]=Mathf.Max(0,attackers.Attack[slot]+by);
                                            if(reason!=null)board.Inspire(1-p,slot,false,true);
                                        }
                                }
                                if(strike!=null)RevealCaption(strike,reason);
                            });
                        }
                        // A revealed material can already have been replaced in the resolved state.
                        var after=D.Side[p].Field[z];
                        if(after!=null && after.Id==view.Field[z]?.Id && after.Slug==view.Field[z].Slug && after.Hidden==e.Hidden)
                        {
                            view.Read(D,p,z,after);
                            yield return board.Turn(p,z);
                        }
                        break;
                    case "style" when e.Kind=="sign" && e.Z is int saved:
                        var survivor=view.Field[saved];
                        var savedName=survivor!=null?Short(match.Name(survivor,p)):"the monster";
                        IEnumerator Shield()
                        {
                            effect=("Shields Up","Saved "+savedName+" in zone "+(p==0?saved+1:Rule.Zones-saved)+".");
                            effectStart=Time.time;
                            effectUntil=effectStart+2.2f;
                            Sound("ricochet");
                            board.Work(p);
                            yield return board.ShieldHit(p,saved);
                        }
                        if(pendingTrap?.Kind is "mirror" or "pit" && pendingTrap.P!=p)
                        {
                            string kind=pendingTrap.Kind;
                            pendingTrap=null;
                            Sound("trap");
                            yield return board.Spring(kind,p,saved,Shield,true);
                        }
                        else yield return Shield();
                        break;
                    case "count": case "style":
                        board.Work(p);
                        break;
                    case "soar":
                        view.Field[e.Z.Value]=null;
                        leaving.Add(board.StartCoroutine(board.Fly(e)));
                        if(i+1<events.Count && events[i+1].E=="soar")yield return new WaitForSeconds(.13f);
                        else
                        {
                            foreach(var flight in leaving)yield return flight;
                            leaving.Clear();
                            Notice("In flight   /   Returns next turn");
                        }
                        break;
                    case "destroy":
                        bool shot=i>0 && events[i-1].E=="shot" && events[i-1].P!=p && events[i-1].T==e.Z;
                        if(!shot && e.Z is int laneHit && (e.Why=="effect" || e.Why=="ambush" ||
                            e.Why=="spell" && source?.E is not ("feud" or "battle" or "bell")))
                            yield return board.Shatter(p,laneHit,originPoint,Sound);
                        if(e.Why=="split" && e.Z is int origin)
                        {
                            splitOrigin=origin;
                            Sound("pick");
                            var returning=events.Skip(i+1).TakeWhile(a=>a.E=="rise" && a.From=="split" && a.P==p)
                                .OrderByDescending(a=>Mathf.Abs(a.Z.Value-origin)).ThenBy(a=>a.Z.Value).ToArray();
                            foreach(var part in returning)
                                if(!part.Hidden)board.Pieces.Prepare("monsters/"+part.Slug);
                            // A split belongs to the deck. An earlier field spell may still be on screen.
                            var style=Book.StyleOf(D.Side[p].Style);
                            string action=style.Key=="Topology"?" unties":" splits";
                            int toHand=events.Skip(i+1+returning.Length).TakeWhile(a=>a.E=="draw" && a.P==p && a.FromZone==origin).Count();
                            string returns=returning.Length+" to field"+(toHand>0?"   ·   "+toHand+" to hand":"");
                            effect=((p==0?"Your ":"Rival’s ")+Short(D.Facts(e.Slug).Name)+action,style.Name+"   ·   "+returns);
                            revealUntil=0;
                            effectStart=Time.time;
                            effectUntil=effectStart+2.75f;
                            view.Leaving=origin;
                            view.LeftAt=Time.time;
                            yield return board.Leave(e,firstPart:returning.FirstOrDefault());
                            view.Leaving=-1;
                            view.Field[origin]=null;
                            break;
                        }
                        if(e.Why=="trap" && pendingTrap?.Kind is "pit" or "mirror")
                        {
                            var trap=pendingTrap;
                            pendingTrap=null;
                            var spell=Book.SpellOf(trap.Kind,D.Side[trap.P.Value].Style);
                            int zone=e.Z.Value;
                            string victim=p==1 && view.Field[zone]?.Hidden==true?"Face-down monster":Short(D.Facts(e.Slug).Name);
                            Sound("trap");
                            yield return board.Spring(trap.Kind,p,zone,()=>{
                                effect=(LogActor(match,trap.P.Value)+"   /   "+spell.Name,victim+" destroyed.");
                                effectStart=Time.time;
                                effectUntil=effectStart+2.02f;
                                Sound(trap.Kind=="mirror"?"break_ice":"collision");
                                view.Leaving=zone;
                                view.LeftAt=Time.time;
                                return RemoveFromField(e,p,view,trap.Kind=="pit");
                            });
                            view.Leaving=-1;
                        }
                        else if(e.Why=="fuse")
                        {
                            var used=view.Field[e.Z.Value];
                            ingredients.Add(used);
                            // Leave a set material in place until all hand and field cards can move together.
                            if(used?.Hidden==true && !e.Wind)
                            {
                                if(!e.Kept && !e.Token)view.Grave=Math.Min(view.Grave+1,D.Side[p].Grave.Count);
                            }
                            else if(used?.Hidden==true)yield return RemoveFromField(e,p,view);
                            else leaving.Add(board.StartCoroutine(RemoveFromField(e,p,view)));
                        }
                        else
                        {
                            view.Leaving=e.Z.Value;
                            view.LeftAt=Time.time;
                            yield return RemoveFromField(e,p,view);
                            view.Leaving=-1;
                        }
                        view.Field[e.Z.Value]=null;
                        break;
                    case "rise" when e.From=="split" && splitOrigin>=0:
                        var parts=new List<(int zone,Card card)>();
                        do
                        {
                            var part=events[i];
                            int lane=part.Z.Value;
                            var piece=D.Side[p].Field[lane];
                            if(piece==null || piece.Slug!=part.Slug || piece.Hidden)
                                piece=new Card{Slug=part.Slug,Id=-100-p*Rule.Zones-lane,Pos=part.Pos??"atk"};
                            parts.Add((lane,piece));
                            if(i+1>=events.Count || events[i+1].E!="rise" || events[i+1].From!="split" ||
                                (events[i+1].P??before)!=p)break;
                            Record(events[++i],before,shown[0].Back);
                        } while(true);
                        yield return board.ReturnMaterials(p,splitOrigin,parts,(lane,piece)=>view.Read(D,p,lane,piece),Sound);
                        break;
                    case "summon": case "rise": case "alight":
                        // The material's last hand frame must touch its first frame in the seal.
                        // Face-up field payments finish moving under the incoming sigil.
                        if(!e.Fuse && e.Form==null)foreach(var payment in leaving)yield return payment;
                        leaving.Clear();
                        if(e.Token && pendingTrap?.Kind=="dusk" && D.Side[p].Style=="Magician")
                        {
                            effect=("Magician   /   "+Short(D.Facts(e.Slug).Name),"Casting a spell brings an ink token to the field.");
                            effectStart=Time.time;
                            effectUntil=effectStart+2.1f;
                        }
                        bool callsToken=i+2<events.Count && events[i+1].E=="effect" && events[i+1].Slug==e.Slug &&
                            events[i+2].E=="summon" && events[i+2].Token && events[i+2].P==p && events[i+2].Z!=e.Z;
                        yield return Enter(e,p,paid is {Length:>0}?paid:ingredients.ToArray(),callsToken);
                        ingredients.Clear();
                        paid=null;
                        break;
                    case "set":
                        yield return BackRow(e,p);
                        break;
                    case "draw":
                        yield return Deal(e,p);
                        break;
                    case "drop" when e.Card!=null:
                    case "dock" when e.Id.HasValue:
                        int index=view.Hand.FindIndex(c=>c.Id==(e.Card?.Id??e.Id));
                        if(index<0 && e.E=="dock" && e.Z is int socket && e.Slug!=null)
                        {
                            // A mechanical part can come straight from the graveyard or deck.
                            bool fromDeck=D.Side[p].Deck.Count<view.Deck;
                            var start=fromDeck?board.DeckTop(p):Board.Yard(p);
                            var module=new Card{Type="monster",Id=e.Id.Value,Slug=e.Slug};
                            yield return board.Travel(module,p,start,board.Slot(p,socket),fromDeck,false,.47f,consume:true);
                            Sound("latch");
                            board.Inspire(p,socket,true);
                            break;
                        }
                        if(index<0)break;
                        var card=view.Hand[index];
                        if(e.Part)
                        {
                            var at=HandPlace(p,view.Hand,index);
                            view.Paid.Add((card.Id,at.box,at.angle));
                        }
                        var from=Take(p,index);
                        // Retain the paid slot for a rival card without exposing its face or slug.
                        if(e.Part)ingredients.Add(p==0?card:new Card{Id=card.Id,Hidden=true});
                        else
                        {
                            var to=e.E=="dock"?board.Slot(p,e.Z.Value):Board.Yard(p);
                            if(e.E=="drop")Sound("pick");
                            yield return board.Travel(card,p,from,to,p==1,p==1 && e.E=="drop",.47f,consume:true);
                            if(e.E=="drop")view.Grave=Math.Min(view.Grave+1,D.Side[p].Grave.Count);
                            else if(e.Z is int attached){Sound("latch");board.Inspire(p,attached,true);}
                        }
                        break;
                    case "turn":
                        // Retire the previous play after a full read. A late
                        // response still gets its time while the first card travels.
                        if(Time.time-effectStart>=2.1f)effectUntil=0;
                        for(int seat=0;seat<2;seat++)shown[seat].Status=new SideStatus(D.Side[seat]);
                        Sound(p==0?"turn_you":"turn_foe");
                        break;
                    case "spell": case "snare":
                        // A quick spell can trigger another summon before its target turns over.
                        // Follow the resolved events so the curtain falls on the affected zone.
                        if(e.Kind is "dusk" or "pit" or "mirror")pendingTrap=e;
                        int? revived=e.Kind=="revive"?events.Skip(i+1).FirstOrDefault(a=>a.E=="rise" &&
                            a.From=="grave" && a.P==p)?.Z:null;
                        yield return Cast(e,p,e==pendingTrap,revived);
                        break;
                    case "shot":
                        bool fatal=i+1<events.Count && events[i+1] is {E:"destroy",Why:"effect"} casualty &&
                            casualty.P!=p && casualty.Z==e.T;
                        yield return board.Volley(e,()=>Sound("hit_light"),fatal);
                        break;
                    case "life":
                        if(e.By>0)board.Replenish(p,originPoint);
                        else if(!e.Blow && e.By<0 && e.Now!=targetLife[p] && e.Src?.P!=p &&
                            (source?.E=="effect" || e.Src?.Kind=="burn"))
                            yield return board.Scorch(p,originPoint,Sound);
                        LifeChange(e);
                        break;
                }
            }
            foreach(var payment in leaving)yield return payment;
            sideCaption=false;
            if(D.Ask==null)pendingTrap=null;
        }
    }
}
