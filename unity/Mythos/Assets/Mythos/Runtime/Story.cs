using System;
using System.Linq;
using Mythos.Rules;
using UnityEngine;

namespace Mythos
{
    public sealed partial class MythosGame
    {
        const string IslandKey="mythos.island.1";
        Campaign campaign;
        IslandView island;
        Vector3 destination;
        int nearest;
        float nextSave;
        bool introduction;
        bool showSights,routeToSight;
        int selectedSite=-1;
        const int StationSite=7;
        string invited;
        bool QuayOpen => IslandView.Street.sqrMagnitude<=campaign.Safe*campaign.Safe;
        int MapSites => !showSights && QuayOpen ? StationSite+1 : StationSite;
        Vector3 Site(int n) => n==StationSite?IslandView.Street:
            island.Terrain.Entrance(n+(showSights?island.Terrain.Centers.Length:0));
        bool FollowingSite(int n) => selectedSite==n && (n==StationSite || routeToSight==showSights) && island.Path.Count>0;
        string PlaceName(int n,bool sight)
        {
            if(n==StationSite)return "Duel station";
            if(sight)return TerrainMap.Names[n];
            var regions=Book.Data.Map("lands");
            return regions.Map(regions.Names[n]).Text("name");
        }
        Rect SiteLabel(int i)
        {
            // Keep the extra station stop beside Neon City, clear of the two HUD corners.
            float offset=Mathf.Min(w*.5f-109,h*.65f);
            float x=w*.5f+(i==0?h*.068f:i<=3?offset:-offset);
            float y=i switch {
                0=>h-38,
                1 or 6=>h*.756f,
                2 or 5=>h*.422f,
                StationSite=>h*.56f,
                _=>h*.196f
            };
            return new Rect(x-97,y-27,194,54);
        }
        Rect SiteHit(int i) => Inset(SiteLabel(i),-10);

        Rect PlayerBounds()
        {
            var player=MapPosition(island.Heroes[0].position);
            var top=MapPosition(island.Heroes[0].position+Vector3.up*IslandView.WalkerHeight);
            float head=Mathf.Min(top.y-21,player.y-45);
            return Rect.MinMaxRect(player.x-34,head,player.x+34,player.y+21);
        }

        // The marker shifts clear of the player or moves to an edge. Hit the final artwork.
        Rect RivalMarker(int i,Rect playerArea,out bool edge)
        {
            var hero=island.Heroes[i];
            var feet=MapPosition(hero.position);
            var pt=MapPosition(hero.position+Vector3.up*IslandView.WalkerHeight);
            bool belowMenu=pt.x<365 || pt.x>w-484;
            edge=!island.Overview && (pt.x<54 || pt.x>w-54 || pt.y<(belowMenu?168:82) || feet.y>h-120);
            if(edge)
            {
                float x=Mathf.Clamp(feet.x,29,w-29),y=Mathf.Clamp(pt.y-22,115,h-150);
                // When the header forces a marker down, place it beside
                // the visible duelist. RivalAt uses the same final position.
                if(Mathf.Abs(x-feet.x)<40 && y+21>pt.y && y-21<feet.y)
                    x+=x<w*.5f?56:-56;
                return Square(x,y,40);
            }
            float size=island.Overview?35:40;
            var crest=new Rect(pt.x-size/2,pt.y-size-3,size,size);
            if(crest.Overlaps(playerArea))
            {
                crest.x=pt.x>playerArea.center.x?playerArea.xMax+5:playerArea.x-5-size;
                crest.y+=18;
            }
            return crest;
        }

        int RivalAt(Vector2 point)
        {
            int target=-1;
            float best=38*38;
            var player=PlayerBounds();
            for(int i=1;i<island.Heroes.Length;i++)
            {
                var crest=RivalMarker(i,player,out _);
                float distance=(point-crest.center).sqrMagnitude;
                if(distance>best)continue;
                target=i;
                best=distance;
            }
            return target;
        }

        void SitePointers()
        {
            if(Event.current.type!=EventType.Repaint)return;
            for(int i=0;i<MapSites;i++)
            {
                var button=SiteLabel(i);
                var point=MapPosition(island.Terrain.Ground(Site(i)));
                var line=point-button.center;
                bool active=FollowingSite(i) || Hover(SiteHit(i));
                var color=active?Gold:i==StationSite?Ice:new Color(.92f,.95f,1,.72f);
                var matrix=GUI.matrix;
                GUI.matrix=matrix*Matrix4x4.TRS(button.center,Quaternion.Euler(0,0,Mathf.Atan2(line.y,line.x)*Mathf.Rad2Deg),Vector3.one);
                Fill(new Rect(0,-2,line.magnitude,4),Shade);
                Fill(new Rect(0,-1,line.magnitude,2),color);
                GUI.matrix=matrix;
                Fill(Square(point.x,point.y,13),Deep,7);
                Fill(Square(point.x,point.y,8),color,4);
            }
        }
        void Story()
        {
            showUntil=0;
            var save=PlayerPrefs.GetString(IslandKey,"");
            if(save.Length>0)
            {
                try
                {
                    campaign=JsonUtility.FromJson<Campaign>(save);
                    campaign.UpgradeMap();
                    if(campaign.Rivals==null || campaign.Over || !decks.Contains(campaign.Player) ||
                       campaign.Rivals.Any(r=>!decks.Contains(r))) throw new FormatException();
                    campaign.NightDuels?.RemoveAll(d=>!decks.Contains(d.Winner) || !decks.Contains(d.Loser));
                    mine=campaign.Player;
                    if(!string.IsNullOrEmpty(campaign.Encounter))
                    {
                        theirs=campaign.Encounter;
                        introduction=false;
                        EnterIsland(true);
                        return;
                    }
                    campaign.Encounter=campaign.DuelSave=null;
                }
                catch(Exception e) { Debug.LogWarning(e.Message); campaign=null; }
            }
            introduction=campaign==null;
            if(campaign==null)
            {
                campaign=Campaign.New(mine,UnityEngine.Random.Range(1,int.MaxValue));
                campaign.PlayerList=preview?null:EquippedList(mine);
            }
            EnterIsland();
        }

        void EnterIsland(bool resume=false)
        {
            board.ResetTable();
            match=null;
            page=Page.Island;
            if(island && island.Ready)island.ResumeWalk(campaign);
            else
            {
                art.Clear();
                island=new GameObject("The Crown").AddComponent<IslandView>();
                island.Overview=island.Introduction=introduction;
                island.StartCoroutine(LoadIsland(island,resume));
            }
            destination=new Vector3(campaign.X,0,campaign.Z);
            nearest=selectedSite=-1;
            invited=null;
            showSights=false;
            paused=false;
            SaveIsland();
        }

        System.Collections.IEnumerator LoadIsland(IslandView view,bool resume)
        {
            yield return view.Draw(campaign,board.Eye,art);
            if(!resume || page!=Page.Island || view!=island)yield break;
            StartGame(true);
            if(page==Page.Island)
            {
                campaign.Encounter=campaign.DuelSave=null;
                SaveIsland();
            }
        }

        void CloseIsland()
        {
            if(island)Destroy(island.gameObject);
            island=null;
            campaign=null;
            introduction=false;
            board.DuelCamera();
        }

        void SaveIsland()
        {
            if(campaign==null || preview || introduction) return;
            if(campaign.Over) PlayerPrefs.DeleteKey(IslandKey);
            else
            {
                if(match!=null && campaign.Encounter!=null) campaign.DuelSave=match.Save();
                PlayerPrefs.SetString(IslandKey,JsonUtility.ToJson(campaign));
            }
            PlayerPrefs.Save();
            nextSave=Time.unscaledTime+4;
        }

        void OnApplicationPause(bool away) { if(away) SaveIsland(); }
        void OnApplicationQuit() => SaveIsland();

        void ResolveIsland()
        {
            campaign.Settle(D.Winner==0);
            SaveIsland();
        }

        string IslandOutcome() => campaign.Lost?"Your run ended on day "+campaign.Day+"."
           :campaign.Over?"You hold the Crown.":"Day "+campaign.Day+" begins. "+
                (campaign.Rivals.Count==1?"One rival remains.":campaign.Rivals.Count+" rivals remain.");

        // The first seven landmarks are the region centres. The outer sights use the same order.
        static readonly string[] ShoreNotes = {
            "Dragon tracks climb the peak.\nOnly the rider’s footprints return.",
            "Lanterns hang from the roots.\nSomething below is still awake.",
            "Eight pillars cast nine shadows.\nThe extra one points out to sea.",
            "The towers echo your footsteps\none step before your boots land.",
            "A ticket flutters under the big top.\nIt admits one dragon and a guest.",
            "The windows light up with a score.\nBoth teams claim they won.",
            "The keeper left the lamp burning\nfor a boat with no crew.",
            "A boot print in cooling lava.\nThe next one is on the far bank.",
            "Fox tracks pass under every gate.\nThey stop at your heels.",
            "The aqueduct ran dry years ago.\nIts arches still roar at high tide.",
            "The telescope points to a star\nmissing from every chart.",
            "The miller once staked a year’s bread\non a single card.",
            "Three turbines power the beacon.\nA ship answers from the mist.",
            "Twelve stones hum in tune\nwith the crystal at the Crown."
        };

        (string Name, string Note) ShoreLocation()
        {
            var at=board.IslandFight?new Vector3(campaign.X,0,campaign.Z):island.Heroes[0].position;
            at.y=0;
            if(IslandView.AtStation(campaign))
                return ("Neon City   /   Duel station","The ferry bell rings twice.\nThe next challenger steps off the quay.");
            if(at.sqrMagnitude<16)
                return ("The Crown","The crystal marks the final safe circle.\nBeat your last rival to claim the Crown.");
            var map=island.Terrain;
            int land=map.Region(at),sight=land-map.Centers.Length;
            var regions=Book.Data.Map("lands");
            string name=sight>=0?TerrainMap.Names[sight]:regions.Map(regions.Names[land]).Text("name");
            var place=sight>=0?map.Outposts[sight]:map.Centers[land];
            // The tallest landmark blocks the path up to 3.9 units from its centre.
            return (name,(at-place).sqrMagnitude<4.5f*4.5f?ShoreNotes[land]:null);
        }

        Rect DiscoveryBox => new Rect(w-368,h-110,352,96);

        Rect NightBox()
        {
            int count=campaign.NightDuels?.Count??0;
            float height=40+25*count;
            return count==0?default:new Rect(16,h-height-14,252,height);
        }

        void NightReport()
        {
            var results=campaign.NightDuels;
            if(results==null || results.Count==0)return;
            var box=NightBox();
            Fill(box,Deep,8);
            Text(new Rect(box.x+16,box.y+5,box.width-32,26),"Last night’s duels",19,Gold,TextAnchor.MiddleLeft);
            for(int i=0;i<results.Count;i++)
            {
                var duel=results[i];
                Text(new Rect(box.x+16,box.y+31+i*25,box.width-32,25),Title(duel.Winner)+" beat "+Title(duel.Loser),
                    20,White,TextAnchor.MiddleLeft,normal,single:true);
            }
        }

        void Walk()
        {
            if(!island || paused || campaign.Over) return;
            if(introduction){island.Follow(campaign,Time.deltaTime);return;}
            float dt=Time.deltaTime;
            var pos=island.Heroes[0].position; pos.y=0;
            if(Input.GetMouseButtonDown(0))
            {
                var mouse=Input.mousePosition;
                float xUI=(mouse.x-area.x)/unit,yUI=(area.yMax-mouse.y)/unit;
                bool hud=yUI<94 && (xUI<309 || xUI>w-431);
                if(island.Overview)
                {
                    var point=new Vector2(xUI,yUI);
                    if(NightBox().Contains(point) || DiscoveryBox.Contains(point) &&
                        (ShoreLocation().Note!=null || selectedSite>=0 && island.Path.Count>0))hud=true;
                    for(int i=0;i<MapSites;i++) if(SiteHit(i).Contains(point))hud=true;
                }
                if(!hud && (island.Overview || yUI<h-124))
                {
                    selectedSite=-1;
                    int rival=RivalAt(new Vector2(xUI,yUI));
                    var goal=rival>0 ? island.Heroes[rival].position :
                        island.Terrain.TapPoint(board.Eye.ScreenPointToRay(mouse));
                    island.Terrain.Route(pos,goal,island.Path);
                }
            }
            float x=(Input.GetKey(KeyCode.D)||Input.GetKey(KeyCode.RightArrow)?1:0)-(Input.GetKey(KeyCode.A)||Input.GetKey(KeyCode.LeftArrow)?1:0);
            float z=(Input.GetKey(KeyCode.W)||Input.GetKey(KeyCode.UpArrow)?1:0)-(Input.GetKey(KeyCode.S)||Input.GetKey(KeyCode.DownArrow)?1:0);
            var direction=new Vector3(x,0,z);
            if(direction.sqrMagnitude>0)
            {
                selectedSite=-1;
                island.Path.Clear();
                destination=pos+direction.normalized*.24f;
                if (!island.Terrain.Open(destination)) destination=pos;
            }
            else
            {
                while (island.Path.Count>0 && (pos-island.Path.Peek()).sqrMagnitude<.014f) island.Path.Pop();
                destination=island.Path.Count>0 ? island.Path.Peek() : pos;
            }
            island.Move(0,destination,IslandView.Jog);
            var now=island.Heroes[0].position;
            campaign.X=now.x; campaign.Z=now.z;
            int day=campaign.Day;
            campaign.Advance(dt);
            if(day!=campaign.Day)
            {
                if(selectedSite==StationSite && !QuayOpen)
                {
                    selectedSite=-1;
                    island.Path.Clear();
                }
                island.PlanRoutes(campaign);
                SaveIsland();
            }
            float closest=2.36f;
            nearest=-1;
            for(int i=1;i<island.Heroes.Length;i++)
            {
                island.Patrol(i,campaign);
                float distance=(island.Heroes[i].position-now).magnitude;
                if(distance<closest) { closest=distance;nearest=i-1; }
            }
            if(IslandView.AtStation(campaign) && !campaign.Over)
            {
                if(!campaign.Rivals.Contains(invited))invited=campaign.Rivals[Mathf.Max(0,nearest)];
                nearest=campaign.Rivals.IndexOf(invited);
                if(selectedSite==StationSite && island.Path.Count==0)
                {
                    selectedSite=-1;
                    island.Overview=false;
                    Sound("tap");
                }
            }
            else invited=null;
            island.Partner=invited==null && nearest>=0?nearest+1:-1;
            island.Follow(campaign,dt);
            if(Time.unscaledTime>=nextSave || campaign.Over) SaveIsland();
            if(!island.Overview && nearest>=0 && (Input.GetKeyDown(KeyCode.Space)||Input.GetKeyDown(KeyCode.Return))) Challenge();
        }

        void Challenge()
        {
            if(nearest<0 || campaign.Over || !island) return;
            theirs=campaign.Rivals[nearest];
            campaign.Challenge(theirs);
            StartGame();
            if(page==Page.Island)campaign.Encounter=null;
        }

        Vector2 MapPosition(Vector3 pos)
        {
            var at=board.Eye.WorldToScreenPoint(pos);
            return new Vector2((at.x-area.x)/unit,(area.yMax-at.y)/unit);
        }

        int ShowPath()
        {
            if(island.Path.Count==0)return 0;
            var previous=island.Heroes[0].position;
            previous.y=0;
            float spacing=island.Overview?1.27f:.61f;
            float d=spacing,total=0;
            foreach(var corner in island.Path)
            {
                float length=(corner-previous).magnitude;
                total+=length;
                while(d<length)
                {
                    var q=island.Terrain.Ground(Vector3.Lerp(previous,corner,d/length));
                    var point=MapPosition(q);
                    Fill(Square(point.x,point.y,9),Ink,5);
                    Fill(Square(point.x,point.y,6),White,3);
                    d+=spacing;
                }
                d-=length;
                previous=corner;
            }
            var at=MapPosition(island.Terrain.Ground(previous));
            Fill(new Rect(at.x-11,at.y-11,22,22),Ink,11);
            Fill(new Rect(at.x-9,at.y-9,18,18),Ice,9);
            Fill(new Rect(at.x-5,at.y-5,10,10),Ink,5);
            return selectedSite<0?0:Mathf.Max(1,Mathf.CeilToInt(total/IslandView.Jog));
        }

        void RouteTime(Rect box,int seconds)
        {
            Mark(box.x+19,box.center.y,29,Glyph.Marker,Ice);
            float left=box.x+40,room=box.width-44;
            Text(new Rect(left,box.center.y-35,room,36),PlaceName(selectedSite,routeToSight),22,White,TextAnchor.MiddleLeft,bold,single:true);
            Text(new Rect(left,box.center.y-1,room,35),"Arrive in "+seconds+"s",19,Ice,TextAnchor.MiddleLeft,single:true);
        }

        bool MapButton(Rect r,string caption,float size=23,Glyph glyph=Glyph.None)
        {
            Caption(ButtonFace(r,Panel),caption,glyph==Glyph.None?Icon(caption):glyph,size,White);
            return Tap(new Rect(r.x-4,r.y-10,r.width+8,r.height+20));
        }

        void IslandHud()
        {
            if(!island) return;
            if(!island.Ready)
            {
                Fill(new Rect(-area.x/unit,(area.yMax-Screen.height)/unit,Screen.width/unit,Screen.height/unit),Porcelain);
                float x=w*.5f,y=h*.5f;
                Crest(Square(x,y-58,94),mine);
                Text(new Rect(x-300,y+3,600,67),"THE LAST SHORE",40,Slate,TextAnchor.MiddleCenter,menuFont);
                Fill(new Rect(x-182,y+88,364,6),Line,3);
                Fill(new Rect(x-182,y+88,364*island.Loaded,6),Tone(mine),3);
                return;
            }
            if(campaign.Over)
            {
                Fill(new Rect(0,0,w,h),Shade);
                Text(new Rect(20,h*.4f,w-40,74),"Lost to the tide",52,White,TextAnchor.MiddleCenter,display);
                if(Key(new Rect(w*.5f-140,h*.56f,280,69),"Home",true)) Home();
                return;
            }
            if(introduction)
            {
                float wide=Mathf.Min(594,w*.48f),x=w*.06f,y=h*.5f-250;
                PanelBox(new Rect(x,y,wide,500),Tone(mine));
                Crest(new Rect(x+38,y+32,73,73),mine);
                Text(new Rect(x+136,y+32,wide-299,73),Title(mine)+"   /   "+Method(mine),23,Gold,TextAnchor.MiddleLeft,single:true);
                if(Plain(new Rect(x+wide-159,y+28,140,81),"Back",Glyph.Back,23)){Home();return;}
                Text(new Rect(x+38,y+104,wide-62,82),"The Last Shore",58,White,TextAnchor.MiddleLeft,display);
                Text(new Rect(x+38,y+190,wide-76,78),DeckInfo(mine).Text("story"),23,Gold,TextAnchor.MiddleLeft,normal);
                Text(new Rect(x+38,y+268,wide-76,114),"Eight duelists. One crown. The tide rises every night. Stay inside the blue ring.\nTap to walk or use WASD. Meet a rival or choose Duel station on the map.",22,Mist,TextAnchor.MiddleLeft,normal,fit:true);
                if(Primary(new Rect(x+38,y+398,wide-76,70),"Enter the island",mine))
                { introduction=island.Introduction=island.Overview=false; SaveIsland(); }
                return;
            }
            if(island.Overview)SitePointers();
            int arrival=ShowPath();
            var playerArea=PlayerBounds();
            if(island.Overview)
            {
                // Keep the walker readable above the terrain and the dotted route.
                var hero=island.Heroes[0];
                var at=MapPosition(hero.position);
                Fill(Square(at.x,at.y,41),Ink,21);
                Fill(Square(at.x,at.y,36),Gold,18);
                Fill(Square(at.x,at.y,29),Ink,15);
                var matrix=GUI.matrix;
                var travel=-hero.forward;
                float angle=Mathf.Atan2(travel.x,travel.z)*Mathf.Rad2Deg;
                GUI.matrix=matrix*Matrix4x4.TRS(at,Quaternion.Euler(0,0,angle),Vector3.one);
                Mark(0,1,25,Glyph.Ready,White);
                GUI.matrix=matrix;
            }
            for(int i=1;i<island.Heroes.Length;i++)
            {
                string deck=campaign.Rivals[i-1];
                var crest=RivalMarker(i,playerArea,out bool edge);
                Crest(crest,deck);
                if(!island.Overview && !edge && i-1!=nearest)
                {
                    var name=new Rect(crest.center.x-55,crest.y-34,110,29);
                    if(!name.Overlaps(playerArea))
                    {
                        Fill(name,Deep,4);Text(name,Title(deck),18,White);
                    }
                }
            }
            if(island.Overview)
            {
                for(int i=0;i<MapSites;i++)
                {
                    var r=SiteLabel(i);
                    bool active=FollowingSite(i);
                    bool station=i==StationSite;
                    string name=PlaceName(i,showSights);
                    Symbol(r,Glyph.MenuCut,active?White:Hover(SiteHit(i))?Panel:station?Ice:Deep);
                    Caption(r,name,station?Glyph.Duel:Glyph.Marker,20,active||station?Ink:White);
                    if(Tap(SiteHit(i)))
                    {
                        selectedSite=i;
                        routeToSight=showSights;
                        island.Terrain.Route(island.Heroes[0].position,Site(i),island.Path);
                        Sound("tap");
                    }
                }
            }
            Fill(new Rect(16,15,291,74),ReadingInk,9);
            Text(new Rect(28,19,265,32),"DAY "+campaign.Day+"     /     "+(campaign.Rivals.Count+1)+" ALIVE",21,White);
            string tide=campaign.Day<5?"Tide in "+Mathf.CeilToInt(campaign.TimeLeft)+"s":"Final circle";
            Text(new Rect(28,53,265,26),tide+"   ·   "+campaign.Wins+(campaign.Wins==1?" win":" wins"),18,Ice);
            if(island.Overview && MapButton(new Rect(w-419,20,139,57),showSights?"Regions":"Sights",20,Glyph.Marker))
                showSights=!showSights;
            if(!island.Overview && MapButton(new Rect(w-399,20,120,57),island.Close?"Wide":"Zoom",20)) island.Close=!island.Close;
            if(MapButton(new Rect(w-267,20,118,57),island.Overview?"Follow":"Map"))island.Overview=!island.Overview;
            if(MapButton(new Rect(w-139,20,120,57),"Save & exit",19,Glyph.Home)){ SaveIsland();Home();return; }
            var (here,discovery)=ShoreLocation();
            if(campaign.Grace<11.99f)
            {
                Fill(new Rect(w/2-211,106,422,49),Deep,6);
                Text(new Rect(w/2-211,106,422,49),"Return to safety   /   "+Mathf.CeilToInt(campaign.Grace)+"s",25,Gold);
            }
            else if(Time.unscaledTime<showUntil && !string.IsNullOrEmpty(note))
            {
                var message=new Rect(w*.5f-298,106,596,49);
                Fill(message,Deep,6);
                Text(message,note,21,Gold,single:true);
            }
            if(island.Overview)
            {
                NightReport();
                if(arrival>0 && selectedSite>=0)
                {
                    var box=DiscoveryBox;
                    Fill(box,Deep,8);
                    RouteTime(Inset(box,12),arrival);
                }
                else if(discovery!=null)
                {
                    var box=DiscoveryBox;
                    Fill(box,Deep,8);
                    Text(new Rect(box.x+16,box.y+5,box.width-32,30),here,22,White,TextAnchor.MiddleLeft);
                    Text(new Rect(box.x+16,box.y+35,box.width-32,54),discovery,19,Gold,TextAnchor.MiddleLeft,normal,fit:true);
                }
                return;
            }
            if(invited!=null && nearest>=0 && IslandView.AtStation(campaign))
            {
                StationHud();
                return;
            }
            float panel=Mathf.Min(655,w-32);
            var bar=new Rect((w-panel)/2,h-111,panel,91);
            Fill(bar,Opacity(Carbon,.72f),8);
            string rider=nearest>=0?campaign.Rivals[nearest]:mine;
            Crest(new Rect(bar.x+11,bar.y+13,64,64),rider);
            string hint=nearest>=0?here:campaign.Day<5?"Gold marks tomorrow’s shore":"Defeat the last rival to claim the Crown.";
            string heading=nearest>=0?Title(rider)+"   /   "+Method(rider):here;
            Text(new Rect(bar.x+90,bar.y+5,panel-302,32),heading,24,White,TextAnchor.MiddleLeft,single:true);
            Text(new Rect(bar.x+90,bar.y+36,panel-311,49),nearest>=0?hint:discovery??hint,
                19,Gold,TextAnchor.MiddleLeft,normal,fit:true);
            if(nearest>=0)
            {
                if(Primary(new Rect(bar.xMax-208,bar.y+10,198,70),"Duel "+Title(rider),rider,20))Challenge();
            }
            else if(arrival>0)RouteTime(new Rect(bar.xMax-215,bar.y+8,200,74),arrival);
            else Text(new Rect(bar.xMax-215,bar.y+8,200,74),
                "Approach "+(campaign.Rivals.Count==1?Title(campaign.Rivals[0]):"a rival"),19,Mist,single:true);
        }

        void StationHud()
        {
            float panel=Mathf.Min(w-32,753);
            var bar=new Rect((w-panel)/2,h-112,panel,95);
            Fill(bar,Opacity(Carbon,.79f),9);
            float mid=bar.center.y;
            int count=campaign.Rivals.Count;
            var rider=campaign.Rivals[nearest];
            if(count>1)
            {
                int change=RoundKey(bar.x+51,mid,74,Glyph.Left)?-1:0;
                if(RoundKey(bar.xMax-286,mid,74,Glyph.Right))change=1;
                if(change!=0)
                {
                    nearest=(nearest+count+change)%count;
                    rider=invited=campaign.Rivals[nearest];
                    Sound("tap");
                }
            }
            Crest(Square(bar.x+131,mid,62),rider);
            float left=bar.x+176,room=panel-510;
            Text(new Rect(left,mid-36,room,32),"NEON CITY   /   DUEL STATION",18,Ice,TextAnchor.MiddleLeft,single:true);
            Text(new Rect(left,mid-5,room,42),Title(rider)+"   ·   "+Method(rider),24,White,TextAnchor.MiddleLeft,single:true);
            if(Primary(new Rect(bar.xMax-234,bar.y+10,224,75),"Duel "+Title(rider),rider,22,Glyph.Duel))Challenge();
        }
    }
}
