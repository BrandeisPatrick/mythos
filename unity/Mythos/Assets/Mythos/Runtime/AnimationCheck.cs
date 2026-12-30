#if DEVELOPMENT_BUILD || UNITY_EDITOR
using System;
using System.Collections;
using System.IO;
using System.Linq;
using System.Text;
using UnityEngine;
using Mythos.Rules;

namespace Mythos
{
    public sealed partial class MythosGame
    {
        bool scanning;

        // Use the shipped fonts and real line breaking. Long costs and conditions vary by deck.
        void TypeReview()
        {
            scanning=true;
            static float Light(Color color)
            {
                var c=color.linear;
                return .2126f*c.r+.7152f*c.g+.0722f*c.b;
            }
            float least=float.PositiveInfinity;
            foreach(var deck in decks)
            for(int mode=0;mode<3;mode++)
            {
                float background=Light(ButtonColor(Tone(deck),true,mode==1,mode==2));
                float foreground=Light(Contrast(deck));
                float ratio=(Mathf.Max(background,foreground)+.05f)/(Mathf.Min(background,foreground)+.05f);
                if(ratio<4.5f)throw new InvalidDataException("Low button contrast in "+deck);
                least=Mathf.Min(least,ratio);
            }
            Debug.Log("TYPE CHECK "+decks.Count*3+" button colours, minimum contrast "+least.ToString("F2"));
            label=new GUIStyle {padding=new RectOffset(),wordWrap=true,richText=false};
            int checks=0,failures=0;
            foreach(var size in new[]{new Vector2(844,390),new Vector2(844,315),new Vector2(1024,768),new Vector2(1200,700),new Vector2(1280,720),new Vector2(1920,1080)})
            {
                unit=Mathf.Min(size.x/1170,size.y/680);
                w=size.x/unit;
                h=size.y/unit;
                float drawer=DrawerWidth;
                void Check(string text,Font font,float points,float width,float height,bool single=true,int minimum=0)
                {
                    if(string.IsNullOrEmpty(text))return;
                    checks++;
                    var content=new GUIContent(text);
                    var r=new Rect(0,0,Mathf.Round(width*unit),Mathf.Round(height*unit));
                    Typeset(r,content,points,font,true,single);
                    if(label.CalcHeight(content,r.width)<=r.height && (!single || label.CalcSize(content).x<=r.width) &&
                        (minimum==0 || label.fontSize>=Pixels(minimum) &&
                        text.Split('\n').All(line=>label.CalcSize(new GUIContent(line)).x<=r.width)))return;
                    if(++failures<=24)Debug.LogWarning("TYPE OVERFLOW "+size+" "+label.fontSize+"px in "+r.width+"x"+r.height+" "+text);
                }
                void CheckSide(string name,string text)
                {
                    const int edge=204;
                    var (title,total)=SideNotice(name,text,edge);
                    Check(name,bold,21,edge-24,title,false);
                    Check(text,normal,20,edge-24,total-title-15,false);
                }
                float historyWidth=Mathf.Clamp(w*.71f,848,996)-201;
                Check("Kitchen   /   Clubossus   /   You lost Vengeful Mirror, Hallowed Ground",normal,23,historyWidth,70,false);
                Check("House Burger attacked directly   ·   You  -2500 LP",normal,23,historyWidth,70,false);
                Check("You   /   Torquebull   /   destroyed   ·   You  -600 LP",normal,23,historyWidth,70,false);
                float sealScale=Mathf.Min(1.22f,h/680);
                Check("RIVAL F SUMMON",bold,32*sealScale,.52f*w,.068f*h);
                Check("4 from hand  +  1 from field",bold,24*sealScale,.50f*w,.052f*h);
                // A crowded board keeps both neighbours tappable. Use the narrowest action tile.
                float action=Mathf.Clamp(65*unit,48,74)/unit;
                foreach(string text in new[]{"Attack","Defend","Destroy","Return foe","Mark","Draw","Fly","Release",
                    "Force fight","Hide","+2000 ATK","Disarm foe","+1 attack","Weaken","Hit back row","Set target",
                    "Revive","Deal 1000","Foe drops 1","Take aim","Skill","Wind","Untie","Split","More"})
                    Check(CompactSkill(text),bold,action*.258f,action*.87f,action*.327f);
                Check("At risk",bold,action*RiskText,action*.87f,action*RiskHeight);
                Check("Face down",bold,action*.231f,action*1.142f,action*.38f);
                float gears=Mathf.Min(w*.55f,692)-48;
                Check(WindHelp,normal,23,gears,68,false);
                Check("Free a monster zone before using Level 4 from hand.",bold,25,gears,41);
                Check("No open zone. Wind a matching monster on your field instead.",normal,23,gears,68,false);
                Check("Wind  11/12",bold,24,118,39);
                Check("Used this turn",normal,21,151,34);
                Check("Summon boss",bold,action*.231f,action*1.38f,action*.38f);
                Check("Opens when this play ends",bold,22,296,38);
                Check("Campanorex is already on your field.",bold,25,gears,41);
                Check("The clock resets after a summon. You can only have one Campanorex on your field.",normal,23,gears,68,false);
                Check("Their shield protects their monsters.",bold,21,Mathf.Min(533,w-drawer-319)-40,36);
                Check("You can Wind to 12 and summon Campanorex. End anyway?",normal,23,421,56,false);
                Check("8 + 5 = 13   ·   Wraps to 1",normal,24,drawer-38,37);
                Check("Summon Campanorex now. Their shield protects their monsters.",normal,22,drawer-38,61,false);
                Check("No summon yet. Your next gear will pass 12 and wrap around.",normal,22,drawer-38,61,false);
                Check("Cannot attack until your next turn.",bold,21,Mathf.Min(533,w-drawer-319)-40,36);
                Check("Disarm foe   ·   Spend attack",bold,22,391-.82f*action,32);
                Check("Slide across your hand to read. Drag up to aim.",bold,20,w-715,31);
                CheckSide("Kitchen countered Maw of the Deep","The effect was cancelled.");
                CheckSide("Rival’s Cheeseburger splits","Everything in Its Place   ·   1 to field   ·   2 to hand");
                Check(EffectText.ShieldedTrap("mirror"),bold,21,Mathf.Min(w-342,839)-184,34);
                Check("Melt Away   ·   Your rival’s face-up monsters lose 200 ATK.",bold,21,514,29);
                Check("WASD or arrows",bold,20,Mathf.Min(236,w-1011)-10,30);
                for(int i=0;i<PerPage;i++)
                {
                    var (tile,print,name,count)=EditorCell(i);
                    if(name.xMin<tile.xMin || name.xMax>tile.xMax || name.yMin<print.yMax ||
                        count.yMin<name.yMax || count.yMax>tile.yMax || tile.yMax>h-79)
                        throw new InvalidDataException("Deck editor overlap at "+size+" in cell "+i);
                }
                string longest=decks.Select(Title).OrderByDescending(t=>TextWidth(t,21,bold)).First();
                foreach(var deck in decks)
                {
                    float span=Mathf.Min(w*.321f,432),picker=w*.255f;
                    int sides=w>=1340?3:4;
                    float step=Mathf.Min((w-216)/(sides*2+1),sides==3?166:137);
                    Check(Title(deck),menuFont,33,span-164,45);
                    Check(LifeTitle(deck,0,true),menuFont,20,143,29);
                    Check(LifeTitle(deck,1,true),menuFont,20,143,29);
                    Check(Title(deck),menuFont,45,picker-76,62);
                    Check(DeckPlan(deck),normal,23,picker+22,90,false);
                    Check(DeckPlan(deck),normal,25,463,78,false);
                    Check(DeckPlan(deck),normal,24,w-130,60,false);
                    Check(Title(deck),bold,24,step*.98f,36);
                    Check("Use "+Title(deck),menuFont,24,232,67);
                    Check("Using "+Title(deck),bold,24,209,36);
                    // Every cell has the same label widths, even after sorting and filtering.
                    var cell=EditorCell(0);
                    foreach(var entry in new DeckList(deck).Cards)
                    {
                        string title=EditorName(entry.Name,cell.name.width);
                        Check(title,bold,EditorNameSize,cell.name.width,cell.name.height,false,17);
                        for(int n=0;n<=entry.Limit;n++)
                            Check(EditorQuantity(entry.Card.Extra,n),bold,EditorCountSize,cell.count.width,cell.count.height,true,17);
                    }
                    var roster=Book.Monsters.FindAll(m=>!m.Old && m.Deck==deck);
                    var spells=Deck.Build(roster.Where(m=>m.Role!="token").ToList(),deck)
                        .Where(c=>c.Kind!=null).GroupBy(c=>c.Kind).Select(g=>g.First());
                    foreach(var card in roster.Select(m=>new Card{Slug=m.Slug}).Concat(spells))
                    {
                        Check(CardName(card,deck),caps,39,drawer-180,51);
                        string effectText=Effect(card,deck);
                        Check(effectText,normal,24,w*.43f,128,false);
                        Check(effectText,normal,20,Mathf.Min(w-558,750)-76,67,false);
                        if(card.Slug==null)
                        {
                            Check(SpellLabel(card,deck),bold,23,drawer-218,47);
                            CheckSide(longest+" countered "+CardName(card,deck),"The effect was cancelled.");
                        }
                        int split=effectText.IndexOf(" · ",StringComparison.Ordinal);
                        // The small read-only panel is also available while the rival moves.
                        Check(CardName(card,deck),caps,29,224,42);
                        Check(CardName(card,deck),caps,29,306,39);
                        if(card.Slug!=null && Book.StyleOf(deck).Call=="fusion")
                        {
                            string title=deck=="Topology"?LoopText(Book.LoopsOf(card.Slug)):CardName(card,deck);
                            foreach(int count in new[]{6,8,10})
                            {
                                float available=MaterialTagWidth(count,HandSlot(0,count,0).box.width)-6;
                                Check(MaterialLabel(title,false,count,available),bold,21,available,32,true,15);
                                Check(MaterialLabel(title,true,count,available),bold,21,available,32,true,15);
                            }
                        }
                        if(split>0)Check(effectText[..split],bold,21,352,27);
                        Check(split>0?effectText[(split+3)..]:effectText,normal,22,382,split>0?82:111,false);
                        if(split>0)Check(effectText[..split],bold,21,298,27);
                        Check(split>0?effectText[(split+3)..]:effectText,normal,22,328,split>0?91:120,false);
                        if(card.Slug!=null)
                            Check("Lose "+CardName(card,deck)+" and 8000 LP",normal,21,(Mathf.Min(w-342,839)-184)*.5f-31,34);
                        if(split>0)Check(effectText[..split],bold,21,drawer-73,27);
                        Check(split>0?effectText[(split+3)..]:effectText,normal,22,drawer-43,split>0?61:90,false);
                    }
                    var lesson=Practice.Open(deck);
                    void CheckOptions()
                    {
                        foreach(var c in lesson.Game.Me.Hand.Concat(lesson.Game.Me.Field).Concat(lesson.Game.Me.Extra))
                        foreach(var option in lesson.Options(c))
                        {
                            if(c.Kind=="make" && Book.StyleOf(deck).Call=="fusion" && option.Move.As.HasValue)
                            {
                                // This price wraps in the Extra Deck picker, outside the single-line drawer.
                                var result=option.Payment.Card;
                                int count=Math.Min(3,lesson.Game.Makes().Select(x=>x.Slug).Distinct().Count());
                                float pitch=Mathf.Min(734,(Mathf.Min(1470,w)-46)/count);
                                float room=pitch-59-(count==3?104:125);
                                Check("Choose summon",bold,23,drawer-90,55);
                                Check(CardName(result,deck),caps,29,room-22,42);
                                Check(Price(lesson.Game,result,option.Detail),bold,20,room,46,false);
                                Check(Effect(result,deck),normal,20,room,88,false);
                                continue;
                            }
                            Check(option.Move.As.HasValue?option.Title.Replace("Call",Method(deck)):option.Title,bold,23,drawer-114,31);
                            Check(option.Detail,normal,20,drawer-122,26);
                        }
                    }
                    CheckOptions();
                    lesson.DisplayStep(lesson.Options(Practice.Starter(lesson)).First(x=>x.Move.As.HasValue).Move);
                    CheckOptions();
                }
            }
            Debug.Log("TYPE CHECK "+checks+" labels and paragraphs, "+failures+" overflows");
            if(failures!=0)throw new InvalidDataException("Type too large for the player");
        }

        // Visual fixtures only. Use the same camera and scale as a duel, without writing a save.
        IEnumerator FieldReview()
        {
            scanning=true;
            Application.targetFrameRate=24;
            string dir=Environment.GetEnvironmentVariable("MYTHOS_SHOTS");
            Directory.CreateDirectory(dir);
            var cam=board.Eye;
            var target=new RenderTexture(768,432,24){antiAliasing=2};
            cam.targetTexture=target;
            cam.enabled=false;
            cam.aspect=16f/9;
            board.Frame(1280,720);
            var shot=new Texture2D(target.width,target.height,TextureFormat.RGB24,false);
            void Capture(string key)
            {
                cam.Render();
                RenderTexture.active=target;
                shot.ReadPixels(new Rect(0,0,target.width,target.height),0,0);
                RenderTexture.active=null;
                shot.Apply();
                File.WriteAllBytes(Path.Combine(dir,key+".jpg"),shot.EncodeToJPG(92));
            }
            var d=new Session("Dragon","Egypt",17).Game;
            board.Set(d,art,"Dragon");
            yield return null;
            while(board.Pieces.Active>0)yield return null;
            Capture("empty");
            foreach(var kind in new[]{"draw","dusk","equip","hush","mirror","pit","revive"})
            {
                var obj=board.ShowSpell(kind);
                yield return null;
                while(board.Pieces.Active>0)yield return null;
                var anim=obj.GetComponentInChildren<Animation>();
                if(!anim || anim["work"]==null)throw new InvalidDataException(kind);
                foreach(var skin in obj.GetComponentsInChildren<SkinnedMeshRenderer>())skin.updateWhenOffscreen=true;
                var clip=anim["work"].clip;
                anim.Stop();
                for(int frame=0;frame<8;frame++)
                {
                    clip.SampleAnimation(anim.gameObject,clip.length*(frame+.25f)/8);
                    yield return null;
                    Capture(kind+"-"+frame);
                }
                Destroy(obj.gameObject);
                yield return null;
            }
            int id=800;
            Card Unit(string name) => new Card{Slug=name,Id=id++,Pos="atk"};
            d.Side[0].Field=new[]{Unit("dravenna"),Unit("frostvane"),Unit("ashkarion"),Unit("rimelda"),Unit("cindermaw")};
            d.Side[1].Field=new[]{Unit("papyrath"),Unit("selkarth"),Unit("khepharon"),Unit("khepsol"),Unit("mantepher")};
            board.Sync(false);
            yield return null;
            while(board.Pieces.Active>0)yield return null;
            Capture("full");
            d.Side[0].Field[1]=null;
            d.Side[0].Tomb[1]="frostvane";
            d.Side[1].Ground=new Card{Kind="field",Id=id++};
            board.Sync(false);
            yield return null;
            while(board.Pieces.Active>0)yield return null;
            yield return null;
            Capture("wrapped");
            cam.targetTexture=null;
            target.Release();
            Destroy(shot);
            Debug.Log("FIELD CHECK complete "+board.Pieces.Faults+" faults");
            Application.Quit(board.Pieces.Faults==0?0:1);
        }

        // Fixed field of view across all units. An individually fitted portrait hides size errors.
        IEnumerator ScaleReview()
        {
            scanning=true;
            Application.targetFrameRate=24;
            var folder=Environment.GetEnvironmentVariable("MYTHOS_SHOTS");
            Directory.CreateDirectory(folder);
            var cam=board.Eye;
            var target=new RenderTexture(2048,448,24) {antiAliasing=4};
            cam.targetTexture=target;
            cam.enabled=false;
            cam.aspect=target.width/(float)target.height;
            cam.orthographic=true;
            cam.orthographicSize=3.5f;
            cam.backgroundColor=new Color(.105f,.136f,.19f);
            var shot=new Texture2D(target.width,target.height,TextureFormat.RGB24,false);
            int count=0;
            using var logFile=new StreamWriter(Path.Combine(folder,"units.tsv"));
            logFile.WriteLine("deck\tslug\tscale\tx\theightToHead");
            var gate=Environment.GetEnvironmentVariable("MYTHOS_LOAD");
            foreach(var deck in decks)
            {
                while(!string.IsNullOrEmpty(gate) && File.Exists(gate) && File.ReadAllText(gate).Contains("HOLD"))
                    yield return new WaitForSeconds(3);
                var order=Book.Monsters.Where(m=>!m.Old && m.Deck==deck)
                    .OrderBy(m=>deck=="Topology"?Book.LoopsOf(m.Slug):m.Role=="token"?-1:m.Extra?20:m.Level).ToArray();
                var row=new GameObject(deck);
                for(int n=0;n<order.Length;n++)
                {
                    var info=order[n];
                    var root=new GameObject(info.Slug).transform;
                    root.SetParent(row.transform,false);
                    root.localScale=Board.ModelScale(info);
                    root.localPosition=Vector3.right*(n-(order.Length-1)*.5f)*3.81f;
                    board.Pieces.Spawn("monsters/"+info.Slug,root);
                    yield return null;
                    while(board.Pieces.Active>0)yield return null;
                    var anim=root.GetComponentInChildren<Animation>();
                    if(!anim || anim["idle"]==null) throw new InvalidDataException(info.Slug+" missing idle");
                    anim.Stop();
                    anim["idle"].clip.SampleAnimation(anim.gameObject,.27f);
                    foreach(var r in root.GetComponentsInChildren<SkinnedMeshRenderer>())r.updateWhenOffscreen=true;
                    var head=root.GetComponentsInChildren<Transform>().FirstOrDefault(x=>x.name=="head");
                    logFile.WriteLine(deck+"\t"+info.Slug+"\t"+root.lossyScale.x+"\t"+root.position.x+"\t"+(head?head.position.y:0));
                    count++;
                }
                foreach(var angle in new[]{11,Board.TableAngle})
                {
                    cam.transform.rotation=Quaternion.Euler(angle,0,0);
                    cam.transform.position=Vector3.up*1.87f-cam.transform.forward*42;
                    row.transform.rotation=Quaternion.Euler(0,angle==11?180:0,0);
                    for(int j=0;j<row.transform.childCount;j++)
                    {
                        var model=row.transform.GetChild(j);
                        var pos=model.localPosition;
                        pos.x=(j-(order.Length-1)*.5f)*3.81f*(angle==11?-1:1);
                        model.localPosition=pos;
                    }
                    yield return null;
                    cam.Render();
                    RenderTexture.active=target;
                    shot.ReadPixels(new Rect(0,0,target.width,target.height),0,0);
                    RenderTexture.active=null;
                    shot.Apply();
                    File.WriteAllBytes(Path.Combine(folder,deck+"-"+angle+".png"),shot.EncodeToPNG());
                }
                logFile.Flush();
                Destroy(row);
                board.Pieces.Clear();
                yield return Resources.UnloadUnusedAssets();
            }
            cam.targetTexture=null;
            target.Release();
            Destroy(shot);
            Debug.Log("SCALE CHECK "+count+" models in "+decks.Count+" decks");
            Application.Quit(count==154 && board.Pieces.Faults==0?0:1);
        }

        // Render the same viewpoints for every art pass. No saved campaign is opened or written.
        IEnumerator Places()
        {
            scanning=true;
            Application.targetFrameRate=24;
            string output=Environment.GetEnvironmentVariable("MYTHOS_SHOTS");
            Directory.CreateDirectory(output);
            var scene=new GameObject("Shore review").AddComponent<IslandView>();
            var run=Campaign.New("Dragon",79);
            var cam=board.Eye;
            var target=new RenderTexture(1280,720,24) {antiAliasing=4};
            cam.targetTexture=target;
            cam.enabled=false;
            cam.aspect=16f/9;
            var shot=new Texture2D(target.width,target.height,TextureFormat.RGB24,false);
            yield return scene.Draw(run,cam,art);
            void Capture(string title)
            {
                cam.Render();
                RenderTexture.active=target;
                shot.ReadPixels(new Rect(0,0,target.width,target.height),0,0);
                RenderTexture.active=null;
                shot.Apply();
                File.WriteAllBytes(Path.Combine(output,title+".png"),shot.EncodeToPNG());
            }
            scene.Overview=true;
            scene.Follow(run,0);
            yield return null;
            Capture("00-island");
            var focus=new [] {"ember-peak","wild-grove","sun-ruins","night-hollow","fairground","neon-city","galehorn","crown","cataracts",
                "cinder-steps","lantern-shrine","amber-gorge","frostwatch","mill-vale","signal-bluffs","standing-stones","moraine-lake"};
            for(int i=0;i<focus.Length;i++)
            {
                var site=i<7?scene.Land(i):i==7?Vector3.zero:i==8?new Vector3(13,0,-3.86f):
                    i==16?new Vector3(-6.25f,0,32.47f):scene.Terrain.Outposts[i-9];
                var center=scene.Terrain.Ground(site)+Vector3.up*(i==7?1.51f:2.1f);
                cam.transform.rotation=Quaternion.Euler(i==3?43:39,i==6?16:-9,0);
                cam.transform.position=center-cam.transform.forward*55;
                cam.orthographicSize=i==7?4.75f:6.9f;
                yield return null;
                Capture((i+1).ToString("00")+"-"+focus[i]);
            }
            scene.Overview=false;
            scene.Close=true;
            var actor=scene.Heroes[0];
            actor.position=scene.Terrain.Ground(IslandView.Street);
            foreach(var t in new[]{0,10,16,22})
            {
                if(t==0)scene.Follow(run,0);
                else
                    for(int frame=0;frame<36;frame++)
                    {
                        scene.Follow(run,1f/24);
                        yield return null;
                    }
                scene.PoseTram(t);
                cam.transform.rotation=Quaternion.Euler(23,-12,0);
                cam.transform.position=new Vector3(-12.43f,2.29f,1)-cam.transform.forward*55;
                cam.orthographicSize=4.37f;
                yield return null;
                Capture("market-"+t);
            }
            // The studio turntable below uses the rig's authoring coordinates.
            actor.localScale=Vector3.one;
            actor.position=scene.Terrain.Ground(scene.Terrain.Nearest(new Vector3(3.5f,0,-3.5f)));
            var start=actor.position;
            scene.Follow(run,0);
            for(int i=1;i<scene.Heroes.Length;i++)scene.Heroes[i].gameObject.SetActive(false);
            // A fixed studio background makes every silhouette and the full gait visible.
            foreach(var renderer in scene.GetComponentsInChildren<Renderer>())
                if(!renderer.transform.IsChildOf(actor)) renderer.enabled=false;
            cam.backgroundColor=new Color(.105f,.136f,.19f);
            for(int i=0;i<10;i++)
            {
                actor.rotation=Quaternion.Euler(0,36*i,0);
                cam.orthographicSize=1.71f;
                cam.transform.rotation=Quaternion.Euler(6,0,0);
                cam.transform.position=start+Vector3.up*1.39f-cam.transform.forward*37;
                yield return null;
                Capture("hero-"+i);
            }
            actor.rotation=Quaternion.Euler(0,-32,0);
            cam.transform.rotation=Quaternion.Euler(2,0,0);
            cam.transform.position=start+Vector3.up*2.23f-cam.transform.forward*28;
            cam.orthographicSize=.64f;
            scene.StudioActor.Pose(0,.15f,true);
            yield return null;
            Capture("hero-detail");
            cam.transform.position=start+Vector3.up*1.35f-cam.transform.forward*28;
            cam.orthographicSize=1.56f;
            for(int i=0;i<4;i++)
            {
                scene.StudioActor.Signal(.1f,i/3f);
                yield return null;
                Capture("gesture-"+i);
            }
            actor.rotation=Quaternion.Euler(0,76,0);
            for(int i=-5;i<14;i++)
            {
                scene.StudioActor.Pose(7.63f/24,1f/24);
                yield return null;
                if(i>=0)Capture("stride-"+i.ToString("00"));
            }
            cam.targetTexture=null;
            target.Release();
            Destroy(target);
            Destroy(shot);
            Debug.Log("LANDMARK CHECK complete");
            Application.Quit(0);
        }

        // Render the imported clips on the actual player, never in the release.
        IEnumerator Scan()
        {
            scanning=true;
            Application.targetFrameRate=24;
            string output=Environment.GetEnvironmentVariable("MYTHOS_SHOTS");
            var cam=board.Eye;
            const int size=128, frames=8;
            var target=new RenderTexture(size,size,24);
            cam.targetTexture=target;
            cam.enabled=false;
            cam.aspect=1;
            cam.orthographic=true;
            cam.orthographicSize=3.35f;
            cam.backgroundColor=new Color(.105f,.136f,.19f);
            bool table=Environment.GetCommandLineArgs().Contains("-tableAngle");
            cam.transform.rotation=table ? Quaternion.Euler(Board.TableAngle,0,0) : Quaternion.Euler(18,153,0);
            cam.transform.position=Vector3.up*1.45f-cam.transform.forward*14;
            int clips=0,loaded=0;
            using var file=new StreamWriter(Path.Combine(output,"clips.tsv"));
            file.WriteLine("deck\tslug\tclip\tseconds\tfinite\tcurves");
            var gate=Environment.GetEnvironmentVariable("MYTHOS_LOAD");
            bool props=Environment.GetCommandLineArgs().Contains("-props");
            var models=props ? Directory.GetFiles(Path.Combine(Application.streamingAssetsPath,"Mythos","props"),"*.bytes")
                .OrderBy(path=>path).Select(path=>new Monster {Slug=Path.GetFileNameWithoutExtension(path),Deck="Spells",Data=new JsonMap()})
                : Book.Monsters.Where(m=>!m.Old);
            foreach (var info in models)
            {
                while(!string.IsNullOrEmpty(gate) && File.Exists(gate) && File.ReadAllText(gate).Contains("HOLD"))
                    yield return new WaitForSeconds(3);
                var root=new GameObject(info.Slug);
                root.transform.localScale=props?Vector3.one*1.4f:Board.ModelScale(info);
                board.Pieces.Spawn((props?"props/":"monsters/")+info.Slug,root.transform);
                yield return null;
                while(board.Pieces.Active>0) yield return null;
                yield return null;
                var anim=root.GetComponentInChildren<Animation>();
                if(anim==null) Debug.LogError("No animation for "+info.Slug);
                else
                {
                    loaded++;
                    var states=anim.Cast<AnimationState>().Where(s=>s.name==s.clip.name).OrderBy(s=>s.name).ToArray();
                    var bones=anim.GetComponentsInChildren<Transform>();
                    foreach(var renderer in anim.GetComponentsInChildren<SkinnedMeshRenderer>()) renderer.updateWhenOffscreen=true;
                    var look=info.Data.Map("look");
                    float tall=(float)(look?.Number("tall") ?? 3.0)*root.transform.localScale.y;
                    float length=(float)(look?.Number("deep") ?? 0)*root.transform.localScale.z;
                    float baseSize=Mathf.Clamp(Mathf.Max(tall*1.2f,length*.77f),2.65f,5.25f);
                    var strip=new Texture2D(frames*size,states.Length*size,TextureFormat.RGB24,false);
                    for(int row=0;row<states.Length;row++)
                    {
                        var state=states[row];
                        var clip=state.clip;
                        bool entrance=state.name=="summon" || state.name=="apart" || state.name=="rise";
                        cam.orthographicSize=entrance?7.55f:props?5.75f:state.name=="idle"?baseSize:Mathf.Max(4.9f,baseSize);
                        cam.transform.position=Vector3.up*(entrance?2.6f:props?1.44f:tall*.54f)-cam.transform.forward*14;
                        anim.Stop();
                        bool finite=clip.length>0;
                        for(int i=0;i<frames;i++)
                        {
                            clip.SampleAnimation(anim.gameObject,clip.length*(i+.25f)/frames);
                            foreach(var bone in bones)
                            {
                                var v=bone.position.sqrMagnitude;
                                if(float.IsNaN(v)||float.IsInfinity(v)) finite=false;
                            }
                            // Skinning is cached for one player frame, even across manual camera renders.
                            yield return null;
                            cam.Render();
                            RenderTexture.active=target;
                            strip.ReadPixels(new Rect(0,0,size,size),size*i,(states.Length-1-row)*size,false);
                            RenderTexture.active=null;
                        }
                        file.WriteLine(info.Deck+"\t"+info.Slug+"\t"+state.name+"\t"+clip.length+"\t"+finite+"\t"+bones.Length);
                        clips++;
                        yield return null;
                    }
                    strip.Apply();
                    File.WriteAllBytes(Path.Combine(output,info.Slug+".jpg"),strip.EncodeToJPG(91));
                    Destroy(strip);
                }
                file.Flush();
                Destroy(root);
                board.Pieces.Clear();
                if(loaded%12==0) yield return Resources.UnloadUnusedAssets();
                yield return null;
            }
            cam.targetTexture=null;
            target.Release();
            Debug.Log("ANIMATION CHECK "+loaded+" monsters "+clips+" clips "+board.Pieces.Faults+" faults");
            Application.Quit(loaded==(props?30:154) && board.Pieces.Faults==0 ? 0 : 1);
        }
    }
}
#endif
