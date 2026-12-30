using System.Collections;
using System.Collections.Generic;
using System.Linq;
using Mythos.Rules;
using UnityEngine;

namespace Mythos
{
    public sealed partial class Board
    {
        readonly GameObject[,] tombs=new GameObject[2,Rule.Zones];
        readonly Renderer[] grounds=new Renderer[2];
        readonly (int id,GameObject body)[,] permanent=new (int,GameObject)[2,Rule.Zones+1];
        readonly Material[] fieldFaces=new Material[2];
        Material fieldRim;
        Mesh fieldToken;
        readonly Dictionary<int,GameObject> modules=new();
        readonly HashSet<int> attached=new();
        public static Vector3 GroundSlot(int p) => new Vector3(p==0?-7.78f:7.78f,.09f,p==0?-.17f:.17f);

        void ClearSpell(int p,int z)
        {
            var body=permanent[p,z].body;
            permanent[p,z]=default;
            if(body)
            {
                body.SetActive(false);
                Destroy(body);
            }
            var tile=z==Rule.Zones?grounds[p]:tiles[p,z,1];
            tile.enabled=false;
            tile.sharedMaterial.SetFloat(Departing,0);
        }

        // A face-down card owns only its back. A public spell keeps its print
        // through the download, then yields the same spot to its own object.
        void SpellSlot(int p,int z,Card card,bool landing=false)
        {
            bool field=z==Rule.Zones;
            bool active=field?card!=null:card is {Up:true,Kind:"way"};
            var prior=permanent[p,z];
            if(prior.body && active && prior.id==card.Id)return;
            if(prior.body)ClearSpell(p,z);
            var tile=field?grounds[p]:tiles[p,z,1];
            tile.enabled=card!=null;
            if(card==null)return;
            SetPrint(tile,card,p,!field && !card.Up,true);
            if(!active)return;

            var body=new GameObject(field?"Hallowed Ground":"Continuous spell");
            body.transform.SetParent(stage,false);
            body.transform.position=tile.transform.position;
            permanent[p,z]=(card.Id,body);
            if(field)
            {
                MountField(body,p,tile.sharedMaterial);
                if(landing)StartCoroutine(UnfoldSpell(p,z,body,tile));
                else tile.enabled=false;
                return;
            }
            body.transform.rotation=Quaternion.Euler(0,180*p,0);
            body.transform.localScale=Vector3.one*1.24f;
            Pieces.Spawn("props/relic_"+FileOf(p),body.transform,ready:anim=>{
                if(!body || permanent[p,z].body!=body)return;
                if(!landing && !HasSurface && anim && anim["idle"]!=null)
                {
                    anim.Stop();
                    anim.Play("idle");
                    anim.Sample();
                    tile.enabled=false;
                }
                else StartCoroutine(UnfoldSpell(p,z,body,tile));
            });
        }

        IEnumerator UnfoldSpell(int p,int z,GameObject body,Renderer tile)
        {
            bool field=z==Rule.Zones;
            var medallion=field?body.GetComponent<Renderer>():null;
            var transfer=field?new MaterialPropertyBlock():null;
            float end=field?.40f:.49f;
            for(float t=0;t<end;t+=Time.deltaTime)
            {
                if(!body || permanent[p,z].body!=body)yield break;
                if(field)
                {
                    float up=Motion.Ease(t,.015f,.31f);
                    float settle=Motion.Ease(t,.26f,end);
                    float span=.76f+.27f*up-.03f*settle;
                    body.transform.localScale=new Vector3(span,.08f+1.05f*up-.13f*settle,span);
                    transfer.SetVector(Transfer,new Vector4(Motion.Ease(t,.035f,.255f),.16f,0,1));
                    medallion.SetPropertyBlock(transfer);
                }
                tile.sharedMaterial.SetFloat(Departing,Motion.Ease(t,field?.07f:.16f,end));
                yield return null;
            }
            if(!body || permanent[p,z].body!=body)yield break;
            if(field)
            {
                body.transform.localScale=Vector3.one;
                medallion.SetPropertyBlock(null);
            }
            tile.enabled=false;
            tile.sharedMaterial.SetFloat(Departing,0);
        }

        // A replacement settles over the old field as its setting folds down.
        IEnumerator ReplaceField(int p,GameObject old,float flight)
        {
            for(float t=0;old && permanent[p,Rule.Zones].body==old && t<flight;t+=Time.deltaTime)
            {
                float fold=Motion.Ease(t,flight*.33f,flight*.96f);
                old.transform.localScale=new Vector3(1-.36f*fold,1-.97f*fold,1-.36f*fold);
                yield return null;
            }
        }

        void MountField(GameObject body,int p,Material print)
        {
            if(!fieldToken)fieldToken=FieldMedallion(print.GetVector(Art.PrintUV));
            if(!fieldRim)
            {
                fieldRim=Pieces.GetDefaultMaterial();
                materials.Add(fieldRim);
                fieldRim.SetFloat("_Flat",2);
                fieldRim.SetFloat("_Surface",1);
                fieldRim.renderQueue=2010;
            }
            if(!fieldFaces[p])
            {
                fieldFaces[p]=Pieces.GetDefaultMaterial();
                materials.Add(fieldFaces[p]);
                fieldFaces[p].SetFloat("_Flat",1);
                fieldFaces[p].renderQueue=2010;
            }
            fieldFaces[p].mainTexture=print.mainTexture;
            body.AddComponent<MeshFilter>().sharedMesh=fieldToken;
            body.AddComponent<MeshRenderer>().sharedMaterials=new[]{fieldRim,fieldFaces[p]};
        }

        // The base rests flat. A sloped bezel presents the round spell window
        // to the fixed camera, with the landscape upright from either seat.
        static Mesh FieldMedallion(Vector4 window)
        {
            const int sides=64;
            var points=new List<Vector3>();
            var ink=new List<Color32>();
            var uv=new List<Vector2>();
            var rim=new List<int>();
            var face=new List<int>();
            // The inner rail is 43 units from (50,49) on a 100 × 146 spell.
            Vector2 Crop(float x,float z)=>new Vector2((.5f+.43f*x)*window.x+window.z,
                (97+43*z)/146*window.y+window.w);
            void Band(float radius,float height,float slope,Color32 shade,bool marks=false)
            {
                int first=points.Count;
                for(int i=0;i<sides;i++)
                {
                    float a=i*2*Mathf.PI/sides,x=Mathf.Cos(a),z=Mathf.Sin(a);
                    points.Add(new Vector3(x*radius,height+slope*z*radius,z*radius));
                    uv.Add(Crop(x,z));
                    float glint=Mathf.Pow(Mathf.Abs(.78f*x+.62f*z),8);
                    var tint=marks && i%8==0?new Color32(255,238,164,255):shade;
                    ink.Add((Color)tint*(.89f+.14f*x+.25f*glint));
                    if(first==0)continue;
                    int a0=first+i,a1=first+(i+1)%sides;
                    rim.Add(a0-sides);rim.Add(a0);rim.Add(a1-sides);
                    rim.Add(a1-sides);rim.Add(a0);rim.Add(a1);
                }
            }
            Band(.88f,0,0,new Color32(18,20,36,255));
            Band(1.02f,.06f,.025f,new Color32(45,30,42,255));
            Band(1.06f,.13f,.06f,new Color32(245,168,77,255));
            Band(1.04f,.19f,.08f,new Color32(72,39,38,255));
            Band(1.04f,.32f,.14f,new Color32(13,115,112,255),true);
            Band(1.06f,.39f,.16f,new Color32(108,59,36,255));
            Band(.98f,.47f,.16f,new Color32(255,220,122,255));
            Band(.86f,.47f,.16f,new Color32(197,115,43,255),true);
            Band(.82f,.415f,.16f,new Color32(26,18,32,255));
            int center=points.Count;
            points.Add(Vector3.up*.415f);
            ink.Add(Color.white);
            uv.Add(Crop(0,0));
            for(int i=0;i<sides;i++)
            {
                face.Add(center);
                face.Add(center-sides+(i+1)%sides);
                face.Add(center-sides+i);
            }
            var mesh=new Mesh{name="Field medallion",subMeshCount=2};
            mesh.SetVertices(points);
            mesh.SetColors(ink);
            mesh.SetUVs(0,uv);
            mesh.SetTriangles(rim,0);
            mesh.SetTriangles(face,1);
            mesh.RecalculateNormals();
            mesh.UploadMeshData(true);
            return mesh;
        }

        void Details()
        {
            attached.Clear();
            for(int p=0;p<2;p++)
            {
                var side=duel.Side[p];
                SpellSlot(p,Rule.Zones,side.Ground);
                for(int z=0;z<Rule.Zones;z++)
                {
                    var m=side.Field[z];
                    if(side.Tomb[z]!=null && !tombs[p,z])
                    {
                        var statue=tombs[p,z]=new GameObject("Wrapped "+side.Tomb[z]);
                        statue.transform.SetParent(stage,false);
                        statue.transform.position=Spot(p,z);
                        statue.transform.rotation=Quaternion.Euler(0,180*p,0);
                        statue.transform.localScale=ModelScale(duel.Facts(side.Tomb[z]))*.84f;
                        Pieces.Spawn("monsters/"+side.Tomb[z],statue.transform);
                        StartCoroutine(Wrap(statue));
                    }
                    if(side.Style!="Tech" || m==null || m.Hidden || m.Parts==null || !units.TryGetValue(m.Id,out var host))continue;
                    float height=(float)(duel.Info(m).Data.Map("look")?.Number("tall")??2);
                    for(int i=0;i<m.Parts.Count;i++)
                    {
                        var part=m.Parts[i];
                        attached.Add(part.Id);
                        if(!modules.TryGetValue(part.Id,out var module) || !module)
                        {
                            module=modules[part.Id]=new GameObject("Docked "+part.Slug);
                            Pieces.Spawn("monsters/"+part.Slug,module.transform);
                        }
                        var t=module.transform;
                        if(t.parent!=host.transform)t.SetParent(host.transform,false);
                        float inv=1/host.transform.localScale.y;
                        float sideX=i==2?0:i==0?-.91f:.91f;
                        t.localPosition=new Vector3(sideX*inv,height*(i==2?.89f:.43f),-.55f*inv);
                        t.localScale=ModelScale(duel.Info(part))*(.32f*inv);
                    }
                }
            }
            foreach(int id in modules.Keys.Where(id=>!attached.Contains(id)).ToArray())
            {
                if(modules[id])Destroy(modules[id]);
                modules.Remove(id);
            }
        }

        static IEnumerator Wrap(GameObject statue)
        {
            for(int i=0;i<600 && statue && statue.transform.childCount==0;i++)yield return null;
            if(!statue) yield break;
            var anim=statue.GetComponentInChildren<Animation>();
            if(anim){anim.Sample(); anim.Stop(); anim.enabled=false;}
            var linen=new MaterialPropertyBlock();
            linen.SetFloat("_Wrapped",1);
            foreach(var r in statue.GetComponentsInChildren<Renderer>())
            {
                if(r.sharedMaterial && r.sharedMaterial.HasProperty("_Wrapped"))r.SetPropertyBlock(linen);
                else r.enabled=false;
            }
        }

        public IEnumerator Turn(int p,int z)
        {
            var card=duel.Side[p].Field[z];
            var unit=standing[p,z];
            if(!unit || card==null || card.Hidden)yield break;
            var origin=unit.position;
            var facing=unit.rotation;
            Place(p,z,card,false);
            if(Quaternion.Angle(facing,unit.rotation)>.5f || Vector3.Distance(origin,unit.position)>.01f)
                yield return Adjust(unit,origin,facing);
        }

        // Both rigs reach the strike near 0.55 in the source take. The jaws
        // close at 33/78 of their take. Keep glass, contact and recoil in phase.
        internal IEnumerator Spring(string kind,int p,int z,System.Func<IEnumerator> caught,bool blocked=false)
        {
            var actor=standing[p,z];
            var point=actor?actor.position:Spot(p,z);
            var target=FocusOf(p,z);
            var prop=ShowSpell(kind);
            bool pit=kind=="pit";
            prop.position=point+Vector3.up*.036f;
            if(!pit)
            {
                float side=point.x>0?-1:1;
                prop.position+=new Vector3(side*(p==0?.84f:2.82f),0,p==0?2.64f:-3.04f);
                // The glass and its lance face local +Z.
                prop.rotation=Quaternion.LookRotation(Vector3.ProjectOnPlane(point-prop.position,Vector3.up));
            }
            prop.localScale=Vector3.one*(pit?.82f:.925f);
            var pane=prop.TransformPoint(new Vector3(0,1.92f,.1f));
            float limit=Time.time+.43f;
            while(prop && prop.childCount==0 && Time.time<limit)yield return null;
            if(!prop)yield break;
            float rate=pit?.9f:.76f;
            float length=Length(prop,"work",1.3f)/rate;
            float hit=pit?length*(33f/78f):.55f/rate;
            var anim=prop.GetComponentInChildren<Animation>();
            if(anim && anim["work"]!=null)
            {
                anim["work"].speed=rate;
                anim["work"].time=0;
            }
            // A late download must not erase the hit or place a second prop.
            else if(prop.childCount==0)prop.gameObject.SetActive(false);
            veiledSeat=p;
            veiledZone=z;
            veilBehind=1;
            Coroutine fall=null;
            for(float t=0;t<length;t+=Time.deltaTime)
            {
                veilLabel=1-Motion.Ease(t,0,.12f);
                if(blocked)veilLabel+=Motion.Ease(t,hit+.21f,hit+.54f);
                if(p==0)veilBehind=1-Motion.Ease(t,.04f,.21f)+Motion.Ease(t,hit+.11f,hit+.5f);
                if(pit)
                {
                    // Close the fangs into the last ring of water as the
                    // authored mouth descends through the plane of the table.
                    float shut=Motion.Ease(t,hit+.15f,hit+.49f);
                    prop.localScale=new Vector3(1-.91f*shut,1-.98f*shut,1-.91f*shut)*.82f;
                    PitJaws(point,t,hit);
                }
                else ReflectedStrike(pane,target,t,hit,blocked);
                if(fall==null && t>=hit)
                {
                    Illuminate(target,blocked?Azure:pit?Brass:RoseGlass,2.62f,.83f,.43f);
                    if(!blocked)Facets(target,pit?Vector3.up:(target-pane).normalized,pit?Ember:RoseGlass,1.27f,21);
                    fall=StartCoroutine(caught());
                }
                yield return null;
            }
            Destroy(prop.gameObject);
            if(fall!=null)yield return fall;
            else yield return caught();
            veiledSeat=-1;
        }

        internal IEnumerator ShieldHit(int p,int z) => Repel(FocusOf(p,z));

        int veiledSeat=-1,veiledZone=-1;
        float veilLabel=1,veilBehind=1;

        // Close the curtain over the affected zone. Its authored halves meet at frame 16.
        // Restore the print under the figure and turn that same print face down in place.
        public IEnumerator Cover(int p,int z,Ev spell,System.Action faceDown)
        {
            var card=duel.Side[p].Field[z];
            if(card==null || !card.Hidden)yield break;
            var body=standing[p,z];
            var tile=tiles[p,z,0];
            var center=Spot(p,z);
            Transform cloth=null;
            if(spell!=null)
            {
                cloth=ShowSpell(spell.Kind);
                cloth.position=center+Vector3.up*.04f;
                float deadline=Time.time+.85f;
                while(cloth && cloth.childCount==0 && Time.time<deadline)yield return null;
                if(cloth && cloth.childCount==0){Destroy(cloth.gameObject);cloth=null;}
            }
            veiledSeat=p;
            veiledZone=z;
            var start=body?body.position:center;
            var size=body?body.localScale:Vector3.one;
            var pose=tile.transform.rotation;
            var turned=Flat(true);
            bool hidden=false;
            forming[p,z]=null;
            SetPrint(tile,card,p,false,true);
            tile.enabled=true;
            float delay=cloth?.25f:0;
            for(float t=0;t<delay+1.03f;t+=Time.deltaTime)
            {
                float time=t-delay;
                float sink=Motion.Ease(time,0,.37f);
                if(body)
                {
                    body.position=Vector3.Lerp(start,center-Vector3.up*1.2f,sink);
                    body.localScale=size*(1-.61f*sink);
                    if(sink>=1)body.gameObject.SetActive(false);
                }
                veilLabel=1-Motion.Ease(t,0,.15f)+Motion.Ease(time,.78f,1.03f);
                veilBehind=cloth?1-Motion.Ease(t,0,.105f)+Motion.Ease(t,.55f,.86f):1;
                float turn=Motion.Ease(time,.28f,.84f);
                if(!hidden && turn>=.5f)
                {
                    hidden=true;
                    SetPrint(tile,card,p,true,true);
                    faceDown();
                }
                var point=center+Vector3.up*(.74f*Mathf.Sin(turn*Mathf.PI));
                tile.transform.SetPositionAndRotation(point,FlipAtEdge(Quaternion.Slerp(pose,turned,turn),point,turn,hidden));
                Paper(tile,.36f,body?1-Motion.Ease(time,.015f,.29f):0);
                yield return null;
            }
            if(cloth)Destroy(cloth.gameObject);
            if(body)
            {
                body.gameObject.SetActive(false);
                body.position=start;
                body.localScale=size;
            }
            tile.transform.SetPositionAndRotation(center,turned);
            covered[p,z]=card;
            standing[p,z]=null;
            large[p,z]=false;
            EndPaper(p,z,true);
            veiledSeat=-1;
        }

        public IEnumerator Volley(Ev e,System.Action contact,bool targetFalls)
        {
            if(e.T is not int z)yield break;
            int p=e.P.Value;
            var source=e.Z.HasValue?standing[p,e.Z.Value]:null;
            if(source)
            {
                yield return Battle(new Ev("shot",p,e.Z){Slug=source.name,Target=z},_=>contact(),targetFalls:targetFalls);
                yield break;
            }
            // A delayed strike can outlive its shooter.
            var site=Spot(1-p,z);
            for(float t=0;t<1;t+=Time.deltaTime/.82f)
            {
                Ring(site,t);
                yield return null;
            }
            Ring(site,1);
            contact();
        }

        public IEnumerator Fly(Ev e)
        {
            if(e.P is not int p || e.Z is not int z)yield break;
            counters.Remove(p,z);
            if(covered[p,z]!=null || !e.Id.HasValue || !units.TryGetValue(e.Id.Value,out var bird) || !loaded.Contains(e.Id.Value))
            {
                // Carry a set back or a still-loading print with the flock. Never
                // fetch a concealed rig. Each slot can rise independently.
                if(e.Id is int id && units.TryGetValue(id,out var pending) && pending)
                    pending.SetActive(false);
                var tile=tiles[p,z,0];
                if(!tile.enabled)yield break;
                var from=new CardPose(tile.transform);
                for(float t=0;t<1;t+=Time.deltaTime/1.34f)
                {
                    float lift=Mathf.Clamp01((t-.12f)/.88f);
                    float bank=(from.Point.x<0?-1:1)*Mathf.Sin(t*Mathf.PI);
                    tile.transform.SetPositionAndRotation(from.Point+Vector3.up*(lift*lift*16),
                        from.Rotation*Quaternion.Euler(0,bank*22,bank*13));
                    tile.transform.localScale=from.Scale*(1-Motion.Ease(t,.44f,.89f));
                    yield return null;
                }
                tile.enabled=false;
                covered[p,z]=null;
                tile.transform.SetPositionAndRotation(from.Point,from.Rotation);
                tile.transform.localScale=from.Scale;
                yield break;
            }
            var root=bird.transform;
            Vector3 origin=root.position;
            var pose=root.rotation;
            // The birds unfold their wings in the first beat of their own attack.
            float hit=(float)duel.Facts(e.Slug).Data.Map("clips").Map("attack").Number("hit");
            float length=Length(root,"attack",2.3f);
            Clip(root,"attack",1.38f*length/Mathf.Max(.38f,hit),null);
            for(float t=0;t<1;t+=Time.deltaTime/1.34f)
            {
                float lift=Mathf.Clamp01((t-.12f)/.88f);
                float bank=(origin.x<0?-1:1)*Mathf.Sin(t*Mathf.PI);
                root.rotation=pose*Quaternion.Euler(-23*lift,0,bank*12);
                root.position=origin+Vector3.up*(lift*lift*16)+pose*Vector3.forward*(lift*2.3f);
                yield return null;
            }
            bird.SetActive(false);
        }
    }
}
