#if DEVELOPMENT_BUILD || UNITY_EDITOR
using System;
using System.Collections;
using System.IO;
using System.Linq;
using UnityEngine;
using Mythos.Rules;

namespace Mythos
{
    public sealed partial class MythosGame
    {
        // Inspect the actual game camera and HUD at every landmark. No preference keys are written.
        IEnumerator EncounterReview()
        {
            string output=Environment.GetEnvironmentVariable("MYTHOS_SHOTS");
            Directory.CreateDirectory(output);
            preview=muted=true;
            Application.targetFrameRate=30;
            mine="Dragon";
            theirs="Kitchen";
            yield return new WaitForSeconds(.42f);
            int checks=0;
            IEnumerator Shot(string tag)
            {
                yield return new WaitForEndOfFrame();
                var picture=ScreenCapture.CaptureScreenshotAsTexture();
                File.WriteAllBytes(Path.Combine(output,tag+".jpg"),picture.EncodeToJPG(94));
                Destroy(picture);
                checks++;
                if(tag is "street-fair" or "street-city" or "street-station" or "walking-camp" or "station-path" or "tide-closing")
                {
                    shoreHelp=true;
                    yield return null;
                    yield return Shot("help-"+tag);
                    shoreHelp=false;
                }
            }
            OpenDecks(Page.Player);
            foreach(string key in new[]{"Dragon","Clockwork","Candy","Shadow"})
            {
                PreviewDeck(key);
                yield return new WaitForSeconds(.66f);
                yield return Shot("fan-"+key);
                lookingAtBox=true;
                yield return Shot("case-"+key);
                lookingAtBox=false;
            }
            Home();
            var names=new[]{"ember","grove","ruins","hollow","fair","city","gale","steps",
                "shrine","gorge","frost","mill","bluffs","stones","crown","bridge","camp","station","evening"};
            for(int n=0;n<names.Length;n++)
            {
                if(campaign==null || campaign.Over || n==17)
                {
                    Home();
                    mine="Dragon";
                    campaign=Campaign.New(mine,79+n);
                    introduction=false;
                    EnterIsland();
                    while(!island.Ready)yield return null;
                }
                var map=island.Terrain;
                if(n==0)
                {
                    introduction=island.Introduction=island.Overview=true;
                    island.Follow(campaign,0);
                    yield return Shot("arrival");
                    introduction=island.Introduction=island.Overview=false;
                    island.Follow(campaign,0);
                    var campPosition=island.Heroes[0].position;
                    foreach(bool overview in new[]{false,true})
                    {
                        island.Overview=overview;
                        island.Follow(campaign,0);
                        StoryPress(new Vector2(w*.61f,h*.43f),MouseStick);
                        StoryPress(RivalMarker(1,PlayerBounds(),out _).center,MouseStick);
                        if(overview)StoryPress(MapPosition(map.Ground(Site(4))),MouseStick);
                        yield return null;
                        if(island.Path.Count>0 || island.Heroes[0].position!=campPosition || stickDragging || stickAxis!=Vector2.zero)
                            throw new InvalidOperationException("Scenery or a rival started a walk");
                        ReleaseStick();
                    }
                    island.Overview=false;
                    foreach(bool zoom in new[]{false,true})
                    {
                        island.Close=zoom;
                        island.Follow(campaign,0);
                        yield return null;
                        StoryPress(StickHome,MouseStick);
                        if(stickPointer!=MouseStick || stickAxis!=Vector2.zero)
                            throw new InvalidOperationException("The center of the stick should be neutral");
                        SteerStick(StickHome+new Vector2(100,-100));
                        var heading=WalkDirection(stickAxis);
                        var onScreen=MapPosition(campPosition+heading)-MapPosition(campPosition);
                        if(!Mathf.Approximately(stickAxis.magnitude,1) ||
                            Vector2.Dot(onScreen.normalized,new Vector2(1,-1).normalized)<.999f)
                            throw new InvalidOperationException("Stick and screen directions differ");
                        yield return Shot(zoom?"stick-zoom":"stick-wide");
                        CancelStoryInput();
                        if(stickPointer!=NoStick || stickAxis!=Vector2.zero)
                            throw new InvalidOperationException("Stick held after focus loss");
                    }
                    island.Close=false;
                    island.Follow(campaign,0);
                }
                var point=n<14?map.Entrance(n):
                    n==14?Vector3.zero:n==15?new Vector3(13,0,-3.86f):n==16?new Vector3(3.75f,0,-7.25f):
                    n==17?IslandView.Street:IslandView.Street+Vector3.right*.75f;
                var loc=map.Ground(map.Nearest(point));
                if(n<14)
                {
                    var centre=n<7?map.Centers[n]:map.Outposts[n-7];
                    if(!map.Open(point) || map.Region(point)!=n || (point-centre).magnitude>4.44f)
                        throw new InvalidOperationException("Unreachable landmark entrance at "+names[n]);
                }
                if(n==4 || n==5)
                {
                    // A roof crossed the traveler on the old walk to the station.
                    var behind=map.Ground(map.Nearest(n==4?new Vector3(-9,0,12.25f):new Vector3(-16,0,7.25f)));
                    island.Heroes[0].position=behind;
                    campaign.X=behind.x;campaign.Z=behind.z;
                    island.Partner=-1;
                    foreach(bool zoom in new[]{true,false})
                    {
                        island.Close=zoom;
                        island.Follow(campaign,0);
                        yield return Shot("roof-"+names[n]+(zoom?"-near":"-wide"));
                    }
                }
                if(n==14)
                {
                    island.Partner=-1;
                    for(int j=0;j<3;j++)
                    {
                        var approach=map.Ground(map.Nearest(new Vector3(j==2?.87f:0,0,j==0?3.5f:1.76f)));
                        island.Heroes[0].position=approach;
                        campaign.X=approach.x;campaign.Z=approach.z;
                        foreach(bool zoom in new[]{true,false})
                        {
                            island.Close=zoom;
                            island.Follow(campaign,0);
                            yield return Shot("crown-north-"+j+(zoom?"-near":"-wide"));
                        }
                    }
                }
                if(n==17)
                {
                    campaign.Visit(Campaign.Fairground);
                    island.Overview=true;
                    island.Follow(campaign,0);
                    selectedSite=StationSite;
                    island.Terrain.Route(island.Heroes[0].position,Site(StationSite),island.Path);
                    yield return Shot("station-path");
                    float start=Time.time;
                    bool approached=false;
                    while(island.Path.Count>0 && Time.time-start<25)
                    {
                        if(!approached && (island.Heroes[0].position-loc).magnitude<4.5f)
                        {
                            island.Overview=false;
                            island.Follow(campaign,0);
                            yield return Shot("station-approach");
                            island.Overview=true;
                            approached=true;
                        }
                        yield return null;
                    }
                    if(!IslandView.AtStation(campaign) || island.Overview || campaign.Invitation==null || nearest<0)
                        throw new InvalidOperationException("Station route or invitation failed");
                    loc=island.Heroes[0].position;
                    Debug.Log("Station reached in "+(Time.time-start)+" seconds");
                }
                else
                {
                    campaign.X=loc.x;campaign.Z=loc.z;
                    island.Heroes[0].position=loc;
                    var projection=new Vector3(loc.x,0,loc.z);
                    island.Move(0,projection,0);
                    var neighbor=map.Nearest(projection+Vector3.right*1.65f);
                    if(Mathf.Abs(neighbor.x-loc.x)<.57f)
                        neighbor=map.StepAside(projection,projection,1);
                    island.Heroes[1].position=map.Ground(neighbor);
                    island.Move(1,neighbor,0);
                    nearest=0;
                    island.Partner=n==18?-1:1;
                    if(n==18)campaign.TimeLeft=9;
                }
                island.Follow(campaign,0);
                // On arrival let patrols clear the traveler's final step before
                // inspecting the occupied gate, particularly in a crowded camp.
                if(n<7)
                {
                    yield return new WaitForSeconds(1.35f);
                    var other=island.Heroes[1].position;
                    if(!map.Open(other) || (n==1 || n==4) && map.ClearAngle(other)>55)
                        throw new InvalidOperationException("Rival stayed behind scenery at "+names[n]+" "+other);
                    for(int j=1;j<island.Heroes.Length;j++)
                        if((island.Heroes[j].position-island.Heroes[0].position).sqrMagnitude<.29f*.29f)
                            throw new InvalidOperationException("Overlapping walkers at "+names[n]);
                }
                if(n<14 || n>=17)
                {
                    island.Close=true;
                    island.Follow(campaign,0);
                    yield return null;
                    yield return Shot("street-"+names[n]);
                    island.Close=false;
                    island.Follow(campaign,0);
                }
                yield return Shot("walking-"+names[n]);
                if(n<14 || n==17)
                {
                    int site=n==17?Campaign.NeonCity:n;
                    if(ShoreLocation().Site!=site || VisitLabel(site)==null)
                        throw new InvalidOperationException("Missing story action at "+names[n]);
                    Explore(site);
                    if(!campaign.Visited(site) || n==17 && !campaign.TicketPunched)
                        throw new InvalidOperationException("Missing visit at "+names[n]);
                    yield return new WaitForSeconds(.72f);
                    yield return Shot("visit-"+names[n]);
                    if(site<7)
                    {
                        island.Close=true;
                        island.Follow(campaign,0);
                        yield return new WaitForSeconds(.35f);
                        yield return Shot("souvenir-"+names[n]);
                        if(n==0)
                        {
                            yield return new WaitForSeconds(.96f);
                            yield return Shot("scale-lower");
                            yield return new WaitForSeconds(.47f);
                            yield return Shot("scale-away");
                            yield return new WaitForSeconds(1.55f);
                            if(VisitLabel(site)!="Look again")
                                throw new InvalidOperationException("Could not revisit the scale");
                            int visits=campaign.Visits;
                            string firstLook=VisitReply(site);
                            Explore(site);
                            yield return new WaitForSeconds(.22f);
                            yield return Shot("scale-lift");
                            yield return new WaitForSeconds(.38f);
                            yield return Shot("scale-raised");
                            if(campaign.Visits!=visits || VisitReply(site)==firstLook)
                                throw new InvalidOperationException("Expected a second look without another mark");
                        }
                        island.Close=false;
                        island.Follow(campaign,0);
                    }
                }
                if(nearest<0)nearest=0;
                Challenge();
                if(page!=Page.Duel || !board.IslandFight || !island.Ready || !board.HasSurface)
                    throw new InvalidOperationException("Missing duel at "+names[n]);
                var framing=new Board.ViewCheck(board);
                nextAction=float.PositiveInfinity;
                if(n==17)
                {
                    for(int k=0;k<=8;k++)
                    {
                        island.Unfold(k/8f);
                        framing.Sample();
                        yield return Shot("station-open-"+k);
                    }
                }
                yield return new WaitForSeconds(.44f);
                string saved=match.Save();
                if(!campaign.Matches(Session.Load(saved)))throw new InvalidOperationException("Encounter lost on replay");
                yield return Shot("table-"+names[n]);
                if(n==1 || n==6 || n==11 || n==16 || n>=17)
                {
                    var source=D.Side[0].Hand.FirstOrDefault(c=>D.CanSummon(c) &&
                        match.Options(c).Any(o=>o.Move.A=="summon" && !o.Move.Hidden));
                    if(source!=null)
                    {
                        Select(source);
                        yield return new WaitForSeconds(.23f);
                        yield return Shot("choice-"+names[n]);
                        yield return Act(options.First(o=>o.Move.A=="summon" && !o.Move.Hidden).Move);
                        yield return Shot("monster-"+names[n]);
                    }
                }
                framing.Sample();
                if(n==0 || n==10 || n==16 || n>=17)
                {
                    campaign.DuelSave=match.Save();
                    var restored=JsonUtility.FromJson<Campaign>(JsonUtility.ToJson(campaign));
                    restored.UpgradeMap();
                    Home();
                    campaign=restored;
                    mine=campaign.Player;
                    theirs=campaign.Encounter;
                    EnterIsland(true);
                    while(page==Page.Island && !island.Ready)yield return null;
                    yield return null;
                    if(!board.IslandFight || page!=Page.Duel || match.Save()!=restored.DuelSave)
                        throw new InvalidOperationException("Resumed on the wrong board");
                    nextAction=float.PositiveInfinity;
                    yield return new WaitForSeconds(.36f);
                    yield return Shot("resume-"+names[n]);
                    // Compare the restored board with the pre-save projection too.
                    framing.Sample();
                    if(n==17)
                    {
                        paused=true;
                        AskAbandonRun();
                        yield return Shot("abandon-duel");
                        AnswerAbandonRun(false);
                        if(!paused || abandonRun || page!=Page.Duel || match.Save()!=restored.DuelSave)
                            throw new InvalidOperationException("Keeping the run changed a resumed duel");
                        paused=false;
                    }
                }
                framing.Dispose();
                Debug.Log("FIXED VIEW "+names[n]+" "+framing.Samples+" samples, peak board drift "+framing.Drift+" px");
                // Simulate the result solely to check camera restoration and roster compaction.
                campaign.Settle(true);
                if(!campaign.Over)
                {
                    EnterIsland();
                    if(!board.Eye.orthographic || island.Heroes.Length!=1+campaign.Rivals.Count ||
                       (island.Heroes[0].position-loc).sqrMagnitude>.001f)
                        throw new InvalidOperationException("Walk failed to resume at "+names[n]);
                    if(n==17)yield return Shot("station-return");
                }
                Debug.Log("Encounter verified "+names[n]+" at "+loc);
            }
            // This is on the platform, but rounding both coordinates pushes
            // the traveler out. Hold an invitation as its owner leaves at night.
            Home();
            campaign=new Campaign { Player="Dragon",Seed=123,MapVersion=2,X=-15.35f,Z=-.10f,Invitation="Undead",
                Rivals={ "Kitchen","Magician","Undead","Tech","Bird","Fish","Norse" } };
            campaign=JsonUtility.FromJson<Campaign>(JsonUtility.ToJson(campaign));
            campaign.UpgradeMap();
            mine=campaign.Player;
            introduction=false;
            EnterIsland();
            while(!island.Ready)yield return null;
            yield return null;
            if(!IslandView.AtStation(campaign) || CurrentRival!="Undead" ||
                Mathf.Abs(campaign.X+15.35f)>.001f || Mathf.Abs(campaign.Z+.1f)>.001f)
                throw new InvalidOperationException("The saved position lost its invitation");
            pressedRival=CurrentRival;
            campaign.TimeLeft=.001f;
            yield return null;
            if(campaign.Day!=2 || campaign.Rivals.Contains(pressedRival) || CurrentRival==pressedRival || CurrentRival==null)
                throw new InvalidOperationException("The overnight rival did not change");
            ReleaseChallenge();
            if(page!=Page.Island || campaign.Encounter!=null)
                throw new InvalidOperationException("A held press challenged the new rival");
            yield return Shot("station-overnight");

            // Repeat the walk from the station to Signal Bluffs. The warning
            // changes as the tide reaches it. The player can still take the risk.
            const int bluffs=5;
            float retreatStart=Time.time;
            while(campaign.Radius>campaign.Safe && Time.time-retreatStart<6)yield return null;
            if(campaign.Radius>campaign.Safe)throw new InvalidOperationException("Second tide did not settle");
            island.Overview=showSights=true;
            island.Follow(campaign,0);
            campaign.TimeLeft=.001f;
            yield return null;
            if(campaign.Day!=3 || SiteRisk(bluffs)!=Campaign.Risk.Closing)
                throw new InvalidOperationException("Expected a receding shoreline at Signal Bluffs");
            yield return Shot("tide-closing");
            while(campaign.Radius>campaign.Safe && Time.time-retreatStart<12)yield return null;
            if(campaign.Radius>campaign.Safe)throw new InvalidOperationException("Third tide did not settle");
            var stationPosition=island.Heroes[0].position;
            ChooseSite(bluffs);
            if(SiteRisk(bluffs)!=Campaign.Risk.Outside || warnedSite!=bluffs || island.Path.Count>0)
                throw new InvalidOperationException("The unsafe route did not ask first");
            yield return Shot("tide-warning");
            if(!TidePress(new Vector2(w*.55f,h*.48f)) || warnedSite>=0 || island.Path.Count>0)
                throw new InvalidOperationException("Tapping blank space should only dismiss the warning");
            ChooseSite(bluffs);
            AnswerTideChoice(false);
            yield return null;
            if(warnedSite>=0 || island.Path.Count>0 || island.Heroes[0].position!=stationPosition)
                throw new InvalidOperationException("Cancel started a walk");
            yield return Shot("tide-cancel");
            ChooseSite(bluffs);
            AnswerTideChoice(true);
            if(!FollowingSite(bluffs) || warnedSite>=0)
                throw new InvalidOperationException("Could not deliberately visit an unsafe sight");
            yield return new WaitForSeconds(.4f);
            yield return Shot("tide-route");
            island.Overview=false;
            float walkStart=Time.time;
            while(island.Path.Count>0 && Time.time-walkStart<20 && !campaign.Over)yield return null;
            if(campaign.Over || !campaign.Outside || ShoreLocation().Site!=bluffs+StationSite || !ShowSafety)
                throw new InvalidOperationException("Expected a live return button at Signal Bluffs");
            yield return Shot("tide-outside");
            island.Overview=true;
            island.Follow(campaign,0);
            yield return Shot("tide-outside-map");
            float remaining=campaign.Grace;
            var stranded=island.Heroes[0].position;
            if(!TidePress(SafetyButton.center) || !returning || island.Path.Count==0 || selectedSite>=0)
                throw new InvalidOperationException("Return did not find a route");
            var wayBack=island.Path.ToArray();
            if(!TidePress(SafetyButton.center) || !island.Path.SequenceEqual(wayBack) ||
               campaign.Grace!=remaining || island.Heroes[0].position!=stranded)
                throw new InvalidOperationException("A second press moved the traveler or changed the timer");
            yield return Shot("tide-return");
            while(returning && !campaign.Over && Time.time-walkStart<32)
            {
                if(!island.Terrain.Open(island.Heroes[0].position))
                    throw new InvalidOperationException("The route back crossed a blocked cell");
                yield return null;
            }
            if(returning || campaign.Over || campaign.Outside || campaign.Day!=3 || island.Path.Count!=0)
                throw new InvalidOperationException("Failed to walk back into the blue ring");
            yield return Shot("tide-safe");
            island.Overview=false;
            island.Follow(campaign,0);
            StoryPress(StickHome,MouseStick);
            SteerStick(StickHome+Vector2.right*62);
            if(!stickDragging || stickAxis.x<.99f)throw new InvalidOperationException("No active drag before the prompt");
            AskAbandonRun();
            if(!abandonRun || stickPointer!=NoStick)throw new InvalidOperationException("Stick survived the prompt");
            float secondsLeft=campaign.TimeLeft;
            yield return Shot("abandon-walk");
            AnswerAbandonRun(false);
            if(campaign.TimeLeft!=secondsLeft || page!=Page.Island || abandonRun)
                throw new InvalidOperationException("Keeping the run spent time or left the island");
            var quick=PlayerPrefs.GetString(SaveKey);
            var story=PlayerPrefs.GetString(IslandKey);
            AskAbandonRun();
            AnswerAbandonRun(true);
            if(page!=Page.Home || campaign!=null || PlayerPrefs.GetString(SaveKey)!=quick ||
               PlayerPrefs.GetString(IslandKey)!=story)
                throw new InvalidOperationException("A private abandon check touched a real save or failed to leave");
            Debug.Log("Encounters complete "+checks+" pictures");
            Application.Quit(0);
        }
    }
}
#endif
