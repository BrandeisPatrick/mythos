using System;
using System.IO;
using System.IO.Compression;
using System.Collections.Generic;
using UnityEngine;

namespace Mythos
{
    // The Blender scene and this collision grid are exported together by blender/island.py.
    sealed class TerrainMap
    {
        public readonly List<Mesh> Tiles=new();
        public readonly Vector3[] Centers = new Vector3[7];
        public readonly Vector3[] Outposts = new Vector3[7];
        public readonly Vector4[] Spindles = new Vector4[4];
        public static readonly string[] Names = { "Cinder Steps","Lantern Shrine","Amber Gorge","Frostwatch","Mill Vale","Signal Bluffs","Standing Stones" };
        float[] elevation;
        bool[] walkable;
        int width;
        int[] before;
        readonly Queue<int> open = new();

        public IEnumerable<float> Load()
        {
            var data=Resources.Load<TextAsset>("LastShore");
            using var zipped=new GZipStream(new MemoryStream(data.bytes),CompressionMode.Decompress);
            using var r=new BinaryReader(new BufferedStream(zipped,65536));
            int count=r.ReadInt32();
            // Keep the WebGL main thread available while inflating and uploading the island.
            var slice=Time.realtimeSinceStartupAsDouble;
            for(int i=0;i<count;i++)
            {
                Tiles.Add(ReadTile(r));
                if(Time.realtimeSinceStartupAsDouble-slice<.010 && i+1<count)continue;
                yield return (i+1f)/count;
                slice=Time.realtimeSinceStartupAsDouble;
            }
            foreach(var sites in new[] { Centers,Outposts })
                for(int i=0;i<sites.Length;i++)sites[i]=new Vector3(r.ReadSingle(),0,r.ReadSingle());
            for(int i=0;i<Spindles.Length;i++)
            {
                float x=r.ReadSingle(),z=r.ReadSingle(),y=r.ReadSingle();
                Spindles[i]=new Vector4(x,y,z,i==0?.28f:.53f+i*.036f);
            }
            width=r.ReadInt32();
            elevation=new float[width*width];
            walkable=new bool[elevation.Length];
            before=new int[elevation.Length];
            for(int i=0;i<elevation.Length;i++){elevation[i]=r.ReadSingle();walkable[i]=r.ReadBoolean();}
        }

        static Mesh ReadTile(BinaryReader r)
        {
            int total=r.ReadInt32()*3;
            var v=new Vector3[total];
            var colors=new Color32[total];
            var faces=new int[total];
            for(int i=0;i<total;i+=3)
            {
                for(int j=0;j<3;j++)
                {
                    float x=r.ReadSingle(),z=r.ReadSingle(),y=r.ReadSingle();
                    v[i+j]=new Vector3(x,y,z);
                    faces[i+j]=i+2-j;
                }
                var color=new Color32(r.ReadByte(),r.ReadByte(),r.ReadByte(),r.ReadByte());
                colors[i]=colors[i+1]=colors[i+2]=color;
            }
            var tile=new Mesh { indexFormat=total>65535 ? UnityEngine.Rendering.IndexFormat.UInt32 :
                UnityEngine.Rendering.IndexFormat.UInt16, vertices=v, colors32=colors, triangles=faces };
            tile.RecalculateNormals(); tile.RecalculateBounds();
            var bounds=tile.bounds;
            bounds.Expand(6);
            tile.bounds=bounds;
            tile.UploadMeshData(true);
            return tile;
        }

        int Index(Vector3 p) => Mathf.Clamp(Mathf.RoundToInt(p.x*4)+width/2,0,width-1)
                        +width*Mathf.Clamp(Mathf.RoundToInt(p.z*4)+width/2,0,width-1);
        Vector3 Position(int i) => new Vector3((i%width-width/2)*.25f,0,(i/width-width/2)*.25f);
        public Vector3 Ground(Vector3 p)
        {
            float x=Mathf.Clamp(p.x*4+width/2,0,width-1.001f);
            float y=Mathf.Clamp(p.z*4+width/2,0,width-1.001f);
            int k=(int)y*width+(int)x;
            float a=Mathf.Lerp(elevation[k],elevation[k+1],x-(int)x);
            float b=Mathf.Lerp(elevation[k+width],elevation[k+width+1],x-(int)x);
            return new Vector3(p.x,Mathf.Lerp(a,b,y-(int)y)+.075f,p.z);
        }
        public bool Open(Vector3 p) => walkable[Index(p)];

        public Vector3 TapPoint(Ray ray)
        {
            // Trace the actual height grid, including the bridge decks and ridges.
            var distance=(10-ray.origin.y)/ray.direction.y;
            var start=ray.GetPoint(distance);
            for (int i=0;i<200;i++)
            {
                var point=start+ray.direction*(i*.125f);
                if (point.y<=Ground(point).y) return point;
            }
            return start;
        }
        public Vector3 Nearest(Vector3 p)
        {
            int i=Index(p);
            if(walkable[i])return Position(i);
            float best=float.MaxValue;
            int at=0;
            for(int n=0;n<walkable.Length;n++)
            {
                if(!walkable[n])continue;
                var distance=(p-Position(n)).sqrMagnitude;
                if(distance<best){best=distance;at=n;}
            }
            return Position(at);
        }

        public int Region(Vector3 p)
        {
            p.y=0;
            int best=0;
            float square=float.MaxValue;
            for(int i=0;i<Outposts.Length;i++)
            {
                float d=(p-Outposts[i]).sqrMagnitude;
                if(d<square) { square=d; best=i; }
            }
            if(square<35)return best+Centers.Length;
            best=0;
            for(int i=1;i<Centers.Length;i++)
                if((Centers[i]-p).sqrMagnitude<(Centers[best]-p).sqrMagnitude)best=i;
            return best;
        }

        public void Route(Vector3 start,Vector3 target,Stack<Vector3> path)
        {
            path.Clear();
            open.Clear();
            int goal=Index(Nearest(target)),origin=Index(Nearest(start));
            Array.Fill(before,-1);
            open.Enqueue(origin); before[origin]=origin;
            while(open.Count>0 && before[goal]<0)
            {
                var n=open.Dequeue();
                for(int y=-1;y<=1;y++) for(int x=-1;x<=1;x++)
                {
                    int to=n+y*width+x;
                    if(to<0 || to>=before.Length || before[to]>=0 || !walkable[to])continue;
                    if(x!=0 && y!=0 && (!walkable[n+x] || !walkable[n+y*width]))continue;
                    before[to]=n;
                    open.Enqueue(to);
                }
            }
            if(before[goal]<0)return;
            int last=0;
            for(int i=goal;i!=origin;i=before[i])
            {
                int step=i-before[i];
                if(step!=last)path.Push(Position(i));
                last=step;
            }
        }
    }
}
