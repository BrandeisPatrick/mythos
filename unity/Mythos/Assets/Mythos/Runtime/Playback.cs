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
            public int Deck, Grave, Flying=-1;
            public int[] Previous;
            public float Changed;

            public View(Duel d,int p)
            {
                var side=d.Side[p];
                Deck=side.Deck.Count;
                Grave=side.Grave.Count;
                Hand=new List<Card>(side.Hand);
                Back=side.Back.Append(side.Ground).ToArray();
                for(int z=0;z<Rule.Zones;z++)Read(d,p,z,side.Field[z]);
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
                Previous=Hand.Select(c=>c.Id).ToArray();
                Changed=Time.time+delay;
            }
        }
        View[] shown;
        int? held;
        int? inspectNext;
        float fanStart;

        // Shared geometry for hand rendering, card travel and reflow.
        (Rect box,float angle) HandSlot(int p,int count,int index)
        {
            if(p==1)
            {
                float pitch=Mathf.Min(34,(w-528)/Mathf.Max(1,count));
                return (new Rect(w*.5f+(index-count*.5f)*pitch-5,-23,47,69),0);
            }
            float span=w-543;
            float size=Mathf.Clamp(span/(count*1.105f+.22f),64,108);
            float spacing=Mathf.Min(size*1.115f,(span-size*1.23f)/Mathf.Max(1,count-1));
            float end=(count-1)*.5f, offset=index-end;
            float curve=Mathf.Min(7,end*end*.65f);
            float tilt=Mathf.Sin(Mathf.Deg2Rad*Mathf.Min(6,end*2));
            float margin=Mathf.Max(23,4+curve+size*(.152f+.652f*tilt));
            float y=h-size*1.458f-margin+Mathf.Min(7,offset*offset*.65f);
            return (new Rect(w*.5f+offset*spacing-size*.5f,y,size,size*1.458f),Mathf.Clamp(offset*2,-6,6));
        }

        (Rect box,float angle) HandPlace(int p,List<Card> hand,int index)
        {
            var end=HandSlot(p,hand.Count,index);
            // Stagger the first paint of each face and cutout. Use the same moving slot
            // for drawing, hit testing and taking a card before the fan has settled.
            float sinceDeal=Time.unscaledTime-fanStart;
            if(p==0 && !extra && sinceDeal<.76f)
            {
                float delay=.025f+.039f*Mathf.Min(index,9);
                end.box.y=Mathf.Lerp(h+72,end.box.y,Motion.Ease(sinceDeal,delay,delay+.36f));
            }
            var view=shown?[p];
            if(view?.Previous==null || Time.time-view.Changed>=.32f)return end;
            int old=Array.IndexOf(view.Previous,hand[index].Id);
            if(old<0)return end;
            var start=HandSlot(p,view.Previous.Length,old);
            float f=Motion.Ease(Time.time-view.Changed,0,.32f);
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
            view.Reflow(p==0?.26f:.13f);
            view.Hand.RemoveAt(i);
            return Front(slot.box,slot.angle,raised?22:0);
        }

        int Spent(int p,Card card)
        {
            var hand=shown[p].Hand;
            int index=hand.FindIndex(c=>c.Id==card.Id);
            if(index>=0)return index;
            return hand.FindIndex(c=>c.Slug==card.Slug && c.Kind==card.Kind && D.Side[p].Hand.All(remains=>remains.Id!=c.Id));
        }

        IEnumerator Deal(Ev e,int p)
        {
            var view=shown[p];
            var card=e.Card;
            if(card==null || view.Hand.Any(c=>c.Id==card.Id))yield break;
            view.Reflow();
            view.Hand.Add(card);
            view.Flying=card.Id;
            view.Deck=Math.Max(D.Side[p].Deck.Count,view.Deck-1);
            var to=HandSlot(p,view.Hand.Count,view.Hand.Count-1);
            Sound("draw");
            yield return board.Travel(card,p,board.DeckTop(p),Front(to.box,to.angle),true,p==1,.63f);
            view.Flying=-1;
        }

        IEnumerator Enter(Ev e,int p,Card[] paid)
        {
            int z=e.Z.Value;
            var side=D.Side[p];
            var card=side.Field[z];
            if(card==null || card.Slug!=e.Slug)
                card=new Card{Slug=e.Slug,Id=-100-p*Rule.Zones-z,Hidden=e.Hidden,Pos=e.Hidden?"def":"atk"};
            bool great=e.Fuse || e.Form!=null;
            if(!e.Hidden)board.Pieces.Prepare("monsters/"+e.Slug);
            var to=board.Slot(p,z,sideways:card.Pos=="def");
            if(great && !e.Hidden)
            {
                Sound("fuse");
                yield return Arrival(e,paid);
                yield return board.Travel(card,p,Front(Portrait),to,false,false,.75f,true);
            }
            else if(!e.Token && e.E!="alight")
            {
                int index=Spent(p,card);
                var from=index>=0?Take(p,index):e.From=="grave"?Board.Yard(p):board.DeckTop(p);
                if(e.From=="grave")shown[p].Grave=Math.Max(0,shown[p].Grave-1);
                else if(e.From=="deck")shown[p].Deck=Math.Max(0,shown[p].Deck-1);
                Sound("draw");
                yield return board.Travel(card,p,from,to,p==1 || index<0 && e.From!="grave",e.Hidden,.82f,true);
            }
            Sound(e.Hidden?"tap":"summon_medium");
            shown[p].Read(D,p,z,card);
            yield return board.LandMonster(p,z,card,true);
        }

        IEnumerator BackRow(Ev e,int p)
        {
            int z=e.Z.Value;
            var card=D.Side[p].Back[z] ?? shown[p].Hand.Find(c=>c.Kind!=null && D.Side[p].Hand.All(t=>t.Id!=c.Id));
            if(card==null)yield break;
            int i=Spent(p,card);
            if(i<0)yield break;
            Sound("draw");
            yield return board.Travel(card,p,Take(p,i),board.Slot(p,z,true),p==1,p==1,.74f);
            board.LandSpell(p,z,card);
            Sound("tap");
        }

        IEnumerator Cast(Ev e,int p)
        {
            int? rear=e.E=="snare"?e.Z:e.FromZone;
            var view=shown[p];
            var side=D.Side[p];
            var card=rear.HasValue?view.Back[rear.Value]:null;
            card??=new Card{Kind=e.Kind,Id=-1};
            int i=rear.HasValue?-1:Spent(p,card);
            bool field=e.Kind=="field";
            int stay=field?Rule.Zones:Array.FindIndex(side.Back,c=>c!=null && c.Up && c.Kind==e.Kind &&
                !view.Back.Any(b=>b!=null && b.Up && b.Id==c.Id));
            var to=field?board.FieldSlot(p):stay>=0?board.Slot(p,stay,true):
                new Board.CardPose(new Vector3(0,.92f,0),new Vector3(2.14f,3.12f,1),Quaternion.Euler(58,0,0));
            if(rear.HasValue)board.Lift(p,rear.Value,true);
            var from=rear.HasValue?board.Slot(p,rear.Value,true):i>=0?Take(p,i):board.DeckTop(p);
            board.WarmSpell(e.Kind);
            if(rear.HasValue || i>=0)
                yield return board.Travel(card,p,from,to,p==1,false,stay>=0?.76f:.93f,consume:stay<0);
            if(stay>=0)board.LandSpell(p,stay,field?side.Ground:side.Back[stay]);
            Sound("spell");
            yield return board.Spell(e);
        }

        IEnumerator Clash(List<Ev> events,int i,int before)
        {
            var e=events[i];
            int p=e.P.Value, other=e.E=="feud"?p:1-p;
            if(e.Flipped && e.Target is int q)
            {
                void FaceUp()
                {
                    Uncover(other,q);
                    RevealCaption(e);
                }
                yield return board.Reveal(other,q,FaceUp);
            }
            Record(e,before,shown[0].Back);
            var results=events.Skip(i+1).TakeWhile(next=>next.E is not ("battle" or "feud" or "summon" or "rise" or "turn")).ToArray();
            var hit=results.FirstOrDefault(x=>x.E=="life" && (x.Blow || e.E=="feud"));
            bool Fell(int who,int? z)=>z.HasValue && results.Any(x=>x.E=="destroy" && x.Z==z && x.P==who &&
                (x.Why=="battle" || e.E=="feud" && x.Why=="spell"));
            bool lost=Fell(p,e.Z),down=Fell(other,e.Target);
            yield return board.Battle(e,point=>{
                Sound("hit_light");
                if(hit!=null)LifeChange(hit,point);
                if(down)shown[other].Field[e.Target.Value]=null;
                if(lost)shown[p].Field[e.Z.Value]=null;
            },lost,down);
        }

        void Uncover(int p,int z)
        {
            var old=shown[p].Field[z];
            if(old==null)return;
            old.Hidden=false;
            shown[p].Read(D,p,z,D.Side[p].Field[z]??old);
        }

        IEnumerator ShowMove(List<Ev> events,int before,Card[] paid)
        {
            var ingredients=new List<Card>();
            var leaving=new List<Coroutine>();
            for(int i=0;i<events.Count;i++)
            {
                var e=events[i];
                int p=e.P??before;
                var view=shown[p];
                if(e.E is "feud" or "battle")
                {
                    yield return Clash(events,i,before);
                    continue;
                }
                Record(e,before,shown[0].Back);
                switch(e.E)
                {
                    case "position" when e.Z is int z:
                        if(e.Hidden)yield return board.Cover(p,z);
                        else yield return board.Reveal(p,z,()=>{
                            Uncover(p,z);
                            var strike=events.Skip(i+1).FirstOrDefault(x=>x.E=="battle" && x.Flipped && x.Target==z);
                            if(strike!=null)RevealCaption(strike);
                        });
                        if(D.Side[p].Field[z]!=null)
                        {
                            view.Read(D,p,z,D.Side[p].Field[z]);
                            yield return board.Turn(p,z);
                        }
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
                        if(e.Why=="fuse")
                        {
                            var used=view.Field[e.Z.Value];
                            ingredients.Add(used?.Hidden==true && p==1?null:used);
                            // There is one physical travelling card. Two face-down payments turn in order.
                            if(used?.Hidden==true)yield return board.Leave(e);
                            else leaving.Add(board.StartCoroutine(board.Leave(e)));
                        }
                        else yield return board.Leave(e);
                        view.Field[e.Z.Value]=null;
                        if(!e.Kept && !e.Token && e.Why!="return")view.Grave=Math.Min(view.Grave+1,D.Side[p].Grave.Count);
                        break;
                    case "summon": case "rise": case "alight":
                        // The payment is already moving. Let it finish under the sigil.
                        if(leaving.Count>0 && (e.Fuse || e.Form!=null))yield return new WaitForSeconds(.31f);
                        else foreach(var payment in leaving)yield return payment;
                        leaving.Clear();
                        yield return Enter(e,p,paid is {Length:>0}?paid:ingredients.ToArray());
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
                        if(index<0)break;
                        var card=view.Hand[index];
                        var from=Take(p,index);
                        if(e.Part)ingredients.Add(p==0?card:null);
                        else
                        {
                            var to=e.E=="dock"?board.Slot(p,e.Z.Value):Board.Yard(p);
                            yield return board.Travel(card,p,from,to,p==1,p==1 && e.E=="drop",.67f,consume:true);
                        }
                        break;
                    case "turn":
                        Sound(p==0?"turn_you":"turn_foe");
                        break;
                    case "spell": case "snare":
                        yield return Cast(e,p);
                        break;
                    case "shot":
                        yield return board.Volley(e,()=>Sound("hit_light"));
                        break;
                    case "life":
                        LifeChange(e);
                        break;
                }
            }
            foreach(var payment in leaving)yield return payment;
        }
    }
}
