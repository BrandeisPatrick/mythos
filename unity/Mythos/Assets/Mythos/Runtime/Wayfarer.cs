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
                    uv.Add(new Vector2(.5f-src[k].x/.388f,.5f+(src[k].y-1.494f)/.388f));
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
                new Color32(27,40,67,255),new Color32(112,50,35,255),new Color32(54,32,62,255),
                new Color32(33,64,61,255),new Color32(93,77,52,255)
            }[index%5]);
            renderer.sharedMaterial=material;
            return new Actor(root,bones,index);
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
            float phase,blend;
            readonly float offset;
            public Actor(Transform root,Transform[] rig,int index)
            {
                Root=root; bones=rig; offset=index*1.91f;
                Root.localScale=Vector3.one*(index==0?1:.89f+index*.012f);
            }

            // Drive the stride by ground distance, so stopping at an obstacle stops the legs.
            public void Pose(float distance,float dt,bool portrait=false)
            {
                float time=Time.time+offset;
                float breath=Mathf.Sin(time*2.7f);
                float wind=Mathf.Sin(time*3.5f);
                float blink=Mathf.Clamp01(1-Mathf.Abs(Mathf.Repeat(time+.83f,4.69f)-2.35f)*11);
                bones[19].localScale=new Vector3(1,1-blink*.92f,1);
                blend=Mathf.MoveTowards(blend,distance>.0001f?1:0,dt*9);
                phase+=distance*2.64f;
                float sway=Mathf.Sin(phase)*blend;
                float rise=Mathf.Abs(Mathf.Cos(phase))*blend;
                bones[0].localPosition=new Vector3(.027f*sway,1.267f+.06f*rise+.009f*breath,0);
                bones[0].localRotation=Quaternion.Euler(0,8*sway,2.8f*sway+(portrait?2:0));
                bones[1].localRotation=Quaternion.Euler(-7*blend-1.5f*breath,-17*sway+(portrait?6:0),1.2f*breath-(portrait?4:0));
                bones[2].localRotation=Quaternion.Euler(1.8f*breath+7*blend,(portrait?-22:0)+3*Mathf.Sin(.96f*time)+6*sway,1.8f*wind);
                for(int k=0;k<2;k++)
                {
                    int i=3+6*k;
                    float sign=k==0?-1:1;
                    float foot=sway*sign;
                    float lift=Mathf.Max(0,Mathf.Cos(phase)*sign)*blend;
                    float knee=5+49*lift;
                    float thigh=34*foot+.44f*knee+(portrait?sign*10:0);
                    bones[i].localRotation=Quaternion.Euler(thigh,0,sign*(portrait?7:3));
                    bones[i+1].localRotation=Quaternion.Euler(-knee,0,0);
                    bones[i+2].localRotation=Quaternion.Euler(knee-thigh-12*lift,portrait?-sign*14:0,0);
                    bool relaxed=portrait && k==0;
                    bones[i+3].localRotation=Quaternion.Euler(-28*foot-(relaxed?24:7),0,sign*((relaxed?21:7)+1.4f*breath));
                    bones[i+4].localRotation=Quaternion.Euler((relaxed?46:10)+16*blend-8*foot,0,relaxed?43:0);
                    bones[i+5].localRotation=Quaternion.Euler(3*wind,0,sign*2);
                    bones[15+k].localRotation=Quaternion.Euler(-5-17*blend+8*foot+2*wind,0,sign*4);
                }
                bones[17].localRotation=Quaternion.Euler(-5-21*blend+3*wind,4*breath,3*sway);
                bones[18].localRotation=Quaternion.Euler(-8-10*blend+6*wind,6*breath,5*wind);
            }
        }
    }
}
