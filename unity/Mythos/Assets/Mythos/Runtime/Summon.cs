using System.Collections;
using System.Linq;
using UnityEngine;
using Mythos.Rules;

namespace Mythos
{
    public sealed partial class MythosGame
    {
        Card ace;
        Card[] offerings;
        string ritualDeck;
        float arrival;
        Rect Portrait => new Rect(w*.5f-h*.16f,h*(.482f-.32f*.73f),h*.32f,h*.32f*1.46f);

        Card[] Materials(Move move)
        {
            if(fusion!=null) return fusion.Chosen.ToArray();
            if(move?.As==null) return null;
            var target=D.Me.Extra.Find(c=>c.Id==move.As);
            if(target==null) return null;
            return D.Recipe(target).Of.Select(q=>q.Z is int z ? D.Me.Field[z] :
                q.Id is int id ? match.Find(id) ?? D.Foe.Grave.Find(c=>c.Id==id) : null)
                .Where(c=>c!=null).ToArray();
        }

        IEnumerator Arrival(Ev e,Card[] materials)
        {
            ace=new Card{Slug=e.Slug,Extra=true};
            ritualDeck=match.Decks[e.P??D.Player];
            art.Face(ace,ritualDeck,this);
            offerings=materials;
            int sides=Method(ritualDeck)[0] switch { 'S'=>4, 'X'=>6, 'R'=>5, _=>0 };
            var fx=board.Sigil(Tone(ritualDeck),sides);
            bool changedPile=false;
            for(arrival=0;arrival<1;arrival+=Time.deltaTime/2.32f)
            {
                if(!fx) break;
                if(!changedPile && arrival>=.20f){board.RefreshExtra(e.P??D.Player);changedPile=true;}
                fx.sharedMaterial.SetFloat("_Progress",arrival);
                yield return null;
            }
            if(fx) fx.enabled=false;
            ace=null;
            offerings=null;
        }

        void Summoning()
        {
            float t=arrival;
            Vector2 center=new Vector2(w*.5f,h*.482f);
            int count=offerings?.Length??0;
            char kind=Method(ritualDeck)[0];
            var matrix=GUI.matrix;
            var tint=GUI.color;
            GUI.color=Opacity(tint,Motion.Ease(t,.045f,.145f)*(1-Motion.Ease(t,.88f,1)));
            if(t<.46f)
            {
                float phase=Mathf.SmoothStep(0,1,t/.46f);
                float radius=Mathf.Lerp(h*.375f,0,phase);
                float size=Mathf.Lerp(139,28,phase)*Motion.Ease(t,.04f,.14f);
                float spacing=Mathf.Min(radius*1.29f,(w-200)*(1-phase)/Mathf.Max(1,count-1));
                for(int i=0;i<count && size>4;i++)
                {
                    float a=2*Mathf.PI*i/count+2.29f*phase;
                    var pt=center+new Vector2(Mathf.Cos(a),Mathf.Sin(a)*.66f)*radius;
                    float turn=phase*95;
                    if(kind=='X')
                    {
                        // Layers fall onto the same point from the two sides.
                        float side=i-(count-1)*.5f;
                        pt=center+new Vector2(side*spacing,-radius*.61f+side*15);
                        turn=side*(1-phase)*16;
                    }
                    else if(kind=='S')
                    {
                        pt=center+new Vector2((i-(count-1)*.5f)*spacing,Mathf.Sin(i*2.9f+phase*5)*radius*.66f);
                        turn=0;
                    }
                    else if(kind=='R')
                    {
                        pt=center+new Vector2((i-(count-1)*.5f)*spacing,.64f*radius);
                        turn=(i-(count-1)*.5f)*15*(1-phase);
                    }
                    var r=new Rect(pt.x-size/2,pt.y-size*.73f,size,size*1.46f);
                    var pivot=new Vector3(pt.x,pt.y,0);
                    GUI.matrix=matrix*Matrix4x4.TRS(pivot,Quaternion.Euler(0,0,turn),Vector3.one)*Matrix4x4.Translate(-pivot);
                    if(offerings[i]==null)GUI.DrawTexture(r,art.Get("back"));
                    else PaintCard(r,offerings[i],ritualDeck);
                    GUI.matrix=matrix;
                }
            }
            else
            {
                float k=Motion.Ease(t,.46f,.72f);
                float size=Portrait.width*k;
                var color=GUI.color;
                GUI.color=tint;
                if(size>4)PaintCard(new Rect(center.x-size/2,center.y-.73f*size,size,size*1.46f),ace,ritualDeck,true);
                GUI.color=color;
                var m=Info(ace);
                Text(new Rect(w*.18f,h*.726f,w*.64f,64),Short(m.Name),46,White,TextAnchor.MiddleCenter,display);
                Text(new Rect(w*.20f,h*.835f,w*.60f,38),"ATK  "+m.Atk+"     DEF  "+m.Defense,25,Gold);
            }
            Text(new Rect(w*.24f,h*.086f,w*.52f,62),Method(ritualDeck).ToUpperInvariant(),36,Gold);
            GUI.color=tint;
        }
    }
}
