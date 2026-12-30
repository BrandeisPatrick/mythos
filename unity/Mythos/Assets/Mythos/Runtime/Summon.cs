using System.Collections;
using System.Linq;
using UnityEngine;
using Mythos.Rules;

namespace Mythos
{
    public sealed partial class MythosGame
    {
        Card ace;
        Card[] offerings;
        int?[,] beforePayment;
        readonly System.Collections.Generic.Dictionary<int,int> fromGrave=new();
        (Vector2 point,float width,float angle,bool hand,float setHeight)[] origins;
        string ritualDeck,materialSource;
        float arrival;
        int arrivalSeat;
        const float PortraitY=.45f;
        Rect Portrait => new Rect(w*.5f-h*.16f,h*(PortraitY-.32f*.73f),h*.32f,h*.32f*1.46f);

        Card[] Materials(Move move)
        {
            // Playback clears a paid field slot before the ceremony begins.
            beforePayment??=new int?[2,Rule.Zones];
            fromGrave.Clear();
            for(int p=0;p<2;p++)
                for(int z=0;z<Rule.Zones;z++)beforePayment[p,z]=D.Side[p].Field[z]?.Id;
            if(fusion!=null) return fusion.Chosen.Select(c=>c.Clone()).ToArray();
            if(move?.As==null) return null;
            var target=D.Me.Extra.Find(c=>c.Id==move.As);
            if(target==null) return null;
            var price=D.Recipe(target).Of.Select(q=>q.Z is int z ? D.Me.Field[z] :
                q.Id is int id ? match.Find(id) ?? D.Foe.Grave.Find(c=>c.Id==id) : null)
                .Where(c=>c!=null).ToArray();
            foreach(var card in price)
                for(int seat=0;seat<2;seat++)
                    if(D.Side[seat].Grave.Contains(card))fromGrave[card.Id]=seat;
            return price.Select(c=>c.Clone()).ToArray();
        }

        // The paid prints meet under a face of the same size. Only then does the new card lift.
        static float Join(float t) => Motion.Ease(t,.192f,.462f);
        static float NewFace(float t) => Motion.Ease(t,.388f,.469f);
        static float LiftFace(float t) => Motion.Ease(t,.413f,.652f);

        (Vector2 point,float width,float angle,bool hand,float setHeight) OfferOrigin(Card card)
        {
            if(card==null || shown==null)return default;
            if(fromGrave.TryGetValue(card.Id,out int seat))
            {
                var yard=CardBounds(Board.Yard(seat));
                return (yard.center,Mathf.Max(53,yard.width),0,false,0);
            }
            foreach(var start in shown[arrivalSeat].Paid)
            {
                if(start.id!=card.Id)continue;
                // The fan rotates about the lower edge of the card.
                float raise=arrivalSeat==0 && held==card.Id?HandRaise(start.rect):0;
                Vector2 offset=Quaternion.Euler(0,0,start.angle)*new Vector3(0,-start.rect.height*.5f-raise,0);
                var pivot=new Vector2(start.rect.center.x,start.rect.yMax);
                return (pivot+offset,start.rect.width,start.angle,true,0);
            }
            for(int z=0;z<Rule.Zones;z++)
                if(beforePayment[arrivalSeat,z]==card.Id)
                {
                    if(card.Hidden)
                    {
                        var back=CardBounds(board.TakeSetMaterial(arrivalSeat,z));
                        return (back.center,back.height,90,false,back.width);
                    }
                    var slot=CardBounds(board.Slot(arrivalSeat,z));
                    return (slot.center,slot.width,0,false,0);
                }
            return default;
        }

        IEnumerator Arrival(Ev e,Card[] materials)
        {
            ace=new Card{Slug=e.Slug,Extra=true};
            arrivalSeat=e.P??D.Player;
            ritualDeck=match.Decks[arrivalSeat];
            art.Face(ace,ritualDeck,this);
            // Keep the left-to-right order of every source, including three-part payments.
            // In particular, an S Summon's two hand cards must not cross on the way to the seal.
            var approach=materials?.Select(card=>(card,start:OfferOrigin(card)))
                .OrderBy(o=>o.start.width>0?o.start.point.x:w*.5f).ToArray();
            // Locate a set material before hiding its identity from the other seat.
            offerings=approach?.Select(o=>arrivalSeat==1 && o.card?.Hidden==true?null:o.card).ToArray();
            origins=approach?.Select(o=>o.start).ToArray();
            materialSource=null;
            if(arrivalSeat==1 && Method(ritualDeck)[0]=='F' && origins is {Length:>0} &&
                origins.All(o=>o.width>0) && fromGrave.Count==0)
            {
                int inHand=origins.Count(o=>o.hand), onField=origins.Length-inHand;
                if(inHand>0)materialSource=inHand+" from hand";
                if(onField>0)materialSource+=(inHand>0?"  +  ":"")+onField+" from field";
            }
            int sides=Method(ritualDeck)[0] switch { 'S'=>4, 'X'=>6, 'R'=>5, _=>0 };
            var fx=board.Sigil(Tone(ritualDeck),sides);
            var metal=fx.sharedMaterial;
            bool changedPile=false;
            for(arrival=0;arrival<1;arrival+=Time.deltaTime/2.32f)
            {
                if(!fx) break;
                if(!changedPile && arrival>=.20f){board.RefreshExtra(arrivalSeat);changedPile=true;}
                // The sigil covers the camera. The cards and labels live inside the safe area.
                Rect safe=Screen.safeArea;
                if(safe.height>0 && safe.width>0)
                    metal.SetVector("_Stage",new Vector4(safe.center.x/Screen.width,
                        (safe.yMax-PortraitY*safe.height)/Screen.height,Screen.height/safe.height,1/safe.height));
                metal.SetFloat("_Progress",arrival);
                metal.SetVector("_Motion",new Vector4(Join(arrival),NewFace(arrival),LiftFace(arrival),0));
                yield return null;
            }
            if(fx) fx.enabled=false;
            ace=null;
            offerings=null;
            origins=null;
        }

        void Offer(Card card,int index,int count,char kind,float t,Vector2 center)
        {
            var source=origins[index];
            float rank=index-(count-1)*.5f;
            float side=rank/Mathf.Max(.5f,(count-1)*.5f);
            float pitch=Mathf.Min(.307f,.72f/Mathf.Max(1,count-1));
            float join=Join(t);
            float ready=Motion.Ease(t,.015f,.20f);
            float x=rank*pitch, y=.048f*(1-ready), turn=0;
            switch(kind)
            {
                case 'S':
                    // The two ranks level out before closing along the diamond's long axis.
                    y-=side*.078f*(1-Motion.Ease(t,.14f,.32f));
                    break;
                case 'X':
                    // Drop the lower layer first. The edges remain visible until the last layer seats.
                    float drop=Motion.Ease(t,.16f+.038f*side,.39f+.038f*side);
                    x=Mathf.Lerp(x,.032f*side,drop);
                    y+=Mathf.Lerp(-.062f-.046f*side,-.016f*side,drop);
                    turn=side*8*(1-drop);
                    break;
                case 'R':
                    y+=.13f-.039f*Mathf.Abs(side)-.205f*join;
                    turn=side*15;
                    break;
                default:
                    // Opposite arcs keep the two faces apart until they meet.
                    y+=side*.394f*join;
                    turn=side*7+38*join;
                    break;
            }
            float left=1-join;
            Vector2 at=center+new Vector2(x,y)*(h*left);
            float width=h*Mathf.Lerp(Mathf.Min(.202f,pitch*.80f)*(.87f+.13f*ready),.18f,join);
            turn*=left;
            float alpha=Motion.Ease(t,.02f,.128f);
            if(source.width>0)
            {
                at=Vector2.Lerp(source.point,at,ready);
                width=Mathf.Lerp(source.width,width,ready);
                turn=Mathf.LerpAngle(source.angle,turn,ready);
                if(source.hand || card==null || card.Hidden || fromGrave.ContainsKey(card.Id))alpha=1;
            }
            var tint=GUI.color;
            var basis=GUI.matrix;
            GUI.matrix=Tilt(basis,at,turn);
            GUI.color=Opacity(tint,tint.a*alpha*(1-Motion.Ease(t,.43f,.483f)));
            float height=1.46f*width;
            bool back=card==null;
            if(source.setHeight>0)
            {
                height=Mathf.Lerp(source.setHeight,height,ready);
                if(!back)
                {
                    // Only the owner sees the front as their set material turns over.
                    float flip=Motion.Ease(t,.044f,.181f);
                    width*=Mathf.Max(.025f,Mathf.Abs(Mathf.Cos(Mathf.PI*flip)));
                    back=flip<.5f;
                }
            }
            var paper=new Rect(at.x-.5f*width,at.y-.5f*height,width,height);
            if(back)GUI.DrawTexture(paper,art.Get("back"));
            else PaintCard(paper,card,ritualDeck);
            GUI.matrix=basis;
            GUI.color=tint;
        }

        void Summoning()
        {
            if(Event.current.type!=EventType.Repaint)return;
            float t=arrival;
            var center=Portrait.center;
            int count=offerings?.Length??0;
            string method=Method(ritualDeck);
            if(t<.483f)
                for(int i=0;i<count;i++)Offer(offerings[i],i,count,method[0],t,center);

            var tint=GUI.color;
            float exit=1-Motion.Ease(t,.88f,1);
            float scale=Mathf.Min(1.22f,h/680);
            // The top hand crosses the title on the way in.
            float title=arrivalSeat==1?Motion.Ease(t,.11f,.18f):Motion.Ease(t,.045f,.145f);
            GUI.color=Opacity(tint,tint.a*title*exit);
            if(materialSource!=null)
            {
                // Keep both lines above the rim, even when the sigil reaches its full size.
                Text(new Rect(.24f*w,.006f*h,.52f*w,.068f*h),"RIVAL "+method.ToUpperInvariant(),32*scale,Gold,single:true);
                Text(new Rect(.25f*w,.071f*h,.50f*w,.052f*h),materialSource,24*scale,White,single:true);
            }
            else Text(new Rect(.24f*w,.032f*h,.52f*w,.09f*h),method.ToUpperInvariant(),35*scale,Gold,single:true);
            if(t>.388f)
            {
                // Match Front(Portrait) exactly as the world card takes over, including its bare rim.
                float width=Mathf.Lerp(.18f*h,Portrait.width,LiftFace(t));
                GUI.color=Opacity(tint,tint.a*NewFace(t));
                PaintCard(new Rect(center.x-width*.5f,center.y-width*.73f,width,width*1.46f),ace,ritualDeck);
                var m=Info(ace);
                GUI.color=Opacity(tint,tint.a*Motion.Ease(t,.422f,.525f)*exit);
                Text(new Rect(.18f*w,.772f*h,.64f*w,.094f*h),Short(m.Name),46*scale,White,
                    TextAnchor.MiddleCenter,display,single:true);
                GUI.color=Opacity(tint,tint.a*Motion.Ease(t,.455f,.558f)*exit);
                Text(new Rect(.20f*w,.869f*h,.60f*w,.062f*h),"Base    "+BaseStats(m,arrivalSeat),
                    26*scale,Gold,single:true);
            }
            GUI.color=tint;
        }
    }
}
