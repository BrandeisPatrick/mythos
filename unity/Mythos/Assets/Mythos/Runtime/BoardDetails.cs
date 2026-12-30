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
        readonly Dictionary<int,GameObject> modules=new();
        readonly HashSet<int> attached=new();
        public static Vector3 GroundSlot(int p) => new Vector3(p==0?-7.78f:7.78f,.09f,p==0?-.17f:.17f);

        void Details()
        {
            attached.Clear();
            for(int p=0;p<2;p++)
            {
                var side=duel.Side[p];
                var slot=grounds[p];
                slot.enabled=side.Ground!=null;
                if(slot.enabled)
                {
                    slot.sharedMaterial.mainTexture=art.BoardFace(side.Ground,side.Style);
                    FrameCard(slot.sharedMaterial,side.Ground);
                }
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
