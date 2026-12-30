using System;
using System.Linq;
using Mythos.Rules;
using UnityEngine;

namespace Mythos
{
    public sealed partial class MythosGame
    {
        void FusionChoice()
        {
            bool choosing=fusion.Target==null;
            float width=Mathf.Min(1470,w);
            float height=408, x=(w-width)/2, y=h-height;
            Fill(new Rect(0,0,w,h),new Color(.018f,.034f,.064f,.24f));
            Fill(new Rect(0,y,w,height),Night);
            Fill(new Rect(0,y,w,3),Tone(mine));
            Life(1);
            float left=x+30;
            Crest(Square(left+22,y+38,48),mine);
            Text(new Rect(left+60,y+4,297,37),Method(mine).ToUpperInvariant(),22,Gold,TextAnchor.MiddleLeft,menuFont,single:true);
            Text(new Rect(left+60,y+34,284,33),CardName(fusion.Spell,mine),20,Mist,TextAnchor.MiddleLeft,single:true);
            string line=choosing?"Choose an Extra Deck monster":fusion.Full?"Review your summon":
                "Choose "+fusion.Remaining+(fusion.Chosen.Count>0?" more":"")+(fusion.Remaining==1?" material":" materials");
            Text(new Rect(w/2-258,y+4,547,61),line,30,White,single:true);
            if(!choosing && Plain(new Rect(x+width-306,y+4,141,65),"Back",Glyph.Left,22))
            {fusion=new Fusion(D,fusion.Spell);first=0;Sound("tap");return;}
            if(Plain(new Rect(x+width-161,y+4,145,65),"Cancel",Glyph.Close,22))
            {ClearChoice();Sound("tap");return;}
            Fill(new Rect(x+22,y+72,width-44,1.5f),Line);
            if(choosing)FusionTargets(x,y,width);
            else FusionMaterials(x,y,width);
            Life(0);
        }

        string Price(Card c) => Price(D,c,options.FirstOrDefault(o=>o.Move.As==c.Id)?.Detail??"");

        static string Price(Duel game,Card c,string parts)
        {
            if(game.Asks(c))parts+="  +  discard 1";
            if(game.Fee(c)>0)parts+="  +  "+game.Fee(c)+" LP";
            return parts;
        }

        void FusionTargets(float x,float y,float width)
        {
            var cards=fusion.Targets.GroupBy(c=>c.Slug).Select(g=>g.First()).ToArray();
            const int pageSize=3;
            int count=Math.Min(cards.Length-first,pageSize);
            float pitch=Mathf.Min(734,(width-46)/count);
            for(int i=0;i<count;i++)
            {
                var card=cards[first+i];
                float left=w/2+(i-count*.5f)*pitch;
                var hit=new Rect(left,y+80,pitch-3,214);
                if(i>0) Fill(new Rect(left-2,y+89,1.3f,192),Line);
                if(Pressed(hit)||Hover(hit))Fill(hit,Panel,9);
                float cw=count==3?104:125;
                var portrait=new Rect(left+19,y+185-cw*.729f,cw,cw*1.458f);
                PaintCard(portrait,card,mine);
                float info=portrait.xMax+20, room=hit.xMax-info-17;
                Text(new Rect(info,y+80,room-22,42),CardName(card,mine),29,White,TextAnchor.MiddleLeft,caps,single:true);
                Mark(hit.xMax-22,y+102,22,Glyph.Right,Gold);
                var m=D.Info(card);
                Text(new Rect(info,y+120,room,31),"ATK  "+m.Atk+"     DEF  "+m.Defense,20,Gold,TextAnchor.MiddleLeft,single:true);
                Text(new Rect(info,y+151,room,46),Price(card),20,Ice,TextAnchor.MiddleLeft,null,fit:true);
                Text(new Rect(info,y+202,room,88),Effect(card,mine),20,White,TextAnchor.UpperLeft,normal,fit:true);
                if(!Tap(hit))continue;
                fusion.Choose(card);
                art.Face(card,mine,this);
                // Use material selection to prepare just the chosen ace, before its ceremony.
                board.Pieces.Prepare("monsters/"+card.Slug);
                first=0;Sound("tap");return;
            }
            int page=(first/pageSize)+1, pages=(cards.Length+pageSize-1)/pageSize;
            Text(new Rect(284,h-95,w-300-(pages>1?287:20),76),"Choose a result to see its materials. You can still go back.",
                21,Mist,TextAnchor.MiddleCenter,normal,fit:true);
            if(pages>1 && Key(new Rect(w-253,h-87,223,65),"More  "+page+" / "+pages,false,21,Glyph.Right))
                first=page==pages?0:first+pageSize;
        }

        string SourceOf(Card c)
        {
            return fusion.Field(c)?"Zone "+(1+Array.IndexOf(D.Me.Field,c)):
                (D.Asks(fusion.Target)?"Discard ":"Hand ")+(D.Me.Hand.IndexOf(c)+1);
        }

        string ReviewPrice()
        {
            var target=fusion.Target;
            bool form=D.Info(target).Role=="form";
            string Describe(IGrouping<(string name,bool field),Card> group)
            {
                var (name,field)=group.Key;
                string where=field?"Zone ":"Hand ";
                string indices=string.Join(", ",group.Select(c=>1+(field?Array.IndexOf(D.Me.Field,c):D.Me.Hand.IndexOf(c))).OrderBy(n=>n));
                string verb=form?(field?"Transform ":"Discard "):group.Count()>1?group.Count()+"× ":"";
                return verb+name+" ("+where+indices+")";
            }
            var sets=fusion.Chosen.GroupBy(c=>(CardName(c,mine),fusion.Field(c)));
            string payment=CardName(fusion.Spell,mine)+"  ·  "+string.Join("  +  ",sets.Select(Describe));
            int fee=D.Fee(target);
            return payment+(fee>0?"  +  "+fee+" LP":"");
        }

        void FusionMaterials(float x,float y,float width)
        {
            var target=fusion.Target;
            var m=D.Info(target);
            float span=350, left=x+28;
            PaintCard(new Rect(left+4,y+96,75,109),target,mine);
            Text(new Rect(left+96,y+91,span-113,43),CardName(target,mine),29,White,TextAnchor.MiddleLeft,caps,single:true);
            Text(new Rect(left+96,y+135,span-113,32),"ATK  "+m.Atk+"     DEF  "+m.Defense,20,Gold,TextAnchor.MiddleLeft,single:true);
            Text(new Rect(left+96,y+168,span-113,35),"Level "+m.Level,20,Mist,TextAnchor.MiddleLeft);
            Text(new Rect(left,y+212,span-24,83),Effect(target,mine),20,White,TextAnchor.UpperLeft,normal,fit:true);
            Fill(new Rect(left+span-5,y+90,1.5f,199),Line);
            var list=fusion.Materials;
            int across=Mathf.Clamp((int)((width-span-57)/142),5,7);
            int count=Math.Min(across,list.Count-first);
            float delta=Mathf.Min(164,(width-span-57)/count);
            float mid=left+span+(width-span-57)/2;
            for(int i=0;i<count;i++)
            {
                var card=list[first+i];
                bool picked=fusion.Chosen.Contains(card),fits=fusion.Fits(card);
                float center=mid+(i-(count-1)*.5f)*delta;
                var hit=new Rect(center-delta*.5f,y+78,delta,220);
                var rect=new Rect(center-48,y+94-(picked?7:0),96,140);
                PaintCard(rect,card,mine,picked);
                if(fusion.Field(card))
                {
                    int zone=Array.IndexOf(D.Me.Field,card);
                    bool defending=card.Pos=="def",ready=D.CanAttack(zone);
                    var statusKey=new Rect(rect.x-9,rect.yMax-28,rect.width+18,30);
                    Fill(statusKey,Night,6);
                    var tint=ready?Gold:defending?Ice:Mist;
                    Mark(statusKey.x+15,statusKey.center.y,19,defending?Glyph.Guard:Glyph.Attack,tint);
                    var note=defending?"Defense":ready?"Ready":card.Attacked?"Spent":"No attack";
                    Text(new Rect(statusKey.x+29,statusKey.y,statusKey.width-33,30),note,18,tint,TextAnchor.MiddleLeft,single:true);
                }
                if(!picked && !fits)Mark(rect.xMax-4,rect.y+5,22,Glyph.Again,Gold);
                if(picked)
                {
                    Fill(Square(rect.xMax-6,rect.y+14,34),Ink,18);
                    Mark(rect.xMax-6,rect.y+14,26,Glyph.Check,Gold);
                }
                Text(new Rect(hit.x+4,y+237,delta-8,30),CardName(card,mine),21,picked?Gold:White,single:true);
                Text(new Rect(hit.x+3,y+265,delta-6,31),(!fits&&!picked?"Swap · ":"")+SourceOf(card),19,picked?Gold:Mist,single:true);
                if(!Tap(hit))continue;
                fusion.Toggle(card);Sound("tap");return;
            }
            float start=Mathf.Max(284,left+259);
            if(list.Count>across)
            {
                if(Plain(new Rect(start,h-87,130,64),"More",Glyph.Right,20))
                {first=first+across>=list.Count?0:first+across;return;}
                start+=137;
            }
            float confirm=x+width-342;
            string bill=fusion.Chosen.Count>0?ReviewPrice():Price(target);
            string status=fusion.Full?"READY":fusion.Chosen.Count==0?"RECIPE":"SELECTED";
            Text(new Rect(start,h-101,confirm-start-12,32),status,17,Ice,TextAnchor.MiddleLeft,menuFont);
            Text(new Rect(start,h-70,confirm-start-17,63),bill,20,White,TextAnchor.UpperLeft,normal,fit:true);
            var action=new Rect(confirm,h-91,316,71);
            if(fusion.Full)
            {
                if(Primary(action,"Summon "+CardName(target,mine),mine,23,Glyph.Summon))
                {StartCoroutine(Act(fusion.Confirm()));return;}
            }
            else
            {
                Symbol(action,Glyph.Slash,Panel);
                Caption(Inset(action,8),"Select "+fusion.Remaining+(fusion.Remaining==1?" material":" materials"),Glyph.Lock,22,Mist);
            }
        }
    }
}
