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
        readonly List<Material> materials = new();
        readonly Renderer[,,] tiles = new Renderer[2, 5, 2];
        readonly Color empty = new Color(.17f, .19f, .24f);
        readonly Color back = new Color(.85f,.85f,.91f);
        Mesh quad;
        Art art;
        readonly GameObject[] relics=new GameObject[2];
        TablePieces counters;
        readonly Dial[] dials=new Dial[2];
        readonly int[] lit=new int[2];
        int? preview;
        readonly Renderer[,] stacks=new Renderer[2,2];
        static readonly HashSet<string> Objects=new() { "draw","dusk","equip","hush","mirror","pit","revive" };
        public static Vector3 Grave(int p) => new Vector3(p==0?9.17f:-9.17f,.08f,p==0?-2.95f:2.95f);
        public static Vector3 Pile(int p,bool extra) => new Vector3((p==0?1:-1)*(extra?-9:9),.12f,p==0?-6.7f:6.7f);
        Duel duel;
        Transform stage;
        float tableLight;
        static readonly int TableLight=Shader.PropertyToID("_TableLight");
        static readonly int TableHue=Shader.PropertyToID("_TableHue");
        static readonly int CastShadows=Shader.PropertyToID("_CastShadows");

        void LateUpdate()
        {
            if(!stage || duel==null) return;
            tableLight=Mathf.MoveTowards(tableLight,duel.Player==0?-1:1,4*Time.deltaTime);
            Shader.SetGlobalFloat(TableLight,tableLight);
            counters?.Draw(Eye);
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
        }

        void OnDestroy() { counters?.Clear(); Destroy(quad); }

        public const int TableAngle=44;
        public void DuelCamera()
        {
            Eye.orthographic = false;
            Eye.transform.rotation = Quaternion.Euler(TableAngle, 0, 0);
            Eye.transform.position = -Eye.transform.forward * 34 + Vector3.down * 1.36f;
        }

        public void Frame(float width, float height)
        {
            Eye.fieldOfView = Mathf.Rad2Deg * 2 * Mathf.Atan(Mathf.Max(7.28f, 12.28f * height / width) / 34);
        }

        public void ResetTable()
        {
            StopAllCoroutines();
            if (stage) Destroy(stage.gameObject);
            stage=null;
            preview=null;
            for(int p=0;p<2;p++) { relics[p]=null; dials[p]=null; }
            Shader.SetGlobalFloat(CastShadows,0);
            Pieces.Clear();
            foreach (var mat in materials) Destroy(mat);
            materials.Clear();
            modules.Clear();
            System.Array.Clear(tombs,0,tombs.Length);
            System.Array.Clear(standing,0,standing.Length);
            System.Array.Clear(covered,0,covered.Length);
            System.Array.Clear(large,0,large.Length);
            units.Clear();
            keys.Clear();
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

        public void Set(Duel d, Art pictures, string deck)
        {
            ResetTable();
            duel = d;
            counters ??= new TablePieces(Pieces);
            art = pictures;
            tableLight=duel.Player==0?-1:1;
            if(!ColorUtility.TryParseHtmlString(Book.Data.Map("decks").Map(deck).Text("color"),out var hue))
                hue=Color.white;
            Shader.SetGlobalColor(TableHue,hue);
            Shader.SetGlobalFloat(CastShadows,1);
            var ground=Book.Data.Map("decks").Map(deck).Text("ground");
            stage = new GameObject("Board").transform;
            stage.SetParent(transform, false);
            var land = new GameObject(ground).transform;
            land.SetParent(stage, false);
            land.localRotation = Quaternion.Euler(0,180,0);
            Pieces.Spawn("grounds/" + ground, land);
            var sky=Plane("Horizon",Vector3.down*5,128,96,new Color(.52f,.55f,.61f));
            sky.sharedMaterial.mainTexture=art.Get("lit_"+deck.ToLowerInvariant());
            for (int p = 0; p < 2; p++)
            for (int z = 0; z < 5; z++)
            for (int r = 0; r < 2; r++)
            {
                var spot = Spot(p, z, r == 1);
                float w = r == 0 ? 1.87f : 1.46f;
                tiles[p,z,r] = Plane("Card", spot, w, w * 1.4f, empty);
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
                    for(int n=0;n<5;n++)
                        Plane("Stack",point+Vector3.up*n*.058f,1.97f,2.75f,n%2==0?Color.white:empty);
                    stacks[p,k]=Plane("Top",point+Vector3.up*.3f,1.97f,2.75f,Color.white);
                }
            }
            Sync(false);
        }

        string FileOf(int p) => Book.Data.Map("decks").Map(duel.Side[p].Style).Text("file");

        public Renderer Sigil(Color accent,int sides)
        {
            var plane=new GameObject("Summon");
            plane.AddComponent<MeshFilter>().sharedMesh=quad;
            plane.transform.SetParent(Eye.transform,false);
            plane.transform.localPosition=Vector3.forward;
            float size=2*Mathf.Tan(Eye.fieldOfView*.5f*Mathf.Deg2Rad);
            plane.transform.localScale=new Vector3(size*Eye.aspect,size,1);
            var draw=plane.AddComponent<MeshRenderer>();
            var mat=new Material(Resources.Load<Shader>("Summon")) { color=accent };
            mat.SetFloat("_Aspect",Eye.aspect);
            mat.SetFloat("_Sides",sides);
            draw.sharedMaterial=mat;
            return draw;
        }

        public void Spell(Ev e)
        {
            if(!Objects.Contains(e.Kind) || !stage)return;
            StartCoroutine(Expire(ShowSpell(e.Kind)));
        }

        // Allow the whole clip to play even on a cold network request.
        static IEnumerator Expire(Transform piece)
        {
            float limit=Time.time+31;
            while(piece && piece.childCount==0 && Time.time<limit) yield return null;
            if(!piece)yield break;
            var anim=piece.GetComponentInChildren<Animation>();
            Destroy(piece.gameObject,(anim?anim["work"]?.length??1.3f:0)+.05f);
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

        public void Sync(bool summon = true)
        {
            counters.Sync(duel);
            var live = new HashSet<int>();
            for(int p=0;p<2;p++)
            {
                var side=duel.Side[p];
                stacks[p,0].sharedMaterial.mainTexture=art.Get("back");
                stacks[p,1].sharedMaterial.mainTexture=side.Extra.Count>0?art.Face(side.Extra[0],side.Style):art.Get("back");
                FrameCard(stacks[p,1].sharedMaterial,side.Extra.Count>0?side.Extra[0]:null);
                bool clock=side.Style=="Clockwork", tally=clock || side.Style=="Trooper";
                if(tally) lit[p]=clock?side.Count:duel.Stood(p)?0:Mathf.Min(3,side.Field.Count(x=>x!=null));
                if((tally || duel.On(p)) && !relics[p])
                {
                    var piece=relics[p]=new GameObject("Relic");
                    piece.transform.SetParent(stage,false);
                    int sign=p==0?1:-1;
                    if(tally) dials[p]=new Dial();
                    piece.transform.position=tally?new Vector3(7.47f*sign,clock ? .48f : .09f,-5.22f*sign)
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
                    bool visible = card != null && (r == 0 ? !card.Hidden : card.Up || p == 0);
                    tiles[p,z,r].enabled = card != null;
                    if (card == null) continue;
                    var mat = tiles[p,z,r].sharedMaterial;
                    mat.color = visible ? Color.white : back;
                    mat.mainTexture = visible ? art.Face(card, side.Style) : art.Get("back");
                    FrameCard(mat,visible?card:null);
                    tiles[p,z,r].transform.rotation = Quaternion.Euler(0, card.Pos == "def" ? 90 : 0, 0) * Quaternion.Euler(90,0,0);
                }
                var m = side.Field[z];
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
            }
        }

        void Place(int p,int z,Card m,bool summon)
        {
            var side=duel.Side[p];
            if (keys.TryGetValue(m.Id, out string old) && old != m.Slug)
            {
                Destroy(units[m.Id]);
                units.Remove(m.Id);
            }
            if (!units.TryGetValue(m.Id, out var go))
            {
                go = new GameObject(m.Slug);
                go.transform.SetParent(stage, false);
                go.transform.localScale = ModelScale(duel.Info(m));
                Pieces.Spawn("monsters/" + m.Slug, go.transform, summon);
                units[m.Id] = go;
                keys[m.Id] = m.Slug;
            }
            go.SetActive(true);
            standing[p,z]=go.transform;
            var anim=go.GetComponentInChildren<Animation>();
            if(anim && anim["stance"]!=null)
            {
                if(m.Pos=="def" && !anim.IsPlaying("stance")) anim.CrossFade("stance",.14f);
                if(m.Pos!="def" && anim.IsPlaying("stance")) anim.CrossFade("idle",.14f);
            }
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
            // Keep tall heads off the rival's stat line. Turn a long flank into open space.
            if(p==0 && large[p,z]) go.transform.position+=Vector3.back*.57f;
            if(depth>4.45f && !left && !right)
                facing=guard?1.15f:p==0?.96f:.58f;
            bool winged=info.Slug=="glacendra" || info.Slug=="ashkarion" || info.Slug=="cindermaw"
                || info.Slug=="kondorath" || info.Slug=="polarion";
            if(winged && (left || right))
            {
                facing=guard?1.24f:1.02f;
                if(left!=right)go.transform.position+=Vector3.right*(left?.33f:-.33f)*(p==0?1:-1);
            }
            go.transform.rotation=Quaternion.Euler(0,p*180+(x>.1f?-1:1)*(p==0?1:-1)*facing*Mathf.Rad2Deg,0);
        }

        // Resolve can remove a defender in the same step as its reveal. Use the previous
        // slot for the animation, and only show the face after the rules turn it up.
        public IEnumerator Reveal(int p,int z)
        {
            var card=covered[p,z];
            if(card==null || card.Hidden)yield break;
            covered[p,z]=null;
            var tile=tiles[p,z,0];
            var pose=tile.transform.rotation;
            var upright=Quaternion.Euler(0,card.Pos=="def"?90:0,0)*Quaternion.Euler(90,0,0);
            var origin=tile.transform.position;
            bool shown=false;
            for(float t=0;t<1;t+=Time.deltaTime/.38f)
            {
                float f=Mathf.SmoothStep(0,1,t);
                if(!shown && f>=.5f)
                {
                    shown=true;
                    var mat=tile.sharedMaterial;
                    mat.color=Color.white;
                    mat.mainTexture=art.Face(card,duel.Side[p].Style);
                    FrameCard(mat,card);
                }
                var pivot=Quaternion.Slerp(pose,upright,f);
                tile.transform.rotation=pivot*Quaternion.Euler(0,180*(f-(shown?1:0)),0);
                tile.transform.position=origin+Vector3.up*(1.04f*Mathf.Sin(f*Mathf.PI));
                yield return null;
            }
            tile.transform.rotation=upright;
            tile.transform.position=origin;
            Place(p,z,card,false);
            var model=standing[p,z];
            float limit=Time.time+1.5f;
            while(model && model.childCount==0 && Time.time<limit)yield return null;
            yield return new WaitForSeconds(.2f);
        }

        void FrameCard(Material mat,Card card)
        {
            mat.SetFloat("_Framed",card==null?0:1);
            if(card!=null)mat.SetTexture("_Frame",art.Frame(card));
        }

        // Keep each shooter's own arrow, beam or breath. Map only the flight beyond its muzzle.
        static Renderer[] Aim(Transform unit,Monster actor,Vector3 direction,Vector3 goal)
        {
            var path=actor.Data.Map("shot");
            if(path==null)return System.Array.Empty<Renderer>();
            float k=unit.localScale.y;
            float from=(float)path.Number("from")*k, end=(float)path.Number("end")*k;
            var origin=unit.position;
            var offset=goal-origin-direction*end-Vector3.up*(float)path.Number("high")*k;
            var flight=new MaterialPropertyBlock();
            flight.SetVector("_ShotStart",new Vector4(origin.x,origin.y,origin.z,from));
            flight.SetVector("_ShotDirection",new Vector4(direction.x,direction.y,direction.z,1/Mathf.Max(.15f,end-from)));
            flight.SetVector("_ShotCorrection",offset);
            var parts=unit.GetComponentsInChildren<Renderer>(true);
            foreach(var part in parts) part.SetPropertyBlock(flight);
            return parts;
        }

        static bool Clip(Transform root,string name,float seconds,string then="idle")
        {
            if(!root) return false;
            var anim=root.GetComponentInChildren<Animation>();
            if(!anim || anim[name]==null) return false;
            anim[name].time=0;
            anim[name].speed=anim[name].length/seconds;
            anim.CrossFade(name,.07f);
            if(then!=null && anim[then]!=null) anim.CrossFadeQueued(then,.09f);
            return true;
        }

        public IEnumerator Leave(Ev e)
        {
            if(!e.Z.HasValue || !e.P.HasValue || e.Hidden) yield break;
            var unit=standing[e.P.Value,e.Z.Value];
            if(!unit || !unit.gameObject.activeSelf || unit.name!=e.Slug) yield break;
            const float seconds=.58f;
            bool animated=e.Why switch {
                "fuse" => Clip(unit,"tie",seconds,null),
                "split" => Clip(unit,"apart",seconds,null) || Clip(unit,"untie",seconds,null),
                "battle" => Clip(unit,"fall",seconds,null) || Clip(unit,"defeat",seconds,null),
                _ => Clip(unit,"defeat",seconds,null)
            };
            if(animated) yield return new WaitForSeconds(seconds-.04f);
            unit.gameObject.SetActive(false);
        }

        public IEnumerator Battle(Ev e,System.Action<Vector3> contact)
        {
            int p=e.P.Value;
            var unit=standing[p,e.Z.Value];
            var end=e.Target.HasValue?Spot(1-p,e.Target.Value):new Vector3(0,.08f,p==0?6:-6);
            if(!unit) { contact(end); yield break; }
            var target=e.Target.HasValue?standing[1-p,e.Target.Value]:null;
            var start=unit.position;
            if(target)end=target.position;
            var actor=duel.Facts(e.Slug);
            bool ranged=actor.Data.Text("range")=="ranged";
            var attack=actor.Data.Map("clips")?.Map("attack");
            float point=attack==null?.43f:Mathf.Clamp((float)(attack.Number("hit")/attack.Number("seconds")),.12f,.85f);
            var original=unit.rotation;
            var direction=(end-start).normalized;
            var facing=Quaternion.LookRotation(direction);
            float tall=target?(float)(duel.Facts(target.name).Data.Map("look")?.Number("tall")??2.4)*target.localScale.y:3.1f;
            var goal=end+Vector3.up*Mathf.Clamp(tall*.45f,.31f,1.7f)-direction*.23f;
            var shot=ranged?Aim(unit,actor,direction,goal):System.Array.Empty<Renderer>();
            var rivalPose=target?target.rotation:Quaternion.identity;
            float reach=Mathf.Clamp((float)(actor.Data.Map("look")?.Number("tip")??1.65)*unit.localScale.y,.55f,3.94f);
            var impact=new GameObject("Contact");
            impact.transform.SetParent(stage,false);
            impact.transform.rotation=Eye.transform.rotation;
            impact.AddComponent<MeshFilter>().sharedMesh=quad;
            var spark=impact.AddComponent<MeshRenderer>();
            var mat=new Material(Resources.Load<Shader>("Impact"));
            mat.color=ColorUtility.TryParseHtmlString(actor.Data.Text("accent"),out var color)?color:Color.white;
            spark.sharedMaterial=mat;
            spark.enabled=false;

            float footwork=!ranged && Clip(unit,"walk",.24f,null)?.22f:0;
            bool striking=false,touched=false,returning=false,braced=false;
            float hit=footwork+point*1.21f;
            float finish=Mathf.Max(footwork+1.25f,hit+.57f);
            for(float t=0;t<finish;t+=Time.deltaTime)
            {
                float lean=Mathf.SmoothStep(0,1,Mathf.Min(t/Mathf.Max(.18f,hit), (finish-t)/Mathf.Max(.15f,finish-hit)));
                Eye.transform.rotation=Quaternion.Euler(TableAngle+lean*4,(direction.x<0?1:-1)*lean*(ranged?5:13),0);
                Eye.transform.position=-Eye.transform.forward*34+Vector3.down*1.36f;
                unit.rotation=Quaternion.Slerp(original,facing,Mathf.SmoothStep(0,1,Mathf.Min(t/.14f,(finish-t)/.22f)));
                impact.transform.rotation=Eye.transform.rotation;
                if(!striking && t>=footwork) { Clip(unit,"attack",1.21f);striking=true; }
                if(target)
                {
                    target.rotation=Quaternion.Slerp(rivalPose,Quaternion.LookRotation(-direction),lean);
                    if(!braced && t>=hit-.29f) { braced=true; Clip(target,"defend",.68f); }
                }
                if(!ranged)
                {
                    float k=t<hit?t/hit:1-(t-hit)/(finish-hit);
                    unit.position=Vector3.Lerp(start,end-direction*reach,Mathf.SmoothStep(0,1,k));
                    if(actor.Deck=="Topology")
                        unit.position+=Vector3.Cross(Vector3.up,direction)*Mathf.Sin(t/finish*2*Mathf.PI)*.84f;
                    if(!returning && t>=hit+.18f) { returning=true;Clip(unit,"back",finish-t); }
                }
                if(t>=hit)
                {
                    if(!touched)
                    {
                        touched=true;
                        contact(end);
                        Clip(target,"hit",.44f);
                    }
                    float k=Mathf.Clamp01((t-hit)/.37f);
                    mat.SetFloat("_Burst",k);
                    impact.transform.position=goal-Eye.transform.forward*.32f;
                    impact.transform.localScale=Vector3.one*(Mathf.Clamp(tall*.72f,1,2.32f)+k);
                    spark.enabled=k<1;
                }
                yield return null;
            }
            Destroy(impact);
            Destroy(mat);
            foreach(var part in shot)if(part)part.SetPropertyBlock(null);
            if(target)target.rotation=rivalPose;
            DuelCamera();
            unit.position=start;
            unit.rotation=original;
        }
    }
}
