using Mythos.Rules;
using UnityEngine;

namespace Mythos
{
    public sealed partial class MythosGame
    {
        // Six columns in the same order as shore-icons.mjs.
        enum ShoreIcon
        {
            Help, Zoom, Wide, Map, Follow, Leave,
            Abandon, Sights, Regions, Duel, Explore, Ticket,
            Baker, Rescue, Day, Night, Alive, Wins,
            Tide, Time, Compass, Close, Previous, Next
        }

        bool shoreHelp;
        static Color ShoreGlass => Opacity(Carbon,.55f);

        void ShoreMark(float x,float y,float size,ShoreIcon sign)
        {
            if(Event.current.type!=EventType.Repaint)return;
            int i=(int)sign;
            GUI.DrawTextureWithTexCoords(Square(x,y,size),art.Get("ShoreIcons"),
                new Rect((i%6)/6f,1-(i/6+1)/4f,1/6f,1/4f));
        }

        void ToggleShoreHelp()
        {
            shoreHelp=!shoreHelp;
            GuideStick(shoreHelp && !island.Overview);
            Sound("tap");
        }

        // The touch rectangle stays put when a label expands.
        bool ShoreButton(Rect hit,ShoreIcon sign,string title,bool action=false)
        {
            bool down=Pressed(hit),hot=!shoreTouch && Hover(hit);
            bool top=hit.y<90;
            bool show=shoreHelp || hot;
            float x=hit.center.x,y=hit.center.y;
            float diameter=Mathf.Min(hit.width,top?74:92);
            if(show)
            {
                float room=Mathf.Min(top?120:208,hit.width);
                float span=Mathf.Clamp(TextWidth(title,20,bold)+20,diameter,room);
                float tall=Mathf.Min(top?86:108,hit.height);
                var glass=new Rect(x-span/2,y-tall/2,span,tall);
                Fill(glass,Opacity(Carbon,down?.81f:.68f),16);
                float textY=glass.yMax-31;
                Text(new Rect(glass.x+5,textY,span-10,28),title,20,down?Gold:White,
                    TextAnchor.MiddleCenter,bold,single:true);
                y-=top?13:14;
                diameter*=.86f;
            }
            else
            {
                if(action || down)Fill(Square(x,y,diameter*.92f),Opacity(down?Gold:Carbon,down?.37f:.17f),diameter*.46f);
                GUI.DrawTexture(Square(x,y,diameter),art.Get("ShoreGlass"));
            }
            ShoreMark(x,y+(down?2:0),diameter*(down?.64f:.71f),sign);
            return Tap(hit) && !dismissingRisk;
        }

        bool ShoreTools()
        {
            // Keep a small group in the leading corner, outside the play area.
            bool rising=campaign.Radius>campaign.Safe,finalCircle=campaign.Day>=5;
            string tide=finalCircle?"Last":rising?"Now":Mathf.CeilToInt(campaign.TimeLeft)+"s";
            Fill(new Rect(15,shoreHelp?6:20,322,shoreHelp?85:56),ShoreGlass,18);
            void Counter(float x,float width,ShoreIcon sign,string value,string caption,Color ink)
            {
                float y=shoreHelp?34:48;
                ShoreMark(x+18,y,40,sign);
                Text(new Rect(x+37,y-19,width-36,38),value,25,ink,TextAnchor.MiddleLeft,bold,single:true);
                if(shoreHelp)Text(new Rect(x-2,57,width,30),caption,18,White,TextAnchor.MiddleCenter,bold,single:true);
            }
            Counter(23,67,ShoreIcon.Day,campaign.Day.ToString(),"Day",White);
            Counter(91,67,ShoreIcon.Alive,(campaign.Rivals.Count+1).ToString(),"Alive",White);
            Counter(159,66,ShoreIcon.Wins,campaign.Wins.ToString(),"Wins",White);
            Counter(226,102,rising?ShoreIcon.Tide:ShoreIcon.Time,tide,
                rising?"Rising":finalCircle?"Final ring":"Tide in",rising || campaign.TimeLeft<12?TideInk:Ice);

            if(shoreHelp)ShoreGuide();
            Rect Top(float centre)=>new Rect(centre-60,1,120,94);
            if(ShoreButton(Top(406),ShoreIcon.Abandon,"Abandon run")){AskAbandonRun();return true;}
            if(ShoreButton(Top(w-465),shoreHelp?ShoreIcon.Close:ShoreIcon.Help,shoreHelp?"Hide labels":"Help"))
            {ToggleShoreHelp();return true;}
            if(island.Overview)
            {
                if(ShoreButton(Top(w-338),showSights?ShoreIcon.Regions:ShoreIcon.Sights,showSights?"Regions":"Sights"))
                {warnedSite=-1;showSights=!showSights;Sound("tap");return true;}
            }
            else if(ShoreButton(Top(w-338),island.Close?ShoreIcon.Wide:ShoreIcon.Zoom,island.Close?"Wide":"Zoom"))
            {island.Close=!island.Close;Sound("tap");return true;}
            if(ShoreButton(Top(w-206),island.Overview?ShoreIcon.Follow:ShoreIcon.Map,island.Overview?"Follow":"Map"))
            {ReleaseStick();warnedSite=-1;island.Overview=!island.Overview;Sound("tap");return true;}
            if(ShoreButton(Top(w-80),ShoreIcon.Leave,"Save & exit"))
            {SaveIsland();Home();return true;}
            return false;
        }

        // Help occupies the gap between Abandon and the map tools. It never takes a tap.
        void ShoreGuide()
        {
            float width=Mathf.Min(236,w-1011);
            var box=new Rect((w-59-width)*.5f,9,width,77);
            Fill(box,ShoreGlass,14);
            if(island.Overview)
            {
                bool next=campaign.Tomorrow<campaign.Safe;
                float x=box.center.x-65,y=box.center.y-(next?16:0);
                Fill(new Rect(x,y-2,32,4),Ice);
                Text(new Rect(x+43,y-15,94,30),"Safe now",20,White,TextAnchor.MiddleLeft,single:true);
                if(!next)return;
                for(int i=0;i<3;i++)Fill(new Rect(x+i*12,y+30,8,4),Gold);
                Text(new Rect(x+43,y+17,94,30),"Next ring",20,White,TextAnchor.MiddleLeft,single:true);
                return;
            }
            bool keys=keyboardWalking || !shoreTouch;
            Text(new Rect(box.x+5,16,width-10,29),keys?"Move":"Drag to move",20,Gold,single:true);
            Text(new Rect(box.x+5,48,width-10,30),keys?"WASD or arrows":"Lower left",20,White,single:true);
        }

        void PlaceHint(string name,string hint,string deck)
        {
            float span=Mathf.Clamp(Mathf.Max(TextWidth(name,23,bold),TextWidth(hint,19,normal))+106,240,412);
            var pane=new Rect((w-span)*.5f,h-113,span,94);
            Fill(pane,ShoreGlass,20);
            Crest(Square(pane.x+43,pane.center.y,61),deck);
            Text(new Rect(pane.x+89,pane.y+6,span-104,33),name,23,White,TextAnchor.MiddleLeft,bold,single:true);
            Text(new Rect(pane.x+89,pane.y+39,span-104,48),hint,19,Gold,TextAnchor.MiddleLeft,normal,fit:true);
        }

        void RoutePill(int seconds)
        {
            var goal=Site(selectedSite,routeToSight);
            bool danger=crossesTide || campaign.TideAt(goal.x,goal.z,seconds)!=Campaign.Risk.None;
            var box=new Rect(w/2-162,h-96,324,60);
            Fill(box,ShoreGlass,29);
            ShoreMark(box.x+29,box.center.y,43,danger?ShoreIcon.Tide:ShoreIcon.Compass);
            Text(new Rect(box.x+53,box.y,164,60),PlaceName(selectedSite,routeToSight),22,White,TextAnchor.MiddleLeft,bold,single:true);
            Text(new Rect(box.x+219,box.y,90,60),(danger?"! ":"")+seconds+"s",23,danger?TideInk:Ice,TextAnchor.MiddleCenter,bold,single:true);
        }

        ShoreIcon VisitSign(int site)
        {
            if(FindBaker(site))return ShoreIcon.Baker;
            if(site==Campaign.NeonCity && campaign.ShowTicket)return ShoreIcon.Ticket;
            if(campaign.Visited(site))return ShoreIcon.Explore;
            return site==Campaign.Fairground?ShoreIcon.Ticket:site==Campaign.NeonCity?ShoreIcon.Baker:ShoreIcon.Explore;
        }
    }
}
