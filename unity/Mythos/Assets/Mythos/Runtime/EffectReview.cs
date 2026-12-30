#if DEVELOPMENT_BUILD || UNITY_EDITOR
using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using Mythos.Rules;
using UnityEngine;

namespace Mythos
{
    public sealed partial class MythosGame
    {
        string effectSave;
        Action<string> effectCue;

        // One saved decision, including the same prompt and playback as a resumed duel.
        IEnumerator EffectReview()
        {
            preview=muted=true;
            fastRival=fastAttack=false;
            Application.runInBackground=true;
            Application.targetFrameRate=30;
            QualitySettings.vSyncCount=0;
            Time.captureDeltaTime=1f/30;
            bool passed=false;
            Texture2D frame=null;
            try
            {
                string root=Environment.GetEnvironmentVariable("MYTHOS_SHOTS");
                string cases=Environment.GetEnvironmentVariable("MYTHOS_CASES");
                string selection=Environment.GetEnvironmentVariable("MYTHOS_CASE");
                if(!Path.IsPathRooted(cases) || Directory.EnumerateFileSystemEntries(root).Any())
                    throw new ArgumentException("Expected an absolute cases file and an empty shots directory.");
                var rows=(List<object>)Json.Read(File.ReadAllText(cases));
                bool batch=selection=="all";
                var decisions=rows.Cast<JsonMap>().Where(r=>batch || r.Text("name")==selection).ToArray();
                if(decisions.Length==0)throw new ArgumentException("No saved play named "+selection);
                var names=new HashSet<string>();
                foreach(var row in decisions)
                {
                    string key=row.Text("name");
                    if(string.IsNullOrEmpty(key) || !key.All(ch=>char.IsLetterOrDigit(ch) || ch=='-') || !names.Add(key))
                        throw new FormatException("Expected a unique case name");
                    string dir=batch?Directory.CreateDirectory(Path.Combine(root,key)).FullName:root;
                    var move=MoveText.ReadMove(row.Map("move"));
                    effectSave=row.Text("save")??throw new FormatException("Missing opening");
                    StartGame(resume:true);
                    if(match==null || !match.Human || match.Save()!=effectSave)
                        throw new InvalidOperationException("Could not resume "+key);
                    effectSave=null;
                    int steps=match.Steps,frames=0;
                    var cues=new List<string>();
                    void Log(string text)=>File.AppendAllText(Path.Combine(dir,"events.txt"),frames+" "+text+"\n");
                    bool finished=false;
                    IEnumerator Play()
                    {
                        yield return new WaitForSeconds(.42f);
                        if(move.A=="answer")
                        {
                            if(D.Ask==null || !options.Any(o=>MoveText.Write(o.Move)==MoveText.Write(move)))
                                throw new InvalidOperationException("Missing response for "+key);
                        }
                        else
                        {
                            var card=move.A is "attack" or "power" or "split"?D.Me.Field[move.Z.Value]:match.Find(move.Id.Value);
                            if(card==null || D.Ask!=null)throw new InvalidOperationException("Missing source for "+key);
                            Select(card);
                        }
                        yield return new WaitForSeconds(.7f);
                        Log("perform "+MoveText.Write(move));
                        yield return Act(move);
                        nextAction=float.PositiveInfinity;
                        Log("resolved "+D.Check());
                        yield return new WaitForSeconds(Mathf.Max(.65f,Mathf.Max(lifeAt[0],lifeAt[1])+CountTime+.35f-Time.time));
                        finished=true;
                    }

                    var view=new Board.ViewCheck(board);
                    using(view)
                    {
                        yield return null;
                        while(board.Pieces.Active>0)yield return null;
                        yield return new WaitForSeconds(.54f);
                        frame=new Texture2D(Screen.width,Screen.height,TextureFormat.RGB24,false);
                        var end=new WaitForEndOfFrame();
                        Log("begin "+key);
                        effectCue=cue=>cues.Add(frames+" "+cue);
                        StartCoroutine(Play());
                        while(!finished)
                        {
                            yield return end;
                            if(frames>=840)throw new TimeoutException("Playback stalled for "+key);
                            frame.ReadPixels(new Rect(0,0,frame.width,frame.height),0,0,false);
                            File.WriteAllBytes(Path.Combine(dir,$"play-{frames:D4}.jpg"),frame.EncodeToJPG(91));
                            frames++;
                        }
                    }
                    Log(FormattableString.Invariant($"view samples={view.Samples} drift={view.Drift}"));
                    File.WriteAllLines(Path.Combine(dir,"sounds.txt"),cues);
                    File.WriteAllText(Path.Combine(dir,"finish.txt"),match.Save());
                    if(match.Steps!=steps+1 || D.Check()!=row.Text("check") || board.Pieces.Faults!=0 || cues.Count==0 ||
                        DisplayLife(0)!=D.Side[0].Life || DisplayLife(1)!=D.Side[1].Life)
                        throw new InvalidOperationException("Unexpected result for "+key);
                    Log($"done lp={DisplayLife(0)}/{DisplayLife(1)}");
                    effectCue=null;
                    Destroy(frame);
                    frame=null;
                    if(batch)yield return null;
                }
                passed=true;                passed=true;
            }
            finally
            {
                effectCue=null;
                if(frame)Destroy(frame);
                Application.Quit(passed?0:1);
            }
        }
    }
}
#endif
