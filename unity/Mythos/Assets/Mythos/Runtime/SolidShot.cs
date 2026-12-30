using System;
using System.Collections.Generic;
using Mythos.Rules;
using UnityEngine;

namespace Mythos
{
    // A fired object can have a painted core and a translucent trail on the
    // same bone. Keep the original bone for the trail, which Veil already aims.
    // A child moves the solid piece as a whole, including its edge and shadow.
    internal sealed class SolidShot : MonoBehaviour
    {
        readonly List<Transform> tips=new();
        Vector3 origin,direction,correction;
        float from,inverse,groundScale;

        internal static SolidShot Aim(Transform owner,JsonMap path,Vector3 direction,
            Vector3 correction,float from,float inverse,float groundScale)
        {
            if(path.List("solid")==null)return null;
            var shot=owner.GetComponent<SolidShot>();
            if(!shot)
            {
                shot=owner.gameObject.AddComponent<SolidShot>();
                shot.Bind(path.Texts("solid"));
            }
            shot.origin=owner.position;
            shot.direction=direction;
            shot.correction=correction;
            shot.from=from;
            shot.inverse=inverse;
            shot.groundScale=groundScale;
            shot.enabled=true;
            return shot;
        }

        void Bind(List<string> prefixes)
        {
            var offsets=new Dictionary<Transform,Transform>();
            foreach(var skin in GetComponentsInChildren<SkinnedMeshRenderer>(true))
            {
                if(!skin.sharedMaterial || skin.sharedMaterial.shader.name=="Mythos/Veil")continue;
                var bones=skin.bones;
                bool changed=false;
                for(int i=0;i<bones.Length;i++)
                {
                    var bone=bones[i];
                    if(!bone)continue;
                    var name=bone.name;
                    if(!prefixes.Exists(prefix=>name.StartsWith(prefix,StringComparison.Ordinal)))continue;
                    if(!offsets.TryGetValue(bone,out var tip))
                    {
                        tip=new GameObject("Shot offset").transform;
                        tip.SetParent(bone,false);
                        offsets.Add(bone,tip);
                        tips.Add(tip);
                    }
                    bones[i]=tip;
                    changed=true;
                }
                if(changed)skin.bones=bones;
            }
            if(tips.Count==0)Debug.LogError("Missing painted shot on "+name);
        }

        void LateUpdate()
        {
            foreach(var tip in tips)
            {
                var bone=tip.parent;
                var scale=bone.localScale;
                var delta=bone.position-origin;
                float progress=Mathf.Clamp01((Vector3.Dot(delta,direction)-from)*inverse);
                // A dormant effect collapses to zero in the source animation.
                if(progress<=0 || Mathf.Abs(scale.x*scale.y*scale.z)<1e-10f)
                {
                    tip.localPosition=Vector3.zero;
                    continue;
                }
                var move=progress*correction;
                if(groundScale>0)move.y*=Motion.Ease(delta.y*groundScale,.3f,.8f);
                tip.position=bone.position+move;
            }
        }

        void OnDisable()
        {
            foreach(var tip in tips)if(tip)tip.localPosition=Vector3.zero;
        }
    }
}
