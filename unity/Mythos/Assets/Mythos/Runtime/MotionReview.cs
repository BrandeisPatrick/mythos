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
        // Measure the physical board, not its changing shadows or particle colours.
        // Sample automatic draws as well as simulated steps that never render.
        internal sealed class ViewCheck : IDisposable
        {
            readonly Board board;
            readonly Matrix4x4 view,lens,stagePose,floorPose;
            readonly Rect viewport;
            readonly Vector3[] anchors=new Vector3[4];
            public int Samples { get; private set; }
            public float Drift { get; private set; }
            bool changed;

            public ViewCheck(Board table)
            {
                board=table;
                var eye=table.Eye;
                view=eye.worldToCameraMatrix;
                lens=eye.projectionMatrix;
                viewport=eye.pixelRect;
                stagePose=table.stage.localToWorldMatrix;
                floorPose=table.surface.localToWorldMatrix;
                for(int i=0;i<4;i++)anchors[i]=Project(i);
                Camera.onPreCull+=OnDraw;
            }

            Vector3 Project(int i) => board.Eye.WorldToScreenPoint(board.stage.TransformPoint(
                Spot(i/2,i%2==0?0:Rule.Zones-1,true)));

            void OnDraw(Camera eye)
            {
                if(eye==board.Eye && board.stage && board.surface)Sample();
            }

            public void Sample()
            {
                Samples++;
                var eye=board.Eye;
                changed|=eye.orthographic || viewport!=eye.pixelRect || view!=eye.worldToCameraMatrix ||
                    lens!=eye.projectionMatrix || stagePose!=board.stage.localToWorldMatrix ||
                    floorPose!=board.surface.localToWorldMatrix;
                for(int i=0;i<anchors.Length;i++)
                    Drift=Mathf.Max(Drift,Vector3.Distance(anchors[i],Project(i)));
            }

            public void Dispose()
            {
                Camera.onPreCull-=OnDraw;
                if(changed || Samples==0 || !float.IsFinite(Drift) || Drift>.01f)
                    throw new InvalidOperationException("Battle board moved during "+Samples+" samples, drift "+Drift+" px");
            }
        }

        internal bool HasPrintedPiece(int p,int z) => tiles[p,z,0].enabled;
        internal bool HasMountedPiece(int p,int z) => standing[p,z] && standing[p,z].childCount>0;
        internal Vector3 ReviewPosition(int p,int z) => standing[p,z].position;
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
            // A paid set card has no public face for the flight to the graveyard.
            foe.Hidden=true;
            board.Sync();
            yield return null;
            ok&=board.HasPrintedPiece(1,2) && !board.HasMountedPiece(1,2);
            yield return board.Leave(new Ev("destroy",1,2){Why="tribute",Hidden=true});
            ok&=!board.HasPrintedPiece(1,2) && !board.MovingCard;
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
            // Continuous review is opt-in and limited to an explicit shortlist.
            // Record every pose at a known interval. Live draw times are measured separately.
            bool film=!string.IsNullOrWhiteSpace(only) && Environment.GetEnvironmentVariable("MYTHOS_FILM")=="1";
            Time.captureDeltaTime=film?1f/60:1f/24;
            var still=film?new Texture2D(width,height,TextureFormat.RGB24,false):null;
            bool reverse=Environment.GetCommandLineArgs().Contains("-reverseSeats");
            int done=0,failed=0,views=0;
            float drift=0;
            using var table=new StreamWriter(Path.Combine(dir,"duels.tsv"));
            table.WriteLine("deck\tslug\tdefender\tseat\tarrival_s\tseat_s\tcontact_s\tattack_s\tfall\tok\tflight_s\trush_s\tpush");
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
                int frame=0;
                Board.ViewCheck framing=null;
                void RecordFrame()
                {
                    framing.Sample();
                    if(!film)return;
                    string folder=Path.Combine(dir,actor.Slug);
                    if(frame==0)Directory.CreateDirectory(folder);
                    cam.Render();
                    RenderTexture.active=rt;
                    still.ReadPixels(new Rect(0,0,width,height),0,0,false);
                    RenderTexture.active=null;
                    still.Apply();
                    File.WriteAllBytes(Path.Combine(folder,(frame++).ToString("D4")+".jpg"),still.EncodeToJPG(94));
                }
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
                framing=new Board.ViewCheck(board);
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
                float flight=-1,seat=-1;bool sawPrint=false,sawOverlap=false;
                IEnumerator Arrive()
                {
                    // Match the destination and flight used by a visible hand play. The
                    // browser walkthrough separately exercises paid cards and actual input.
                    var from=board.ScreenCard(new Vector2(.64f*width,p==0?height*.14f:height*.97f),
                        p==0?32:18,p==0?47:26);
                    yield return board.Travel(attacker,p,from,board.Slot(p,z),p==1,false,Motion.PlaceCard,true);
                    flight=Time.time-start;
                    yield return board.LandMonster(p,z,attacker,true);
                }
                StartCoroutine(Play(Arrive()));
                int col=0;
                while(!finished && Time.time-start<7)
                {
                    yield return null;
                    bool print=board.HasPrintedPiece(p,z), mounted=board.HasMountedPiece(p,z);
                    sawPrint|=print;
                    sawOverlap|=print && mounted;
                    if(seat<0 && mounted)seat=Time.time-start;
                    ok&=board.MovingCard || print || mounted;
                    float at=Time.time-start;
                    RecordFrame();
                    bool scene=col switch {
                        0=>at>=.12f,1=>at>=.34f,2=>print,3=>mounted && at>=seat+.14f,
                        4=>mounted && at>=seat+.34f,5=>mounted && at>=seat+.61f,
                        6=>mounted && at>=seat+length*.67f,7=>mounted && at>=seat+length*.93f,
                        _=>false
                    };
                    if(scene)Capture(0,col++);
                }
                while(col<columns)Capture(0,col++);
                float arrivalTime=Time.time-start;
                ok&=finished && sawPrint && sawOverlap && flight>=.40f && flight<=.58f
                    && seat-flight>=.15f && seat-flight<.39f && Mathf.Abs(arrivalTime-seat-length)<.17f
                    && board.CheckPiece(p,z,actor.Slug);
                float contact=-1;
                int beats=0,falls=0;
                float scatter=-1;
                var home=board.ReviewPosition(p,z);
                var foe=board.ReviewPosition(q,t);
                float rush=-1,push=0;
                bool melee=actor.Data.Text("range")!="ranged";
                bool fall=(n%3!=0)!=reverse;
                var hit=new Ev("battle",p,z){Target=t,Slug=actor.Slug,Foe=rival.Slug,Pos="def"};
                var data=actor.Data.Map("clips").Map("attack");
                float seconds=(float)data.Number("seconds"), point=(float)data.Number("hit")/seconds;
                float expectedHit=point*Motion.Strike(seconds,point)+Motion.Windup(actor,actor.Data.Map("clips").Map("walk")!=null);
                start=Time.time;
                finished=false;
                StartCoroutine(Play(board.Battle(hit,_=>{contact=Time.time-start;beats++;},false,fall,
                    fall:()=>{scatter=Time.time-start;falls++;})));
                col=0;
                while(!finished && Time.time-start<8)
                {
                    yield return null;
                    float time=Time.time-start;
                    RecordFrame();
                    float advance=Vector3.Dot(board.ReviewPosition(p,z)-home,(foe-home).normalized);
                    if(rush<0 && advance>.025f)rush=time;
                    if(contact>=0 && time-contact<.28f)
                        push=Mathf.Max(push,Vector3.Distance(board.ReviewPosition(q,t),foe));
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
                float drive=rush<0?0:contact-rush;
                ok&=finished && contact>=.75f && beats==1 && Mathf.Abs(contact-expectedHit)<.13f
                    && (fall?falls==1 && scatter>=contact+.7f && scatter<end:falls==0)
                    && (melee?drive>=0 && drive<.59f:rush<0) && push>.10f
                    && end-contact>=.65f && board.CheckPiece(p,z,actor.Slug)
                    && board.CheckPiece(q,t,rival.Slug)!=fall;
                framing.Sample();
                framing.Dispose();
                views+=framing.Samples;
                drift=Mathf.Max(drift,framing.Drift);
                if(!ok)failed++;
                done++;
                table.WriteLine(string.Join("\t",actor.Deck,actor.Slug,rival.Slug,p,Sec(arrivalTime),Sec(seat),Sec(contact),Sec(end),fall,ok,
                    Sec(flight),Sec(drive),Sec(push)));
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
            if(still)Destroy(still);
            Debug.Log("FIXED VIEW "+views+" samples, peak board drift "+Sec(drift)+" px");
            Debug.Log("MOTION CHECK "+done+" pairs, "+failed+" failures, "+board.Pieces.Faults+" load errors");
            bool passed=done>0 && failed==0 && board.Pieces.Faults==0 && (!string.IsNullOrEmpty(only) || done==154);
            Application.Quit(passed?0:1);
        }
    }
}
#endif
