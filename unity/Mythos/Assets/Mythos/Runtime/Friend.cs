using Mythos.Rules;
using UnityEngine;

namespace Mythos
{
    /// <summary>The line to a friend on another device, as the duel sees it. Whoever owns the connection brings it along with the session.</summary>
    public interface IFriendLine
    {
        /// <summary>Seconds the friend may still stay away, or null while they are there.</summary>
        float? Left { get; }
        /// <summary>The connection of this device is broken just now and is being made again.</summary>
        bool Broken { get; }
        /// <summary>Another duel is possible. When it is not, <see cref="Why"/> says why.</summary>
        bool Open { get; }
        string Why { get; }
        /// <summary>The friend would like a rematch; the local player would like one.</summary>
        bool Asked { get; }
        bool Asking { get; }
        void GiveUp();
        void Again();
        void Leave();
    }

    public sealed partial class MythosGame
    {
        IFriendLine friend;
        /// <summary>The duel on the table, for whoever watches over it.</summary>
        public Session Duel => match;
        public bool Resulting => page==Page.Result;

        /// <summary>Starts a duel against a friend, or the next one after a rematch. Their moves come through the session.</summary>
        public void Play(Session duel, Venue place, IFriendLine line)
        {
            Venue.Now=place;
            enabled=true;
            campaign=null;
            friend=line;
            StartGame(friendly:duel);
        }

        /// <summary>The question that the local player has to answer. The friend's questions are not theirs.</summary>
        Ask Asked => match.Human ? D.Ask : null;
        bool FriendAnswers => match.Friendly && !match.Over && D.Ask!=null && !match.Human;

        void LeaveFriend()
        {
            var line=friend;
            friend=null;
            line?.Leave();
        }

        static string FriendEnd(string why) => why switch
        {
            "resign"=>"Your friend gave up.",
            "left"=>"Your friend left the duel.",
            "gone"=>"Your friend did not come back within a minute.",
            "yield"=>"You gave up.",
            "late"=>"You were away for more than a minute.",
            _=>null
        };

        /// <summary>What the player should know about the friend just now: who is missing, or what is being thought about. Null if there is nothing to say.</summary>
        public string News
        {
            get
            {
                if(friend==null || match==null || match.Over || page!=Page.Duel)return null;
                if(friend.Broken)return "Your connection is broken. Trying again…";
                if(friend.Left is float left)return "Your friend is away   ·   "+Mathf.CeilToInt(left)+" s";
                if(match.Yielding)return "Giving up…";
                if(busy || !FriendAnswers)return null;
                return D.Ask.When switch { "draft"=>"Your friend drafts a player", "pick"=>"Your friend chooses who comes", "fall"=>"Your friend may bring their hero back",
                    _=>"Your friend may answer with a set card" };
            }
        }

        // One quiet line, clear of the controls at the top and of the question panel.
        void FriendNews()
        {
            if(!(News is string line))return;
            bool alarm=friend.Broken || friend.Left!=null;
            float width=TextWidth(line,21,null)+(alarm?86:60);
            var box=new Rect((w-width)*.5f,Asked!=null?124:7,width,43);
            Print(box,Cut.Panel,Opacity(Carbon,.78f));
            if(alarm)Mark(box.x+31,box.center.y,26,Glyph.Hour,Gold);
            Text(new Rect(box.x+(alarm?50:0),box.y,width-(alarm?66:0),box.height),line,21,alarm?Gold:White,single:true);
        }

        void FriendMenu()
        {
            Fill(new Rect(0,0,w,h),Opacity(Shade,.42f));
            var column=new Rect(w/2-188,h/2-267,376,80);
            bool Row(int i,string words,bool first=false,Glyph sign=Glyph.None)=>
                Key(new Rect(column.x,column.y+i*90,column.width,80),words,first,23,sign);
            if(Row(0,fastAttack?"My attack animations   1.5×":"My attack animations   1×",false,Glyph.Attack)){ChangeSpeed(true);return;}
            if(Row(1,fastRival?"Rival speed   1.5×":"Rival speed   1×",false,Glyph.Skip)){ChangeSpeed(false);return;}
            if(Row(2,"Continue",true) || OutsidePopup(new Rect(w/2-200,h/2-275,400,456))){paused=false;return;}
            if(!match.Over && Row(3,"Give up",false,Glyph.Close)){paused=false;friend?.GiveUp();return;}
            if(Row(4,"Leave",false,Glyph.Back))Home();
        }

        // The lower half of the result: whether the two want another duel.
        void FriendResult(float x,float y,float width)
        {
            var key=new Rect(x,y+267,width,79);
            bool open=friend!=null && friend.Open;
            if(open && !friend.Asking)
            {
                if(Primary(key,friend.Asked?"Your friend wants a rematch":"Rematch",mine,friend.Asked?24:27,Glyph.Again)){Sound("tap");friend.Again();}
            }
            else
            {
                Symbol(key,Glyph.Slash,Opacity(Carbon,.72f));
                key.xMax-=key.height*.25f;
                Text(key,open?"Waiting for your friend…":friend?.Why??"Your friend has left.",23,Mist,fit:true);
            }
            if(Plain(new Rect(x,y+363,width,71),Venue.Now!=null?Venue.Now.Back:"Home",Venue.Now!=null?Glyph.Back:Glyph.Home))Home();
        }

        /// <summary>For a duel that plays itself: called every frame, the computer moves for the local player too. True while the duel is on the table.</summary>
        public bool PlayAlone()
        {
            if(page!=Page.Duel || match==null)return false;
            if(!busy && !paused && !openingTable && Time.unscaledTime>=meetingUntil && Time.time>=nextAction && match.Human && !match.Due && !match.Over && !match.Yielding)
                StartCoroutine(Act(match.Advice()));
            return true;
        }
    }
}
