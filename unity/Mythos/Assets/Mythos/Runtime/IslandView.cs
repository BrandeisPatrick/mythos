using UnityEngine;
using System.Collections.Generic;
using Mythos.Rules;

namespace Mythos
{
    // Tiles share a material. Unity can cull distant areas as the camera follows the player.
    sealed partial class IslandView : MonoBehaviour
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
        readonly Vector4[] walkers=new Vector4[10];
        static Vector3 Dir(float angle) => new Vector3(Mathf.Cos(angle),0,Mathf.Sin(angle));
        static Color C(string html)
        {
            ColorUtility.TryParseHtmlString("#"+html.TrimStart('#'),out var c);
            c.a=.75f;
            return c;
        }
        public TerrainMap Terrain;
        // One island unit is 2.25 m. The rig spans 2.768 units from sole to hair.
        public const float WalkerHeight=.78f, WalkerScale=WalkerHeight/2.768f;
        public const float Jog=2.15f;
        internal const float TramTravel=7.35f;
        internal static float TramX(float time)
        {
            // Dwell at the shops, glide out to the river stop, then return.
            float t=Mathf.Repeat(time,26f);
            return TramTravel*(Mathf.SmoothStep(0,1,(t-7)/7)-Mathf.SmoothStep(0,1,(t-19)/7));
        }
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
        readonly HashSet<int> greeted=new();
        public Camera Eye;
        float height,mapBlend,nearBlend,crownBlend,clearAngle,tiltRate,stillTime;
        Vector3 partnerOffset;
        internal int Partner=-1;
#if DEVELOPMENT_BUILD || UNITY_EDITOR
        internal Wayfarer.Actor StudioActor => actors[0];
        internal void PoseTram(float t) => mat.SetFloat("_Tram",TramX(t));
#endif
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
            if(stone)Destroy(stone);
            if(townCloth)Destroy(townCloth);
            if(sunlight) Destroy(sunlight);
        }

        public System.Collections.IEnumerator Draw(Campaign game,Camera eye,Art art)
        {
            Eye=eye;
            yield return null;
            mat=new Material(Resources.Load<Shader>("Island"));
            mat.SetFloat("_FigureScale",WalkerScale);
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
                Heroes[i].localScale*=WalkerScale;
                if(i>0) Heroes[i].rotation=Quaternion.LookRotation(Land(i-1));
                if(i==0) greeter=characters.Spawn(transform,coat,badge,0);
                var at=i==0?new Vector3(game.X,0,game.Z):Land(i-1).normalized*game.CampDistance(i-1);
                // Rounding a valid save to the nearest cell can move the player
                // beyond the last step of the station and lose the invitation.
                Heroes[i].position=Terrain.Ground(i==0 && Terrain.Open(at)?at:Terrain.Nearest(at));
                actors[i].Pose(0,0,soleDrop:Terrain.SoleDrop(Heroes[i].position)/Heroes[i].localScale.y);
            }
            var marker=new Shape();
            marker.Spire(Vector3.zero,0,.24f,.43f,new Color32(255,230,162,255),4);
            marker.Spire(Vector3.up*.43f,.24f,0,.14f,new Color32(255,246,206,255),4);
            pointer=Place(marker,"Player",transform);
            LayStation();
            MakeTownsfolk();
            foreach(int index in LoadFinds())
            {
                Loaded=.94f+index*.008f;
                if(index%3==2)yield return null;
            }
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
            greeted.Clear();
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
            float reached=greeted.Contains(i)?.0051f:.014f;
            while(path.Count>0 && (position-path.Peek()).sqrMagnitude<reached)path.Pop();
            var camp=Land(i-1).normalized*game.CampDistance(i-1);
            var target=camp+new Vector3(Mathf.Sin(Time.time*.7f+i),0,Mathf.Cos(Time.time*.7f+i))*1.05f;
            var player=Heroes[0].position;
            player.y=0;
            var apart=position-player;
            // A straight step cannot clear the back of a building. Plan once
            // when the two meet, then walk out from under the eaves.
            if(i==Partner && stillTime>.19f && apart.sqrMagnitude<2.36f*2.36f)
            {
                if(greeted.Add(i))
                {
                    path.Clear();
                    if(Terrain.ClearAngle(position)>54)
                        Terrain.Route(position,player,path,meeting:true);
                }
                if(path.Count>0)
                {
                    Move(i,path.Peek(),2.05f);
                    return;
                }
                if(apart.sqrMagnitude<.76f*.76f)
                {
                    var clear=Terrain.StepAside(player,position,apart.x>0?1:-1);
                    if((clear-position).sqrMagnitude>.012f)
                    {
                        Move(i,clear,1.55f);
                        return;
                    }
                }
                Move(i,position,0);
                if(apart.sqrMagnitude>.05f)
                    Heroes[i].rotation=Quaternion.Slerp(Heroes[i].rotation,Quaternion.LookRotation(apart),Time.deltaTime*5);
                return;
            }
            if(greeted.Remove(i))Terrain.Route(position,camp,path);
            if(apart.sqrMagnitude<.76f*.76f || Mathf.Abs(apart.x)<.43f && Mathf.Abs(apart.z)<.95f)
            {
                var yieldTo=Terrain.StepAside(player,position,apart.x>0?1:-1);
                Move(i,yieldTo,Jog);
                return;
            }
            if (apart.sqrMagnitude<.95f && Vector3.Dot(target-position,player-position)>0)
            {
                Move(i,position,0);
                return;
            }
            Move(i,path.Count>0?path.Peek():target,path.Count>0?1.28f:.74f);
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
            if(i==0 && distance>0)stillTime=0;
            actors[i].Pose(distance/t.localScale.y,Time.deltaTime,soleDrop:Terrain.SoleDrop(t.position)/t.localScale.y);
        }

        public void Follow(Campaign game,float dt)
        {
            pointer.position=Heroes[0].position+Vector3.up*(WalkerHeight+.094f+.026f*Mathf.Sin(Time.time*3));
            float ease=dt==0?1:1-Mathf.Exp(-7.8f*dt);
            mapBlend=Mathf.Lerp(mapBlend,Overview?1:0,ease);
            nearBlend=Mathf.Lerp(nearBlend,Close?1:0,ease);
            pointer.localScale=Vector3.one*Mathf.Lerp(Mathf.Lerp(.48f,.28f,nearBlend),3.7f,mapBlend);
            mat.SetVector("_Player",Heroes[0].position);
            MoveTownsfolk(dt);
            for(int i=0;i<walkers.Length;i++)
            {
                var p=i<Heroes.Length?Heroes[i].position:TownPosition(i-8);
                walkers[i]=new Vector4(p.x,p.z,p.y,0);
            }
            mat.SetVectorArray("_Walkers",walkers);
            mat.SetFloat("_SafeRadius",game.Radius);
            mat.SetFloat("_Evening",Mathf.SmoothStep(0,1,1-Mathf.Clamp01(game.TimeLeft/34)));
            mat.SetFloat("_NextRadius",game.Tomorrow<game.Safe ? game.Tomorrow : -1);
            var leader=Heroes[0].position;
            // Look down over the crystal from the north steps. Rotating only
            // the pitch keeps directions and taps aligned with the island.
            float north=Mathf.SmoothStep(0,1,Mathf.InverseLerp(.2f,1.55f,leader.z));
            float nearSteps=Mathf.SmoothStep(0,1,Mathf.InverseLerp(5.4f,2.35f,leader.z));
            float crossing=Mathf.SmoothStep(0,1,Mathf.InverseLerp(2.78f,.75f,Mathf.Abs(leader.x)));
            crownBlend=Mathf.Lerp(crownBlend,north*nearSteps*crossing,ease);
            bool meeting=Partner>0 && Partner<Heroes.Length && !Introduction;
            Vector3 companion=meeting?Heroes[Partner].position:leader;
            mat.SetVector("_Companion",new Vector4(companion.x,companion.y,companion.z,meeting?WalkerHeight:0));
            var fromStreet=leader-Street;
            float market=Mathf.SmoothStep(0,1,Mathf.InverseLerp(3.39f,2.18f,Mathf.Abs(fromStreet.z)))*
                Mathf.SmoothStep(0,1,Mathf.InverseLerp(6.38f,3.98f,Mathf.Abs(fromStreet.x)));
            float sight=Terrain.ClearAngle(leader);
            // Keep the shot on the traveler while an obscured rival approaches.
            if(meeting && routes[roster[Partner]].Count==0)
            {
                // A clear foot position can leave the coat behind a roof edge.
                float centre=Terrain.ClearAngle(companion);
                var margin=Vector3.right*.21f;
                float coat=Mathf.Max(Terrain.ClearAngle(companion-margin),Terrain.ClearAngle(companion+margin));
                sight=Mathf.Max(sight,Mathf.Max(centre,Mathf.Min(51,coat+Mathf.Clamp(coat-25,0,4))));
            }
            // The foreground stalls already yield in the close street view.
            sight=Mathf.Lerp(sight,25,market*nearBlend);
            // Hold a single pitch while walking. Looking over each tree on a
            // long route made the camera seesaw, especially near the docks.
            stillTime+=dt;
            if(dt==0){clearAngle=sight;tiltRate=0;}
            else
            {
                float desired=Mathf.Lerp(25,sight,Mathf.SmoothStep(0,1,Mathf.InverseLerp(.15f,.48f,stillTime)));
                clearAngle=Mathf.SmoothDamp(clearAngle,desired,ref tiltRate,.23f,67,dt);
            }
            float walkPitch=Mathf.Max(clearAngle,Mathf.Lerp(Mathf.Lerp(49,25,nearBlend),72,crownBlend));
            Eye.transform.rotation=Quaternion.Euler(Mathf.Lerp(walkPitch,53,mapBlend),0,0);
            partnerOffset=Vector3.Lerp(partnerOffset,(companion-leader)*.48f,ease);
            float room=Mathf.Abs(Vector3.Dot(partnerOffset,Eye.transform.up));
            float nearSize=Mathf.Max(1.39f+crownBlend*.72f,room+.94f);
            float size=Overview?Mathf.Max(41.5f,51/Eye.aspect):Close?nearSize:Mathf.Max(3.36f,4.48f/Eye.aspect);
            height=Mathf.Lerp(height,size,ease);
            Eye.orthographicSize=height;
            var close=leader+partnerOffset*nearBlend+Vector3.up*Mathf.Lerp(.14f,.25f,nearBlend);
            close+=Vector3.back*(crownBlend*Mathf.Lerp(.27f,.72f,nearBlend));
            var focus=Vector3.Lerp(close,Vector3.back*1.8f,mapBlend);
            Eye.transform.position=focus-Eye.transform.forward*90;
            ShowFind();
            mat.SetFloat("_Intro",Introduction?1:0);
            mat.SetFloat("_Follow",1-mapBlend);
            mat.SetVector("_Near",new Vector4(nearBlend*(1-crownBlend),market,WalkerHeight,0));
            mat.SetFloat("_Tram",TramX(Time.time));
            greeter.Root.gameObject.SetActive(Introduction);
            pointer.gameObject.SetActive(!Introduction && !Overview);
            if(Introduction)
            {
                greeter.Root.position=Eye.ViewportToWorldPoint(new Vector3(.722f,.089f,19));
                greeter.Root.rotation=Eye.transform.rotation*Quaternion.Euler(4,7,0);
                greeter.Root.localScale=Vector3.one*(height*.596f);
                greeter.Pose(0,dt,true);
            }
            for(int i=0;i<Heroes.Length;i++)
            {
                Heroes[i].gameObject.SetActive(!Introduction);
                actors[i].MarkBehindScenery(!Introduction && mapBlend<.45f && (i==0 || meeting && i==Partner));
            }
        }
    }
}
