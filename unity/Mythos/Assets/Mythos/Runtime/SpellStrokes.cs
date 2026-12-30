using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

namespace Mythos
{
    public sealed partial class Board
    {
        // World-space ribbons share the fragment material. Submit them in one
        // batch after every active effect has added its strokes for this frame.
        readonly List<Vector3> strokes=new(2048);
        readonly List<Color32> inks=new(2048);
        readonly List<Vector4> strokesUV=new(2048);
        readonly List<int> seams=new(3072);
        Mesh lines;
        Renderer drawing;

        void Stroke(Vector3 a,Vector3 b,float width,float end,Color tone)
        {
            if(tone.a<.012f || width+end<.001f || strokes.Count>=8192)return;
            var side=Vector3.Cross(b-a,Eye.transform.forward);
            if(side.sqrMagnitude<.000001f)return;
            side.Normalize();
            int at=strokes.Count;
            strokes.Add(a-side*width);strokes.Add(a+side*width);
            strokes.Add(b+side*end);strokes.Add(b-side*end);
            seams.Add(at);seams.Add(at+1);seams.Add(at+2);
            seams.Add(at);seams.Add(at+2);seams.Add(at+3);
            var color=(Color32)tone;
            for(int i=0;i<4;i++)
            {
                inks.Add(color);
                strokesUV.Add(new Vector4(i==0 || i==3?-1:1,i<2?0:1,11,0));
            }
        }

        void FlushStrokes()
        {
            if(strokes.Count==0)
            {
                if(drawing)drawing.enabled=false;
                return;
            }
            if(!lines)
            {
                if(!cloud)CreateCloud();
                var host=new GameObject("Spell strokes");
                host.transform.SetParent(stage,false);
                lines=new Mesh{name="Spell strokes"};
                lines.MarkDynamic();
                host.AddComponent<MeshFilter>().sharedMesh=lines;
                drawing=host.AddComponent<MeshRenderer>();
                drawing.sharedMaterial=cloud.sharedMaterial;
                drawing.shadowCastingMode=ShadowCastingMode.Off;
                drawing.receiveShadows=false;
            }
            lines.Clear(false);
            lines.SetVertices(strokes);
            lines.SetUVs(0,strokesUV);
            lines.SetColors(inks);
            lines.SetTriangles(seams,0,false);
            lines.bounds=new Bounds(Vector3.up*4,new Vector3(32,27,32));
            drawing.enabled=true;
            ClearStrokes();
        }

        void ClearStrokes()
        {
            strokes.Clear();strokesUV.Clear();inks.Clear();seams.Clear();
        }

        static Color Wash(Color tone,float opacity)
        {
            tone.a*=Mathf.Clamp01(opacity);
            return tone;
        }

        // The two axes give the plane of the brushstroke. Sweep may be
        // negative. Taper the beginning and end of each segment of the seal.
        void Inscribe(Vector3 point,Vector3 u,Vector3 v,float phase,float sweep,float width,Color ink,int count=24)
        {
            if(width<=0 || ink.a<=.01f)return;
            var prev=point+u*Mathf.Cos(phase)+v*Mathf.Sin(phase);
            float from=0;
            for(int j=1;j<=count;j++)
            {
                float t=(float)j/count;
                float a=phase+t*sweep;
                var next=point+u*Mathf.Cos(a)+v*Mathf.Sin(a);
                float to=width*Mathf.Sin(t*Mathf.PI);
                Stroke(prev,next,from,to,ink);
                prev=next;
                from=to;
            }
        }

        void Facets(Vector3 point,Vector3 direction,Color tint,float scale,int count=15)
        {
            for(int n=0;n<count;n++)
            {
                float a=n*2.39996f,seed=Sequence(n,9);
                var side=new Vector3(Mathf.Cos(a),.3f+Sequence(n,7),Mathf.Sin(a));
                var velocity=side*(2.1f+seed*4.4f)+direction*2;
                var tone=Color.Lerp(tint,new Color(1,.98f,.86f),Sequence(n,3)*.8f);
                Add(n%3==0?Fleck.Spark:Fleck.Crystal,point+.085f*side,velocity,tone,
                    scale*(.71f+seed*.95f),.32f+seed*.33f,15,a,.037f*seed);
            }
        }
    }
}
