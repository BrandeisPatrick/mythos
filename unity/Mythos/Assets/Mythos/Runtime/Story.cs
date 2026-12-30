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
        int warnedSite=-1;
        bool returning,waitForRelease,dismissingRisk;
        float safeUntil,promptUntil;
        readonly System.Collections.Generic.Stack<Vector3> proposedWalk=new();
        static readonly Color TideInk=new Color32(255,164,120,255);
        string pressedRival;
        string CurrentRival => nearest>=0 && nearest<campaign.Rivals.Count?campaign.Rivals[nearest]:null;
        bool QuayOpen => IslandView.Street.sqrMagnitude<=campaign.Safe*campaign.Safe;
        int MapSites => !showSights && QuayOpen ? StationSite+1 : StationSite;
        Vector3 Site(int n) => Site(n,showSights);
        Vector3 Site(int n,bool sight) => n==StationSite?IslandView.Street:
            island.Terrain.Entrance(n+(sight?island.Terrain.Centers.Length:0));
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
            // Leave the padded bottom label clear of Cancel even in a
            // near-square landscape window. Keep it fixed as warnings open.
            if(i==0)x=Mathf.Min(x,TidePrompt.xMin-112);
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

        Campaign.Risk SiteRisk(int i)
        {
            var goal=Site(i);
            var from=new Vector3(campaign.X,0,campaign.Z);
            return campaign.TideAt(goal.x,goal.z,(goal-from).magnitude/IslandView.Jog);
        }

        Rect TidePrompt => new Rect(w-423,h-128,407,124);
        Rect SafetyButton => new Rect(w*.5f-211,99,422,75);
        bool ShowSafety => campaign.Outside || returning || Time.unscaledTime<safeUntil;

        void ChooseSite(int i,bool confirmed=false)
        {
            if(!island.Overview || i<0 || i>=MapSites || confirmed && i!=warnedSite)return;
            var from=new Vector3(campaign.X,0,campaign.Z);
            var goal=Site(i);
            island.Terrain.Route(from,goal,proposedWalk);
            bool risk=SiteRisk(i)!=Campaign.Risk.None;
            float seconds=0;
            foreach(var turn in proposedWalk)
            {
                seconds+=(turn-from).magnitude/IslandView.Jog;
                // A safe destination can still require a detour beyond the ring.
                if(!campaign.Outside || turn==goal)
                    risk|=campaign.TideAt(turn.x,turn.z,seconds)!=Campaign.Risk.None;
                from=turn;
            }
            Sound("tap");
            if(risk && !confirmed)
            {
                warnedSite=i;
                // A question must never interrupt an escape already in progress.
                if(!returning){selectedSite=-1;island.Path.Clear();}
                return;
            }
            warnedSite=-1;
            returning=false;
            selectedSite=i;
            routeToSight=showSights;
            island.Path.Clear();
            foreach(var turn in proposedWalk.Reverse())island.Path.Push(turn);
        }

        void AnswerTideChoice(bool proceed)
        {
            promptUntil=Time.unscaledTime+.4f;
            if(proceed)ChooseSite(warnedSite,true);
            else warnedSite=-1;
        }

        void ReturnToSafety()
        {
            warnedSite=selectedSite=-1;
            var from=new Vector3(campaign.X,0,campaign.Z);
            returning=island.Terrain.ToSafety(from,campaign.Safe,island.Path);
            if(returning)waitForRelease=true;
        }

        // A tap outside the warning dismisses it without starting another action.
        bool TidePress(Vector2 point)
        {
            if(ShowSafety && SafetyButton.Contains(point))
            {
                warnedSite=-1;
                if(campaign.Outside && !returning){ReturnToSafety();Sound("tap");}
                return true;
            }
            if(warnedSite<0)return Time.unscaledTime<promptUntil && TidePrompt.Contains(point);
            if(!TidePrompt.Contains(point))
            {
                // IMGUI also processes this press. Suppress its release on
                // underlying route and toolbar buttons until the next press.
                warnedSite=-1;
                dismissingRisk=true;
            }
            return true;
        }

        Rect PlayerBounds()
        {
            var player=MapPosition(island.Heroes[0].position);
            if(island.Overview)return Square(player.x,player.y,68);
            var top=MapPosition(island.Heroes[0].position+Vector3.up*IslandView.WalkerHeight);
            float head=Mathf.Min(top.y-21,player.y-45);
            return Rect.MinMaxRect(player.x-34,head,player.x+34,player.y+21);
        }

        // Keep the marker clear of the traveler and steering control.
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
                return ClearStick(Square(x,y,40),ref edge);
            }
            float size=island.Overview?35:40;
            var crest=new Rect(pt.x-size/2,pt.y-size-3,size,size);
            if(crest.Overlaps(playerArea))
            {
                crest.x=pt.x>playerArea.center.x?playerArea.xMax+5:playerArea.x-5-size;
                crest.y+=18;
            }
            return ClearStick(crest,ref edge);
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
            var station=MapSites>StationSite;
            for(int i=0;i<MapSites;i++)
            {
                var button=SiteLabel(i);
                var point=MapPosition(island.Terrain.Ground(Site(i)));
                // Both stops are on one block. Use a single junction at map
                // scale, with a separate labelled control for each route.
                bool city=station && i==Campaign.NeonCity;
                if(city)point=MapPosition(island.Terrain.Ground(Site(StationSite)));
                var line=point-button.center;
                bool active=FollowingSite(i) || !shoreTouch && Hover(SiteHit(i));
                bool bakery=i==StationSite && campaign.ShowTicket;
                var color=SiteRisk(i)!=Campaign.Risk.None?TideInk:active || bakery?Gold:i==StationSite?Ice:new Color(.92f,.95f,1,.72f);
                var direction=line.normalized;
                float inset=Mathf.Min(button.width/Mathf.Max(.001f,Mathf.Abs(direction.x)),
                    button.height/Mathf.Max(.001f,Mathf.Abs(direction.y)))*.5f;
                float length=Mathf.Max(0,line.magnitude-inset);
                var matrix=GUI.matrix;
                GUI.matrix=matrix*Matrix4x4.TRS(button.center,Quaternion.Euler(0,0,Mathf.Atan2(line.y,line.x)*Mathf.Rad2Deg),Vector3.one);
                Fill(new Rect(inset,-2,length,4),Shade);
                Fill(new Rect(inset,-1,length,2),color);
                GUI.matrix=matrix;
                if(city)continue;
                float size=i==StationSite?23:13;
                Fill(Square(point.x,point.y,size),Deep,size*.5f);
                Fill(Square(point.x,point.y,size-5),color,(size-5)*.5f);
                if(i==StationSite)Fill(Square(point.x,point.y,8),Deep,4);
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
            shoreHelp=false;
            board.ResetTable();
            match=null;
            page=Page.Island;
            if(island && island.Ready)island.ResumeWalk(campaign);
            else
            {
                art.Clear();
                island=new GameObject("Island").AddComponent<IslandView>();
                island.Overview=island.Introduction=introduction;
                island.StartCoroutine(LoadIsland(island,resume));
            }
            destination=new Vector3(campaign.X,0,campaign.Z);
            nearest=selectedSite=-1;
            warnedSite=-1;
            ReleaseStick();
            GuideStick(shoreTouch);
            abandonRun=false;
            returning=waitForRelease=dismissingRisk=false;
            safeUntil=promptUntil=0;
            pressedRival=null;
            lastVisit=-1;
            pressedVisit=-1;
            visitUntil=0;
            showSights=false;
            paused=false;
            SaveIsland();
        }

        System.Collections.IEnumerator LoadIsland(IslandView view,bool resume)
        {
            yield return view.Draw(campaign,board.Eye,art);
            if(page==Page.Island && view==island && !introduction)GuideStick(shoreTouch);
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
            ReleaseStick();
            abandonRun=false;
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

        void OnApplicationPause(bool away)
        {
            if(!away)return;
            CancelStoryInput();
            SaveIsland();
        }
        void OnApplicationQuit() => SaveIsland();

        void ResolveIsland()
        {
            campaign.Settle(D.Winner==0);
            SaveIsland();
        }

        string IslandOutcome() => campaign.Lost?"Your run ended on day "+campaign.Day+"."
           :campaign.Over?"You won the island run on day "+campaign.Day+".":"Day "+campaign.Day+" begins. "+
                (campaign.Rivals.Count==1?"One rival remains.":campaign.Rivals.Count+" rivals remain.");

        (string Name,string Note,int Site) ShoreLocation()
        {
            var at=board.IslandFight?new Vector3(campaign.X,0,campaign.Z):island.Heroes[0].position;
            at.y=0;
            if(IslandView.AtStation(campaign))
                return ("Neon City   /   Duel station",VisitHint(Campaign.NeonCity),Campaign.NeonCity);
            if(at.sqrMagnitude<16)
                return ("Island center","The final ring closes here.",-1);
            var map=island.Terrain;
            int land=map.Region(at),sight=land-map.Centers.Length;
            var regions=Book.Data.Map("lands");
            string name=sight>=0?TerrainMap.Names[sight]:regions.Map(regions.Names[land]).Text("name");
            var place=sight>=0?map.Outposts[sight]:map.Centers[land];
            // The tallest landmark blocks the path up to 3.9 units from its centre.
            if((at-place).sqrMagnitude>=4.5f*4.5f)return (name,null,-1);
            return (name,VisitHint(land),land);
        }

        Rect DiscoveryBox => new Rect(w-368,h-110,352,96);

        void NightReport(bool visiting)
        {
            var results=campaign.NightDuels;
            if(results==null || results.Count==0)return;
            float height=40+25*results.Count;
            var box=new Rect(visiting?VisitButton.xMax+8:16,h-height-14,252,height);
            Fill(box,Opacity(Carbon,.67f),8);
            ShoreMark(box.x+22,box.y+18,31,ShoreIcon.Night);
            Text(new Rect(box.x+42,box.y+5,box.width-55,26),"Last night’s duels",19,Gold,TextAnchor.MiddleLeft);
            for(int i=0;i<results.Count;i++)
            {
                var duel=results[i];
                Text(new Rect(box.x+16,box.y+31+i*25,box.width-32,25),Title(duel.Winner)+" beat "+Title(duel.Loser),
                    20,White,TextAnchor.MiddleLeft,normal,single:true);
            }
        }

        void Walk()
        {
            if(!island || paused || abandonRun || campaign.Over) return;
            if(introduction){island.Follow(campaign,Time.deltaTime);return;}
            float dt=Time.deltaTime;
            var pos=island.Heroes[0].position; pos.y=0;
            if(!island.Overview)warnedSite=-1;
            var axis=ReadStoryControls();
            float speed=IslandView.Jog;
            if(axis.sqrMagnitude==0)waitForRelease=false;
            if(axis.sqrMagnitude>0 && !waitForRelease)
            {
                warnedSite=selectedSite=-1;
                returning=false;
                island.Path.Clear();
                destination=ManualStep(pos,WalkDirection(axis));
                speed*=axis.magnitude;
            }
            else
            {
                while (island.Path.Count>0 && (pos-island.Path.Peek()).sqrMagnitude<.014f) island.Path.Pop();
                destination=island.Path.Count>0 ? island.Path.Peek() : pos;
            }
            island.Move(0,destination,speed);
            var now=island.Heroes[0].position;
            campaign.X=now.x; campaign.Z=now.z;
            int day=campaign.Day;
            campaign.Advance(dt);
            if(day!=campaign.Day)
            {
                if(returning)ReturnToSafety();
                if(warnedSite==StationSite && !QuayOpen)warnedSite=-1;
                if(selectedSite==StationSite && !QuayOpen)
                {
                    selectedSite=-1;
                    island.Path.Clear();
                }
                island.PlanRoutes(campaign);
                SaveIsland();
            }
            if(returning && island.Path.Count==0)
            {
                returning=false;
                safeUntil=Time.unscaledTime+1.35f;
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
                if(!campaign.Rivals.Contains(campaign.Invitation))campaign.Invitation=campaign.Rivals[Mathf.Max(0,nearest)];
                nearest=campaign.Rivals.IndexOf(campaign.Invitation);
                if(selectedSite==StationSite && island.Path.Count==0)
                {
                    selectedSite=-1;
                    island.Overview=false;
                    Sound("tap");
                }
            }
            else campaign.Invitation=null;
            island.Partner=campaign.Invitation==null && nearest>=0?nearest+1:-1;
            island.Follow(campaign,dt);
            if(Time.unscaledTime>=nextSave || campaign.Over) SaveIsland();
            if(!island.Overview && nearest>=0 && (Input.GetKeyDown(KeyCode.Space)||Input.GetKeyDown(KeyCode.Return))) Challenge();
        }

        void ReleaseChallenge()
        {
            // A walker can pass or be eliminated between press and release.
            if(pressedVisit<0 && pressedRival!=null && pressedRival==CurrentRival)Challenge();
            pressedRival=null;
        }

        void Challenge()
        {
            if(nearest<0 || campaign.Over || !island) return;
            ReleaseStick();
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

        bool crossesTide;
        int ShowPath()
        {
            crossesTide=false;
            if(island.Path.Count==0)return 0;
            var previous=island.Heroes[0].position;
            previous.y=0;
            float spacing=island.Overview?1.27f:.61f;
            float d=spacing,total=0;
            foreach(var corner in island.Path)
            {
                float length=(corner-previous).magnitude;
                total+=length;
                bool unsafeLeg=campaign.TideAt(corner.x,corner.z,total/IslandView.Jog)!=Campaign.Risk.None;
                crossesTide|=unsafeLeg;
                while(d<length)
                {
                    var q=island.Terrain.Ground(Vector3.Lerp(previous,corner,d/length));
                    var point=MapPosition(q);
                    Fill(Square(point.x,point.y,9),Ink,5);
                    Fill(Square(point.x,point.y,6),campaign.TideAt(q.x,q.z,(total-length+d)/IslandView.Jog)
                        ==Campaign.Risk.None?White:TideInk,3);
                    d+=spacing;
                }
                d-=length;
                previous=corner;
            }
            var at=MapPosition(island.Terrain.Ground(previous));
            Fill(new Rect(at.x-11,at.y-11,22,22),Ink,11);
            Fill(new Rect(at.x-9,at.y-9,18,18),crossesTide && !returning?TideInk:Ice,9);
            Fill(new Rect(at.x-5,at.y-5,10,10),Ink,5);
            return selectedSite<0?0:Mathf.Max(1,Mathf.CeilToInt(total/IslandView.Jog));
        }

        void RouteTime(Rect box,int seconds)
        {
            var goal=Site(selectedSite,routeToSight);
            var risk=campaign.TideAt(goal.x,goal.z,seconds);
            bool danger=crossesTide || risk!=Campaign.Risk.None;
            var tint=danger?TideInk:Ice;
            ShoreMark(box.x+19,box.center.y,39,danger?ShoreIcon.Tide:ShoreIcon.Compass);
            float left=box.x+40,room=box.width-44;
            Text(new Rect(left,box.center.y-35,room,36),PlaceName(selectedSite,routeToSight),22,White,TextAnchor.MiddleLeft,bold,single:true);
            string eta=danger?"Unsafe · "+seconds+"s walk":"Arrive in "+seconds+"s";
            Text(new Rect(left,box.center.y-1,room,35),eta,19,tint,TextAnchor.MiddleLeft,single:true);
        }

        void SiteControl(int i)
        {
            var r=SiteLabel(i);
            bool active=FollowingSite(i),station=i==StationSite;
            string name=PlaceName(i,showSights);
            bool seen=!station && campaign.Visited(i+(showSights?StationSite:0));
            var risk=SiteRisk(i);
            if(risk==Campaign.Risk.None)
            {
                bool bakery=station && campaign.ShowTicket;
                bool hot=!shoreTouch && Hover(SiteHit(i));
                Color plate=active?White:hot?Panel:bakery?Gold:station?Ice:Carbon;
                Symbol(r,Glyph.MenuCut,Opacity(plate,active || station?.84f:hot?.79f:.62f));
                var ink=active || station && !hot?Ink:White;
                if(bakery)
                {
                    ShoreMark(r.x+32,r.center.y,44,ShoreIcon.Baker);
                    Text(new Rect(r.x+58,r.y+1,131,27),name,20,ink,TextAnchor.MiddleLeft,single:true);
                    Text(new Rect(r.x+58,r.y+26,131,25),"Bakery",18,ink,TextAnchor.MiddleLeft,single:true);
                }
                else Caption(r,name,station?Glyph.Duel:seen?Glyph.Check:Glyph.Marker,20,ink);
            }
            else
            {
                bool marked=active || warnedSite==i;
                var accent=marked?Ink:TideInk;
                r.y-=4;
                r.height+=8;
                Symbol(r,Glyph.MenuCut,Opacity(marked?TideInk:!shoreTouch && Hover(SiteHit(i))?Panel:Carbon,marked?.87f:.70f));
                Fill(Square(r.x+21,r.center.y,26),accent,13);
                Text(Square(r.x+21,r.center.y,27),"!",23,marked?TideInk:Ink);
                Text(new Rect(r.x+43,r.y+3,144,29),name,20,marked?Ink:White,TextAnchor.MiddleLeft,single:true);
                Text(new Rect(r.x+43,r.center.y-1,122,27),risk==Campaign.Risk.Outside?"Outside ring":"Tide closing",
                    18,accent,TextAnchor.MiddleLeft,single:true);
                if(seen)Mark(r.xMax-29,r.center.y+12,20,Glyph.Check,accent);
            }
            // Register the button on every event. Dropping it for a dismissal
            // can lose the next press between IMGUI and the input update.
            if(Tap(SiteHit(i)) && warnedSite<0 && !dismissingRisk)ChooseSite(i);
        }

        void TideChoice()
        {
            var box=TidePrompt;
            Fill(box,Opacity(Carbon,.78f),8);
            string risk=SiteRisk(warnedSite) switch {
                Campaign.Risk.Outside=>"Outside ring",
                Campaign.Risk.Closing=>"Tide closing",
                _=>"Risky route"
            };
            Text(new Rect(box.x+8,box.y+1,box.width-16,25),PlaceName(warnedSite,showSights)+"   /   "+risk,
                22,TideInk,single:true);
            string warning=campaign.Outside?"Get back in "+Mathf.CeilToInt(campaign.Grace)+"s or lose this run.":
                campaign.Grace<11.99f?"Time outside the ring is still limited.":"12s outside the ring ends your run.";
            Text(new Rect(box.x+8,box.y+24,box.width-16,22),warning,19,White,single:true);
            var cancel=new Rect(box.x+7,box.y+47,188,72);
            var go=new Rect(box.x+203,box.y+47,197,72);
            Caption(ButtonFace(cancel,Opacity(White,.84f),true),"Cancel",Glyph.Close,22,Ink);
            Caption(ButtonFace(go,Opacity(Panel,.67f)),"Go anyway",Glyph.Go,22,White);
            bool stop=Tap(Inset(cancel,-3));
            bool proceed=Tap(Inset(go,-3));
            if(stop || proceed)AnswerTideChoice(proceed);
        }

        void SafetyControl()
        {
            var button=SafetyButton;
            if(campaign.Outside)
            {
                string action=returning?"Returning to safety":"Return to safety";
                var face=ButtonFace(button,Opacity(returning?Carbon:Gold,.84f),true);
                ShoreMark(face.x+36,face.center.y,53,ShoreIcon.Rescue);
                Text(new Rect(face.x+67,face.y,face.width-78,face.height),
                    action+"   /   "+Mathf.CeilToInt(campaign.Grace)+"s left",24,returning?Gold:Ink,single:true);
            }
            else
            {
                Fill(button,ShoreGlass,9);
                Caption(button,returning?"Inside ring   /   Moving inland":"Back inside the ring",Glyph.Check,23,Ice);
            }
        }

        void IslandHud()
        {
            if(!island) return;
            if(!island.Ready)
            {
                Fill(new Rect(-area.x/unit,(area.yMax-Screen.height)/unit,Screen.width/unit,Screen.height/unit),Porcelain);
                float x=w*.5f,y=h*.5f;
                Crest(Square(x,y-58,94),mine);
                Text(new Rect(x-300,y+3,600,67),"ISLAND RUN",40,Slate,TextAnchor.MiddleCenter,menuFont);
                Fill(new Rect(x-182,y+88,364,6),Line,3);
                Fill(new Rect(x-182,y+88,364*island.Loaded,6),Tone(mine),3);
                return;
            }
            if(campaign.Over)
            {
                Fill(new Rect(0,0,w,h),Shade);
                Text(new Rect(20,h*.4f,w-40,74),"Too long outside the ring",52,White,TextAnchor.MiddleCenter,display);
                if(Key(new Rect(w*.5f-140,h*.56f,280,69),"Home",true)) Home();
                return;
            }
            if(abandonRun){AbandonPrompt();return;}
            if(introduction)
            {
                float wide=Mathf.Min(594,w*.48f),x=w*.06f,y=h*.5f-250;
                PanelBox(new Rect(x,y,wide,500),Tone(mine));
                Crest(new Rect(x+38,y+32,73,73),mine);
                Text(new Rect(x+136,y+32,wide-299,73),Title(mine)+"   /   "+Method(mine),23,Gold,TextAnchor.MiddleLeft,single:true);
                if(Plain(new Rect(x+wide-159,y+28,140,81),"Back",Glyph.Back,23)){Home();return;}
                Text(new Rect(x+38,y+104,wide-62,82),"Island run",58,White,TextAnchor.MiddleLeft,display);
                Text(new Rect(x+38,y+190,wide-76,78),"Last player standing wins.",23,Gold,TextAnchor.MiddleLeft,normal);
                const string route="Stay in the blue ring. Duel nearby rivals.\nChoose Map › Duel station to walk there.\n";
                string guide=shoreTouch?route+"Drag at lower left. Tap ? for labels.":
                    route+"Move with WASD or arrows. H shows labels.";
                Text(new Rect(x+38,y+268,wide-76,114),guide,22,Mist,TextAnchor.MiddleLeft,normal,fit:true);
                if(Primary(new Rect(x+38,y+398,wide-76,70),"Enter the island",mine))
                { introduction=island.Introduction=island.Overview=false; GuideStick(shoreTouch); SaveIsland(); }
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
                // A fixed compass rim distinguishes the rotating heading from rival crests.
                Fill(new Rect(at.x-33,at.y-3,66,6),Ink,2);
                Fill(new Rect(at.x-3,at.y-33,6,66),Ink,2);
                Fill(new Rect(at.x-32,at.y-1.5f,64,3),Gold);
                Fill(new Rect(at.x-1.5f,at.y-32,3,64),Gold);
                Fill(Square(at.x,at.y,53),Ink,27);
                Fill(Square(at.x,at.y,48),Gold,24);
                Fill(Square(at.x,at.y,40),Ink,20);
                var matrix=GUI.matrix;
                var travel=-hero.forward;
                float angle=Mathf.Atan2(travel.x,travel.z)*Mathf.Rad2Deg;
                GUI.matrix=matrix*Matrix4x4.TRS(at,Quaternion.Euler(0,0,angle),Vector3.one);
                Mark(0,1,35,Glyph.Ready,White);
                GUI.matrix=matrix;
            }
            for(int i=1;i<island.Heroes.Length;i++)
            {
                string deck=campaign.Rivals[i-1];
                var crest=RivalMarker(i,playerArea,out bool edge);
                Crest(crest,deck);
                if(!island.Overview && !edge && (shoreHelp || i-1==nearest))
                {
                    var name=new Rect(crest.center.x-55,crest.y-34,110,29);
                    bool selected=i-1==nearest;
                    if(selected && name.Overlaps(playerArea))
                        name.x=crest.center.x>playerArea.center.x?playerArea.xMax+5:playerArea.x-5-name.width;
                    if(!name.Overlaps(playerArea) && !CoversStick(name))
                    {
                        Fill(name,Opacity(Carbon,.57f),9);Text(name,Title(deck),18,selected?Gold:White);
                    }
                }
            }
            if(island.Overview)
            {
                for(int i=0;i<MapSites;i++)SiteControl(i);
            }
            else DrawStick();
            if(ShoreTools())return;
            var (here,discovery,site)=ShoreLocation();
            if(ShowSafety)SafetyControl();
            else if(Time.unscaledTime<showUntil && !string.IsNullOrEmpty(note))
            {
                var message=new Rect(w*.5f-298,106,596,49);
                Fill(message,ShoreGlass,6);
                Text(message,note,21,Gold,single:true);
            }
            if(island.Overview)
            {
                string action=warnedSite<0 && discovery!=null?VisitLabel(site):null;
                if(shoreHelp)NightReport(action!=null);
                if(warnedSite>=0)TideChoice();
                else if(arrival>0 && selectedSite>=0)
                {
                    var box=DiscoveryBox;
                    Fill(box,Opacity(Carbon,.67f),8);
                    RouteTime(Inset(box,12),arrival);
                }
                else if(discovery!=null)
                {
                    var box=DiscoveryBox;
                    if(shoreHelp)
                    {
                        Fill(box,Opacity(Carbon,.67f),8);
                        Text(new Rect(box.x+16,box.y+5,box.width-32,30),here,22,White,TextAnchor.MiddleLeft,single:true);
                        Text(new Rect(box.x+16,box.y+35,box.width-32,54),discovery,19,Gold,TextAnchor.MiddleLeft,normal,fit:true);
                    }
                    if(action!=null && ShoreButton(VisitButton,VisitSign(site),action,true) && pressedVisit==site)
                        Explore(site);
                }
                return;
            }
            bool atShop=IslandView.AtStation(campaign);
            if(site>=0 && !ShowSafety)VisitControl(site,atShop);
            if(campaign.Invitation!=null && nearest>=0 && IslandView.AtStation(campaign))
            {
                StationHud();
                return;
            }
            if(nearest>=0)
            {
                var rider=campaign.Rivals[nearest];
                if(shoreHelp)PlaceHint(here,Method(rider),rider);
                if(ShoreButton(DuelButton,ShoreIcon.Duel,"Duel "+Title(rider),true))ReleaseChallenge();
            }
            else if(arrival>0 && selectedSite>=0)RoutePill(arrival);
            else if(shoreHelp && !ShowSafety && (lastVisit!=site || Time.unscaledTime>=visitUntil))
                PlaceHint(here,discovery??"Approach a rival",mine);
        }

        void StationHud()
        {
            float x=w*.5f,y=h-65;
            int count=campaign.Rivals.Count;
            var rider=campaign.Rivals[nearest];
            if(count>1)
            {
                int change=ShoreButton(Square(x-212,y,94),ShoreIcon.Previous,"Previous")?-1:0;
                if(ShoreButton(Square(x+212,y,94),ShoreIcon.Next,"Next"))change=1;
                if(change!=0)
                {
                    nearest=(nearest+count+change)%count;
                    rider=campaign.Invitation=campaign.Rivals[nearest];
                    Sound("tap");
                }
            }
            var name=new Rect(x-152,y-37,304,74);
            Fill(name,ShoreGlass,34);
            Crest(Square(x-112,y,58),rider);
            Text(new Rect(x-70,y-(shoreHelp?32:24),207,45),Title(rider),28,White,TextAnchor.MiddleLeft,bold,single:true);
            if(shoreHelp)Text(new Rect(x-70,y+6,212,28),"Rival   /   "+Method(rider),18,Gold,TextAnchor.MiddleLeft,bold,single:true);
            if(ShoreButton(DuelButton,ShoreIcon.Duel,"Duel "+Title(rider),true))ReleaseChallenge();
        }
    }
}
