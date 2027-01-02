using System;
using UnityEngine;
using Mythos.Rules;

namespace Mythos
{
    public sealed partial class MythosGame
    {
        // The table streams behind the matchup. Tap anywhere to skip it.
        void Matchup()
        {
            if(board.IslandFight)
            {
                var header=new Rect(w*.5f-282,16,564,99);
                Print(header,Cut.Panel,ReadingInk);
                Crest(Square(header.x+55,header.center.y,68),mine);
                Crest(Square(header.xMax-55,header.center.y,68),theirs);
                Text(new Rect(header.x+97,header.y+6,370,39),match.Friendly?D.First==0?"YOU GO FIRST":"YOUR FRIEND GOES FIRST":Venue.Now!=null?Venue.Now.Title:"DAY "+campaign.Day+"    /    "+ShoreLocation().Name.ToUpperInvariant(),
                    21,Gold,TextAnchor.MiddleCenter,bold,single:true);
                Text(new Rect(header.x+95,header.y+37,374,56),Title(mine)+"   vs   "+Title(theirs),
                    32,White,TextAnchor.MiddleCenter,menuFont,single:true);
                if(Tap(new Rect(0,0,w,h)))meetingUntil=0;
                return;
            }
            Fill(new Rect(0,0,w,h),Ink);
            float width=w*.5f;
            for(int i=0;i<2;i++)
            {
                string key=match.Decks[i],file=key.ToLowerInvariant();
                float x=i*width;
                GUI.DrawTexture(new Rect(x,0,width,h),art.Get("lit_"+file),ScaleMode.ScaleAndCrop);
                float size=width*(key=="Kitchen"?.83f:.93f), bottom=h-153;
                GUI.DrawTexture(new Rect(x+(width-size)/2,24,size,bottom-25),art.Large("lobby/"+file,this),ScaleMode.ScaleToFit);
                Dusk(new Rect(x,h-268,width,268),1,true);
                float start=x+width*.18f;
                Crest(Square(start+40,h-117,77),key);
                float left=start+102;
                Text(new Rect(left,h-165,width*.75f-105,31),(i==0?"YOU":"RIVAL")+"    /    "+Method(key).ToUpperInvariant(),19,Gold,TextAnchor.MiddleLeft);
                Text(new Rect(left,h-132,width*.75f-110,73),Title(key),58,White,TextAnchor.MiddleLeft,caps,single:true);
            }
            Fill(new Rect(width-2,0,4,h),Gold);
            Fill(Square(width,h*.5f,126),Gold,64);
            Fill(Square(width,h*.5f,120),Ink,60);
            Text(Square(width,h*.5f,115),"VS",56,Gold,TextAnchor.MiddleCenter,caps);
            var firstSeat=new Rect(width-144,h-61,288,55);
            Fill(firstSeat,Night,7);
            Text(firstSeat,D.Player==0?"You go first":"Rival goes first",23,Gold);
            if(Tap(new Rect(0,0,w,h)))meetingUntil=0;
        }

        void ResultScreen()
        {
            string deck=D.Winner==1?theirs:mine;
            bool won=guided || D.Winner==0;
            float x=w*.061f,width=Mathf.Min(572,w*.433f),center=w*.715f;
            if(!Papered(false))
            {
                Backdrop(deck,false);
                Dusk(new Rect(0,0,w*.75f,h),1);
                Dusk(new Rect(0,h-190,w,190),.94f,true);
            }
            Mark(center,h*.481f,Mathf.Min(h*.8f,w*.47f),Glyph.Ring,Opacity(Gold,.25f));
            if(decisive!=null)
            {
                float size=Mathf.Min(h*.43f,w*.28f);
                PaintCard(new Rect(center-size*.5f,h*.09f,size,size*1.46f),decisive,deck);
                Text(new Rect(center-w*.23f,h*.762f,w*.46f,74),CardName(decisive,deck),43,White,TextAnchor.MiddleCenter,caps,single:true);
                if(finishPower!=null)
                    Text(new Rect(center-w*.22f,h*.762f+69,w*.44f,40),finishPower+"  ·  Final blow",25,Gold,single:true);
                else Stats(new Rect(center-148,h*.762f+69,359,40),decisive,deck,D.Winner??0);
            }
            else GUI.DrawTexture(new Rect(w*.45f,26,w*.52f,h-52),art.Large("lobby/"+deck.ToLowerInvariant(),this),ScaleMode.ScaleToFit);
            if(log){LogPanel();return;}
            if(Plain(new Rect(x-26,22,171,66),"Duel log",Glyph.Log)) {log=true;scroll=0;return;}
            float y=h*.5f-218;
            var accent=won?Gold:Mist;
            Mark(x+18,y+24,34,won?Glyph.Trophy:Glyph.Duel,accent);
            Text(new Rect(x+50,y,width-32,47),Title(mine)+"  vs  "+Title(theirs)+"     /     Turn "+D.Turn,23,accent,TextAnchor.MiddleLeft,single:true);
            Text(new Rect(x,y+43,width+25,116),guided?"Lesson clear":won?"Victory":D.Winner==null?"No winner":"Defeat",guided?79:97,White,TextAnchor.MiddleLeft,caps,single:true);
            Text(new Rect(x,y+170,width,82),finishReason,26,White,TextAnchor.UpperLeft,normal,fit:true);
            if(campaign!=null)
            {
                Text(new Rect(x,y+246,width,65),IslandOutcome(),23,Mist,TextAnchor.MiddleLeft,normal,fit:true);
                if(Primary(new Rect(x,y+337,width,79),campaign.Over?"Home":"Return to island",mine))
                { if(campaign.Over)Home();else EnterIsland(); }
                return;
            }
            if(match.Friendly){FriendResult(x,y,width);return;}
            string action=guided?"More practice":Practicing?"Practice again":"Rematch";
            if(Primary(new Rect(x,y+267,width,79),action,mine,27,guided?Glyph.Practice:Glyph.Again))
            {
                if(guided){Home();page=Page.Lessons;}
                else StartGame(false,Practicing?mine:null);
                return;
            }
            if(guided && Plain(new Rect(x,y+363,width*.51f,71),"Replay lesson",Glyph.Again))
            { StartGame(false,"Dragon");return; }
            string other=guided?null:Venue.Now?.Other;
            if(other!=null && Plain(new Rect(x,y+363,width*.51f,71),other,Glyph.Decks)){Venue.Now.Others();Home();return;}
            var home=guided||other!=null?new Rect(x+width*.56f,y+363,width*.44f,71):new Rect(x,y+363,width,71);
            if(Plain(home,Venue.Now!=null?Venue.Now.Back:"Home",Venue.Now!=null && other==null?Glyph.Marker:Glyph.Home))Home();
        }
    }
}
