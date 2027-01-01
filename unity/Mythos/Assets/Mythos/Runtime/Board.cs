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
#if UNITY_WEBGL && !UNITY_EDITOR
        // Returning Home unloads unused assets. Keep these programs through a table reset.
        readonly List<Material> firstDraw = new();
#endif
        Art art;
        readonly GameObject[] relics=new GameObject[2];
        TablePieces counters;
        readonly Dial[] dials=new Dial[2];
        readonly int[] lit=new int[2];
        int? preview;
        public int? PreviewHour => preview;
        readonly Renderer[,] stacks=new Renderer[2,2];
        readonly Renderer[,,] stock=new Renderer[2,2,5];
        static readonly HashSet<string> Objects=new() { "draw","dusk","equip","hush","mirror","pit","revive" };
        public static Vector3 Grave(int p) => new Vector3(p==0?9.17f:-9.17f,.08f,p==0?-2.95f:2.95f);
        public static Vector3 Pile(int p,bool extra) => new Vector3((p==0?1:-1)*(extra?-9:9),.12f,p==0?-6.7f:6.7f);
        public static Vector3 DialSpot(int p,bool clock=true) =>
            new Vector3(p==0?7.47f:-7.47f,clock?.48f:.09f,p==0?-5.22f:5.22f);
        Duel duel;
        Transform stage;
        Transform surface;
        readonly List<Transform> entering=new();

        // The floor and duelists appear in place, already framed for play.
        internal void OpenPlatform(float progress)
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
        }
        internal bool IslandFight { get; private set; }
        internal int CallingSeat => sourceSeat>=0?sourceSeat:entrySeat;
        internal bool HasSurface => surface && surface.childCount>0;
        float tableLight;
        static readonly int TableLight=Shader.PropertyToID("_TableLight");
        static readonly int TableHue=Shader.PropertyToID("_TableHue");
        static readonly int CastShadows=Shader.PropertyToID("_CastShadows");
        static readonly int StageNear=Shader.PropertyToID("_StageNear");

        void LateUpdate()
        {
            if(!stage || duel==null) return;
            DrawEffects();
            FlushStrokes();
            tableLight=Mathf.MoveTowards(tableLight,duel.Player==0?-1:1,4*Time.deltaTime);
            Shader.SetGlobalFloat(TableLight,tableLight);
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
            var piece=relics[seat];
            for(int z=0;!piece && z<Rule.Zones;z++)piece=permanent[seat,z].body;
            if(!piece)return;
            var anim=piece.GetComponentInChildren<Animation>();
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
#if UNITY_WEBGL && !UNITY_EDITOR
            // WebKit can synchronously compile a program at its first draw. Use the
            // same camera and render target under the splash, with a subpixel quad.
            var pose=Matrix4x4.TRS(sigil.transform.position,sigil.transform.rotation,Vector3.one*.00001f);
            foreach(string pass in new[]{"Enamel","Island","Traveller","CardStock","Landing","Formation","Fragments"})
            {
                var material=new Material(Resources.Load<Shader>(pass));
                firstDraw.Add(material);
                Graphics.DrawMesh(quad,pose,material,0,Eye,0,null,UnityEngine.Rendering.ShadowCastingMode.Off,false);
            }
#endif
            yield return new WaitForEndOfFrame();
            sigil.enabled = false;
        }

        void OnDestroy()
        {
            ClearEffects();
            counters?.Clear();
#if UNITY_WEBGL && !UNITY_EDITOR
            foreach(var material in firstDraw)Destroy(material);
#endif
            if(sigil) Destroy(sigil.sharedMaterial);
            if(fieldToken)Destroy(fieldToken);
            Destroy(quad);
        }

        public const int TableAngle=44;
        public void DuelCamera()
        {
            Eye.orthographic=false;
            Eye.transform.rotation=Quaternion.Euler(TableAngle,0,0);
            // Reserve space for the tallest far-side summons before the first card.
            // The street has a wider lens to include both duelists.
            Eye.transform.position=IslandFight
                ? -Eye.transform.forward*35f+Vector3.down*.90f
                : -Eye.transform.forward*38.6f+Vector3.down*.20f;
            var screen=Screen.safeArea;
            if(Eye.targetTexture)Frame(Eye.targetTexture.width,Eye.targetTexture.height);
            else Frame(screen.width,screen.height);
        }

        // Only a change in the available display area can change this framing.
        public void Frame(float width,float height)
        {
            if(width<=0 || height<=0)return;
            float span=IslandFight?Mathf.Max(8.62f,14.36f*height/width):Mathf.Max(7.28f,12.28f*height/width);
            float fov=Mathf.Rad2Deg*2*Mathf.Atan(span/34);
            if(!Mathf.Approximately(Eye.fieldOfView,fov))Eye.fieldOfView=fov;
        }

        public void ResetTable()
        {
            StopAllCoroutines();
            ClearEffects();
            sigil.enabled = false;
            if (stage) Destroy(stage.gameObject);
            stage=null;
            entering.Clear();
            IslandFight=false;
            surface=null;
            lobbyKey=null;
            champion=null;
            arena=null;
            lobbySky=null;
            preview=null;
            for(int p=0;p<2;p++) { relics[p]=null; dials[p]=null; fieldFaces[p]=null; }
            fieldRim=null;
            System.Array.Clear(permanent,0,permanent.Length);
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
            IslandFight=Venue.Now!=null || island && journey!=null;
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
            if(Venue.Now!=null)Venue.Now.Stand(this,land);
            else if(IslandFight)island.Stand(journey,this,land);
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
                    // Thin ivory stock and a navy edge.
                    for(int n=0;n<5;n++)
                        stock[p,k,n]=Plane("Stack",point+Vector3.up*n*.036f,1.97f,2.87f,n%2==0?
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

        internal void WarmSpell(int p,string kind,float flight)
        {
            if(kind=="way")Pieces.Prepare("props/relic_"+FileOf(p));
            else if(kind=="field" && permanent[p,Rule.Zones].body)
                StartCoroutine(ReplaceField(p,permanent[p,Rule.Zones].body,flight));
            else if(Objects.Contains(kind))Pieces.Prepare("props/deed_"+kind);
        }

        internal bool Casting { get; private set; }
        internal IEnumerator Spell(Ev e,int? lane,System.Action apply)
        {
            if(!Objects.Contains(e.Kind) || !stage)
            {
                apply();
                yield break;
            }
            Casting=true;
            int p=e.P.Value;
            var piece=ShowSpell(e.Kind);
            if(lane is int z && e.Kind is "equip" or "revive")
            {
                var spot=Spot(p,z);
                // An equipped blade stands beside the bearer. Favour an empty
                // neighbour and use the seam between lanes in a crowded row.
                float sign=spot.x>0?-1:1;
                int near=z+(p==0?1:-1)*(int)sign;
                if(standing[p,near] && z>0 && z<Rule.Zones-1 && !standing[p,2*z-near])sign=-sign;
                piece.position=spot+(e.Kind=="revive"?Vector3.forward*.72f:new Vector3(sign*1.36f,0,.31f));
                piece.rotation=Quaternion.Euler(0,180,0);
            }
            float limit=Time.time+.54f;
            while(piece && piece.childCount==0 && Time.time<limit)yield return null;
            bool loaded=piece && piece.childCount>0;
            if(!loaded && piece)piece.gameObject.SetActive(false);
            float duration=loaded?Length(piece,"work",1.3f):.72f;
            yield return new WaitForSeconds(.55f);
            apply();
            if(e.Kind=="equip" && lane is int slot)Inspire(p,slot,true);
            if(e.Kind=="hush")StartCoroutine(Toll(p));
            if(e.Kind=="draw")Facets(Pile(p,false)+Vector3.up*.27f,Vector3.up,Brass,.96f,10);
            // Deal through the open vault and bring the revived figure through
            // the gate while its doors are still open.
            float exit=duration-.55f;
            if(e.Kind is "revive" or "draw")StartCoroutine(RetireProp(piece,exit));
            else yield return RetireProp(piece,exit);
            Casting=false;
        }

        static IEnumerator RetireProp(Transform prop,float remaining)
        {
            if(remaining>0)yield return new WaitForSeconds(remaining);
            if(prop)Destroy(prop.gameObject);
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

        internal void SetPile(int p,int pile,int count)
        {
            int layers=Mathf.Clamp(count-1,0,5);
            for(int n=0;n<5;n++)stock[p,pile,n].enabled=n<layers;
            stacks[p,pile].enabled=count>0;
            stacks[p,pile].transform.position=Pile(p,pile==1)+Vector3.up*(layers*.036f);
        }

        internal void RefreshExtra(int p)
        {
            var side=duel.Side[p];
            SetPile(p,1,side.Extra.Count);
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
                SetPile(p,0,side.Deck.Count);
                stacks[p,0].sharedMaterial.mainTexture=art.Get("back");
                RefreshExtra(p);
                bool clock=side.Style=="Clockwork", tally=clock || side.Style=="Trooper";
                if(tally) lit[p]=clock?side.Count:duel.Stood(p)?0:Mathf.Min(3,side.Field.Count(x=>x!=null));
                // These counters belong to the deck, independent of spell slots.
                if(tally && !relics[p])
                {
                    var piece=relics[p]=new GameObject("Relic");
                    piece.transform.SetParent(stage,false);
                    dials[p]=new Dial();
                    piece.transform.position=DialSpot(p,clock);
                    piece.transform.rotation=clock?Quaternion.Euler(19,180,0):Quaternion.Euler(0,180*p,0);
                    piece.transform.localScale=Vector3.one*(clock?1.54f:1.37f);
                    Pieces.Spawn("props/relic_"+FileOf(p),piece.transform);
                }
            }
            for (int p = 0; p < 2; p++)
            for (int z = 0; z < 5; z++)
            {
                var side = duel.Side[p];
                SpellSlot(p,z,side.Back[z]);
                var m = side.Field[z];
                var tile=tiles[p,z,0];
                if(!StillForming(p,z,m))
                {
                    if(forming[p,z] || paper && tile.sharedMaterial.shader==paper)EndPaper(p,z,false);
                    tile.enabled=m!=null && (m.Hidden || !loaded.Contains(m.Id) || keys[m.Id]!=m.Slug);
                    if(tile.enabled)
                    {
                        SetPrint(tile,m,p,m.Hidden,true);
                        tile.transform.rotation=Flat(m.Pos=="def");
                    }
                }
                standing[p,z]=null;
                covered[p,z]=m?.Hidden==true?m:null;
                large[p,z]=false;
                if (m == null || m.Hidden) continue;
                live.Add(m.Id);
                Place(p,z,m,summon);
            }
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
                        // Keep the opening pose tucked until the descent begins.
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

        internal bool FaceDown(int seat,int zone) => covered[seat,zone]!=null;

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
            if(card!=null)art.BindFrame(mat,card);
        }
    }
}
