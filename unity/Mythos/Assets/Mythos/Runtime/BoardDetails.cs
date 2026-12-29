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
                    slot.sharedMaterial.mainTexture=art.Face(side.Ground,side.Style);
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

        public IEnumerator Fly(Ev e)
        {
            if(!e.Id.HasValue || !units.TryGetValue(e.Id.Value,out var bird))yield break;
            var root=bird.transform;
            Vector3 origin=root.position;
            Clip(root,"soar",.67f);
            for(float t=0;t<1;t+=Time.deltaTime/.68f)
            {
                float up=t*t;
                root.position=origin+Vector3.up*(up*16)+root.forward*(1.43f*t);
                yield return null;
            }
            bird.SetActive(false);
        }
    }
}
