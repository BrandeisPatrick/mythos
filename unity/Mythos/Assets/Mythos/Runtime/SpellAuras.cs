using System.Collections;
using Mythos.Rules;
using UnityEngine;

namespace Mythos
{
    public sealed partial class Board
    {
        // Keep effects attached to revealed positions. Never query a future
        // occupant of a zone that has just been cleared or reassigned.
        internal void Inspire(int seat,int lane,bool grow,bool quiet=false)
        {
            if(lane<0 || lane>=Rule.Zones || !standing[seat,lane])return;
            StartCoroutine(Rising(standing[seat,lane].position,grow,quiet));
        }

        IEnumerator Rising(Vector3 floor,bool grow,bool quiet)
        {
            var tint=grow?Brass:Orchid;
            int dir=grow?1:-1;
            if(!quiet)Illuminate(floor+Vector3.up,tint,2,.57f,.45f);
            for(int n=0;n<(quiet?5:10);n++)
            {
                float a=n*2.39996f;
                var pos=floor+new Vector3(.91f*Mathf.Cos(a),grow?.2f:2.2f,.89f*Mathf.Sin(a));
                Add(Fleck.Spark,pos,Vector3.up*(dir*(4f+Sequence(n,3)*2f)),tint,
                    1.46f,.42f,0,0,Sequence(n,6)*.2f,.5f);
            }
            for(float t=0;t<.60f;t+=Time.deltaTime)
            {
                float f=t/.60f;
                float gain=Motion.Ease(f,0,.88f);
                float width=.091f*Mathf.Sin(f*Mathf.PI)*(quiet?.72f:1);
                var a=floor+Vector3.up*(.19f+1.94f*(grow?gain:1-gain));
                for(int k=0;k<2;k++)
                {
                    float q=k*Mathf.PI+dir*f*4.5f;
                    var u=Vector3.right*(1.14f-gain*.29f);
                    var v=Vector3.forward*1.12f+Vector3.up*(dir*.35f);
                    Inscribe(a,u,v,q,2.74f*dir,width,tint,13);
                }
                yield return null;
            }
        }

        internal IEnumerator EnchantField(int p,Vector3 origin,int mask,bool boost)
        {
            var deck=duel.Side[p].Style;
            if(!ColorUtility.TryParseHtmlString(Book.Data.Map("decks").Map(deck).Text("color"),out var tone))tone=Azure;
            tone=Color.Lerp(tone,Color.white,.27f);
            float mirror=p==0?1:-1;
            origin.y=.21f;
            int reached=0;
            Illuminate(origin,tone,3,.85f,.69f);
            for(float t=0;t<.74f;t+=Time.deltaTime)
            {
                float f=t/.74f;
                float head=Mathf.Lerp(-9,11,Mathf.Pow(f,.79f));
                float width=.107f*Mathf.Sin(f*Mathf.PI);
                var center=new Vector3(head*mirror,.15f,-mirror*3.35f);
                Inscribe(center,new Vector3(mirror*1.22f,0,0),new Vector3(0,0,mirror*3.31f),-1.71f,3.42f,width,tone);
                for(int z=0;z<Rule.Zones;z++)
                {
                    var slot=Spot(p,z);
                    if(head+1.12f<mirror*slot.x || (reached&(1<<z))!=0)continue;
                    reached|=1<<z;
                    if(boost && (mask&(1<<z))!=0)Inspire(p,z,true,true);
                    else for(int j=0;j<3;j++)
                    {
                        var at=slot+new Vector3(j-1,.14f,-.86f+Sequence(z,j)*1.74f);
                        Add(Fleck.Crystal,at,Vector3.up*2.9f,tone,.79f,.35f,4,0);
                    }
                }
                Inscribe(origin,Vector3.right*(1+f),Vector3.forward*(1+f),f*3,5.66f,width,tone);
                yield return null;
            }
        }

        internal void Replenish(int p,Vector3? source)
        {
            var far=p==1;
            var destination=new Vector3(far?5.91f:-5.91f,.52f,far?5.36f:-5.36f);
            var start=source??new Vector3(0,.58f,far?2.2f:-2.2f);
            Illuminate(start,SpringTint,2,.70f,.54f);
            for(int i=0;i<18;i++)
            {
                float a=i*2.4f;
                var leaf=start+new Vector3(Mathf.Cos(a),.25f,Mathf.Sin(a));
                var end=destination+Vector3.up*Sequence(i,3);
                float life=.53f+Sequence(i,7)*.23f;
                var v=(end-leaf+Vector3.up*(life*life*7.1f))*(1/life+Drag);
                Add(i%3==1?Fleck.Petal:Fleck.Coal,leaf,v,SpringTint,1.17f,life,14.2f,a,Sequence(i,4)*.13f,.56f);
            }
            StartCoroutine(Bloom(start));
        }

        IEnumerator Bloom(Vector3 point)
        {
            for(float t=0;t<.58f;t+=Time.deltaTime)
            {
                float show=Mathf.Sin(Mathf.PI*t/.58f);
                for(int j=0;j<6;j++)
                {
                    float a=j*Mathf.PI/3+t*.83f;
                    var arm=new Vector3(Mathf.Cos(a),.42f,Mathf.Sin(a));
                    var tangent=new Vector3(-arm.z,0,arm.x);
                    var center=point+arm*(.63f*show);
                    Inscribe(center,arm*(.81f*show),tangent*.31f,Mathf.PI,6.28f,.056f*show,SpringTint,16);
                }
                yield return null;
            }
        }

        internal IEnumerator Bind(int p,int z,bool aim,Vector3? source=null)
        {
            var eye=Eye.transform;
            var center=FocusOf(p,z)-eye.forward*.63f;
            var ink=aim?Ember:Orchid;
            for(float t=0;t<.61f;t+=Time.deltaTime)
            {
                float spin=Motion.Ease(t,0,.41f);
                float fade=1-Motion.Ease(t,.36f,.61f);
                if(source.HasValue)
                    Stroke(source.Value,Vector3.Lerp(source.Value,center,Motion.Ease(t,0,.27f)),.019f,.058f,Wash(ink,fade));
                int arcs=aim?4:3;
                for(int j=0;j<arcs;j++)
                {
                    float a=j*2*Mathf.PI/arcs+spin*2.14f;
                    float r=1.46f-.87f*spin;
                    var axis=aim?eye.up:new Vector3(0,j%2==0?.57f:-.57f,.8f);
                    Inscribe(center,eye.right*r,axis*r,a,aim?1.09f:2.9f,.092f*fade,ink,14);
                    if(aim)
                    {
                        var ray=eye.right*Mathf.Cos(a)+eye.up*Mathf.Sin(a);
                        Stroke(center+ray*r*.65f,center+ray*r*1.54f,.084f*fade,.033f*fade,Brass);
                    }
                }
                yield return null;
            }
        }

        internal IEnumerator Toll(int p)
        {
            var center=Spot(p,2)+Vector3.up*.36f;
            for(float t=0;t<.69f;t+=Time.deltaTime)
            {
                for(int j=0;j<3;j++)
                {
                    float f=Mathf.Clamp01((t-j*.092f)/.48f);
                    if(f==0 || f>=1)continue;
                    float radius=.48f+f*9;
                    float a=p==0?0:Mathf.PI;
                    Inscribe(center,Vector3.right*radius,Vector3.forward*radius,a,Mathf.PI,
                        .141f*Mathf.Sin(f*Mathf.PI),j==1?Azure:Brass,42);
                }
                yield return null;
            }
        }
    }
}
