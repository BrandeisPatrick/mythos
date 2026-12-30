using System.Collections.Generic;
using Mythos.Rules;
using UnityEngine;

namespace Mythos
{
    public sealed partial class Board
    {
        // Share the print handoff's visible skeleton. Import bounds span every pose and effect.
        readonly (Transform owner,Transform[] bones,Transform joint,Vector3 start,Vector3 tip)[,] plateRigs=
            new (Transform,Transform[],Transform,Vector3,Vector3)[2,Rule.Zones];
        readonly (int frame,float fade)[,] plateFades=new (int,float)[2,Rule.Zones];
        readonly List<Vector2> platePoints=new(256);
        readonly List<(Vector2 a,Vector2 b)> plateLines=new(2);
        int projectedFrame=-1;

        Transform[] PlateBones(int p,int z,Transform owner,Renderer[] parts=null)
        {
            ref var rig=ref plateRigs[p,z];
            if(parts!=null || rig.owner!=owner)
            {
                var bones=BodyBones(parts??owner.GetComponentsInChildren<Renderer>(true));
                var actor=duel.Facts(owner.name);
                // The entire snout or hull moves on one joint. Measured in
                // the bind pose, head bones point along Y and ships along Z.
                float snout=actor?.Slug switch { "regnath"=>1.49f, "drakhavn"=>1.12f, "megalorn"=>1.73f, _=>0 };
                var start=Vector3.zero;
                var tip=Vector3.up*snout;
                Transform joint=snout>0?System.Array.Find(bones,b=>b.name=="head"):null;
                if(actor?.Deck=="Starship")
                {
                    var data=actor.Data;
                    joint=System.Array.Find(bones,b=>b.name=="ship");
                    start=Vector3.back*(.86f*(float)(double)data.List("max")[1]);
                    tip=Vector3.back*(float)(double)data.List("min")[1];
                }
                rig=(owner,bones,joint,start,tip);
            }
            return rig.bones;
        }

        void ProjectBody(int p,int z,Rect area,float unit)
        {
            if(p<0 || z<0 || covered[p,z]!=null)return;
            var body=standing[p,z];
            if(!body || !body.gameObject.activeInHierarchy || body.childCount==0 || tiles[p,z,0].transform.parent==body)return;
            float minimum=body.localScale.y*.2f;
            Vector2 Project(Vector3 at)=>new Vector2((at.x-area.x)/unit,(area.yMax-at.y)/unit);
            var bones=PlateBones(p,z,body);
            ref var rig=ref plateRigs[p,z];
            foreach(var bone in bones)
            {
                if(!bone)continue;
                var pose=bone.localToWorldMatrix;
                // Ignore joints still below the floor or folded to a point.
                if(pose.m13<.08f || pose.GetColumn(1).sqrMagnitude<minimum*minimum)continue;
                var at=Eye.WorldToScreenPoint(pose.GetColumn(3));
                if(at.z>0)platePoints.Add(Project(at));
                if(bone!=rig.joint)continue;
                var a=Eye.WorldToScreenPoint(pose.MultiplyPoint3x4(rig.start));
                var b=Eye.WorldToScreenPoint(pose.MultiplyPoint3x4(rig.tip));
                if(a.z>0 && b.z>0)plateLines.Add((Project(a),Project(b)));
            }
        }

        float Overlap(Rect plate,float margin,float needed)
        {
            var center=plate.center;
            var half=plate.size*.5f;
            // Check the entire line as the figure passes the plate. Sampling
            // just the pivot makes the numbers flash back over the nose.
            foreach(var (a,b) in plateLines)
            {
                var reach=half+Vector2.one*margin;
                var delta=(b-a)*.5f;
                var gap=(a+b)*.5f-center;
                float x=Mathf.Abs(delta.x),y=Mathf.Abs(delta.y);
                if(Mathf.Abs(gap.x)<=reach.x+x && Mathf.Abs(gap.y)<=reach.y+y &&
                   Mathf.Abs(gap.x*delta.y-gap.y*delta.x)<=reach.x*y+reach.y*x)return 1;
            }
            float weight=0;
            foreach(var point in platePoints)
            {
                float gap=Mathf.Max(Mathf.Abs(point.x-center.x)-half.x,Mathf.Abs(point.y-center.y)-half.y);
                if(gap>=margin)continue;
                weight+=Mathf.Min(1,1-gap/margin);
                if(weight>=needed)return 1;
            }
            return Motion.Ease(weight,needed*.45f,needed);
        }

        // Keep a forgiving footprint around a figure without letting an empty
        // part of the table above a short unit steal a tap to dismiss a panel.
        internal bool ReachesPoint(int p,int z,Vector2 point,float step,Rect area,float unit)
        {
            projectedFrame=-1;
            platePoints.Clear();
            plateLines.Clear();
            ProjectBody(p,z,area,unit);
            if(platePoints.Count==0)return true;
            // Keep lateral forgiveness for a wing or tail. The full zone below
            // this narrow top strip already receives the entire tap.
            var touch=new Rect(point.x-step*.20f,point.y-step*.025f,step*.40f,step*.05f);
            return Overlap(touch,step*.08f,1)>0;
        }

        internal float PlateVisibility(int p,int z,Rect plate,float step,Rect area,float unit)
        {
            if(entrySeat<0 || entryTime<=.02f || p==entrySeat && z==entryZone)return 1;
            int frame=Time.frameCount;
            ref var prior=ref plateFades[p,z];
            if(prior.frame==frame)return 1-prior.fade;
            if(projectedFrame!=frame)
            {
                projectedFrame=frame;
                platePoints.Clear();
                plateLines.Clear();
                ProjectBody(entrySeat,entryZone,area,unit);
            }
            // Leave a little width either side of a projecting nose.
            // Ignore isolated armour during the handoff.
            float body=Mathf.Clamp(platePoints.Count*.2f,1,8);
            float fade=Motion.Ease(entryTime,.02f,.1f)*Overlap(plate,step*(plateLines.Count>0?.10f:.07f),body);
            float before=prior.frame==frame-1?prior.fade:0;
            prior=(frame,Mathf.MoveTowards(before,fade,Time.deltaTime/(fade>before?.065f:.14f)));
            return 1-prior.fade;
        }

        // Pick once on the first public frame. Keep the numbers attached to their zone as the head moves.
        internal Vector2 RevealOffset(int attacker,Rect plate,float step,bool left,bool right,Rect area,float unit)
        {
            projectedFrame=-1;
            platePoints.Clear();
            plateLines.Clear();
            ProjectBody(0,attacker,area,unit);
            if(Overlap(plate,step*.09f,1)<.1f)return default;
            var offset=new Vector2(.48f,0);
            bool Clear(Vector2 shift)=>Overlap(new Rect(plate.position+shift*step,plate.size),step*.18f,1)==0;
            if(right && Clear(offset))return offset;
            if(left && Clear(-offset))return -offset;
            offset=new Vector2(0,.34f);
            return Clear(offset)?offset:default;
        }
    }
}
