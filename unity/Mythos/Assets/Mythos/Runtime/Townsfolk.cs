using System.IO;
using System.IO.Compression;
using UnityEngine;

namespace Mythos
{
    sealed partial class IslandView
    {
        Material townCloth;
        Citizen[] townsfolk;
        bool watching;

        // The two figures share one material. Neither belongs to the duel roster,
        // accepts taps or changes the routes through the market.
        void MakeTownsfolk()
        {
            var data=Resources.Load<TextAsset>("Townsfolk");
            using var zip=new GZipStream(new MemoryStream(data.bytes),CompressionMode.Decompress);
            using var r=new BinaryReader(new BufferedStream(zip,32768));
            townCloth=new Material(Resources.Load<Shader>("Traveller"));
            townsfolk=new[] { new Citizen(this,r,false), new Citizen(this,r,true) };
        }

        Vector3 TownPosition(int i)
        {
            if(townsfolk!=null && i>=0 && i<townsfolk.Length && townsfolk[i].Root.gameObject.activeSelf)
                return townsfolk[i].Root.localPosition;
            return new Vector3(100,0,100);
        }

        void MoveTownsfolk(float dt)
        {
            watching=false;
            var here=Heroes[0].position-Street;
            bool near=!Introduction && mapBlend<.91f && Mathf.Abs(here.x)<17 && Mathf.Abs(here.z)<10;
            foreach(var person in townsfolk)
            {
                if(near)person.Walk(Heroes,Mathf.Min(dt,.09f));
                else person.Show(false);
            }
        }

        void WatchStation(bool street)
        {
            watching=street;
            townsfolk[0].Show(street);
            townsfolk[1].Show(false);
            WatchStationIdle();
        }

        void WatchStationIdle()
        {
            // The courier watches from the corner by the pier, clear of both seats.
            if(watching)townsfolk[0].Watch();
        }

        sealed class Citizen
        {
            public readonly Transform Root;
            readonly Transform[] rig;
            readonly Vector3[] bind;
            readonly bool florist;
            const float West=-18.79f,East=-13.31f;
            readonly float lane,stride,pace,near,far;
            readonly float[] previousZ=new float[8];
            Vector3 center;
            float yaw,pause,step=1,speed,drift;
            int direction,swing;
            bool settling;
            readonly Vector3[] feet=new Vector3[2];
            readonly float[] toe=new float[2];
            Vector3 start,landing;
            float startAngle,landingAngle,stepSize;

            public Citizen(IslandView view,BinaryReader r,bool flowers)
            {
                florist=flowers;
                Root=new GameObject(florist?"Florist":"Courier").transform;
                Root.SetParent(view.transform,false);
                int count=r.ReadByte(),points=r.ReadUInt16(),triangles=r.ReadUInt16();
                // The Blender file stores positions in quarter millimetres, Z up.
                float scale=r.ReadSingle()/9000;
                Vector3 ReadPoint()
                {
                    int x=r.ReadInt16(),z=r.ReadInt16(),y=r.ReadInt16();
                    return new Vector3(x,y,z)*scale;
                }
                rig=new Transform[count];
                bind=new Vector3[count];
                var poses=new Matrix4x4[count];
                string[] names={"Pelvis","Chest","Head","Left thigh","Left shin","Left shoe",
                    "Right thigh","Right shin","Right shoe","Left sleeve","Left arm",
                    "Right sleeve","Right arm","Satchel"};
                for(int i=0;i<count;i++)
                {
                    int parent=r.ReadSByte();
                    bind[i]=ReadPoint();
                    poses[i]=Matrix4x4.Translate(-bind[i]);
                    var joint=rig[i]=new GameObject(names[i]).transform;
                    joint.SetParent(parent<0?Root:rig[parent],false);
                    joint.localPosition=parent<0?bind[i]:bind[i]-bind[parent];
                }
                var v=new Vector3[points];
                var normals=new Vector3[points];
                var colors=new Color32[points];
                var weights=new BoneWeight[points];
                for(int i=0;i<points;i++)
                {
                    v[i]=ReadPoint();
                    int x=r.ReadSByte(),z=r.ReadSByte(),y=r.ReadSByte();
                    normals[i]=new Vector3(x,y,z).normalized;
                    colors[i]=new Color32(r.ReadByte(),r.ReadByte(),r.ReadByte(),r.ReadByte());
                    weights[i]=new BoneWeight { boneIndex0=r.ReadByte(),weight0=1 };
                }
                var indices=new int[triangles*3];
                for(int i=0;i<indices.Length;i++)indices[i]=r.ReadUInt16();
                var mesh=new Mesh { name=Root.name,vertices=v,normals=normals,colors32=colors,
                    bindposes=poses,boneWeights=weights,triangles=indices };
                view.meshes.Add(mesh);
                var skin=Root.gameObject.AddComponent<SkinnedMeshRenderer>();
                skin.sharedMesh=mesh;
                skin.sharedMaterial=view.townCloth;
                skin.bones=rig;
                skin.rootBone=rig[0];
                skin.quality=SkinQuality.Bone1;
                skin.localBounds=new Bounds(Vector3.zero,new Vector3(.86f,1,.86f));
                skin.shadowCastingMode=UnityEngine.Rendering.ShadowCastingMode.Off;
                skin.receiveShadows=false;

                lane=florist?-2.57f:.93f;
                near=florist?-2.77f:.47f;
                far=florist?-1.97f:1.19f;
                stride=florist?.219f:.252f;
                pace=florist?.44f:.585f;
                direction=florist?-1:1;
                speed=pace*direction;
                yaw=-90*direction;
                center=new Vector3(florist?-15.31f:-17.48f,.757f,lane);
                for(int i=0;i<2;i++)
                {
                    feet[i]=StandAt(i,center,yaw);
                    toe[i]=yaw;
                }
            }

            public void Show(bool visible)
            {
                if(Root.gameObject.activeSelf!=visible)Root.gameObject.SetActive(visible);
            }

            Vector3 StandAt(int foot,Vector3 at,float angle)
            {
                return at+Quaternion.Euler(0,angle,0)*bind[5+3*foot];
            }

            // The kerbs and gutters are a few millimetres above the granite.
            static float Ground(float z)
            {
                float edge=Mathf.Abs(z-Street.z);
                return edge>1.44f?.757f:edge>1.31f?.765f:.759f;
            }

            void Advance(Transform[] heroes,float dt)
            {
                float end=direction>0?East:West;
                float remaining=Mathf.Abs(end-center.x);
                if(remaining<.004f && pause<=0)
                {
                    pause=florist?3.47f:2.64f;
                    direction=-direction;
                }
                pause=Mathf.Max(0,pause-dt);
                float desired=pause>0?0:direction*pace*Mathf.Clamp(remaining/.21f,.33f,1);
                float target=lane,pressure=0;
                for(int i=0;i<heroes.Length;i++)
                {
                    var p=heroes[i].position;
                    float velocity=(p.z-previousZ[i])/dt;
                    previousZ[i]=p.z;
                    float dx=Mathf.Abs(center.x-p.x);
                    float dz=Mathf.Abs(lane-p.z);
                    if(dx>1.71f || dz>1.56f)continue;
                    // Make room along the kerb for a crossing duelist. A person
                    // coming down the same pavement needs a gap the other way.
                    if(Mathf.Abs(velocity)>.4f && Mathf.Abs(velocity)<Jog+.1f)
                    {
                        float time=(lane-p.z)/velocity;
                        if(dx<.7f && time>-.15f && time<.73f)
                        {
                            int away=center.x>=p.x?1:-1;
                            if(center.x<West+.4f)away=1;
                            if(center.x>East-.4f)away=-1;
                            desired=away*.725f*(away==direction?1:Mathf.InverseLerp(.67f,.19f,dx));
                        }
                        continue;
                    }
                    float side=Mathf.InverseLerp(1.71f,.96f,dx)*Mathf.InverseLerp(.77f,.38f,dz);
                    if(side>pressure)
                    {
                        float escape=p.z<(near+far)*.5f?far:near;
                        target=Mathf.Lerp(lane,escape,side);
                        pressure=side;
                    }
                }
                speed=Mathf.MoveTowards(speed,desired,dt*5);
                drift=Mathf.MoveTowards(drift,Mathf.Clamp((target-center.z)*7,-.83f,.83f),dt*6);
                var next=center;
                next.x=Mathf.Clamp(center.x+dt*speed,West,East);
                next.z=Mathf.MoveTowards(center.z,target,dt*Mathf.Abs(drift));
                next.y=Ground(next.z);
                float goal=pause>.65f?0:-90*direction;
                if(pause<=0)
                    goal-=direction*Mathf.Clamp(Mathf.Atan2(next.z-center.z,dt*pace)*Mathf.Rad2Deg,-48,48);
                Step(next,goal,dt);
            }

            public void Walk(Transform[] heroes,float dt)
            {
                if(dt>0)Advance(heroes,dt);
                // A save can put a duelist directly on a route. Clear the overlap
                // before the civilian is shown, including the player's cape.
                bool visible=true;
                float gap=Root.gameObject.activeSelf?.29f:.43f;
                for(int i=0;i<heroes.Length;i++)
                {
                    var d=heroes[i].position-center;
                    if(d.x*d.x+d.z*d.z<gap*gap)visible=false;
                }
                Show(visible);
                Pose(center,yaw,false);
            }

            bool AtRest(int i) => (feet[i]-StandAt(i,center,yaw)).sqrMagnitude<.000009f &&
                Mathf.Abs(toe[i]-yaw)<2;

            void Step(Vector3 next,float heading,float dt)
            {
                var delta=next-center;
                delta.y=0;
                float nextYaw=Mathf.MoveTowards(yaw,heading,dt*148);
                float turn=nextYaw-yaw;
                // One shoe stays locked in street coordinates until the other lands.
                float advance=Mathf.Max(delta.magnitude/stride,Mathf.Abs(turn)/45);
                bool move=advance>.00001f;
                bool first=step>=1 || move && settling;
                if(first)
                {
                    int other=step>=1?1-swing:swing;
                    if(!move)
                    {
                        if(AtRest(other))other=swing;
                        if(AtRest(other))return;
                    }
                    swing=other;
                    start=feet[swing];
                    startAngle=toe[swing];
                    step=0;
                    settling=!move;
                    // Start with a half step from rest. The full stride is only
                    // possible once the support foot is ahead of the hips.
                    float lead=Vector3.Dot(feet[1-swing]-center,delta.normalized);
                    stepSize=delta.sqrMagnitude<1e-10f?1:Mathf.Clamp(.5f+lead/stride,.48f,1);
                }
                var planted=feet[1-swing];
                var reach=StandAt(1-swing,next,nextYaw)-planted;
                reach.y=0;
                center=next-reach+Vector3.ClampMagnitude(reach,.59f*stride);
                yaw=nextYaw;
                if(!move)settling=true;
                step=Mathf.Min(1,step+(move?Mathf.Max(dt*1.86f,advance/stepSize):dt*4.4f));
                float ahead=move?((1-step)*stepSize+.5f)/Mathf.Max(advance,dt*1.86f):0;
                var target=center+delta*ahead;
                target.x=Mathf.Clamp(target.x,West,East);
                target.z=Mathf.Clamp(target.z,near,far);
                float angle=Mathf.MoveTowards(yaw,heading,Mathf.Abs(turn*ahead));
                var goal=StandAt(swing,target,angle);
                goal.y=Ground(goal.z)+bind[5].y;
                landing=first?goal:Vector3.MoveTowards(landing,goal,dt*1.75f);
                landingAngle=first?angle:Mathf.MoveTowards(landingAngle,angle,dt*300);
                var outwards=Quaternion.Euler(0,yaw,0)*Vector3.right*(2*swing-1);
                landing+=outwards*Mathf.Max(0,.055f-Vector3.Dot(landing-planted,outwards));
                float t=Mathf.SmoothStep(0,1,step);
                feet[swing]=Vector3.Lerp(start,landing,t);
                feet[swing].y+=(settling?.015f:.036f)*Mathf.Sin(Mathf.PI*step);
                toe[swing]=Mathf.Lerp(startAngle,landingAngle,t);
            }

            public void Watch()
            {
                Pose(new Vector3(-17.99f,.757f,1.31f),-44,true);
            }

            void Pose(Vector3 at,float angle,bool watch)
            {
                var facing=Quaternion.Euler(0,angle,0);
                Root.localPosition=at;
                Root.localRotation=facing;
                var inverse=Quaternion.Inverse(facing);
                var left=watch?bind[5]:inverse*(feet[0]-at);
                var right=watch?bind[8]:inverse*(feet[1]-at);
                float time=Time.time+(florist?1.61f:0);
                float breath=Mathf.Sin(time*(florist?2.1f:2.56f));
                float swingWeight=watch?0:Mathf.Clamp((right.z-left.z)/stride,-1,1);
                float lift=watch?0:Mathf.Sin(step*Mathf.PI);
                float sway=(swing==0?1:-1)*lift;
                // Flex at the knee enough to reach the grounded ankle even on a turn.
                float x=.011f*sway;
                float reach=bind[3].y-bind[5].y-.0004f;
                float HipHeight(int i,Vector3 foot)
                {
                    float across=foot.x-bind[i].x-x;
                    return foot.y+Mathf.Sqrt(Mathf.Max(0,reach*reach-across*across-foot.z*foot.z));
                }
                float y=Mathf.Min(bind[0].y-.004f+.001f*breath,
                    Mathf.Min(HipHeight(3,left),HipHeight(6,right)));
                rig[0].localPosition=new Vector3(x,y,0);
                float roll=watch?0:-10*lift*Mathf.Sin(step*2*Mathf.PI);
                Leg(3,left,watch?0:toe[0]-angle,swing==0?roll:0);
                Leg(6,right,watch?0:toe[1]-angle,swing==1?roll:0);
                rig[1].localRotation=Quaternion.Euler(-2.5f-.9f*breath,8*swingWeight,1.7f*sway);
                rig[2].localRotation=Quaternion.Euler((watch?-6:2)+breath,
                    5*Mathf.Sin(time*.91f)-5*swingWeight,1.4f*Mathf.Sin(time*1.28f));
                rig[9].localRotation=Quaternion.Euler(-16*swingWeight+breath,0,-3);
                rig[10].localRotation=Quaternion.Euler(6-5*swingWeight,0,0);
                rig[11].localRotation=Quaternion.Euler((florist?3:1)*swingWeight,0,0);
                rig[12].localRotation=Quaternion.Euler(florist?1.5f*breath:0,0,0);
                if(!florist)rig[13].localRotation=Quaternion.Euler(-5+4*sway,3*swingWeight,2*breath);
            }

            void Leg(int i,Vector3 ankle,float angle,float pitch)
            {
                var hip=rig[0].localPosition+bind[i]-bind[0];
                float thigh=bind[i].y-bind[i+1].y,shin=bind[i+1].y-bind[i+2].y;
                var axis=ankle-hip;
                float d=axis.magnitude;
                axis/=d;
                float along=(thigh*thigh-shin*shin+d*d)/(2*d);
                var forward=Vector3.ProjectOnPlane(Vector3.back,axis).normalized;
                var knee=hip+axis*along+forward*Mathf.Sqrt(Mathf.Max(0,thigh*thigh-along*along));
                var upper=Quaternion.FromToRotation(Vector3.down,knee-hip);
                var lower=Quaternion.FromToRotation(Vector3.down,ankle-knee);
                rig[i].localRotation=upper;
                rig[i+1].localRotation=Quaternion.Inverse(upper)*lower;
                rig[i+2].localRotation=Quaternion.Inverse(lower)*Quaternion.Euler(pitch,angle,0);
            }
        }
    }
}
