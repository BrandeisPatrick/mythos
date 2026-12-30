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
        // Walk to the entrance. A landmark's centre is usually inside the
        // building, and its nearest open cell can be behind an awning.
        static readonly Vector3[] Viewpoints = {
            new(.25f,0,-20), new(17,0,-14), new(15.5f,0,1.75f), new(4.5f,0,12.75f),
            new(-10.5f,0,11.5f), new(-18.25f,0,1.25f), new(-14.75f,0,-11.75f),
            new(6,0,-36.25f), new(29.75f,0,-19.75f), new(29.75f,0,14.25f),
            new(9.25f,0,29.75f), new(-20.25f,0,26.5f), new(-28,0,14.25f), new(-24,0,-28.75f)
        };
        public Vector3 Entrance(int index) => Viewpoints[index];
        public readonly Vector4[] Spindles = new Vector4[4];
        public static readonly string[] Names = { "Cinder Steps","Lantern Shrine","Amber Gorge","Frostwatch","Mill Vale","Signal Bluffs","Standing Stones" };
        float[] elevation;
        byte[] sight;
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
            sight=r.ReadBytes(elevation.Length);
            if(sight.Length!=elevation.Length)throw new InvalidDataException("Incomplete island sight lines");
        }

        internal static Mesh ReadTile(BinaryReader r)
        {
            int total=r.ReadInt32()*3;
            var v=new Vector3[total];
            var colors=new Color32[total];
            var faces=new int[total];
            bool tram=false;
            for(int i=0;i<total;i+=3)
            {
                for(int j=0;j<3;j++)
                {
                    float x=r.ReadSingle(),z=r.ReadSingle(),y=r.ReadSingle();
                    v[i+j]=new Vector3(x,y,z);
                    faces[i+j]=i+2-j;
                }
                var color=new Color32(r.ReadByte(),r.ReadByte(),r.ReadByte(),r.ReadByte());
                tram|=color.a==206 || color.a==207;
                colors[i]=colors[i+1]=colors[i+2]=color;
            }
            var tile=new Mesh { indexFormat=total>65535 ? UnityEngine.Rendering.IndexFormat.UInt32 :
                UnityEngine.Rendering.IndexFormat.UInt16, vertices=v, colors32=colors, triangles=faces };
            tile.RecalculateNormals(); tile.RecalculateBounds();
            var bounds=tile.bounds;
            if(tram)bounds.Encapsulate(bounds.max+Vector3.right*IslandView.TramTravel);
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

        // Parallel rays in the Blender scene give a camera pitch at each path
        // sample. Blend between cells while crossing a roof or a slope.
        public float ClearAngle(Vector3 p)
        {
            float x=Mathf.Clamp(p.x*4+width/2,0,width-1.001f);
            float y=Mathf.Clamp(p.z*4+width/2,0,width-1.001f);
            int k=(int)y*width+(int)x;
            float a=Mathf.Lerp(sight[k],sight[k+1],x-(int)x);
            float b=Mathf.Lerp(sight[k+width],sight[k+width+1],x-(int)x);
            return Mathf.Max(25,Mathf.Lerp(a,b,y-(int)y));
        }

        // The navigation grid includes a safety gap above the ground. Take
        // most of it out of the pose on level ground, preserving toe clearance
        // at a riser, on steep banks and on the basalt scree at Ember Peak.
        public float SoleDrop(Vector3 at)
        {
            float crest=at.y;
            const float reach=.082f;
            crest=Mathf.Max(crest,Ground(at+Vector3.right*reach).y);
            crest=Mathf.Max(crest,Ground(at+Vector3.left*reach).y);
            crest=Mathf.Max(crest,Ground(at+Vector3.forward*reach).y);
            crest=Mathf.Max(crest,Ground(at+Vector3.back*reach).y);
            float rise=crest-at.y;
            at.y=0;
            float ground=Mathf.SmoothStep(0,1,Mathf.InverseLerp(4.19f,5.02f,(at-Centers[0]).magnitude));
            float drop=Mathf.Max(0,.059f-rise)*ground;
            // The station disc and its two raised side rails sit above the pavement.
            var from=at-IslandView.Street;
            if(Mathf.Abs(from.x)>2.2f || Mathf.Abs(from.z)>1.45f)return drop;
            float disc=Mathf.SmoothStep(0,1,Mathf.InverseLerp(1.01f,1.31f,from.magnitude));
            float rail=Mathf.Max(Mathf.Abs(Mathf.Abs(from.x)-1.58f)-.23f,Mathf.Abs(from.z)-.86f);
            float lift=Mathf.Lerp(.021f,.059f,Mathf.SmoothStep(0,1,Mathf.InverseLerp(.06f,.28f,rail)));
            return Mathf.Min(drop*disc,lift);
        }

        // A nearby rival should let the traveler pass without stepping into a
        // building or moving behind them in the follow camera.
        public Vector3 StepAside(Vector3 player,Vector3 here,int side)
        {
            Vector3 best=here;
            float score=float.PositiveInfinity;
            for(int i=0;i<16;i++)
            {
                float a=i*Mathf.PI/8;
                var direction=new Vector3(side*Mathf.Cos(a),0,Mathf.Sin(a));
                int cell=Index(player+direction*.99f);
                if(!walkable[cell])continue;
                var goal=Position(cell);
                var gap=goal-player;
                if(gap.sqrMagnitude<.77f*.77f || gap.sqrMagnitude>1.48f*1.48f)continue;
                var step=Vector3.MoveTowards(here,goal,.17f);
                if(!Open(step) || !Open(Vector3.Lerp(here,goal,.5f)))continue;
                bool blocked=false;
                for(int j=1;j<10;j++)
                {
                    var test=Vector3.Lerp(here,goal,j*.1f);
                    if(!Open(test) || (test-player).sqrMagnitude<Mathf.Min(.39f,(here-player).sqrMagnitude))
                    {blocked=true;break;}
                }
                if(blocked)continue;
                float weight=(goal-here).sqrMagnitude+.93f*Mathf.Abs(direction.z)+.3f*Mathf.Abs(Ground(goal).y-Ground(player).y);
                weight+=Mathf.SmoothStep(0,4,Mathf.InverseLerp(35,71,sight[cell]));
                if(weight>=score)continue;
                score=weight;
                best=goal;
            }
            return best;
        }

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

        // Take the straight street first on routes of equal length. Leading with
        // diagonals used to send southbound players on a detour behind the towers.
        static readonly (int x,int y)[] Steps = {
            (0,-1),(-1,0),(1,0),(0,1),(-1,-1),(1,-1),(-1,1),(1,1)
        };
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
                foreach(var (x,y) in Steps)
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
