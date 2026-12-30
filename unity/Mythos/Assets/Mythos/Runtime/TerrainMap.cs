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
        readonly Queue<(int cell,int steps)> open = new();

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
            var peak=at-Centers[0];
            float ground=Mathf.SmoothStep(0,1,Mathf.InverseLerp(4.19f,5.02f,peak.magnitude));
            // The dressed basalt under the shrine is level, unlike the surrounding scree.
            if(Mathf.Abs(peak.x)<1.52f && Mathf.Abs(peak.z+4)<.42f)ground=1;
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

        bool CanStep(int n,int to,int x,int y) =>
            to>=0 && to<walkable.Length && walkable[to] &&
            (x==0 || y==0 || walkable[n+x] && walkable[n+y*width]);

        // Race the tide by distance, including the extra length of diagonals.
        // Search toward the circle itself. Its nearest point may be underwater.
        float[] costToShore;
        public bool ToSafety(Vector3 start,float radius,Stack<Vector3> path)
        {
            int origin=Index(Nearest(start));
            float bound=radius-.45f; // Arrive inside even with the walker's stopping distance.
            costToShore??=new float[walkable.Length];
            Array.Fill(costToShore,float.PositiveInfinity);
            costToShore[origin]=0;
            var pending=new SortedSet<(float estimate,int cell)> { (0,origin) };
            while(pending.Count>0)
            {
                var next=pending.Min;
                pending.Remove(next);
                int n=next.cell;
                if(Position(n).sqrMagnitude<=bound*bound)
                {
                    path.Clear();
                    TracePath(origin,n,path);
                    return path.Count>0;
                }
                foreach(var (x,y) in Steps)
                {
                    int to=n+y*width+x;
                    if(!CanStep(n,to,x,y))continue;
                    float length=costToShore[n]+(x==0 || y==0?.25f:.3535534f);
                    if(length>=costToShore[to])continue;
                    float remaining=Mathf.Max(0,Position(to).magnitude-bound);
                    if(!float.IsPositiveInfinity(costToShore[to]))
                        pending.Remove((costToShore[to]+remaining,to));
                    before[to]=n;
                    costToShore[to]=length;
                    pending.Add((length+remaining,to));
                }
            }
            return false;
        }

        public void Route(Vector3 start,Vector3 target,Stack<Vector3> path,bool meeting=false)
        {
            path.Clear();
            open.Clear();
            int end=Index(Nearest(target)),origin=Index(Nearest(start));
            int goal=meeting?origin:end;
            float best=float.MaxValue;
            Array.Fill(before,-1);
            open.Enqueue((origin,0)); before[origin]=origin;
            while(open.Count>0 && (meeting || before[goal]<0))
            {
                var (n,steps)=open.Dequeue();
                // Around a stall, the nearest clear cell in a straight line can
                // be a long lap around the player. Allow a short greeting only.
                if(meeting && steps>=9)break;
                foreach(var (x,y) in Steps)
                {
                    int to=n+y*width+x;
                    if(!CanStep(n,to,x,y) || before[to]>=0)continue;
                    if(meeting)
                    {
                        var spot=Position(to);
                        var gap=spot-target;
                        float rise=Mathf.Abs(elevation[to]-elevation[end]);
                        // Search only the walkable area around this player.
                        // Don't cross their feet or step out of challenge range.
                        if(gap.sqrMagnitude<.68f*.68f || gap.sqrMagnitude+rise*rise>2.26f*2.26f)continue;
                        if(Mathf.Abs(gap.x)>.48f && gap.sqrMagnitude>.84f*.84f && sight[to]<=54)
                        {
                            // Keep the greeter on the approaching side when possible.
                            // Prefer space for both shoulders and a level eyeline.
                            float crossing=(start.x-target.x)*gap.x<0?1:0;
                            float edges=Mathf.Max(sight[to-1],sight[to+1]);
                            float cost=crossing+.13f*steps+Mathf.Abs(gap.z)+rise+
                                Mathf.Abs(Mathf.Abs(gap.x)-1.26f)+.063f*Mathf.Max(0,sight[to]-30)+.018f*Mathf.Max(0,edges-40);
                            if(cost<best){best=cost;goal=to;}
                        }
                    }
                    before[to]=n;
                    open.Enqueue((to,steps+1));
                }
            }
            if(before[goal]<0)return;
            TracePath(origin,goal,path);
        }

        void TracePath(int origin,int goal,Stack<Vector3> path)
        {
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
