using System.IO;
using System.IO.Compression;
using Mythos.Rules;
using UnityEngine;

namespace Mythos
{
    sealed partial class IslandView
    {
        // The two landmarks of a region share an engraving, cut from different stone.
        static readonly (string inland,string outpost,string metal,string enamel,float grain)[] Slabs={
            ("66545a","584a50","df9367","ff773f", .72f), // Ember Peak
            ("476860","547864","d9bd76","98df82",-.42f), // Wild Grove
            ("7b6954","805e48","e7b45e","5cd9c3", .08f), // Sun Ruins
            ("565d80","627a94","b9d5f3","79d8ff",-.83f), // Night Hollow
            ("725663","786255","edc07b","ff8f86", .36f), // Fairground
            ("484f70","525e75","c6b2e2","4edbde", .00f), // Neon City
            ("40647a","546c77","e7c58d","74dfe7",-.16f)  // Galehorn
        };
        Mesh platform;
        Material stone;
        Board table;
        int challenger;
        internal Transform Rival => Heroes[challenger];
        Vector3 camp;
        Quaternion direction;
        Vector3 leaderScale;
        readonly float[] calling=new float[2];
        float opening=1;
        Vector3 homeStep;

        // The landing on the south side of the Neon City arcade in blender/island.py.
        internal static readonly Vector3 Street=new(-16.25f,0,-.75f);
        internal static bool AtStation(Campaign game)
        {
            var pos=new Vector3(game.X,0,game.Z);
            return Street.sqrMagnitude<=game.Safe*game.Safe && (pos-Street).sqrMagnitude<1.14f*1.14f;
        }

        void LayStation()
        {
            var cut=new Shape();
            var navy=C("172740");
            var silver=C("bfdbe3");
            var gold=C("efc676");
            var teal=new Color32(50,212,217,225);
            Vector3 up=Vector3.up;
            cut.Spire(Vector3.zero,.983f,.951f,.013f,gold,48);
            cut.Spire(up*.013f,.951f,.912f,.006f,navy,48);
            cut.Spire(up*.019f,.824f,.811f,.004f,teal,48);
            cut.Spire(up*.023f,.785f,.781f,.004f,navy,48);
            void Bar(Vector3 center,Vector3 end,float width,Color tint)
            {
                var side=Vector3.Cross(end,up).normalized*width;
                cut.Face(center-end-side,center-end+side,center+end+side,tint);
                cut.Face(center+end+side,center+end-side,center-end-side,tint);
            }
            for(int s=-1;s<=1;s+=2)
            {
                var blade=Dir(s>0?.785398f:2.356194f);
                var guard=Vector3.Cross(blade,up);
                var origin=up*(.033f+.003f*s);
                Bar(origin+blade*.052f,blade*.45f,.058f,silver);
                cut.Face(origin+blade*.5f+guard*.058f,origin+blade*.67f,origin+blade*.5f-guard*.058f,silver);
                Bar(origin-blade*.529f,blade*.104f,.041f,gold);
                Bar(origin-blade*.397f,guard*.192f,.042f,gold);
                var edge=Vector3.right*s;
                Bar(edge*1.68f+up*.003f,Vector3.forward*.81f,.06f,navy);
                Bar(edge*1.68f+up*.009f,Vector3.forward*.75f,.026f,teal);
                for(int k=-1;k<=1;k+=2)
                    Bar(edge*1.56f+up*.01f+Vector3.forward*(.78f*k),edge*.162f,.038f,gold);
            }
            var marker=Place(cut,"Duel station",transform);
            marker.position=Terrain.Ground(Street)-up*.04f;
        }

        public void Stand(Campaign game,Board board,Transform mount)
        {
            HideFind();
            if(!platform)
            {
                var data=Resources.Load<TextAsset>("Encounter");
                using var stream=new GZipStream(new MemoryStream(data.bytes),CompressionMode.Decompress);
                using var r=new BinaryReader(new BufferedStream(stream));
                platform=TerrainMap.ReadTile(r);
                platform.name="Duel platform";
                meshes.Add(platform);
                stone=new Material(Resources.Load<Shader>("Encounter"));
                stone.SetTexture("_Inlay",Resources.Load<Texture2D>("DuelInlay"));
            }
            var field=new GameObject("Slate and brass");
            field.transform.SetParent(mount,false);
            field.AddComponent<MeshFilter>().sharedMesh=platform;
            field.AddComponent<MeshRenderer>().sharedMaterial=stone;
            table=board;
            challenger=roster.IndexOf(game.Encounter);
            var deck=Book.Data.Map("decks");
            stone.SetColor("_Home",C(deck.Map(game.Player).Text("color")));
            stone.SetColor("_Away",C(deck.Map(game.Encounter).Text("color")));
            stone.SetFloat("_Dusk",Mathf.SmoothStep(0,1,1-Mathf.Clamp01(game.TimeLeft/34)));
            camp=Terrain.Ground(new Vector3(game.X,0,game.Z));
            bool street=AtStation(game);
            WatchStation(street);
            var centre=street?Terrain.Ground(Street):camp;
            stone.SetFloat("_Station",street?1:0);
            stone.SetFloat("_Unfold",1);
            mat.SetFloat("_Unfold",1);
            opening=1;
            int site=Terrain.Region(centre),row=site%Slabs.Length;
            var slab=Slabs[row];
            stone.SetColor("_Region",C(site<Slabs.Length?slab.inland:slab.outpost));
            stone.SetColor("_Metal",C(slab.metal));
            stone.SetColor("_Enamel",C(slab.enamel));
            // Angle of the grain, centre of the atlas row, and the saved position of this cut.
            stone.SetVector("_Cut",new Vector4(slab.grain,1-(row+.5f)/8,centre.x,centre.z));
            direction=Heroes[0].rotation;
            leaderScale=Heroes[0].localScale;
            pointer.gameObject.SetActive(false);
            Path.Clear();
            // Keep play coordinates stable for the hand, hits and camera. Move the whole
            // island together so that the saved meeting point sits under the wind rose.
            float stageScale=(street?1.26f:1.12f)/WalkerScale;
            transform.localScale=Vector3.one*stageScale;
            transform.position=-centre*stageScale+Vector3.down*.42f;
            homeStep=(camp-centre)*stageScale+Vector3.down*.49f;
            mat.SetFloat("_Arena",1);
            mat.SetFloat("_Follow",0);
            for(int i=0;i<Heroes.Length;i++)
            {
                actors[i].MarkBehindScenery(false);
                Heroes[i].gameObject.SetActive(i==0 || i==challenger);
            }
            for(int side=0;side<2;side++)
            {
                var actor=actors[side==0?0:challenger];
                var seat=actor.Root;
                seat.position=new Vector3(side==0?-10.18f:10.18f,.057f,0);
                seat.rotation=Quaternion.Euler(0,side==0?-71:71,0);
                seat.localScale=Vector3.one*WalkerScale;
                calling[side]=0;
                actor.Pose(0,.3f,true);
            }
        }

        internal void Unfold(float t)
        {
            if(!table || !table.IslandFight)return;
            opening=t;
            float progress=Mathf.SmoothStep(0,1,Mathf.InverseLerp(.04f,.81f,t));
            stone.SetFloat("_Unfold",progress);
            mat.SetFloat("_Unfold",progress);
            table.OpenPlatform(t);
            float walk=Mathf.SmoothStep(0,1,Mathf.InverseLerp(.015f,.91f,t));
            float step=Mathf.SmoothStep(0,1,Mathf.InverseLerp(.49f,.74f,t));
            for(int side=0;side<2;side++)
            {
                int index=side==0?0:challenger;
                var seat=Heroes[index];
                var from=side==0?homeStep:new Vector3(4.17f,-.49f,.35f);
                var pos=Vector3.Lerp(from,new Vector3(side==0?-10.18f:10.18f,0,0),walk);
                pos.y=Mathf.Lerp(from.y,.057f,step);
                float travel=t>0?Vector3.Distance(seat.position,pos):0;
                seat.position=pos;
                var stride=Quaternion.Euler(0,side==0?89:-89,0);
                var face=Quaternion.Euler(0,side==0?-71:71,0);
                seat.rotation=Quaternion.Slerp(stride,face,Mathf.SmoothStep(0,1,Mathf.InverseLerp(.65f,.97f,t)));
                if(t<.90f)actors[index].Pose(travel/seat.lossyScale.y,Time.deltaTime);
                else actors[index].Signal(Time.deltaTime,0);
            }
        }

        void LateUpdate()
        {
            if(!table || !table.IslandFight)return;
            mat.SetFloat("_Tram",TramX(Time.time));
            WatchStationIdle();
            if(opening<1)return;
            for(int side=0;side<2;side++)
            {
                float dt=Time.deltaTime;
                calling[side]=Mathf.MoveTowards(calling[side],table.CallingSeat==side?1:0,dt*3.8f);
                actors[side==0?0:challenger].Signal(dt,calling[side]);
            }
        }

        public void ResumeWalk(Campaign game)
        {
            table=null;
            transform.localScale=Vector3.one;
            transform.position=Vector3.zero;
            mat.SetFloat("_Arena",0);
            Partner=-1;
            partnerOffset=Vector3.zero;
            Heroes[0].position=camp;
            Heroes[0].rotation=direction;
            Heroes[0].localScale=leaderScale;
            // The defeated challenger drops out. The other rivals keep their exact positions.
            PlanRoutes(game);
            Overview=Close=Introduction=false;
            Eye.orthographic=true;
            Follow(game,0);
        }
    }
}
