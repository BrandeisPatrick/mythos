using UnityEngine;

namespace Mythos
{
    // Glacendra plants her feet while the trailing ice vane is still descending.
    internal sealed class TailClearance : MonoBehaviour
    {
        Transform pivot,tip;

        internal static void Attach(Animation animation)
        {
            foreach(var bone in animation.GetComponentsInChildren<Transform>(true))
            {
                if(bone.name!="tail1")continue;
                var end=bone.Find("tail2/tail3/tail4");
                if(!end)return;
                var tail=animation.gameObject.AddComponent<TailClearance>();
                tail.pivot=bone;
                tail.tip=end;
                return;
            }
        }

        // Ease into contact. Solve the pitch in the rig's vertical plane so
        // rotating the whole tail keeps its length and all three trailing bends.
        static float Lift(Vector3 root,Vector3 point)
        {
            const float margin=.15f;
            if(point.y>=2*margin)return 0;
            float gap=2*margin-point.y;
            float rise=point.y<0?margin-point.y:gap*gap/(4*margin);
            float drop=root.y-point.y, run=root.z-point.z;
            float radius=Mathf.Sqrt(drop*drop+run*run);
            if(radius<.0001f)return 0;
            return Mathf.Atan2(drop,run)-Mathf.Asin(Mathf.Clamp((drop-rise)/radius,-1,1));
        }

        void LateUpdate()
        {
            // Sample both ends after animation. The white fan extends 1.46
            // rig units along tail4 and can rise while its joint is submerged.
            var root=transform.InverseTransformPoint(pivot.position);
            var joint=transform.InverseTransformPoint(tip.position);
            var vane=transform.InverseTransformPoint(tip.TransformPoint(Vector3.up*1.46f));
            float pitch=Mathf.Max(Lift(root,joint),Lift(root,vane));
            if(pitch>0)pivot.Rotate(transform.right,pitch*Mathf.Rad2Deg,Space.World);
        }
    }
}
