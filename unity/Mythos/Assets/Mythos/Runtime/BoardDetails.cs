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

        public IEnumerator Cover(int p,int z)
        {
            var card=duel.Side[p].Field[z];
            if(card==null || !card.Hidden)yield break;
            var body=standing[p,z];
            if(body)yield return Depart(body,"return",Vector3.zero);
            var to=Slot(p,z,sideways:true);
            var from=new CardPose(to.Point+Vector3.up*1.4f,to.Scale*.23f,Flat(false));
            yield return Travel(card,p,from,to,false,true,.54f,true);
            yield return LandMonster(p,z,card,false);
        }

        public IEnumerator Volley(Ev e,System.Action contact)
        {
            if(e.T is not int z)yield break;
            int p=e.P.Value;
            var source=e.Z.HasValue?standing[p,e.Z.Value]:null;
            if(source)
            {
                yield return Battle(new Ev("shot",p,e.Z){Slug=source.name,Target=z},_=>contact());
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
            if(!e.Id.HasValue || !units.TryGetValue(e.Id.Value,out var bird))yield break;
            counters.Remove(e.P.Value,e.Z.Value);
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
