using System.Collections;
using System.Collections.Generic;
using Mythos.Rules;
using UnityEngine;

namespace Mythos
{
    public sealed partial class Board
    {
        static readonly Color SpringTint=new Color(.22f,1,.67f);
        static readonly Color Orchid=new Color(.75f,.37f,1);

        // Keep the thin end of a streak at the last few positions of its head.
        // These marks are in the same depth buffer as the target.
        void Comet(Vector3 from,Vector3 to,float f,Color color,float scale)
        {
            if(f<0 || f>1.28f)return;
            float start=Mathf.Clamp01(f-.28f),end=Mathf.Min(f,1);
            var head=Vector3.Lerp(from,to,end*end);
            var tail=Vector3.Lerp(from,to,start*start);
            float size=(1-Motion.Ease(f,1,1.28f))*scale;
            var mid=Vector3.Lerp(tail,head,.8f);
            Stroke(tail,mid,0,.16f*size,color);
            Stroke(mid,head,.16f*size,.04f*size,color);
            Stroke(Vector3.Lerp(tail,head,.32f),head,.016f*size,.063f*size,Color.white);
        }

        // A rain of six distinct cinders meets the player's side before the
        // final receipt. A monster's burn starts from that monster's lane.
        internal IEnumerator Scorch(int p,Vector3? origin,System.Action<string> sound)
        {
            bool rain=origin==null;
            int count=rain?6:1,arrived=0;
            float flight=rain?.38f:.33f;
            var seat=new Vector3(0,.34f,p==0?-5.25f:5.32f);
            if(rain)sound("kindle");
            for(float t=0;t<flight+(count-1)*.066f+.10f;t+=Time.deltaTime)
            {
                for(int i=0;i<count;i++)
                {
                    float f=(t-i*.066f)/flight;
                    var goal=seat+new Vector3(rain?((i*3.7f)%6)-2.6f:0,.08f*(i%4),Mathf.Sin(i*4)*.56f);
                    var start=origin??(goal+new Vector3(3.45f,7.5f,p==0?3.7f:-3.7f));
                    Comet(start,goal,f,Ember,rain?1.55f:1.22f);
                    if(f>=1 && i==arrived)
                    {
                        arrived++;
                        if(i==count-1)sound("arc_hit");
                        Illuminate(goal,Ember,2.5f,.94f,.30f);
                        for(int n=0;n<10;n++)
                        {
                            float a=n*2.4f;
                            var v=new Vector3(Mathf.Cos(a)*3,2+3*Sequence(n,i),Mathf.Sin(a)*3);
                            Add(n%3==0?Fleck.Flare:Fleck.Coal,goal,v,n%2==0?Brass:Ember,
                                1.12f,.36f+Sequence(n,13)*.18f,14,a);
                        }
                    }
                }
                yield return null;
            }
        }

        // A narrow diagonal star shatters at the printed victim. Its direction
        // changes when a field monster directs it from the other side.
        internal IEnumerator Shatter(int p,int z,Vector3? origin,System.Action<string> sound)
        {
            var target=FocusOf(p,z);
            var start=origin??(target+new Vector3(target.x<=0?4.7f:-4.7f,7.85f,p==0?3.88f:-3.88f));
            var flight=origin.HasValue?.34f:.46f;
            for(float t=0;t<flight;t+=Time.deltaTime)
            {
                float f=t/flight;
                Comet(start,target,f,Brass,2);
                for(int side=-1;side<=1;side+=2)
                {
                    var offset=Vector3.right*(.57f*side);
                    Comet(start+offset,target+offset*.42f,f-.048f,Ember,.86f);
                }
                yield return null;
            }
            sound("arc_hit");
            Facets(target,Vector3.up,Brass,1.4f);
            Illuminate(target,Brass,2.9f,1.02f,.45f);
            for(int ray=0;ray<8;ray++)
            {
                float a=ray*Mathf.PI/4;
                var v=Eye.transform.right*Mathf.Cos(a)+Eye.transform.up*Mathf.Sin(a);
                Add(Fleck.Spark,target-Eye.transform.forward*.55f,v*8,Brass,2.65f,.22f,1,a);
            }
        }

        internal IEnumerator BreakRow(int p,List<int> victims,bool wind,Vector3 start,System.Action<string> sound)
        {
            if(victims==null || victims.Count==0)yield break;
            int count=victims.Count,done=0;
            float gap=wind?.073f:0;
            float travel=wind?.33f:.30f;
            sound(wind?"wind":"loose");
            for(float t=0;t<travel+(count-1)*gap+.33f;t+=Time.deltaTime)
            {
                for(int i=0;i<count;i++)
                {
                    int z=victims[i];
                    bool ground=z==Rule.Zones;
                    var point=(ground?GroundSlot(p):Spot(p,z,true))+Vector3.up*.18f;
                    float at=t-i*gap;
                    if(at<0)continue;
                    float q=Mathf.Clamp01(at/travel);
                    float strength=1-Motion.Ease(at,travel,travel+.30f);
                    if(wind)
                    {
                        float r=1.5f-.78f*q;
                        for(int n=0;n<3;n++)
                        {
                            float y=.29f+n*.39f+.65f*(1-q);
                            var pos=point+Vector3.up*y;
                            var arc=Vector3.right*(r+n*.24f);
                            var depth=new Vector3(0,.28f,r);
                            Inscribe(pos,arc,depth,at*11+n*2,4.64f*q,.084f*strength,Wash(n==1?Azure:SpringTint,.94f),15);
                        }
                    }
                    else
                    {
                        var last=start;
                        for(int n=1;n<=8;n++)
                        {
                            float f=n/8f;
                            float curl=Mathf.Sin(f*Mathf.PI);
                            var corner=Vector3.Lerp(start,point,f)+new Vector3((Sequence(n,5)-.5f)*1.72f,
                                1.5f+(Sequence(n,3)-.5f),.12f)*curl;
                            if(q*8>=n-1)Stroke(last,Vector3.Lerp(last,corner,Mathf.Clamp01(q*8-n+1)),
                                .108f*strength,.052f*strength,Azure);
                            last=corner;
                        }
                    }
                    if(at>=travel && done==i)
                    {
                        done++;
                        var target=ground?grounds[p]:tiles[p,z,1];
                        if(target)target.enabled=false;
                        Facets(point,Vector3.up,wind?SpringTint:Azure,1.04f,12);
                        Illuminate(point,Azure,2.24f,.74f,.33f);
                        if(i==0)sound(wind?"scatter":"arc_hit");
                    }
                }
                yield return null;
            }
        }

        // A stopped card never starts its own effect. The cancelling seal
        // closes first, then the original battle or summon may resume.
        Renderer stoppedPrint;
        internal IEnumerator Counterseal(int seat,string kind)
        {
            var eye=Eye.transform;
            var origin=new Vector3(0,.73f,-.92f);
            // Strike through the interrupted spell itself. The defender and
            // any face-down units on the other side remain unidentified.
            if(!stoppedPrint)stoppedPrint=Plane("Countered spell",origin,1.32f,1.925f,Color.white);
            stoppedPrint.transform.SetPositionAndRotation(origin,eye.rotation);
            SetPrint(stoppedPrint,new Card{Type="spell",Kind=kind},seat,false,false);
            stoppedPrint.enabled=true;
            origin-=eye.forward*.13f;
            bool snap=false;
            for(float t=0;t<.68f;t+=Time.deltaTime)
            {
                float progress=Motion.Ease(t,.08f,.34f);
                float fade=1-Motion.Ease(t,.41f,.68f);
                stoppedPrint.sharedMaterial.SetFloat(Departing,1-Motion.Ease(t,0,.08f)*fade);
                for(int sign=-1;sign<=1;sign+=2)
                {
                    var axis=eye.right*sign+eye.up;
                    var a=origin+axis*.81f;
                    var b=origin-axis*.81f;
                    Stroke(a,Vector3.Lerp(a,b,progress),.205f*fade,.127f*fade,RoseGlass);
                    Inscribe(origin,eye.right*1.17f,eye.up*1.17f,t*4+sign*1.57f,2.94f*progress,.075f*fade,Orchid);
                }
                if(!snap && progress>=.93f){snap=true;Facets(origin,Vector3.up,Orchid,.91f);}
                yield return null;
            }
            stoppedPrint.enabled=false;
        }
    }
}
