using System.Collections;
using System.Collections.Generic;
using Mythos.Rules;
using UnityEngine;
using UnityEngine.Rendering;

namespace Mythos
{
    public sealed partial class Board
    {
        // A single dynamic batch for the table. Particle paths are in world space, with
        // the same depth test as the figures. Nothing here advances the duel's random seed.
        const int Capacity=112;
        const float Drag=1.05f;
        enum Fleck { Haze, Crystal, Coal, Spark, Paper, Petal, Square, Drop, Flare, Grit, Slice }
        struct Fragment
        {
            public Vector3 origin,velocity;
            public float born,life,gravity,width,length,spin,roll,fadeAt;
            public Color color;
            public Fleck shape;
        }
        readonly Fragment[] debris=new Fragment[Capacity];
        readonly Vector3[] vertices=new Vector3[Capacity*4];
        readonly Color32[] colors=new Color32[Capacity*4];
        readonly List<Vector4> texels=new(Capacity*4);
        Mesh spray;
        Renderer cloud,ward;
        int writeAt,activeCount;
        static readonly int GlowOrigin=Shader.PropertyToID("_MythosGlowOrigin");
        static readonly int GlowTint=Shader.PropertyToID("_MythosGlowTint");
        static readonly int Dissolve=Shader.PropertyToID("_Dissolve");
        float glowAt,duration,power;
        Color lightTone;

        readonly struct Finish
        {
            public readonly string nature;
            public readonly Color tone;
            public readonly bool quiet;
            public Finish(Monster m)
            {
                var surface=m?.Data.Map("surface");
                nature=surface?.Text("substance")??"light";
                tone=surface!=null && ColorUtility.TryParseHtmlString(surface.Text("hue"),out var c)
                    ?c:new Color(1,.78f,.4f);
                quiet=m?.Slug is "arcwright" or "obsequia" or "hushby" or "umbrisse";
            }
            public Fleck Part(int n)
            {
                return nature switch {
                    "dust" or "sand" or "powder" => n%3==1?Fleck.Grit:Fleck.Haze,
                    "wood" or "crumb" or "marble" => n%4==3?Fleck.Haze:Fleck.Grit,
                    "water" or "ink" => n%5==3?Fleck.Haze:Fleck.Drop,
                    "page" => Fleck.Paper,
                    "leaf" => Fleck.Petal,
                    "pixel" => Fleck.Square,
                    "frost" => n%4==3?Fleck.Haze:Fleck.Crystal,
                    "bolt" or "spark" => n%3==1?Fleck.Coal:Fleck.Spark,
                    "fire" or "soul" => n%3==1?Fleck.Flare:Fleck.Coal,
                    "steam" => Fleck.Haze,
                    "wind" => Fleck.Spark,
                    _ => n%4==0?Fleck.Crystal:Fleck.Coal
                };
            }
        }

        void CreateCloud()
        {
            var host=new GameObject("Fragments");
            host.transform.SetParent(stage,false);
            spray=new Mesh{name="Table fragments"};
            spray.MarkDynamic();
            var tris=new int[Capacity*6];
            for(int i=0;i<Capacity;i++)
            {
                int n=i*4,j=i*6;
                tris[j]=n;tris[j+1]=n+1;tris[j+2]=n+2;
                tris[j+3]=n;tris[j+4]=n+2;tris[j+5]=n+3;
            }
            spray.vertices=vertices;
            spray.triangles=tris;
            spray.bounds=new Bounds(new Vector3(0,4,0),new Vector3(40,30,40));
            host.AddComponent<MeshFilter>().sharedMesh=spray;
            cloud=host.AddComponent<MeshRenderer>();
            cloud.sharedMaterial=new Material(Resources.Load<Shader>("Fragments"));
            cloud.shadowCastingMode=ShadowCastingMode.Off;
            cloud.receiveShadows=false;
            materials.Add(cloud.sharedMaterial);
            cloud.enabled=false;
        }

        void ClearEffects()
        {
            ClearStrokes();
            if(lines)Destroy(lines);
            lines=null;
            drawing=null;
            if(spray)Destroy(spray);
            cloud=ward=null;
            writeAt=activeCount=0;
            System.Array.Clear(debris,0,debris.Length);
            duration=0;
            Shader.SetGlobalColor(GlowTint,Color.clear);
        }

        void Illuminate(Vector3 at,Color tone,float radius,float energy,float seconds)
        {
            glowAt=Time.time;
            duration=seconds;
            lightTone=tone;
            power=energy;
            Shader.SetGlobalVector(GlowOrigin,new Vector4(at.x,at.y,at.z,1/(radius*radius)));
        }

        void Add(Fleck kind,Vector3 at,Vector3 velocity,Color color,float scale,float lifetime,
            float gravity,float angle,float delay=0,float fadeAt=-1)
        {
            if(!cloud)CreateCloud();
            var width=kind switch {
                Fleck.Haze=>.67f,Fleck.Spark=>.052f,Fleck.Slice=>.088f,
                Fleck.Crystal=>.103f,Fleck.Coal=>.18f,Fleck.Flare=>.31f,_=>.121f
            };
            float ratio=kind switch {
                Fleck.Crystal=>2.5f,Fleck.Spark=>5.6f,Fleck.Slice=>10f,
                Fleck.Petal=>1.6f,Fleck.Drop=>1.52f,Fleck.Flare=>1.85f,_=>1
            };
            debris[writeAt]=new Fragment {
                shape=kind,origin=at,velocity=velocity,gravity=gravity,color=color,
                born=Time.time+delay,life=lifetime,width=scale*width,length=scale*width*ratio,
                spin=3.2f*Mathf.Cos(angle*3.6f),roll=angle,
                fadeAt=fadeAt>=0?fadeAt:kind is Fleck.Spark or Fleck.Slice?.11f:.4f
            };
            writeAt=(writeAt+1)%Capacity;
            activeCount=Capacity;
        }

        void DrawEffects()
        {
            float now=Time.time;
            if(duration>0)
            {
                float f=Mathf.Clamp01((now-glowAt)/duration);
                Shader.SetGlobalColor(GlowTint,lightTone*(power*(1-f)*(1-f)));
                if(f>=1)duration=0;
            }
            if(activeCount==0 || !cloud)return;
            var eye=Eye.transform;
            var right=eye.right;
            var up=eye.up;
            int index=0;
            activeCount=0;
            texels.Clear();
            foreach(var d in debris)
            {
                float t=now-d.born;
                if(t>=d.life || d.life==0)continue;
                activeCount++;
                if(t<0)continue;
                float fraction=t/d.life;
                float drag=t/(1+Drag*t);
                Vector3 center=d.origin+d.velocity*drag-Vector3.up*(d.gravity*t*t*.5f);
                if(center.y<.08f)continue;
                float angle=d.roll+d.spin*t;
                bool line=d.shape is Fleck.Spark or Fleck.Slice;
                float size=1-Motion.Ease(fraction,.58f,1)*.78f;
                if(d.shape==Fleck.Haze)size=.44f+fraction*.98f;
                if(line)
                {
                    var v=d.velocity-Vector3.up*(d.gravity*t);
                    angle=Mathf.Atan2(-Vector3.Dot(v,right),Vector3.Dot(v,up));
                }
                float sn=Mathf.Sin(angle),cs=Mathf.Cos(angle);
                float fold=d.shape is Fleck.Paper or Fleck.Petal?
                    .12f+.88f*Mathf.Abs(Mathf.Cos(d.roll+t*10)):1;
                Vector3 x=(right*cs+up*sn)*(d.width*fold*size);
                Vector3 y=(up*cs-right*sn)*(d.length*size);
                var tone=d.color;
                tone.a*=1-Motion.Ease(fraction,d.fadeAt,1);
                int k=index*4;
                vertices[k]=center-x-y;vertices[k+1]=center+x-y;
                vertices[k+2]=center+x+y;vertices[k+3]=center-x+y;
                for(int i=0;i<4;i++)
                {
                    colors[k+i]=tone;
                    texels.Add(new Vector4(i is 1 or 2?1:-1,i<2?-1:1,(int)d.shape,fraction));
                }
                index++;
            }
            cloud.enabled=index>0;
            if(index==0)return;
            // Collapse unused quads. The arrays and index buffer survive every burst.
            int n=index*4;
            System.Array.Clear(vertices,n,vertices.Length-n);
            while(texels.Count<vertices.Length)texels.Add(Vector4.zero);
            spray.vertices=vertices;
            spray.SetUVs(0,texels);
            spray.colors32=colors;
        }

        static float Sequence(int i,int seed)
        {
            float n=Mathf.Sin(.91f+i*17.32f+seed*5.11f)*437.1f;
            return n-Mathf.Floor(n);
        }

        // At the feet, the wake moves out along the table. At the guard, splinters
        // follow momentum while heavier pieces drop and warm air rises.
        void Scatter(Finish material,Vector3 source,Vector3 impulse,float scale,int pieces,bool atFeet)
        {
            float tilt=Mathf.Atan2(impulse.z,impulse.x);
            for(int i=0;i<pieces;i++)
            {
                float a=tilt+i*2.39996f, u=Sequence(i,11),v=Sequence(i,37);
                var shape=material.Part(i);
                var radial=new Vector3(Mathf.Cos(a),0,Mathf.Sin(a));
                var point=source+(atFeet?radial*((.38f+u*.47f)*scale):radial*.16f);
                var v0=impulse*(.65f+.64f*u)+radial*((atFeet?1.5f:2.2f)+v*2.8f);
                v0.y+=u*4.8f+.27f;
                float life=.37f+u*.31f;
                float gravity=12.5f;
                float width=scale*(.54f+Sequence(i,22)*.67f);
                var color=Color.Lerp(material.tone,new Color(1,.99f,.88f),v*.24f);
                if(shape==Fleck.Haze)
                {
                    v0*=.57f;
                    v0.y*=.43f;
                    gravity=-.15f;
                    color.a=atFeet?.57f:.39f;
                }
                else if(shape==Fleck.Grit)
                {
                    color=Color.Lerp(new Color(.20f,.13f,.11f),material.tone,.23f+.7f*u);
                    gravity=18;
                    width*=.84f;
                }
                else if(shape is Fleck.Coal or Fleck.Spark or Fleck.Flare)
                {
                    gravity=shape==Fleck.Flare?-2:2;
                    if(shape==Fleck.Spark){life*=.52f;v0*=1.36f;}
                }
                else if(shape is Fleck.Paper or Fleck.Petal)
                {
                    gravity=6;
                    width*=1.16f;
                }
                else if(shape==Fleck.Drop && material.nature=="ink")
                    color=new Color(.12f,.085f,.25f);
                Add(shape,point,v0,color,width,life,gravity,a,atFeet?.13f*v:.045f*v);
            }
        }

        // A rise borrows the material of the summoned creature. This starts only
        // after the public rig is visible, never when a hidden card is being set.
        void RiseEffects(Transform body,Vector3 zone,Monster actor,float height)
        {
            var finish=new Finish(actor);
            float size=Mathf.Clamp(.76f+.12f*height,.83f,1.39f);
            float spread=1.83f*size;
            Illuminate(zone+Vector3.up*.5f,finish.tone,spread,.69f,.61f);
            Scatter(finish,zone+Vector3.up*.04f,body.forward*.42f,size,actor.Extra?26:16,true);
        }

        // Concentrate the load around an actual anchor on the rig. Native bow,
        // beam and breath tracks remain in charge of all projectile travel.
        static Transform Weapon(Transform unit,Monster actor)
        {
            string[] names=actor.Deck switch {
                "Norse" when actor.Slug=="drakhavn"=>new[]{"fx_light0"},
                "Hero" when actor.Slug=="cinderin"=>new[]{"fx_arrow","nock","bow"},
                "Starship"=>new[]{"fx_ray","ship"},
                "Fish"=>new[]{"jaw","head"},
                "Dino"=>new[]{"head","jaw"},
                _=>new[]{"sword","blade","lance","nock","barrel","fx_tip","head","bow","ship","body","chest"}
            };
            var bones=unit.GetComponentsInChildren<Transform>(true);
            foreach(string name in names)
                foreach(var bone in bones)
                    if(bone.name==name)return bone;
            return null;
        }

        void PrepareBlow(Finish finish,Transform weapon,Transform unit,Vector3 direction,bool ranged)
        {
            var anchor=weapon && weapon.position.y>.15f?weapon.position:unit.position+Vector3.up*.55f;
            if(finish.quiet)return;
            if(!ranged && finish.nature is "dust" or "sand" or "powder" or "spark" or "crumb")
            {
                Scatter(finish,unit.position+Vector3.up*.06f,-direction*2,.84f,11,true);
                return;
            }
            if(finish.nature is "steam" or "marble" or "wood" or "page")return;
            Illuminate(anchor,finish.tone,1.63f,.46f,.32f);
            for(int i=0;i<7;i++)
            {
                float angle=i*2.4f;
                var root=anchor+new Vector3(Mathf.Cos(angle),.45f*Mathf.Sin(angle*2),Mathf.Sin(angle))*.72f;
                Add(Fleck.Coal,root,(anchor-root)*4.7f,finish.tone,.61f,.25f,0,angle,.013f*i);
            }
        }

        // The bow fires over six frames of its own take. Light the nock,
        // then let the loose embers drift behind that single arrow.
        void EmberTrail(Vector3 origin,Vector3 goal,float flight)
        {
            Color gold=new(1,.69f,.22f,.95f);
            Color flame=new(1,.31f,.054f,.86f);
            Illuminate(origin,flame,1.52f,.68f,flight);
            float span=flight*.72f;
            float delay=flight-span;
            var velocity=(goal-origin)*(1/span+Drag);
            Add(Fleck.Slice,origin,velocity,gold,1.58f,span,0,0,delay,.88f);
            Add(Fleck.Flare,origin,velocity,flame,1.18f,span,0,0,delay,.83f);
            for(int i=0;i<9;i++)
            {
                float u=.09f+i*.097f;
                var trail=Vector3.Lerp(origin,goal,u);
                var drift=new Vector3(.51f*Mathf.Sin(7*i),.84f,.54f*Mathf.Cos(5*i));
                Add(Fleck.Coal,trail,drift,i%3==0?gold:flame,.77f,.18f,1.2f,i,delay+u*span);
            }
        }

        // Drakhavn rolls three folds of northern light out of the hull. Catch
        // their upper edge above the sails, starting on the first moving fold.
        void SailLight(Vector3 origin,Vector3 goal,Vector3 direction,float remaining)
        {
            var side=Vector3.Cross(Vector3.up,direction);
            var crest=origin+Vector3.up*.52f;
            var green=new Color(.23f,1,.75f,.84f);
            var blue=new Color(.37f,.89f,.91f,.68f);
            Illuminate(crest,green,2.1f,.49f,remaining);
            for(int i=-1;i<=1;i++)
            {
                float delay=(i+1)*.016f;
                float life=remaining-delay;
                var start=crest+side*(i*.72f);
                var end=goal+side*(i*.46f);
                // Invert DrawEffects' drag so all three edges die at contact.
                var velocity=(end-start)*(1/life+Drag);
                var tint=i==0?green:blue;
                Add(Fleck.Slice,start,velocity,tint,i==0?1.24f:.86f,life,0,0,delay,.69f);
                Add(Fleck.Coal,start,velocity,tint,1.21f,life,0,0,delay,.76f);
            }
        }

        void BreakGuard(Finish force,Finish guard,Vector3 contact,Vector3 direction,float mass,bool falls,bool direct)
        {
            var hot=Color.Lerp(force.tone,guard.tone,.28f);
            float size=.86f+mass*.24f+(falls?.12f:0);
            Illuminate(contact,hot,size*2.45f,falls?.94f:.69f,.38f);
            Scatter(guard,contact,direction*(falls?3.76f:1.46f),size,falls?21:12,false);
            if(!force.quiet)
                Scatter(force,contact,direction*(falls?1.3f:-2.8f),size*.92f,direct?13:8,false);
            // Chips are thrown across the exposed shoulder. Their plane follows
            // the direction of the actual exchange, independent of the camera yaw.
            var side=Vector3.Cross(Vector3.up,direction);
            int count=falls?11:7;
            for(int i=0;i<count;i++)
            {
                float k=Sequence(i,5);
                var v=side*((i%2==0?1:-1)*(2.8f+k*6.8f))+direction*(falls?3.8f:-3.4f);
                v.y=(Sequence(i,8)-.19f)*5;
                var shade=Color.Lerp(hot,new Color(1,.95f,.79f),.26f+.48f*k);
                Add(i%4==0?Fleck.Slice:Fleck.Spark,contact+v*.035f,v,shade,size*(.63f+.5f*k),
                    .195f+k*.117f,7.2f,k,.007f*i);
            }
        }

        // Direct hits meet the defending deck's badge in the lane in front of it.
        void Ward(int seat,Vector3 goal,Vector3 direction,float at)
        {
            if(!ward)
            {
                ward=Plane("Direct guard",goal,1,1,Color.white);
                ward.sharedMaterial.shader=Resources.Load<Shader>("DirectGuard");
            }
            float show=Motion.Ease(at,-.47f,-.22f)*(1-Motion.Ease(at,.06f,.41f));
            ward.enabled=show>0;
            if(!ward.enabled)return;
            string deck=duel.Side[seat].Style;
            if(!ward.sharedMaterial.mainTexture || at<-.22f)
            {
                ward.sharedMaterial.mainTexture=art.Get("crest_"+deck.ToLowerInvariant());
                if(ColorUtility.TryParseHtmlString(Book.Data.Map("decks").Map(deck).Text("color"),out var c))
                    ward.sharedMaterial.color=c;
            }
            float press=Motion.Ease(at,0,.105f);
            var pos=goal+direction*(press*.69f);
            ward.transform.SetPositionAndRotation(pos,Eye.transform.rotation*Quaternion.Euler(press*26,0,0));
            ward.transform.localScale=Vector3.one*(2.23f*show*(1-.20f*press));
            ward.sharedMaterial.SetFloat(Burst,Mathf.Clamp01(at/.41f));
        }
    }
}
