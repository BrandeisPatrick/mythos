using System.Collections;
using UnityEngine;

namespace Mythos
{
    public sealed partial class Board
    {
        static readonly Color RoseGlass=new Color(1,.19f,.53f);
        static readonly Color PaleGlass=new Color(.95f,.78f,1);
        static readonly Color Azure=new Color(.19f,.83f,1);
        static readonly Color Brass=new Color(1,.71f,.26f);
        static readonly Color Ember=new Color(1,.29f,.075f);

        Vector3 FocusOf(int seat,int zone)
        {
            var body=standing[seat,zone];
            if(!body)return Spot(seat,zone)+Vector3.up*.19f;
            // Read the figure still on the table even if the rules have removed it.
            var look=duel.Facts(body.name)?.Data.Map("look");
            float height=(float)(look?.Number("tall")??2)*body.localScale.y;
            return body.position+Vector3.up*Mathf.Clamp(height*.47f,.54f,1.74f);
        }

        void ReflectedStrike(Vector3 pane,Vector3 target,float t,float hit,bool blocked)
        {
            float open=Motion.Ease(t,.095f,hit*.58f)*(1-Motion.Ease(t,hit+.23f,hit+.54f));
            if(open<=.001f)return;
            var path=target-pane;
            var across=Vector3.Cross(Vector3.up,path).normalized;
            var face=Eye.transform;
            float draw=Motion.Ease(t,.18f,hit-.12f);
            float back=Motion.Ease(t,hit-.15f,hit);
            float gleam=1-Motion.Ease(t,hit,hit+.29f);
            // An elliptical seam folds down to a point in the glass. It remains
            // readable from behind on the far half of the table.
            bool reverse=path.z>0;
            var center=pane-face.forward*(reverse?.94f:.24f);
            var scale=open*(1.12f-.69f*draw+.84f*back);
            if(reverse)
            {
                // Catch the reflected light along the back of the glass too.
                var tilt=(face.up+.22f*face.right*Mathf.Sign(path.x))*(.97f*open);
                var bright=Wash(RoseGlass,open);
                var facet=face.right*(open*(.49f-.24f*draw+.36f*back));
                for(int side=-1;side<=1;side+=2)
                {
                    Stroke(center-tilt,center+side*facet,.01f,.16f,bright);
                    Stroke(center+side*facet,center+tilt,.16f,.01f,bright);
                }
                Stroke(center-tilt,center+tilt,.113f,.069f,Wash(PaleGlass,open));
            }
            for(int sign=-1;sign<=1;sign+=2)
            {
                float angle=t*3.9f+(sign>0?0:Mathf.PI);
                Inscribe(center,face.right*(scale*.79f),face.up*scale,angle,2.86f,.059f,Wash(RoseGlass,open));
                Inscribe(center,face.right*(scale*.64f),face.up*scale,-angle,-2.36f,.028f,Wash(PaleGlass,open));
                var mid=Vector3.Lerp(target,pane,draw)+across*(Mathf.Sin(draw*Mathf.PI)*.38f*sign);
                Stroke(mid,Vector3.Lerp(mid,pane,.55f),.03f,.07f,Wash(RoseGlass,open*(1-back)));
            }
            if(back<=0 || gleam<=0)return;
            if(reverse)
            {
                var end=Vector3.Lerp(center,target-face.forward*.81f,back);
                var high=Vector3.Lerp(center,end,.53f)+Vector3.up*.58f*back;
                Stroke(center,high,.04f,.185f,Wash(RoseGlass,gleam));
                Stroke(high,end,.185f,.065f,Wash(PaleGlass,gleam));
            }
            var point=pane+path*back;
            var elbow=Vector3.Lerp(pane,point,.44f);
            Stroke(pane,elbow,.085f,.32f,Wash(RoseGlass,gleam));
            Stroke(elbow,point,.32f,.07f,Wash(RoseGlass,gleam));
            Stroke(pane,point,.052f,.085f,Wash(PaleGlass,gleam));
            if(t<hit)return;
            var burst=target-face.forward*.60f;
            var edge=blocked?Azure:PaleGlass;
            float scatter=Motion.Ease(t,hit,hit+.34f);
            for(int n=0;n<7;n++)
            {
                float angle=n*2.39996f;
                var ray=face.right*Mathf.Cos(angle)+face.up*Mathf.Sin(angle);
                var tip=burst+ray*(.82f+Sequence(n,14)*.81f)*(.39f+scatter);
                Stroke(Vector3.Lerp(burst,tip,scatter*.92f),tip,.103f*gleam,.004f,edge);
            }
        }

        void PitJaws(Vector3 spot,float t,float hit)
        {
            float rise=Motion.Ease(t,.04f,hit*.74f);
            float snap=Motion.Ease(t,hit-.19f,hit);
            float fade=1-Motion.Ease(t,hit+.04f,hit+.35f);
            float radius=.3f+rise*1.15f-snap*.56f;
            var rim=spot+Vector3.up*.07f;
            var tint=Wash(Ember,rise*fade);
            float wake=Motion.Ease(t,hit+.05f,hit+.26f)*(1-Motion.Ease(t,hit+.46f,hit+.68f));
            if(wake>.001f)
            {
                float aperture=1.35f*(1-Motion.Ease(t,hit+.16f,hit+.64f));
                for(int i=0;i<3;i++)
                {
                    float r=aperture+i*.11f;
                    Inscribe(rim,Vector3.right*r,Vector3.forward*r,t*3+i*2.094f,4.28f,.127f*wake*(1-i*.32f),
                        Wash(Azure,wake));
                }
            }
            for(int j=0;j<2;j++)
                Inscribe(rim,Vector3.right*radius,Vector3.forward*radius,j*Mathf.PI+t*1.6f,3.13f,.108f,tint);
            for(int i=0;i<12;i++)
            {
                float a=i*Mathf.PI/6;
                var v=new Vector3(Mathf.Cos(a),0,Mathf.Sin(a));
                var tooth=rim+v*radius;
                var end=rim+v*(radius-.23f-.48f*snap)+Vector3.up*(.64f+snap*.62f);
                Stroke(tooth,Vector3.Lerp(tooth,end,rise),.104f*fade,0,Wash(Brass,rise*fade));
            }
        }

        internal IEnumerator Repel(Vector3 center)
        {
            var face=Eye.transform;
            center-=face.forward*.94f;
            Facets(center,-face.forward,Azure,.94f,10);
            for(float t=0;t<.58f;t+=Time.deltaTime)
            {
                float size=(.65f+.47f*Motion.Ease(t,0,.22f))*(1-.19f*Motion.Ease(t,.20f,.58f));
                for(int i=0;i<6;i++)
                {
                    Vector3 Point(int n)
                    {
                        float a=(n+.5f)*Mathf.PI/3;
                        return center+size*(face.right*Mathf.Cos(a)+face.up*Mathf.Sin(a));
                    }
                    var a=Point(i);
                    var b=Point(i+1);
                    float strength=1-Motion.Ease(t,.24f,.58f);
                    Stroke(a,b,.067f,.066f,Wash(Azure,strength));
                    Stroke(a,center,.039f,0,Wash(PaleGlass,strength*.8f));
                }
                yield return null;
            }
        }
    }
}
