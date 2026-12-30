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
                    if(!IslandView.AtStation(campaign) || island.Overview || invited==null || nearest<0)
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
                    yield return new WaitForSeconds(.69f);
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
                if(nearest<0)nearest=0;
                Challenge();
                if(page!=Page.Duel || !board.IslandFight || !island.Ready || !board.HasSurface)
                    throw new InvalidOperationException("Missing duel at "+names[n]);
                nextAction=float.PositiveInfinity;
                if(n==17)
                {
                    for(int k=0;k<=8;k++)
                    {
                        island.Unfold(k/8f);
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
                }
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
            Home();
            Debug.Log("Encounters complete "+checks+" pictures");
            Application.Quit(0);
        }
    }
}
#endif
