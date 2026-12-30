using UnityEngine;
using System.Collections.Generic;
using Mythos.Rules;

namespace Mythos
{
    // Tiles share a material. Unity can cull distant areas as the camera follows the player.
    sealed class IslandView : MonoBehaviour
    {
        sealed class Shape
        {
            readonly List<Vector3> v = new();
            readonly List<Color> ink = new();
            readonly List<int> indices = new();

            public void Face(Vector3 a,Vector3 b,Vector3 c, Color col)
            {
                int n=v.Count;
                indices.Add(n);indices.Add(n+1);indices.Add(n+2);
                v.Add(a);v.Add(b);v.Add(c);
                ink.Add(col);ink.Add(col);ink.Add(col);
            }

            public void Spire(Vector3 p,float bottom,float top,float height,Color col,int sides=8,float angle=0)
            {
                var q=p+Vector3.up*height;
                for(int i=0;i<sides;i++)
                {
                    var a=Dir(angle+i*2*Mathf.PI/sides);
                    var b=Dir(angle+(i+1)*2*Mathf.PI/sides);
                    Face(p+bottom*a,q+top*a,p+bottom*b,col);
                    if(top<=0) continue;
                    Face(q+top*a,q+top*b,p+bottom*b,col);
                    Face(q,q+top*b,q+top*a,col);
                }
            }

            public Mesh Finish()
            {
                var mesh=new Mesh { indexFormat=UnityEngine.Rendering.IndexFormat.UInt32 };
                mesh.SetVertices(v); mesh.SetColors(ink); mesh.SetTriangles(indices,0);
                mesh.RecalculateNormals(); mesh.RecalculateBounds();
                return mesh;
            }
        }

        readonly List<Mesh> meshes=new();
        Material mat;
        Texture2D sunlight;
        readonly Vector4[] walkers=new Vector4[8];
        static Vector3 Dir(float angle) => new Vector3(Mathf.Cos(angle),0,Mathf.Sin(angle));
        static Color C(string html)
        {
            ColorUtility.TryParseHtmlString("#"+html.TrimStart('#'),out var c);
            c.a=.75f;
            return c;
        }
        public TerrainMap Terrain;
        public float Loaded { get; private set; }
        public bool Ready => Loaded>=1;
        public Vector3 Land(int i) => Terrain.Centers[i];
        public readonly Stack<Vector3> Path = new();
        public Transform[] Heroes;
        Wayfarer characters;
        Wayfarer.Actor[] actors;
        Wayfarer.Actor greeter;
        public bool Introduction, Close;
        Transform pointer;
        readonly List<string> roster = new();
        readonly Dictionary<string, Stack<Vector3>> routes = new();
        public Camera Eye;
        float height,mapBlend,nearBlend;
        public bool Overview;

        Transform Place(Shape geo,string title,Transform parent)
        {
            var o=new GameObject(title);
            o.transform.SetParent(parent,false);
            var mesh=geo.Finish();
            meshes.Add(mesh);
            o.AddComponent<MeshFilter>().sharedMesh=mesh;
            o.AddComponent<MeshRenderer>().sharedMaterial=mat;
            return o.transform;
        }

        void OnDestroy()
        {
            foreach(var m in meshes) Destroy(m);
            if(Terrain!=null) foreach(var tile in Terrain.Tiles) Destroy(tile);
            characters?.Dispose();
            if(mat)Destroy(mat);
            if(sunlight) Destroy(sunlight);
        }

        public System.Collections.IEnumerator Draw(Campaign game,Camera eye,Art art)
        {
            Eye=eye;
            yield return null;
            mat=new Material(Resources.Load<Shader>("Island"));
            sunlight=new Texture2D(2,2,TextureFormat.RGBA32,true,true);
            sunlight.LoadImage(Resources.Load<TextAsset>("ShoreLight").bytes,true);
            sunlight.wrapMode=TextureWrapMode.Clamp;
            mat.SetTexture("_ShoreLight",sunlight);
            Loaded=.1f;
            yield return null;
            Terrain=new TerrainMap();
            foreach(float share in Terrain.Load())
            {
                Loaded=.1f+.78f*share;
                yield return null;
            }
            mat.SetVectorArray("_Spindles",Terrain.Spindles);
            foreach(var tile in Terrain.Tiles)
            {
                var patch=new GameObject("Land");
                patch.transform.SetParent(transform,false);
                patch.AddComponent<MeshFilter>().sharedMesh=tile;
                patch.AddComponent<MeshRenderer>().sharedMaterial=mat;
            }
            var sea=new Shape();
            var water=C("2486b4");water.a=0;
            sea.Spire(Vector3.down*1.29f,196,196,1,water,40);
            Place(sea,"Sea",transform);
            Eye.orthographic=true;
            roster.Add(game.Player);
            roster.AddRange(game.Rivals);
            Heroes=new Transform[game.Rivals.Count+1];
            Loaded=.92f;
            yield return null;
            characters=new Wayfarer();
            actors=new Wayfarer.Actor[Heroes.Length];
            for(int i=0;i<Heroes.Length;i++)
            {
                var deck=i==0?game.Player:game.Rivals[i-1];
                var coat=C(Book.Data.Map("decks").Map(deck).Text("color"));
                var badge=art.Get("crest_"+deck.ToLowerInvariant());
                actors[i]=characters.Spawn(transform,coat,badge,i);
                Heroes[i]=actors[i].Root;
                if(i>0) Heroes[i].rotation=Quaternion.LookRotation(Land(i-1));
                if(i==0) greeter=characters.Spawn(transform,coat,badge,0);
                Heroes[i].position=Terrain.Ground(Terrain.Nearest(i==0?new Vector3(game.X,0,game.Z):
                    Land(i-1).normalized*game.CampDistance(i-1)));
            }
            var marker=new Shape();
            marker.Spire(Vector3.zero,0,.24f,.43f,new Color32(255,230,162,255),4);
            marker.Spire(Vector3.up*.43f,.24f,0,.14f,new Color32(255,246,206,255),4);
            pointer=Place(marker,"Player",transform);
            PlanRoutes(game);
            height=12;
            Follow(game,0);
            Loaded=1;
        }

        public void PlanRoutes(Campaign game)
        {
            // Compact the three parallel arrays before the HUD sees the new day's roster.
            int count=1;
            for(int i=1;i<Heroes.Length;i++)
            {
                if (!game.Rivals.Contains(roster[i])) { Destroy(Heroes[i].gameObject); continue; }
                Heroes[count]=Heroes[i]; actors[count]=actors[i];
                count++;
            }
            System.Array.Resize(ref Heroes,count);
            System.Array.Resize(ref actors,count);
            roster.RemoveRange(1,roster.Count-1);
            roster.AddRange(game.Rivals);
            routes.Clear();
            for(int i=1;i<count;i++)
            {
                var path=routes[roster[i]]=new Stack<Vector3>();
                var camp=Land(i-1).normalized*game.CampDistance(i-1);
                Terrain.Route(Heroes[i].position,camp,path);
            }
        }

        public void Patrol(int i,Campaign game)
        {
            var path=routes[roster[i]];
            var position=Heroes[i].position;
            position.y=0;
            while(path.Count>0 && (position-path.Peek()).sqrMagnitude<.014f) path.Pop();
            var camp=Land(i-1).normalized*game.CampDistance(i-1);
            var target=camp+new Vector3(Mathf.Sin(Time.time*.7f+i),0,Mathf.Cos(Time.time*.7f+i))*1.05f;
            var player=Heroes[0].position;
            player.y=0;
            var apart=position-player;
            if(apart.sqrMagnitude<1.4f*1.4f)
            {
                // Make room for a player's final step into an encounter.
                var yieldTo=player+(apart.sqrMagnitude>.001f?apart.normalized:Dir(i))*1.48f;
                if(!Terrain.Open(yieldTo))yieldTo=Terrain.Nearest(yieldTo);
                Move(i,yieldTo,4.7f);
                return;
            }
            if (apart.sqrMagnitude<2.56f && Vector3.Dot(target-position,player-position)>0)
            {
                Move(i,position,0);
                return;
            }
            Move(i,path.Count>0?path.Peek():target,path.Count>0?1.65f:.8f);
        }

        public void Move(int i,Vector3 target,float speed)
        {
            var t=Heroes[i];
            var start=t.position;
            start.y=0;
            var delta=target-start;
            float distance=0;
            if(delta.sqrMagnitude>.005f)
            {
                t.rotation=Quaternion.Slerp(t.rotation,Quaternion.LookRotation(-delta),Time.deltaTime*14);
                var next=Vector3.MoveTowards(start,target,speed*Time.deltaTime);
                if(Terrain.Open(next))
                {
                    t.position=Terrain.Ground(next);
                    distance=(next-start).magnitude;
                }
            }
            actors[i].Pose(distance,Time.deltaTime);
        }

        public void Follow(Campaign game,float dt)
        {
            pointer.position=Heroes[0].position+Vector3.up*(3.04f+.083f*Mathf.Sin(Time.time*3));
            float ease=dt==0?1:1-Mathf.Exp(-7.8f*dt);
            mapBlend=Mathf.Lerp(mapBlend,Overview?1:0,ease);
            nearBlend=Mathf.Lerp(nearBlend,Close?1:0,ease);
            pointer.localScale=Vector3.one*Mathf.Lerp(1.22f,3.7f,mapBlend);
            mat.SetVector("_Player",Heroes[0].position);
            for(int i=0;i<walkers.Length;i++)
            {
                var p=i<Heroes.Length?Heroes[i].position:new Vector3(100,0,100);
                walkers[i]=new Vector4(p.x,p.z,p.y,0);
            }
            mat.SetVectorArray("_Walkers",walkers);
            mat.SetFloat("_SafeRadius",game.Radius);
            mat.SetFloat("_Evening",Mathf.SmoothStep(0,1,1-Mathf.Clamp01(game.TimeLeft/34)));
            mat.SetFloat("_NextRadius",game.Tomorrow<game.Safe ? game.Tomorrow : -1);
            float pitch=Mathf.Lerp(Mathf.Lerp(46,28,nearBlend),53,mapBlend);
            Eye.transform.rotation=Quaternion.Euler(pitch,0,0);
            float size=Overview?Mathf.Max(41.5f,51/Eye.aspect):Close?3.94f:Mathf.Max(7.85f,10/Eye.aspect);
            height=Mathf.Lerp(height,size,ease);
            Eye.orthographicSize=height;
            var close=Heroes[0].position+Vector3.up*Mathf.Lerp(.42f,1.06f,nearBlend);
            var focus=Vector3.Lerp(close,Vector3.back*1.8f,mapBlend);
            Eye.transform.position=focus-Eye.transform.forward*90;
            mat.SetFloat("_Intro",Introduction?1:0);
            mat.SetFloat("_Follow",1-mapBlend);
            greeter.Root.gameObject.SetActive(Introduction);
            pointer.gameObject.SetActive(!Introduction);
            if(Introduction)
            {
                greeter.Root.position=Eye.ViewportToWorldPoint(new Vector3(.722f,.089f,19));
                greeter.Root.rotation=Eye.transform.rotation*Quaternion.Euler(4,24,0);
                greeter.Root.localScale=Vector3.one*(height*.596f);
                greeter.Pose(0,dt,true);
            }
            for(int i=0;i<Heroes.Length;i++)
                Heroes[i].gameObject.SetActive(!Introduction);
        }
    }
}
