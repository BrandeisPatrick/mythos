using System.Collections.Generic;
using System.IO;
using System.Linq;
using Mythos.Rules;
using UnityEngine;

namespace Mythos
{
    // The same small models as game/tokens.js, drawn only while the unit is on the board.
    sealed class TablePieces
    {
        sealed class Piece
        {
            public readonly Mesh Shape;
            public readonly float Row, Step, Edge, Ring;
            public Piece(BinaryReader input)
            {
                int count=input.ReadInt32();
                Row=input.ReadSingle();
                Step=input.ReadSingle();
                Edge=input.ReadSingle();
                Ring=input.ReadSingle();
                var pos=new Vector3[count];
                var col=new Color32[count];
                for(int i=0;i<count;i++)
                {
                    pos[i]=new Vector3(input.ReadSingle(),input.ReadSingle(),input.ReadSingle());
                    col[i]=new Color32(input.ReadByte(),input.ReadByte(),input.ReadByte(),input.ReadByte());
                }
                Shape=new Mesh { vertices=pos, colors32=col, triangles=Enumerable.Range(0,count).ToArray() };
                Shape.RecalculateNormals();
                Shape.UploadMeshData(true);
            }
        }
        readonly Dictionary<string,Piece> kinds=new();
        readonly List<(int seat,int zone,Piece piece, Vector3 at, int n, int index, float size)> active=new();
        readonly Material paint;
        public TablePieces(Figures figures)
        {
            paint=figures.GetDefaultMaterial();
            paint.SetFloat("_Flat",2);
            using var src=new MemoryStream(Resources.Load<TextAsset>("Counters").bytes);
            using var input=new BinaryReader(src);
            while(src.Position<src.Length) kinds.Add(input.ReadString(),new Piece(input));
        }

        public void Clear()
        {
            foreach(var item in kinds.Values) Object.Destroy(item.Shape);
            Object.Destroy(paint);
        }

        public void Sync(Duel duel)
        {
            active.Clear();
            for(int p=0;p<2;p++)
            for(int z=0;z<Rule.Zones;z++)
            {
                var s=duel.Side[p];
                var m=s.Field[z];
                if(m==null || p==1 && m.Hidden) continue;
                var info=duel.Info(m);
                string key=s.Style;
                int count=m.Parts?.Count??0;
                if(Book.StyleOf(key).Call=="sum" && !Deck.IsAce(info)) { key="Level"; count=info.Level; }
                else if(key=="Garden") count=m.Leaf>0?1:0;
                else if(m.Hidden) continue;
                if(count<1 || !kinds.TryGetValue(key,out var piece)) continue;
                Vector3 at=Board.Spot(p,z);
                for(int i=0;i<count;i++)
                {
                    float size=key switch {
                        "Candy" => 1-.12f*i, "Bird" or "Garden" => 1.25f,
                        "Level" => 1.38f, _ => 1.1f
                    };
                    var point=at+Vector3.up*.055f;
                    if(piece.Edge>0) point+=new Vector3(-1.09f,0,1.27f-i*piece.Edge);
                    else if(piece.Ring==0)
                        point+=new Vector3((at.x>0?-1:1)*(1.01f-i*piece.Row),i*piece.Step,-.62f);
                    active.Add((p,z,piece,point,count,i,size));
                }
            }
        }

        public void Remove(int p,int z) => active.RemoveAll(item=>item.seat==p && item.zone==z);

        public void Draw(Camera eye, Transform[,] standing)
        {
            foreach(var item in active)
            {
                var where=item.at;
                var turn=Quaternion.identity;
                float high=item.piece.Ring;
                if(high>0)
                {
                    // Keep orbit phase relative to the slot, and its centre on the moving host.
                    var host=standing[item.seat,item.zone];
                    if(!host || !host.gameObject.activeInHierarchy)continue;
                    float a=Time.time*.55f+item.index*2*Mathf.PI/item.n+item.at.x;
                    where.x=host.position.x;
                    where.z=host.position.z;
                    where+=new Vector3(Mathf.Cos(a)*(high>1?1.65f:1.29f),high,Mathf.Sin(a)*.63f);
                    turn=Quaternion.Euler(0,-a*Mathf.Rad2Deg,0);
                }
                Graphics.DrawMesh(item.piece.Shape,Matrix4x4.TRS(where,turn,Vector3.one*item.size),paint,0,eye);
            }
        }
    }

    // Clock hands and lamps are rig bones. Previewing a gear never mutates the duel.
    sealed class Dial
    {
        readonly List<(Transform bone,int step,Vector3 size)> lights=new();
        Transform hand;
        Quaternion origin;
        float progress,angle;
        bool bound;
        public void Show(Transform root,int count)
        {
            if(!bound)
            {
                if(root.childCount==0) return;
                foreach(var part in root.GetComponentsInChildren<Transform>())
                {
                    if(part.name=="hand") { hand=part; origin=part.localRotation; }
                    if(part.name.StartsWith("tick") && int.TryParse(part.name.Substring(4).TrimEnd('b'),out int n))
                        lights.Add((part,n,part.localScale));
                }
                angle=count*30;
                progress=count;
                bound=true;
            }
            progress=Mathf.MoveTowards(progress,count,Time.deltaTime*18);
            foreach(var lamp in lights)
                lamp.bone.localScale=lamp.size*Mathf.Clamp(progress-lamp.step+1,.001f,1);
            if(!hand)return;
            angle=Mathf.MoveTowardsAngle(angle,count*30,Time.deltaTime*350);
            hand.localRotation=origin*Quaternion.Euler(0,angle,0);
        }
    }
}
