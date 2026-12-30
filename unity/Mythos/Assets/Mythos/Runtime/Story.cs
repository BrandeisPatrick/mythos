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
        bool showSights;
        int selectedSite=-1;
        Vector3 Site(int n) => showSights?island.Terrain.Outposts[n]:island.Land(n);
        Rect SiteLabel(int i)
        {
            // Reserve both top corners for the HUD. The two layers share seven touch targets.
            float offset=Mathf.Min(w*.5f-109,h*.65f);
            float x=w*.5f+(i==0?h*.068f:i<=3?offset:-offset);
            float y=i switch {
                0=>h-38,
                1 or 6=>h*.756f,
                2 or 5=>h*.422f,
                _=>h*.196f
            };
            return new Rect(x-97,y-27,194,54);
        }

        void SitePointers()
        {
            if(Event.current.type!=EventType.Repaint)return;
            for(int i=0;i<7;i++)
            {
                var button=SiteLabel(i);
                var point=MapPosition(island.Terrain.Ground(Site(i)));
                var line=point-button.center;
                bool active=selectedSite==i && island.Path.Count>0 || Hover(button);
                var color=active?Gold:new Color(.92f,.95f,1,.72f);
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
            var save=PlayerPrefs.GetString(IslandKey,"");
            if(save.Length>0)
            {
                try
                {
                    campaign=JsonUtility.FromJson<Campaign>(save);
                    campaign.UpgradeMap();
                    if(campaign.Rivals==null || campaign.Over || !decks.Contains(campaign.Player) ||
                       campaign.Rivals.Any(r=>!decks.Contains(r))) throw new FormatException();
                    mine=campaign.Player;
                    if(!string.IsNullOrEmpty(campaign.Encounter))
                    {
                        theirs=campaign.Encounter;
                        StartGame(true);
                        if (page==Page.Duel) return;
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

        void EnterIsland()
        {
            board.ResetTable();
            art.Clear();
            match=null;
            page=Page.Island;
            island=new GameObject("The Crown").AddComponent<IslandView>();
            island.Overview=island.Introduction=introduction;
            island.StartCoroutine(island.Draw(campaign,board.Eye,art));
            destination=new Vector3(campaign.X,0,campaign.Z);
            nearest=selectedSite=-1;
            showSights=false;
            paused=false;
            SaveIsland();
        }

        void CloseIsland()
        {
            if(island)Destroy(island.gameObject);
            campaign=null;
            introduction=false;
            board.DuelCamera();
        }

        void SaveIsland()
        {
            if(campaign==null || preview) return;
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
           :campaign.Over?"You hold the Crown.":"Day "+campaign.Day+" begins. "+campaign.Rivals.Count+" rivals remain.";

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
                    for(int i=0;i<7;i++) if(SiteLabel(i).Contains(new Vector2(xUI,yUI))) hud=true;
                if(!hud && (island.Overview || mouse.y>124*unit))
                {
                    selectedSite=-1;
                    var ray=board.Eye.ScreenPointToRay(mouse);
                    island.Terrain.Route(pos,island.Terrain.TapPoint(ray),island.Path);
                    if(island.Overview)
                        for(int i=0;i<island.Heroes.Length;i++)
                        {
                            var p=MapPosition(island.Heroes[i].position+Vector3.up*2.78f);
                            if(i>0 && (p-Vector2.up*19-new Vector2(xUI,yUI)).sqrMagnitude<23*23)
                                island.Terrain.Route(pos,island.Heroes[i].position,island.Path);
                        }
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
            island.Move(0,destination,4.65f);
            var now=island.Heroes[0].position;
            campaign.X=now.x; campaign.Z=now.z;
            int day=campaign.Day;
            campaign.Advance(dt);
            if(day!=campaign.Day)
            {
                island.PlanRoutes(campaign);
                SaveIsland();
            }
            float closest=3.8f;
            nearest=-1;
            for(int i=1;i<island.Heroes.Length;i++)
            {
                island.Patrol(i,campaign);
                float distance=(island.Heroes[i].position-now).magnitude;
                if(distance<closest) { closest=distance;nearest=i-1; }
            }
            island.Follow(campaign,dt);
            if(Time.unscaledTime>=nextSave || campaign.Over) SaveIsland();
            if(!island.Overview && nearest>=0 && (Input.GetKeyDown(KeyCode.Space)||Input.GetKeyDown(KeyCode.Return))) Challenge();
        }

        void Challenge()
        {
            if(nearest<0 || campaign.Over || !island) return;
            theirs=campaign.Rivals[nearest];
            campaign.Challenge(theirs);
            Destroy(island.gameObject);
            board.DuelCamera();
            StartGame();
        }

        Vector2 MapPosition(Vector3 pos)
        {
            var at=board.Eye.WorldToScreenPoint(pos);
            return new Vector2((at.x-area.x)/unit,(area.yMax-at.y)/unit);
        }

        void ShowPath()
        {
            if(island.Path.Count==0)return;
            var previous=island.Heroes[0].position;
            previous.y=0;
            float spacing=island.Overview?1.27f:.61f;
            float d=spacing;
            foreach(var corner in island.Path)
            {
                float length=(corner-previous).magnitude;
                while(d<length)
                {
                    var q=island.Terrain.Ground(Vector3.Lerp(previous,corner,d/length));
                    var point=MapPosition(q);
                    Fill(new Rect(point.x-3,point.y-3,6,6),Ink,3);
                    Fill(new Rect(point.x-2,point.y-2,4,4),White,2);
                    d+=spacing;
                }
                d-=length;
                previous=corner;
            }
            var at=MapPosition(island.Terrain.Ground(previous));
            Fill(new Rect(at.x-11,at.y-11,22,22),Ink,11);
            Fill(new Rect(at.x-9,at.y-9,18,18),Ice,9);
            Fill(new Rect(at.x-5,at.y-5,10,10),Ink,5);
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
                Text(new Rect(x+136,y+32,wide-151,73),Title(mine)+"   /   "+Method(mine),23,Gold,TextAnchor.MiddleLeft);
                Text(new Rect(x+38,y+104,wide-62,82),"The Last Shore",58,White,TextAnchor.MiddleLeft,display);
                Text(new Rect(x+38,y+190,wide-76,78),DeckInfo(mine).Text("story"),23,Gold,TextAnchor.MiddleLeft,normal);
                Text(new Rect(x+38,y+268,wide-76,114),"Eight duelists. One crown. The tide rises each night.\nMove with WASD or tap the land. Approach a rival to duel. Stay inside the blue ring.",22,Mist,TextAnchor.MiddleLeft,normal);
                if(Primary(new Rect(x+38,y+398,wide-76,70),"Enter the island",mine))
                { introduction=island.Introduction=island.Overview=false; }
                return;
            }
            if(island.Overview)SitePointers();
            ShowPath();
            var player=MapPosition(island.Heroes[0].position);
            var playerArea=new Rect(player.x-34,player.y-109,68,136);
            for(int i=1;i<island.Heroes.Length;i++)
            {
                var pt=MapPosition(island.Heroes[i].position+Vector3.up*2.78f);
                string deck=campaign.Rivals[i-1];
                if(!island.Overview)
                {
                    var feet=MapPosition(island.Heroes[i].position);
                    if(feet.x<20 || feet.x>w-20 || feet.y<50 || feet.y>h-40)
                    {
                        // An off-screen rival has one edge marker, even if their head is still visible.
                        Crest(Square(Mathf.Clamp(feet.x,29,w-29),Mathf.Clamp(feet.y,125,h-151),40),deck);
                        continue;
                    }
                }
                float size=island.Overview?35:40;
                var crest=new Rect(pt.x-size/2,pt.y-size-3,size,size);
                if(crest.Overlaps(playerArea))
                {
                    crest.x=pt.x>player.x?playerArea.xMax+5:playerArea.x-5-size;
                    crest.y+=18;
                }
                Crest(crest,deck);
                if(!island.Overview && i-1!=nearest)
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
                for(int i=0;i<7;i++)
                {
                    var r=SiteLabel(i);
                    bool active=selectedSite==i && island.Path.Count>0;
                    string name=showSights?TerrainMap.Names[i]:Book.Data.Map("lands").Map(Book.Data.Map("lands").Names[i]).Text("name");
                    Symbol(r,Glyph.MenuCut,active?White:Hover(r)?Panel:Deep);
                    Caption(r,name,Glyph.Marker,20,active?Ink:White);
                    if(Tap(r))
                    {
                        selectedSite=i;
                        island.Terrain.Route(island.Heroes[0].position,Site(i),island.Path);
                        Sound("tap");
                    }
                }
            }
            Fill(new Rect(16,15,291,74),Deep,9);
            Text(new Rect(28,19,265,32),"DAY "+campaign.Day+"     /     "+(campaign.Rivals.Count+1)+" ALIVE",21,White);
            Text(new Rect(28,53,265,26),campaign.Day<5?"Tide in "+Mathf.CeilToInt(campaign.TimeLeft)+"s   ·   "+campaign.Wins+" wins":"Final circle",18,Ice);
            if(island.Overview && Key(new Rect(w-419,20,139,57),showSights?"Regions":"Sights",false,20,Glyph.Marker))
            { showSights=!showSights;selectedSite=-1; }
            if(!island.Overview && Key(new Rect(w-399,20,120,57),island.Close?"Wide":"Zoom",false,20)) island.Close=!island.Close;
            if(Key(new Rect(w-267,20,118,57),island.Overview?"Follow":"Map"))island.Overview=!island.Overview;
            if(Key(new Rect(w-139,20,120,57),"Save & exit",false,19,Glyph.Home)){ SaveIsland();Home();return; }
            var title=Book.Data.Map("lands");
            int land=island.Terrain.Region(island.Heroes[0].position);
            string here=new Vector2(campaign.X,campaign.Z).magnitude<4?"The Crown":
                land>=7?TerrainMap.Names[land-7]:title.Map(title.Names[land]).Text("name");
            if(campaign.Grace<11.99f)
            {
                Fill(new Rect(w/2-211,106,422,49),Deep,6);
                Text(new Rect(w/2-211,106,422,49),"Return to safety   /   "+Mathf.CeilToInt(campaign.Grace)+"s",25,Gold);
            }
            if (island.Overview) return;
            float panel=Mathf.Min(655,w-32);
            var bar=new Rect((w-panel)/2,h-111,panel,91);
            Fill(bar,Deep,8);
            string rider=nearest>=0?campaign.Rivals[nearest]:mine;
            Crest(new Rect(bar.x+11,bar.y+13,64,64),rider);
            Text(new Rect(bar.x+90,bar.y+9,panel-302,35),here,24,White,TextAnchor.MiddleLeft);
            Text(new Rect(bar.x+90,bar.y+44,panel-295,38),nearest>=0?Method(rider):"Gold marks tomorrow’s shore",18,Gold,TextAnchor.MiddleLeft);
            if(nearest>=0)
            {
                if(Primary(new Rect(bar.xMax-208,bar.y+10,198,70),"Duel "+Title(rider),rider,20))Challenge();
            }
            else Text(new Rect(bar.xMax-215,bar.y+8,200,74),"Approach a rival",19,Mist);
        }
    }
}
