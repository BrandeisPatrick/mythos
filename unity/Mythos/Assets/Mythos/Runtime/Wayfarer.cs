using System;
using System.Collections.Generic;
using System.IO;
using System.IO.Compression;
using UnityEngine;

namespace Mythos
{
    // The party shares a skinned Blender mesh. Each actor owns its pose and deck colour.
    sealed class Wayfarer : IDisposable
    {
        readonly Mesh mesh;
        readonly string[] names;
        readonly int[] parents;
        readonly Vector3[] pivots;
        readonly Shader shader=Resources.Load<Shader>("Traveller");
        readonly List<Material> costumes=new();

        static Vector3 Position(BinaryReader r)
        {
            float x=r.ReadSingle(),z=r.ReadSingle(),y=r.ReadSingle();
            return new Vector3(x,y,z);
        }

        public Wayfarer()
        {
            var data=Resources.Load<TextAsset>("Wayfarer");
            using var zip=new GZipStream(new MemoryStream(data.bytes),CompressionMode.Decompress);
            using var r=new BinaryReader(new BufferedStream(zip,65536));
            int n=r.ReadByte(),points=r.ReadUInt16(),triangles=r.ReadInt32();
            names=new string[n]; parents=new int[n]; pivots=new Vector3[n];
            var bind=new Matrix4x4[n];
            for(int i=0;i<n;i++)
            {
                int length=r.ReadByte();
                parents[i]=r.ReadSByte();
                pivots[i]=Position(r);
                names[i]=new string(r.ReadChars(length));
                bind[i]=Matrix4x4.Translate(-pivots[i]);
            }
            var src=new Vector3[points];
            var normal=new Vector3[points];
            var joints=new int[points];
            for(int i=0;i<points;i++)
            {
                src[i]=Position(r);
                float x=r.ReadInt16(),z=r.ReadInt16(),y=r.ReadInt16();
                normal[i]=new Vector3(x,y,z).normalized;
                joints[i]=r.ReadByte();
            }
            var v=new List<Vector3>();
            var nl=new List<Vector3>();
            var colors=new List<Color32>();
            var uv=new List<Vector2>();
            var bone=new List<BoneWeight>();
            var indices=new int[triangles*3];
            var shared=new Dictionary<ulong,int>();
            for(int i=0;i<indices.Length;i+=3)
            {
                int a=r.ReadUInt16(),b=r.ReadUInt16(),c=r.ReadUInt16();
                uint packed=r.ReadUInt32();
                var color=new Color32((byte)packed,(byte)(packed>>8),(byte)(packed>>16),(byte)(packed>>24));
                int Add(int k)
                {
                    ulong key=(ulong)packed<<16 | (ushort)k;
                    if(shared.TryGetValue(key,out int j)) return j;
                    j=shared[key]=v.Count;
                    v.Add(src[k]); nl.Add(normal[k]); colors.Add(color);
                    // The small lapel crest faces forward. The larger one follows the cape.
                    uv.Add(src[k].z<0?new Vector2(.5f+src[k].x/.206f,.5f+(src[k].y-1.837f)/.206f):
                        new Vector2(.5f-src[k].x/.388f,.5f+(src[k].y-1.494f)/.388f));
                    bone.Add(new BoneWeight{boneIndex0=joints[k],weight0=1});
                    return j;
                }
                indices[i]=Add(a); indices[i+1]=Add(c); indices[i+2]=Add(b);
            }
            mesh=new Mesh { name="Wayfarer" };
            mesh.SetVertices(v);mesh.SetNormals(nl);mesh.SetColors(colors);mesh.SetUVs(0,uv);
            mesh.bindposes=bind;mesh.boneWeights=bone.ToArray();mesh.triangles=indices;
            mesh.RecalculateBounds();
        }

        public Actor Spawn(Transform parent,Color accent,Texture crest,int index)
        {
            var root=new GameObject("Wayfarer").transform;
            root.SetParent(parent,false);
            var bones=new Transform[names.Length];
            for(int i=0;i<names.Length;i++)
            {
                var joint=bones[i]=new GameObject(names[i]).transform;
                joint.SetParent(root,false);
                joint.localPosition=pivots[i];
                if(parents[i]>=0) joint.SetParent(bones[parents[i]],true);
            }
            var renderer=root.gameObject.AddComponent<SkinnedMeshRenderer>();
            renderer.sharedMesh=mesh; renderer.bones=bones;
            renderer.rootBone=bones[0];
            renderer.localBounds=new Bounds(Vector3.zero,new Vector3(3,4,3));
            var material=new Material(shader);
            costumes.Add(material);
            accent.a=1;
            material.SetColor("_Accent",accent);
            material.SetTexture("_Badge",crest);
            material.SetColor("_Hair",new Color[] {
                new Color32(28,41,70,255),new Color32(140,55,32,255),new Color32(75,44,97,255),
                new Color32(20,82,82,255),new Color32(152,112,53,255),new Color32(95,127,158,255),
                new Color32(96,34,54,255),new Color32(34,30,46,255)
            }[index%8]);
            renderer.sharedMaterial=material;
            return new Actor(root,bones,index,material);
        }

        public void Dispose()
        {
            UnityEngine.Object.Destroy(mesh);
            foreach(var m in costumes)UnityEngine.Object.Destroy(m);
        }

        public sealed class Actor
        {
            public readonly Transform Root;
            readonly Transform[] bones;
            float phase,blend,pace;
            readonly float offset;
            readonly bool visitor;
            readonly Material coat;
            bool marked;
            public Actor(Transform root,Transform[] rig,int index,Material material)
            {
                Root=root; bones=rig; offset=index*1.91f;
                visitor=index>0;
                coat=material;
                Root.localScale=Vector3.one*(index==0?1:.89f+index*.012f);
            }

            public void MarkBehindScenery(bool enabled)
            {
                if(enabled==marked)return;
                marked=enabled;
                coat.renderQueue=enabled?2009:-1;
                coat.SetFloat("_Trace",enabled?(visitor?1:2):0);
            }

            // Drive the stride by ground distance, so stopping at an obstacle stops the legs.
            public void Pose(float distance,float dt,bool portrait=false,float soleDrop=0)
            {
                float time=Time.time+offset;
                float breath=Mathf.Sin(time*2.7f);
                float wind=Mathf.Sin(time*3.5f);
                float blink=Mathf.Clamp01(1-Mathf.Abs(Mathf.Repeat(time+.83f,4.69f)-2.35f)*11);
                bones[19].localScale=new Vector3(1,1-blink*.92f,1);
                blend=Mathf.MoveTowards(blend,distance>.0001f?1:0,dt*9);
                if(distance>.0001f)
                    pace=Mathf.MoveTowards(pace,Mathf.InverseLerp(2.35f,6.85f,distance/Mathf.Max(.0001f,dt)),dt*8);
                // A longer stride at a run keeps the feet from shuffling on a long road.
                phase=Mathf.Repeat(phase+distance*Mathf.Lerp(2.53f,1.484f,pace),2*Mathf.PI);
                float sway=Mathf.Sin(phase)*blend;
                float cross=Mathf.Cos(phase);
                float curve=.999f-.102f*pace*pace*pace;
                float angle=Mathf.Lerp(32,44,pace)*Mathf.Asin(curve*sway)/Mathf.Asin(curve);
                // Account for the shorter vertical reach of an angled leg. Only the
                // last part of toe-off carries both feet above the ground at a run.
                float compression=1.08f*(1-Mathf.Cos(angle*Mathf.Deg2Rad));
                float air=pace*blend*(1-Mathf.SmoothStep(0,1,Mathf.Abs(cross)*1.98f));
                float drop=compression*(1-.48f*air);
                float lean=portrait?(visitor?-1:1):0;
                bones[0].localPosition=new Vector3(.027f*sway+.033f*lean,1.267f-drop-soleDrop+.009f*breath,0);
                bones[0].localRotation=Quaternion.Euler(0,8*sway+lean*3,2.8f*sway+2*lean);
                bones[1].localRotation=Quaternion.Euler(-9*blend-1.5f*breath,-17*sway+lean*9,1.2f*breath-lean*4);
                bones[2].localRotation=Quaternion.Euler(1.8f*breath+8*blend,-21*lean+3*Mathf.Sin(.96f*time)+6*sway,1.8f*wind);
                for(int k=0;k<2;k++)
                {
                    int i=3+6*k;
                    float sign=k==0?-1:1;
                    float foot=sway*sign;
                    float lift=Mathf.Max(0,cross*sign)*blend;
                    float knee=5+(39+24*pace)*lift;
                    float thigh=angle*sign+.46f*knee+lean*sign*10;
                    bones[i].localRotation=Quaternion.Euler(thigh,0,sign*(portrait?7:3));
                    bones[i+1].localRotation=Quaternion.Euler(-knee,0,0);
                    bones[i+2].localRotation=Quaternion.Euler(knee-thigh-12*lift,portrait?-sign*14:0,0);
                    bool relaxed=portrait && k==(visitor?1:0);
                    float fold=visitor?57:44;
                    float shoulder=relaxed?(visitor?10:25):7;
                    bones[i+3].localRotation=Quaternion.Euler(-31*foot-shoulder,0,sign*((relaxed?21:7)+1.4f*breath));
                    bones[i+4].localRotation=Quaternion.Euler((relaxed?fold:10)+28*blend-8*foot,0,relaxed?(visitor?-36:43):0);
                    bones[i+5].localRotation=Quaternion.Euler(3*wind,0,sign*2);
                    bones[15+k].localRotation=Quaternion.Euler(-5-17*blend+8*foot+2*wind,0,sign*4);
                }
                bones[17].localRotation=Quaternion.Euler(-5-21*blend+3*wind,4*breath,3*sway);
                bones[18].localRotation=Quaternion.Euler(-2+5*blend+3*wind,(portrait?-17:0)+5*breath,5*wind);
            }

            // A shorter gesture than calling an ace. Pose already owns the feet
            // and stride, so walking away can blend out the reach immediately.
            public Vector3 Receive(float weight,bool left)
            {
                int arm=left?6:12;
                float side=left?weight:-weight;
                bones[1].localRotation*=Quaternion.Euler(-4*weight,-15*side,0);
                bones[2].localRotation*=Quaternion.Euler(7*weight,13*side,0);
                bones[arm].localRotation*=Quaternion.Euler(27*weight,0,-32*side);
                bones[arm+1].localRotation*=Quaternion.Euler(63*weight,0,0);
                bones[arm+2].localRotation*=Quaternion.Euler(-13*weight,52*side,9*side);
                return bones[arm+2].position;
            }

            public void Signal(float dt,float action)
            {
                Pose(0,dt,true);
                // Shoulder, elbow and wrist extend from the resting pose when calling a unit.
                float sign=visitor?-1:1;
                int arm=visitor?12:6;
                bones[1].localRotation*=Quaternion.Euler(-7*action,-18*action*sign,0);
                bones[2].localRotation*=Quaternion.Euler(0,(19+11*action)*sign,0);
                bones[arm].localRotation=Quaternion.Slerp(bones[arm].localRotation,Quaternion.Euler(52,12*sign,-21*sign),action);
                bones[arm+1].localRotation=Quaternion.Slerp(bones[arm+1].localRotation,Quaternion.Euler(53,0,4*sign),action);
                bones[arm+2].localRotation*=Quaternion.Euler(-20*action,63*sign*action,14*sign*action);
            }
        }
    }
}
