using System.Collections;
using System.Collections.Generic;
using System.Linq;
using Mythos.Rules;
using UnityEngine;

namespace Mythos
{
    public sealed partial class Board : MonoBehaviour
    {
        public Camera Eye { get; private set; }
        public Figures Pieces { get; private set; }
        readonly Dictionary<int, GameObject> units = new();
        readonly Transform[,] standing=new Transform[2,Rule.Zones];
        readonly Card[,] covered=new Card[2,Rule.Zones];
        readonly bool[,] large=new bool[2,Rule.Zones];
        public bool Tall(int p,int z) => large[p,z];
        readonly Dictionary<int, string> keys = new();
        readonly HashSet<int> loaded = new();
        readonly List<Material> materials = new();
        readonly Renderer[,,] tiles = new Renderer[2, 5, 2];
        readonly Color empty = new Color(.17f, .19f, .24f);
        readonly Color back = new Color(.85f,.85f,.91f);
        Mesh quad;
        Renderer sigil;
        Art art;
        readonly GameObject[] relics=new GameObject[2];
        TablePieces counters;
        readonly Dial[] dials=new Dial[2];
        readonly int[] lit=new int[2];
        int? preview;
        public int? PreviewHour => preview;
        readonly Renderer[,] stacks=new Renderer[2,2];
        static readonly HashSet<string> Objects=new() { "draw","dusk","equip","hush","mirror","pit","revive" };
        public static Vector3 Grave(int p) => new Vector3(p==0?9.17f:-9.17f,.08f,p==0?-2.95f:2.95f);
        public static Vector3 Pile(int p,bool extra) => new Vector3((p==0?1:-1)*(extra?-9:9),.12f,p==0?-6.7f:6.7f);
        public static Vector3 DialSpot(int p,bool clock=true) =>
            new Vector3(p==0?7.47f:-7.47f,clock?.48f:.09f,p==0?-5.22f:5.22f);
        Duel duel;
        Transform stage;
        Transform surface;
        float approach;
        readonly List<Transform> entering=new();

        // The platform opens from the crossing before the decks and graves settle.
        // The card camera and hit targets are unchanged once the match begins.
        internal void Approach(float progress,float pitch,float size)
        {
            if(!IslandFight || !stage)return;
            if(progress<=0)
            {
                foreach(Transform child in stage)
                    if(child!=surface && child.gameObject.activeSelf)
                    {
                        entering.Add(child);
                        child.gameObject.SetActive(false);
                    }
            }
            if(progress>=.76f && entering.Count>0)
            {
                foreach(var child in entering)if(child)child.gameObject.SetActive(true);
                entering.Clear();
            }
            float lift=1-Mathf.SmoothStep(0,1,progress);
            approach=lift*(size-8.62f);
            Eye.transform.rotation=Quaternion.Euler(Mathf.Lerp(TableAngle,pitch,lift),0,0);
            FrameTable();
            Eye.transform.position+=Vector3.up*(lift*1.87f);
            Frame(Screen.width,Screen.height);
        }
        internal bool IslandFight { get; private set; }
        internal int CallingSeat => sourceSeat>=0?sourceSeat:entrySeat;
        internal bool HasSurface => surface && surface.childCount>0;
        float tableLight,headroom,requestedRoom;
        readonly float[] farTops=new float[Rule.Zones];
        static readonly int TableLight=Shader.PropertyToID("_TableLight");
        static readonly int TableHue=Shader.PropertyToID("_TableHue");
        static readonly int CastShadows=Shader.PropertyToID("_CastShadows");
        static readonly int StageNear=Shader.PropertyToID("_StageNear");

        void LateUpdate()
        {
            if(!stage || duel==null) return;
            DrawEffects();
            tableLight=Mathf.MoveTowards(tableLight,duel.Player==0?-1:1,4*Time.deltaTime);
            Shader.SetGlobalFloat(TableLight,tableLight);
            if(!Mathf.Approximately(headroom,requestedRoom))
            {
                headroom=Mathf.MoveTowards(headroom,requestedRoom,Time.deltaTime*1.9f);
                FrameTable();
            }
            counters?.Draw(Eye,standing);
            for(int p=0;p<2;p++)
                if(dials[p]!=null && relics[p]) dials[p].Show(relics[p].transform,p==0?preview??lit[0]:lit[1]);
        }

        public void Preview(Card card)
        {
            preview=null;
            if(card==null || duel?.Player!=0 || duel.Me.Style!="Clockwork")return;
            int z=System.Array.IndexOf(duel.Me.Field,card);
            preview=z<0?duel.Winds(id:card.Id):duel.Winds(z);
        }

        public void Work(int seat)
        {
            if(!relics[seat])return;
            var anim=relics[seat].GetComponentInChildren<Animation>();
            if(!anim || anim["work"]==null) return;
            anim.CrossFade("work",.1f);
            if(anim["idle"]!=null)anim.CrossFadeQueued("idle",.2f);
        }

        public static Vector3 Spot(int p, int z, bool rear = false)
            => new Vector3((p == 0 ? z - 2 : 2 - z) * 3f, .08f, (rear ? 6.7f : 3.1f) * (p == 0 ? -1 : 1));

        public static Vector3 ModelScale(Monster info) => Vector3.one*(float)info.Data.Number("scale");

        void Awake()
        {
            quad = new Mesh {
                vertices = new[] { new Vector3(-.5f,-.5f,0),new Vector3(.5f,-.5f,0),new Vector3(.5f,.5f,0),new Vector3(-.5f,.5f,0) },
                uv = new[] { Vector2.zero,Vector2.right,Vector2.one,Vector2.up },
                triangles = new[] { 0,2,1,0,3,2 }
            };
            quad.RecalculateNormals();
            Eye = new GameObject("Duel camera").AddComponent<Camera>();
            Eye.transform.SetParent(transform, false);
            Eye.orthographic = false;
            Eye.clearFlags = CameraClearFlags.SolidColor;
            Eye.backgroundColor = new Color(.04f,.06f,.12f);
            DuelCamera();
            Eye.gameObject.AddComponent<AudioListener>();
            Pieces = gameObject.AddComponent<Figures>();

            var plane = new GameObject("Summon");
            plane.transform.SetParent(Eye.transform,false);
            plane.transform.localPosition = Vector3.forward;
            plane.AddComponent<MeshFilter>().sharedMesh = quad;
            sigil = plane.AddComponent<MeshRenderer>();
            sigil.sharedMaterial = new Material(Resources.Load<Shader>("Summon"));
            sigil.enabled = false;
        }

        IEnumerator Start()
        {
            if(Application.isBatchMode) yield break;
            // Compile the actual summon pass behind the loading screen. At progress zero it is transparent.
            sigil.transform.localScale = Vector3.one * .01f;
            sigil.enabled = true;
            yield return new WaitForEndOfFrame();
            sigil.enabled = false;
        }

        void OnDestroy()
        {
            ClearEffects();
            counters?.Clear();
            if(sigil) Destroy(sigil.sharedMaterial);
            Destroy(quad);
        }

        public const int TableAngle=44;
        public void DuelCamera()
        {
            Eye.orthographic = false;
            Eye.transform.rotation = Quaternion.Euler(TableAngle, 0, 0);
            FrameTable();
        }

        // Make space for a tall silhouette on the far row without changing the scale of any piece.
        void FrameTable()
        {
            float room=Mathf.SmoothStep(0,1,headroom);
            Eye.transform.position=-Eye.transform.forward*(34+room*4.6f)+Vector3.down*(1.36f-room*.84f);
            // Hold the height of an outer lane as the camera leans into a long strike.
            if(sourceSeat>=0)Eye.transform.position+=Eye.transform.up*(combatLane*Eye.transform.up.x);
        }

        void Headroom(bool immediate=false)
        {
            requestedRoom=0;
            for(int z=0;z<Rule.Zones;z++)requestedRoom=Mathf.Max(requestedRoom,farTops[z]);
            if(immediate){headroom=requestedRoom;FrameTable();}
        }

        public void Frame(float width, float height)
        {
            float span=IslandFight?Mathf.Max(8.62f,14.36f*height/width):Mathf.Max(7.28f,12.28f*height/width);
            Eye.fieldOfView = Mathf.Rad2Deg * 2 * Mathf.Atan((span+approach) / 34);
        }

        public void ResetTable()
        {
            StopAllCoroutines();
            ClearEffects();
            sigil.enabled = false;
            if (stage) Destroy(stage.gameObject);
            stage=null;
            entering.Clear();
            approach=0;
            IslandFight=false;
            surface=null;
            lobbyKey=null;
            champion=null;
            arena=null;
            lobbySky=null;
            preview=null;
            for(int p=0;p<2;p++) { relics[p]=null; dials[p]=null; }
            Shader.SetGlobalFloat(CastShadows,0);
            Shader.SetGlobalFloat(StageNear,0);
            Pieces.Clear();
            foreach (var mat in materials) Destroy(mat);
            materials.Clear();
            modules.Clear();
            System.Array.Clear(tombs,0,tombs.Length);
            System.Array.Clear(standing,0,standing.Length);
            System.Array.Clear(plateRigs,0,plateRigs.Length);
            System.Array.Clear(forming,0,forming.Length);
            System.Array.Clear(returningAt,0,returningAt.Length);
            System.Array.Clear(covered,0,covered.Length);
            System.Array.Clear(large,0,large.Length);
            units.Clear();
            keys.Clear();
            loaded.Clear();
            travelling=cutout=landing=outline=spark=null;
            entrySeat=sourceSeat=veiledSeat=-1;
            Casting=false;
            requestedRoom=headroom=0;
            System.Array.Clear(farTops,0,farTops.Length);
        }

        Renderer Plane(string title, Vector3 pos, float width, float height, Color color)
        {
            var tile = new GameObject(title);
            tile.AddComponent<MeshFilter>().sharedMesh = quad;
            tile.transform.SetParent(stage, false);
            tile.transform.position = pos;
            tile.transform.rotation = Quaternion.Euler(90, 0, 0);
            tile.transform.localScale = new Vector3(width, height, 1);
            var renderer = tile.AddComponent<MeshRenderer>();
            var mat = Pieces.GetDefaultMaterial();
            materials.Add(mat);
            mat.SetFloat("_Flat", 1);
            mat.color = color;
            renderer.sharedMaterial = mat;
            return renderer;
        }

        public void Set(Duel d, Art pictures, string deck) => Set(d,pictures,deck,null,null);

        internal void Set(Duel d, Art pictures, string deck, IslandView island, Campaign journey)
        {
            ResetTable();
            duel = d;
            IslandFight=island && journey!=null;
            DuelCamera();
            counters ??= new TablePieces(Pieces);
            art = pictures;
            tableLight=duel.Player==0?-1:1;
            if(!ColorUtility.TryParseHtmlString(Book.Data.Map("decks").Map(deck).Text("color"),out var hue))
                hue=Color.white;
            Shader.SetGlobalColor(TableHue,hue);
            Shader.SetGlobalFloat(CastShadows,1);
            Shader.SetGlobalFloat(StageNear,IslandFight?0:21);
            var ground=Book.Data.Map("decks").Map(deck).Text("ground");
            stage = new GameObject("Board").transform;
            stage.SetParent(transform, false);
            var land = new GameObject(IslandFight?"Duel platform":ground).transform;
            surface=land;
            land.SetParent(stage, false);
            if(IslandFight)island.Stand(journey,this,land);
            else
            {
                land.localRotation = Quaternion.Euler(0,180,0);
                Pieces.Spawn("grounds/" + ground, land);
                var sky=Plane("Horizon",Vector3.down*5,128,96,new Color(.52f,.55f,.61f));
                sky.sharedMaterial.mainTexture=art.BoardSky(deck);
            }
            for (int p = 0; p < 2; p++)
            for (int z = 0; z < 5; z++)
            for (int r = 0; r < 2; r++)
            {
                var spot = Spot(p, z, r == 1);
                float w = r == 0 ? 1.87f : 1.69f;
                tiles[p,z,r] = Plane("Card", spot, w, w * 1.458f, empty);
            }
            for (int p=0;p<2;p++)
            {
                int sign=p==0?1:-1;
                grounds[p]=Plane("Field spell",GroundSlot(p),1.32f,1.93f,Color.white);
                grounds[p].transform.rotation=Quaternion.Euler(0,90,0)*Quaternion.Euler(90,0,0);
                var yard=new GameObject("Graveyard").transform;
                yard.SetParent(stage,false);
                yard.position=Grave(p);
                yard.rotation=Quaternion.Euler(0,180*p,0);
                Pieces.Spawn("graves/"+FileOf(p),yard);
                for(int k=0;k<2;k++)
                {
                    var point=Pile(p,k==1);
                    // Thin ivory stock and a navy edge. Avoid strobing black/white steps as the view leans.
                    for(int n=0;n<5;n++)
                        Plane("Stack",point+Vector3.up*n*.036f,1.97f,2.87f,n%2==0?
                            new Color(.48f,.49f,.52f):new Color(.74f,.70f,.62f));
                    stacks[p,k]=Plane("Top",point+Vector3.up*.18f,1.97f,2.87f,Color.white);
                }
            }
            Sync(false);
        }

        string FileOf(int p) => Book.Data.Map("decks").Map(duel.Side[p].Style).Text("file");

        public Renderer Sigil(Color accent,int sides)
        {
            float size=2*Mathf.Tan(Eye.fieldOfView*.5f*Mathf.Deg2Rad);
            sigil.transform.localScale=new Vector3(size*Eye.aspect,size,1);
            var mat=sigil.sharedMaterial;
            mat.color=accent;
            mat.SetFloat("_Progress",0);
            mat.SetFloat("_Aspect",Eye.aspect);
            mat.SetFloat("_Sides",sides);
            sigil.enabled=true;
            return sigil;
        }

        public void WarmSpell(string kind)
        {
            if(Objects.Contains(kind))Pieces.Prepare("props/deed_"+kind);
        }

        internal bool Casting { get; private set; }
        public IEnumerator Spell(Ev e)
        {
            if(!Objects.Contains(e.Kind) || !stage)yield break;
            Casting=true;
            var piece=ShowSpell(e.Kind);
            float limit=Time.time+1.6f;
            while(piece && piece.childCount==0 && Time.time<limit)yield return null;
            if(piece && piece.childCount>0)yield return new WaitForSeconds(Length(piece,"work",1.3f));
            if(piece)Destroy(piece.gameObject);
            Casting=false;
        }

        internal Transform ShowSpell(string kind)
        {
            var piece=new GameObject(kind);
            piece.transform.SetParent(stage,false);
            piece.transform.position=new Vector3(0,.12f,-.86f);
            float size=kind switch { "equip"=>.69f,"dusk"=>.86f,"draw"=>.96f,_=>1.07f };
            piece.transform.localScale=Vector3.one*size;
            Pieces.Spawn("props/deed_"+kind,piece.transform);
            return piece.transform;
        }

        internal void RefreshExtra(int p)
        {
            var side=duel.Side[p];
            var mat=stacks[p,1].sharedMaterial;
            var top=side.Extra.Count>0?side.Extra[0]:null;
            mat.mainTexture=top==null?art.Get("back"):art.BoardFace(top,side.Style);
            FrameCard(mat,top);
        }

        public void Sync(bool summon = true)
        {
            counters.Sync(duel);
            var live = new HashSet<int>();
            for(int p=0;p<2;p++)
            {
                var side=duel.Side[p];
                stacks[p,0].sharedMaterial.mainTexture=art.Get("back");
                RefreshExtra(p);
                bool clock=side.Style=="Clockwork", tally=clock || side.Style=="Trooper";
                if(tally) lit[p]=clock?side.Count:duel.Stood(p)?0:Mathf.Min(3,side.Field.Count(x=>x!=null));
                if((tally || duel.On(p)) && !relics[p])
                {
                    var piece=relics[p]=new GameObject("Relic");
                    piece.transform.SetParent(stage,false);
                    int sign=p==0?1:-1;
                    if(tally) dials[p]=new Dial();
                    piece.transform.position=tally?DialSpot(p,clock)
                                                    :new Vector3(-9*sign,.08f,-2.25f*sign);
                    piece.transform.rotation=clock?Quaternion.Euler(19,180,0):Quaternion.Euler(0,180*p,0);
                    piece.transform.localScale=Vector3.one*(clock?1.54f:1.37f);
                    Pieces.Spawn("props/relic_"+FileOf(p),piece.transform);
                }
                else if(!tally && !duel.On(p) && relics[p]) Destroy(relics[p]);
            }
            for (int p = 0; p < 2; p++)
            for (int z = 0; z < 5; z++)
            {
                var side = duel.Side[p];
                for (int r = 0; r < 2; r++)
                {
                    var card = r == 0 ? side.Field[z] : side.Back[z];
                    var tile=tiles[p,z,r];
                    if(r==0)
                    {
                        if(StillForming(p,z,card))continue;
                        if(forming[p,z] || paper && tile.sharedMaterial.shader==paper)EndPaper(p,z,false);
                    }
                    tile.enabled=card!=null && (r==1 || card.Hidden || !loaded.Contains(card.Id) || keys[card.Id]!=card.Slug);
                    if(!tile.enabled)continue;
                    SetPrint(tile,card,p,r==0?card.Hidden:!card.Up,true);
                    tile.transform.rotation=Flat(card.Pos=="def");
                }
                var m = side.Field[z];
                standing[p,z]=null;
                covered[p,z]=m?.Hidden==true?m:null;
                large[p,z]=false;
                if(p==1)farTops[z]=0;
                if (m == null || m.Hidden) continue;
                live.Add(m.Id);
                Place(p,z,m,summon);
            }
            Headroom(!summon);
            Details();
            foreach (int id in units.Keys.Where(id => !live.Contains(id)).ToArray())
            {
                Destroy(units[id]);
                units.Remove(id);
                keys.Remove(id);
                loaded.Remove(id);
            }
        }

        void Place(int p,int z,Card m,bool summon,bool fromSplit=false)
        {
            var side=duel.Side[p];
            if (keys.TryGetValue(m.Id, out string old) && old != m.Slug)
            {
                Destroy(units[m.Id]);
                units.Remove(m.Id);
                loaded.Remove(m.Id);
            }
            bool created=!units.TryGetValue(m.Id,out var go);
            if (created)
            {
                go = new GameObject(m.Slug);
                go.transform.SetParent(stage, false);
                go.transform.localScale = ModelScale(duel.Info(m));
                units[m.Id] = go;
                keys[m.Id] = m.Slug;
            }
            go.SetActive(true);
            standing[p,z]=go.transform;
            bool reveal=fromSplit || entrySeat==p && entryZone==z;
            bool handoff=reveal;
            if(handoff)forming[p,z]=go.transform;
            if(loaded.Contains(m.Id) && !forming[p,z])tiles[p,z,0].enabled=false;
            var anim=go.GetComponentInChildren<Animation>();
            if(anim && !anim.IsPlaying("summon") && anim["stance"]!=null)
            {
                if(m.Pos=="def" && !anim.IsPlaying("stance")) anim.CrossFade("stance",.14f);
                if(m.Pos!="def" && anim.IsPlaying("stance")) anim.CrossFade("idle",.14f);
            }
            var previous=go.transform.position;
            var rotation=go.transform.rotation;
            go.transform.position = Spot(p,z) + Vector3.up * .02f;
            var info=duel.Info(m);
            float x=go.transform.position.x;
            bool guard=m.Pos=="def";
            float facing=(float)info.Data.Map("pose").Number(guard?"defend":"turn");
            if(p==1)facing=guard && (info.Data.Map("look")?.Number("deep")??0)*go.transform.localScale.z<4.2
                ?1.05f:Mathf.Min(.3f,Mathf.Abs(.045f*x));
            // Give neighbouring wings room without changing the deck's scale.
            bool left=z>0 && side.Field[z-1]!=null, right=z<4 && side.Field[z+1]!=null;
            var look=info.Data.Map("look");
            float depth=(float)(look?.Number("deep")??0)*go.transform.localScale.z;
            float height=(float)(look?.Number("tall")??0)*go.transform.localScale.y;
            large[p,z]=height>4 || depth>4.45f;
            float top=(float)(double)info.Data.List("max")[2]*go.transform.localScale.y;
            if(p==1)
            {
                // Long tails and the Kitchen assembly also rise above the resting silhouette.
                float peak=Mathf.Max(top,depth*.75f);
                if(info.Deck=="Kitchen" && info.Needs!=null)peak=Mathf.Max(peak,4.12f);
                farTops[z]=Mathf.Clamp01((peak-3.27f)*.96f);
                if(summon || entrySeat==p)Headroom();
            }
            // Keep tall heads off the rival's stat line. Turn a long flank into open space.
            if(p==0 && large[p,z]) go.transform.position+=Vector3.back*.57f;
            if(depth>4.45f && !left && !right)
                facing=guard?1.15f:p==0?.96f:.58f;
            float turn=(x>.1f?-1:1)*(p==0?1:-1);
            // From behind, the rider's cape covers the sword arm at the default angle.
            if(p==0 && info.Slug=="rimelda")facing=guard?1.67f:2.04f;
            // A single neighbour still leaves room for the long snout. Keep
            // the feet in their own lane and turn the jaw toward the free one.
            if(info.Slug=="regnath" && left!=right)
            {
                turn=left?1:-1;
                facing=p==0?.88f:.56f;
                go.transform.position+=Vector3.right*(turn*(p==0?.42f:-.42f));
                if(p==0)go.transform.position+=Vector3.back*.15f;
            }
            // The serpent's neck sweeps over the next column at rest.
            // Show the curved prow below the far row, clear of its labels.
            if(p==0 && info.Slug=="drakhavn" && !left && !right)
            {
                facing=1.28f;
                go.transform.position+=Vector3.back*.38f;
            }
            bool winged=info.Slug=="glacendra" || info.Slug=="ashkarion" || info.Slug=="cindermaw"
                || info.Slug=="kondorath" || info.Slug=="polarion";
            if(winged && (left || right))
            {
                facing=left && right?1.32f:guard?1.24f:1.02f;
                if(left!=right)go.transform.position+=Vector3.right*(left?.33f:-.33f)*(p==0?1:-1);
            }
            // Make room for folded wings on a full front row. Keep neighbouring
            // figures over their own printed slots and preserve their scale.
            if(!winged && !large[p,z] && info.Deck=="Dragon" && left!=right)
            {
                var neighbour=side.Field[left?z-1:z+1];
                if(!neighbour.Hidden && neighbour.Slug is "glacendra" or "ashkarion" or "cindermaw")
                    go.transform.position+=Vector3.right*((left?.28f:-.28f)*(p==0?1:-1));
            }
            go.transform.rotation=Quaternion.Euler(0,p*180+turn*facing*Mathf.Rad2Deg,0);
            if(created)
            {
                int id=m.Id;
                string slug=m.Slug;
                Pieces.Spawn("monsters/"+slug,go.transform,summon,animation=>{
                    if(!go || !go.activeInHierarchy || standing[p,z]!=go.transform ||
                        !units.TryGetValue(id,out var host) || host!=go)return;
                    loaded.Add(id);
                    bool arriving=forming[p,z]==go.transform;
                    bool late=arriving && !fromSplit && (entrySeat!=p || entryZone!=z);
                    if(late && animation)
                    {
                        animation.Stop();
                        if(animation["idle"]!=null)animation.Play("idle");
                    }
                    bool inSlot=!late && arriving && summon && animation && BeginInSlot(slug,animation);
                    if(inSlot && entrySeat==p && entryZone==z)labelAfter=.54f;
                    if(arriving)
                        StartCoroutine(TransferPrint(p,z,go.transform,animation,top,summon && !late));
                    else tiles[p,z,0].enabled=false;
                    if(!animation)return;
                    if(slug=="glacendra")TailClearance.Attach(animation);
                    if(!late && (summon || reveal))
                    {
                        float span=!summon?.32f:inSlot?.41f:top>5.3f?.96f:top>4.1f && p==1?.72f:.47f;
                        float highUntil=!summon || p==0 && slug is not ("campanorex" or "clubossus" or "quadrixel")?0:slug switch {
                            "kondorath"=>.78f, "clubossus"=>p==1?1.43f:.65f,
                            "drakhavn"=>.52f, "umbrisse"=>.35f, "torquebull"=>.43f,
                            "campanorex"=>.96f,"frostvane"=>.44f,"corvantis"=>.51f,
                            "polarion"=>.98f, "lodegar"=>.46f, "quadrixel"=>.68f, _=>0
                        };
                        // Keep the opening pose readable. A few far-side spirals need
                        // the extra headroom until their authored descent has begun.
                        float first=highUntil>0?.62f:p==1 && top>4.1f?.78f:inSlot?.88f:.84f;
                        if(summon && slug=="campanorex")first=p==1?.32f:.54f;
                        if(summon && slug=="polarion" && p==1)first=.48f;
                        if(summon && slug=="quadrixel")first=p==1?.46f:.53f;
                        if(summon && slug=="clubossus")first=p==1?.56f:.79f;
                        float rise=Mathf.Clamp(top*.43f,.38f,1.58f);
                        if(fromSplit)
                        {
                            first=.57f;
                            rise=Mathf.Min(1.04f,top*.52f);
                            span=.46f;
                        }
                        if(summon && slug is "regnath" or "glacendra")
                        {
                            // Give the tucked pose time to rise into the first
                            // footfall or wing beat before reaching full span.
                            first=slug=="regnath"?.68f:.63f;
                            span=.42f;
                            rise=Mathf.Min(top*.50f,1.87f);
                        }
                        StartCoroutine(Emerge(go.transform,animation.transform,Spot(p,z),span,highUntil,first,rise));
                    }
                    if((late || !summon) && m.Pos=="def" && animation["stance"]!=null)animation.CrossFade("stance",.14f);
                });
            }
            else
            {
                if(handoff && loaded.Contains(m.Id))
                    StartCoroutine(TransferPrint(p,z,go.transform,anim,top,summon));
                if(summon && (Vector3.Distance(previous,go.transform.position)>.01f || Quaternion.Angle(rotation,go.transform.rotation)>.5f))
                    StartCoroutine(Adjust(go.transform,previous,rotation));
            }
        }

        static IEnumerator Adjust(Transform piece,Vector3 start,Quaternion before)
        {
            var end=piece.position;
            var after=piece.rotation;
            for(float t=0;piece && t<.34f;t+=Time.deltaTime)
            {
                float f=Motion.Ease(t,0,.34f);
                piece.SetPositionAndRotation(Vector3.Lerp(start,end,f),Quaternion.Slerp(before,after,f));
                yield return null;
            }
            if(piece)piece.SetPositionAndRotation(end,after);
        }

        // Resolve can remove a defender in the same step as its reveal. Use the previous
        // slot for the animation, and only show the face after the rules turn it up.
        public IEnumerator Reveal(int p,int z,System.Action faceUp=null)
        {
            var card=covered[p,z];
            if(card==null || card.Hidden)yield break;
            covered[p,z]=null;
            var tile=tiles[p,z,0];
            var pose=tile.transform.rotation;
            var upright=Quaternion.Euler(0,card.Pos=="def"?90:0,0)*Quaternion.Euler(90,0,0);
            var origin=tile.transform.position;
            bool shown=false;
            for(float t=0;t<1;t+=Time.deltaTime/.89f)
            {
                float f=Mathf.SmoothStep(0,1,t);
                if(!shown && f>=.5f)
                {
                    shown=true;
                    SetPrint(tile,card,p,false,true);
                    Pieces.Prepare("monsters/"+card.Slug);
                    faceUp?.Invoke();
                }
                var pivot=Quaternion.Slerp(pose,upright,f);
                var point=origin+Vector3.up*(1.04f*Mathf.Sin(f*Mathf.PI));
                tile.transform.SetPositionAndRotation(point,FlipAtEdge(pivot,point,f,shown));
                yield return null;
            }
            tile.transform.rotation=upright;
            tile.transform.position=origin;
            yield return LandMonster(p,z,card,false);
        }

        // In perspective a flat card is rarely edge-on at a 90 degree local turn.
        // Change the face only as its normal passes perpendicular to the eye.
        Quaternion FlipAtEdge(Quaternion pose,Vector3 center,float turn,bool flipped)
        {
            Vector3 eye=Quaternion.Inverse(pose)*(Eye.transform.position-center);
            float edge=Mathf.Atan2(-eye.z,eye.x)*Mathf.Rad2Deg;
            if(edge<0)edge+=180;
            float angle=flipped?2*(1-turn)*(edge-180):2*turn*edge;
            return pose*Quaternion.Euler(0,angle,0);
        }

        void FrameCard(Material mat,Card card)
        {
            mat.SetFloat("_Framed",card==null?0:1);
            if(card==null)return;
            mat.SetTexture("_Frame",art.Frame(card));
            mat.SetTexture("_Mask",art.Mask(card));
        }
    }
}
