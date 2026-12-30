using System;
using System.Collections.Generic;
using System.Linq;
using Mythos.Rules;
using UnityEngine;

namespace Mythos
{
    public sealed partial class MythosGame
    {
        const int GearRows=5;
        const string WindHelp="Spend one monster per turn to add its level. Exactly 12 summons Campanorex. Past 12, the clock wraps (13 becomes 1).";
        List<Card> windChoices;
        int windPage;
        string windLocked, windGoal;
        int FullHour => Book.Styles["Clockwork"].N;

        // Use the same landing point as the clock on the physical table.
        Rect ClockFace()
        {
            var spot=Board.DialSpot(0);
            var at=MapPosition(spot);
            float scale=MapPosition(spot+Vector3.right).x-at.x;
            return Square(at.x,at.y-.1f*scale,Mathf.Max(ActionSize(),2.42f*scale));
        }

        static bool OnDial(Rect face,Vector2 point) =>
            (point-face.center).sqrMagnitude<=face.width*face.width*.25f;

        Rect WindButton => new Rect(w-182,board.IslandFight?235:h*.34f+82,175,85);

        int? AfterWind(Card gear)
        {
            int slot=Array.IndexOf(D.Me.Field,gear);
            return slot>=0?D.Winds(slot):D.Winds(id:gear.Id);
        }

        string ClockHint()
        {
            if(D.Stood(0))return "Boss on field";
            if(D.Me.Extra.Count==0)return "No boss left";
            if(D.Me.Pulled)return "Used this turn";
            if(D.Me.Barred)return "Blocked";
            if(board.PreviewHour is int hour && selected?.Slug!=null)
                return hour<D.Me.Count?"Wrap to "+hour: D.Me.Count+" + "+Info(selected).Level+" = "+hour;
            if(extraReady)return "Summon now";
            int left=FullHour-D.Me.Count;
            if(!D.Me.Hand.Exists(c=>c.Slug!=null) && !Array.Exists(D.Me.Field,c=>c!=null && !c.Token))return "No gears";
            if(!D.Free(0).HasValue && D.Me.Hand.Exists(c=>c.Slug!=null && Info(c).Level==left))return "Free a zone";
            return left<3?"Can’t hit 12":left+" to go";
        }

        // Keep the banked hour legible even while a hand card previews the next one.
        bool WindKey()
        {
            var r=WindButton;
            bool ready=board.PreviewHour is int next?next==FullHour:extraReady && !D.Me.Pulled;
            bool locked=match.WindLock()!=null;
            var face=Inset(r,2);
            InkButton(face,ready!=Pressed(r),Pressed(r),Hover(r));
            var ink=ready!=Pressed(r)?Ink:White;
            var accent=ink==Ink?Ink:Gold;
            Mark(r.x+26,r.y+28,30,locked?Glyph.Lock:Glyph.Hour,accent);
            Headline(new Rect(r.x+46,r.y+7,118,39),"Wind  "+D.Me.Count+"/"+FullHour,24,ink,TextAnchor.MiddleLeft,bold);
            Text(new Rect(r.x+12,r.y+42,r.width-24,34),ClockHint(),21,accent,single:true);
            return Tap(r);
        }

        void ReviewWind(Card gear)
        {
            if(gear!=null && gear!=selected)
            {
                ClearChoice();
                Select(gear);
            }
            if(gear!=null && owner==0 && options.Exists(o=>o.Move.A=="wind"))
            {
                // Preview only. Act is called by the separate confirmation in the drawer.
                extra=false;
                board.Preview(gear);
                CanOfferActions();
                payments=options.FindAll(o=>o.Move.A=="wind");
                primaryChoice=null;
                focusTarget=null;
                aiming=false;
                readingDetails=true;
                first=0;
                windChoices=null;
                Sound("tap");
                return;
            }
            ClearChoice();
            LowerHand(false);
            extra=false;
            windPage=0;
            windLocked=match.WindLock();
            windGoal=windLocked??match.WindGoal();
            windChoices=new List<Card>();
            if(windLocked==null)
            {
                // Exact hits first, then moves leaving a reachable level. Never select for the player.
                int Rank(Card c)
                {
                    if(AfterWind(c) is not int next)return 4;
                    if(next==FullHour)return 0;
                    if(next<D.Me.Count)return 3;
                    return FullHour-next<3?2:1;
                }
                windChoices.AddRange(D.Me.Hand.Concat(D.Me.Field)
                    .Where(c=>c?.Slug!=null && !c.Token).OrderBy(Rank));
                if(gear!=null && !D.Me.Extra.Contains(gear))
                    windLocked=match.WindLock(gear);
            }
            Sound("tap");
        }

        string GearPlan(int hour)
        {
            int left=FullHour-hour;
            if(left==0)return "Summon now";
            if(hour<D.Me.Count)return "Wrap to "+hour;
            if(left<3)return "Leaves "+left+" · Wrap next";
            return left+" to go";
        }

        void ChooseGear()
        {
            int total=windChoices.Count;
            int firstRow=windPage*GearRows;
            int rows=Math.Min(total-firstRow,GearRows);
            bool pages=total>GearRows;
            float width=Mathf.Min(w*.55f,692);
            var panel=new Rect(14,13,width,203+rows*76+(pages?72:0));
            int at=D.Me.Count;
            Print(panel,Cut.Panel,Opacity(Carbon,.89f));
            bool locked=windLocked!=null;
            Mark(panel.x+43,panel.y+43,46,locked?Glyph.Lock:Glyph.Hour,Gold);
            Headline(new Rect(panel.x+81,panel.y+12,width-177,57),"Wind   "+at+" / "+FullHour,34,White,TextAnchor.MiddleLeft);
            var cancel=Square(panel.xMax-48,panel.y+42,75);
            Mark(cancel.center.x,cancel.center.y,31,Glyph.Close,Hover(cancel)?Gold:White);
            if(Tap(cancel) || OutsidePopup(panel))
            {ClearChoice();Sound("tap");return;}
            float x=panel.x+24;
            string goal=locked?(total>0?"Choose a different monster.":"Wind unavailable"):windGoal;
            string help=windLocked??WindHelp;
            if(locked && D.Stood(0))
            {
                goal=windLocked;
                help="The clock resets after a summon. You can only have one Campanorex on your field.";
            }
            Text(new Rect(x,panel.y+73,width-48,41),goal,25,Gold,TextAnchor.MiddleLeft,bold,single:true);
            Text(new Rect(x,panel.y+115,width-48,68),help,23,White,TextAnchor.UpperLeft,normal,fit:true);
            for(int i=0;i<rows;i++)
            {
                var c=windChoices[firstRow+i];
                int? next=AfterWind(c);
                int zone=Array.IndexOf(D.Me.Field,c);
                int level=Info(c).Level;
                var r=new Rect(panel.x+12,panel.y+184+i*76,width-24,76);
                var tile=Inset(r,3);
                bool ready=next==FullHour;
                var tint=ready?Gold:next.HasValue?White:Mist;
                Print(tile,Cut.Key,Opacity(ready?Brass:Ice,Hover(r)||Pressed(r)?.29f:ready?.20f:.11f));
                PaintCard(new Rect(r.x+16,r.y+12,36,52),c,mine);
                string origin=zone<0?"Hand "+(1+D.Me.Hand.IndexOf(c)):"Zone "+(zone+1);
                float col=r.width*.42f;
                Text(new Rect(r.x+68,r.y+6,col-68,33),CardName(c,mine),24,White,TextAnchor.MiddleLeft,bold,single:true);
                Text(new Rect(r.x+68,r.y+36,col-68,30),origin+"   ·   Level "+level,20,Mist,TextAnchor.MiddleLeft,single:true);
                Text(new Rect(r.x+col,r.y,r.width*.255f,76),at+" + "+level+" = "+(at+level),
                    25,tint,single:true);
                Text(new Rect(r.x+r.width*.685f,r.y,r.width*.315f-48,76),next is int after?GearPlan(after):"Zone full",
                    21,tint,TextAnchor.MiddleCenter,bold,fit:true);
                Mark(r.xMax-27,r.center.y,26,ready?Glyph.Summon:next.HasValue?Glyph.Right:Glyph.Lock,tint);
                if(!Tap(r))continue;
                if(next.HasValue)ReviewWind(c);
                else {windLocked=match.WindLock(c);Sound("tap");}
                return;
            }
            if(pages)
            {
                float y=panel.yMax-79;
                if(windPage>0 && TableKey(new Rect(x,y,156,70),"Previous",Glyph.Left))
                {windPage--;Sound("tap");}
                if(firstRow+rows<total && TableKey(new Rect(panel.xMax-180,y,156,70),"More",Glyph.Right))
                {windPage++;Sound("tap");}
            }
        }
    }
}

