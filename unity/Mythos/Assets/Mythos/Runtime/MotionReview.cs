#if DEVELOPMENT_BUILD || UNITY_EDITOR
using System;
using System.Collections;
using System.Globalization;
using System.IO;
using System.Linq;
using Mythos.Rules;
using UnityEngine;

namespace Mythos
{
    public sealed partial class Board
    {
        internal bool CheckPiece(int p,int z,string slug)
        {
            var root=standing[p,z];
            return root && root.name==slug && root.gameObject.activeInHierarchy && !tiles[p,z,0].enabled &&
                root.GetComponentInChildren<Animation>() && float.IsFinite(root.position.sqrMagnitude);
        }
    }

    public sealed partial class MythosGame
    {
        // Regression fixture for overlapping printed and physical monsters. Use the real HUD
        // and camera at the same time, with no save or changes to the player's own session.
        IEnumerator BirdTable()
        {
            preview=true;
            muted=true;
            Application.runInBackground=true;
            var dir=Environment.GetEnvironmentVariable("MYTHOS_SHOTS");
            Directory.CreateDirectory(dir);
            StartGame(false,"Bird");
            ClearChoice();
            showUntil=0;
            Card Unit(int id,string slug,string pose)=>new Card{Id=id,Slug=slug,Pos=pose};
            D.Side[0].Field=new Card[Rule.Zones];
            D.Side[1].Field=new Card[Rule.Zones];
            D.Side[0].Back=new Card[Rule.Zones];
            D.Side[1].Back=new Card[Rule.Zones];
            D.Side[0].Ground=D.Side[1].Ground=null;
            D.Side[0].Home=D.Side[1].Home=0;
            var firstBird=D.Side[0].Field[1]=Unit(9101,"alcyrix","atk");
            var second=D.Side[0].Field[2]=Unit(9102,"alcyrix","atk");
            var foe=D.Side[1].Field[2]=Unit(9103,"cheddar","def");
            firstBird.Plus=1800-D.Atk(0,firstBird);
            second.Plus=1100-D.Atk(0,second);
            board.Set(D,art,"Bird");
            yield return null;
            while(board.Pieces.Active>0)yield return null;
            yield return new WaitForSeconds(.6f);
            bool ReadyBoard()=>board.CheckPiece(0,1,"alcyrix") && board.CheckPiece(0,2,"alcyrix")
                && board.CheckPiece(1,2,"cheddar");
            bool ok=ReadyBoard();
            ScreenCapture.CaptureScreenshot(Path.Combine(dir,"birds.png"));
            yield return new WaitForSeconds(.45f);
            board.Sync();
            yield return new WaitForSeconds(.35f);
            ok&=ReadyBoard();
            ScreenCapture.CaptureScreenshot(Path.Combine(dir,"refreshed.png"));
            yield return new WaitForSeconds(.45f);
            // A nonlethal attack tests the guard, both survivors and the return to the same row.
            int startLife=D.Side[0].Life;
            yield return Act(new Move{A="attack",Z=2,T=2});
            yield return new WaitForSeconds(.60f);
            ok&=ReadyBoard() && D.Side[1].Field[2]==foe && D.Def(1,foe)==1200
                && second.Attacked && D.Side[0].Life==startLife-100;
            ScreenCapture.CaptureScreenshot(Path.Combine(dir,"after-guard.png"));
            yield return new WaitForSeconds(.6f);
            Debug.Log("BIRD CHECK figures and printed surfaces "+ok);
            Application.Quit(ok?0:1);
        }

        // Render the real arrival, guard, contact and recovery paths as well as the isolated clips.
        // One permutation covers every creature once as the attacker and once as the defender.
        IEnumerator MotionReview()
        {
            scanning=true;
            Application.runInBackground=true;
            Application.targetFrameRate=60;
            QualitySettings.vSyncCount=0;
            Time.captureDeltaTime=1f/24;
            const int width=384,height=216,columns=8;
            string dir=Environment.GetEnvironmentVariable("MYTHOS_SHOTS");
            Directory.CreateDirectory(dir);
            string gate=Environment.GetEnvironmentVariable("MYTHOS_LOAD");
            var cam=board.Eye;
            var rt=new RenderTexture(width,height,24){antiAliasing=2};
            var sheet=new Texture2D(width*columns,height*2,TextureFormat.RGB24,false);
            cam.targetTexture=rt;
            cam.enabled=false;
            cam.aspect=(float)width/height;
            var roster=Book.Monsters.Where(m=>!m.Old).OrderBy(m=>m.Deck).ThenBy(m=>m.Slug).ToList();
            string only=Environment.GetEnvironmentVariable("MYTHOS_FOCUS");
            bool reverse=Environment.GetCommandLineArgs().Contains("-reverseSeats");
            int done=0,failed=0;
            using var table=new StreamWriter(Path.Combine(dir,"duels.tsv"));
            table.WriteLine("deck\tslug\tdefender\tseat\tarrival_s\tcontact_s\tattack_s\tfall\tok");
            static string Sec(float n)=>n.ToString("F3",CultureInfo.InvariantCulture);
            void Capture(int row,int column)
            {
                cam.Render();
                RenderTexture.active=rt;
                sheet.ReadPixels(new Rect(0,0,width,height),column*width,(1-row)*height,false);
                RenderTexture.active=null;
            }
            for(int n=0;n<roster.Count;n++)
            {
                var actor=roster[n];
                if(!string.IsNullOrEmpty(only) && !only.Split(',').Contains(actor.Slug))continue;
                // The roster has 154 entries. 37 is coprime to its size.
                var rival=roster[(n*37+41)%roster.Count];
                while(!string.IsNullOrEmpty(gate) && File.Exists(gate) && File.ReadAllText(gate).Contains("HOLD"))
                    yield return new WaitForSecondsRealtime(2);
                int p=reverse?1-n%2:n%2,z=1+n%3,q=1-p,t=1+(n/3)%3;
                var session=new Session(p==0?actor.Deck:rival.Deck,p==0?rival.Deck:actor.Deck,17);
                var duel=session.Game;
                var attacker=new Card{Slug=actor.Slug,Id=1001,Pos="atk"};
                var defender=new Card{Slug=rival.Slug,Id=1002,Pos="def"};
                duel.Side[q].Field[t]=defender;
                board.Set(duel,art,session.Decks[0]);
                board.Frame(1280,720);
                board.Pieces.Prepare("monsters/"+actor.Slug);
                yield return null;
                while(board.Pieces.Active>0)yield return null;
                yield return null;
                duel.Side[p].Field[z]=attacker;
                bool finished=false,ok=board.CheckPiece(q,t,rival.Slug);
                IEnumerator Play(IEnumerator job)
                {
                    yield return job;
                    finished=true;
                }
                float start=Time.time;
                float length=Motion.Entrance((float)actor.Data.Map("clips").Map("summon").Number("seconds"));
                StartCoroutine(Play(board.LandMonster(p,z,attacker,true)));
                int col=0;
                while(!finished && Time.time-start<7)
                {
                    yield return null;
                    if(col<columns && Time.time-start>=length*col/columns)Capture(0,col++);
                    if(Time.time-start>.18f)ok&=board.CheckPiece(p,z,actor.Slug);
                }
                while(col<columns)Capture(0,col++);
                float arrivalTime=Time.time-start;
                ok&=finished && arrivalTime>1.62f && board.CheckPiece(p,z,actor.Slug);
                float contact=-1;
                int beats=0;
                bool fall=(n%3!=0)!=reverse;
                var hit=new Ev("battle",p,z){Target=t,Slug=actor.Slug,Foe=rival.Slug,Pos="def"};
                var data=actor.Data.Map("clips").Map("attack");
                float seconds=(float)data.Number("seconds"), point=(float)data.Number("hit")/seconds;
                float expectedHit=point*Motion.Strike(seconds,point)+Motion.Windup(actor,actor.Data.Map("clips").Map("walk")!=null);
                start=Time.time;
                finished=false;
                StartCoroutine(Play(board.Battle(hit,_=>{contact=Time.time-start;beats++;},false,fall)));
                col=0;
                while(!finished && Time.time-start<8)
                {
                    yield return null;
                    float time=Time.time-start;
                    bool sample=col switch {
                        0=>true,1=>time>=expectedHit*.46f,2=>time>=expectedHit*.83f,3=>contact>=0,
                        4=>contact>=0 && time>=contact+.17f,5=>contact>=0 && time>=contact+.48f,
                        6=>contact>=0 && time>=contact+.89f,_=>false
                    };
                    if(sample)Capture(1,col++);
                    if(contact<0)ok&=board.CheckPiece(q,t,rival.Slug);
                }
                while(col<columns)Capture(1,col++);
                float end=Time.time-start;
                ok&=finished && contact>=.75f && beats==1 && end-contact>=.65f && board.CheckPiece(p,z,actor.Slug)
                    && board.CheckPiece(q,t,rival.Slug)!=fall;
                if(!ok)failed++;
                done++;
                table.WriteLine(string.Join("\t",actor.Deck,actor.Slug,rival.Slug,p,Sec(arrivalTime),Sec(contact),Sec(end),fall,ok));
                table.Flush();
                sheet.Apply();
                File.WriteAllBytes(Path.Combine(dir,actor.Slug+".jpg"),sheet.EncodeToJPG(90));
                board.ResetTable();
                art.Clear();
                if(done%8==0)yield return Resources.UnloadUnusedAssets();
                yield return null;
            }
            cam.targetTexture=null;
            rt.Release();
            Destroy(rt);
            Destroy(sheet);
            Debug.Log("MOTION CHECK "+done+" pairs, "+failed+" failures, "+board.Pieces.Faults+" load errors");
            bool passed=done>0 && failed==0 && board.Pieces.Faults==0 && (!string.IsNullOrEmpty(only) || done==154);
            Application.Quit(passed?0:1);
        }
    }
}
#endif
