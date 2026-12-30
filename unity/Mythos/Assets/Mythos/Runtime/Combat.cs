using System.Collections;
using Mythos.Rules;
using UnityEngine;

namespace Mythos
{
    internal static class Motion
    {
        // Preserve the individual tempo and the exact point of contact within each imported clip.
        public static float Entrance(float length) => Mathf.Clamp(.91f*length,1.70f,2.68f);
        public static float Windup(Monster actor,bool walking)
        {
            // A tall stack takes more time to shift its weight than a single ingredient.
            int layers=actor.Deck=="Kitchen"?actor.Needs?.Count??1:1;
            return (walking?.34f:.19f)+Mathf.Clamp(layers-1,0,4)*.072f;
        }
        public static float Strike(float length,float point) =>
            Mathf.Max(Mathf.Clamp(.92f*length,1.97f,3.56f),Mathf.Max(.78f/point,.78f/(1-point)));
        public static float Ease(float at,float start,float end) =>
            Mathf.SmoothStep(0,1,Mathf.InverseLerp(start,end,at));
    }

    public sealed partial class Board
    {
        // Keep each shooter's own arrow, beam or breath. Map only the flight beyond its muzzle.
        static Renderer[] Aim(Transform unit,Monster actor,Vector3 direction,Vector3 goal)
        {
            var path=actor.Data.Map("shot");
            if(path==null)return System.Array.Empty<Renderer>();
            float k=unit.localScale.y;
            float from=(float)path.Number("from")*k, end=(float)path.Number("end")*k;
            var origin=unit.position;
            var offset=goal-origin-direction*end-Vector3.up*(float)path.Number("high")*k;
            var flight=new MaterialPropertyBlock();
            flight.SetVector("_ShotStart",new Vector4(origin.x,origin.y,origin.z,from));
            flight.SetVector("_ShotDirection",new Vector4(direction.x,direction.y,direction.z,1/Mathf.Max(.15f,end-from)));
            flight.SetVector("_ShotCorrection",offset);
            var parts=unit.GetComponentsInChildren<Renderer>(true);
            foreach(var part in parts) part.SetPropertyBlock(flight);
            return parts;
        }


        Renderer spark;
        static readonly int Burst=Shader.PropertyToID("_Burst");

        static Transform GuardPoint(Transform unit,Monster actor)
        {
            string part=actor?.Deck switch { "Fish"=>"fx_guard", "Racer"=>"hips", "Starship"=>"ship", _=>null };
            if(part==null || !unit)return null;
            foreach(var bone in unit.GetComponentsInChildren<Transform>())
                if(bone.name==part)return bone;
            return null;
        }

        static float Length(Transform root,string name,float fallback)
        {
            var anim=root?root.GetComponentInChildren<Animation>():null;
            return anim && anim[name]!=null?anim[name].length:fallback;
        }

        static bool Clip(Transform root,string name,float seconds,string then="idle",float blend=.12f)
        {
            var anim=root?root.GetComponentInChildren<Animation>():null;
            if(!anim || anim[name]==null)return false;
            var state=anim[name];
            state.time=0;
            state.speed=state.length/seconds;
            anim.CrossFade(name,blend);
            if(then!=null && anim[then]!=null)anim.CrossFadeQueued(then,.14f);
            return true;
        }

        static string Rest(Transform root,bool defending)
        {
            var anim=root?root.GetComponentInChildren<Animation>():null;
            return defending && anim && anim["stance"]!=null?"stance":"idle";
        }

        public IEnumerator Leave(Ev e)
        {
            if(e.Z is not int z || e.P is not int p)yield break;
            counters.Remove(p,z);
            if(covered[p,z]!=null)
            {
                var tile=tiles[p,z,0];
                var start=new CardPose(tile.transform);
                tile.enabled=false;
                covered[p,z]=null;
                yield return Travel(null,p,start,Yard(p),true,true,.64f,consume:true);
                yield break;
            }
            var unit=standing[p,z];
            if(!unit || !unit.gameObject.activeSelf || unit.name!=e.Slug)yield break;
            tiles[p,z,0].enabled=false;
            yield return Depart(unit,e.Why,Vector3.zero);
        }

        // Some rigs have a full defeat, split or binding take. Give the others a weight shift
        // and a grounded departure, keeping rigid pieces intact throughout.
        static IEnumerator Depart(Transform body,string why,Vector3 push)
        {
            var anim=body.GetComponentInChildren<Animation>();
            bool has(string clip)=>anim && anim[clip]!=null;
            bool payment=why is "tribute" or "fuse" or "split" or "return";
            string take=why switch {
                "fuse" when has("tie") => "tie",
                "split" when has("apart") => "apart",
                "split" when has("untie") => "untie",
                "battle" when has("fall") => "fall",
                _ when !payment && has("defeat") => "defeat",
                _ => null
            };
            float seconds=take!=null?Mathf.Clamp(anim[take].length*.76f,1.04f,1.82f):payment?.62f:1.02f;
            if(take!=null)Clip(body,take,seconds,null);
            var start=body.position;
            var original=body.rotation;
            var size=body.localScale;
            if(push.sqrMagnitude<.1f)push=-body.forward;
            for(float t=0;t<seconds;t+=Time.deltaTime)
            {
                float f=t/seconds;
                float dissolve=Motion.Ease(f,take!=null?.73f:payment?.18f:.47f,1);
                float recoil=payment?0:Motion.Ease(f,0,.31f);
                float lift=payment?Mathf.Sin(Mathf.PI*f)*.52f:Mathf.Sin(Mathf.PI*recoil)*.11f;
                body.position=start+push*((take==null?.56f:.25f)*recoil)+Vector3.up*lift;
                if(take==null && !payment)
                    body.rotation=Quaternion.AngleAxis(27*recoil,Vector3.Cross(Vector3.up,push))*original;
                body.localScale=size*(1-dissolve);
                yield return null;
            }
            body.gameObject.SetActive(false);
            body.SetPositionAndRotation(start,original);
            body.localScale=size;
        }

        // Delay recoil slightly so that the attacker and the braced defender visibly meet.
        static IEnumerator Knockout(Transform body,Vector3 direction)
        {
            yield return new WaitForSeconds(.105f);
            if(body)yield return Depart(body,"battle",direction);
        }

        public IEnumerator Battle(Ev e,System.Action<Vector3> contact,bool attackerFalls=false,bool targetFalls=false)
        {
            int p=e.P.Value, other=e.E=="feud"?p:1-p;
            var unit=standing[p,e.Z.Value];
            var target=e.Target.HasValue?standing[other,e.Target.Value]:null;
            var end=target?target.position:e.Target.HasValue?Spot(other,e.Target.Value):new Vector3(0,.08f,other==1?6:-6);
            if(!unit){contact(end);yield break;}
            var actor=duel.Facts(e.Slug);
            var start=unit.position;
            bool ranged=actor.Data.Text("range")=="ranged";
            var attack=actor.Data.Map("clips").Map("attack");
            float length=Length(unit,"attack",(float)attack.Number("seconds"));
            float point=Mathf.Clamp((float)attack.Number("hit")/length,.21f,.78f);
            var original=unit.rotation;
            var direction=(end-start).normalized;
            var facing=Quaternion.LookRotation(direction);
            var rival=target?duel.Facts(target.name):null;
            var look=actor.Data.Map("look");
            var guardLook=rival?.Data.Map("look");
            var strike=actor.Data.Map("strike");
            float scale=unit.localScale.y, otherScale=target?target.localScale.y:0;
            float tall=target?(float)guardLook.Number("tall")*otherScale:3.1f;
            float attackerHeight=(float)look.Number("tall")*scale;
            float shield=target?(float)guardLook.Number("guard")*otherScale:0;
            float thickness=target?(float)guardLook.Number("deep")*otherScale:0;
            float bigger=Motion.Ease(tall/Mathf.Max(.4f,attackerHeight),1,2.3f);
            float rim=target?Mathf.Clamp(shield*.52f+thickness*.11f,.18f,1.5f):.23f;
            float floor=target?Mathf.Max(0,(float)(double)rival.Data.List("min")[2]*otherScale):0;
            // From the near side the leading edge of a swimmer's shield projects below
            // the body. Aim at the upper half, including the last segment of a projectile.
            float guardHeight=target && p==0 && rival.Deck=="Fish"?.46f:0;
            var goal=end+Vector3.up*(floor+guardHeight+Mathf.Clamp(tall*.45f,.31f,1.7f))-direction*rim;
            var guardPoint=GuardPoint(target,rival);
            var shot=ranged?Aim(unit,actor,direction,goal):System.Array.Empty<Renderer>();
            var rivalPose=target?target.rotation:Quaternion.identity;
            // An unbroken guard stops the tip. Against a falling giant even a small attacker
            // must stay outside its body. A few measured poses need to lean into a thin target.
            float tip=(float)look.Number("tip")*scale;
            float body=(float)(look.Number("body")+look.Number("deep")*.30f)*scale;
            bool slim=target && targetFalls && tall<1.9f;
            float side=slim?(float)(strike?.Number("side")??0)*scale:0;
            float dip=target && tall<1.9f?Mathf.Max(0,(float)(strike?.Number("dip")??0)-tall*.4f):0;
            float close=(float)((strike?.Number("depth")??0)+(slim?strike?.Number("close")??0:0))*scale;
            bool wraps=(strike?.Number("wrap")??0)>0;
            float reach=wraps?tip:target && !targetFalls?Mathf.Max(tip+shield*.82f,body+shield*.76f):
                Mathf.Max(tip-.06f,body)+bigger*rim*.86f-close;
            float face=direction.x*direction.z<0?1:-1;
            float wide=(float)look.Number("wide")*scale;
            float shoulder=0;
            // These compact rigs travel forward inside their attack clips. Let the leading
            // edge meet the guard without carrying the whole body through the other piece.
            if(target && !ranged && !wraps)
            {
                reach+=actor.Slug switch {
                    "springald"=>.80f,
                    "cabochip" when targetFalls=>.72f,
                    "benbenor" when targetFalls=>.64f,
                    "tickit" when targetFalls=>.55f,
                    _=>0
                };
                if(p==0)shoulder=Motion.Ease(wide,2.06f,3.65f)*Motion.Ease(Mathf.Abs(direction.z),.65f,.97f);
                else if(actor.Slug=="lodegar")shoulder=1.34f*Motion.Ease(tall,2,3.7f);
                else if(actor.Slug is "rondivane" or "domelet")
                {
                    shoulder=1.10f*Motion.Ease(tall,2,3.7f);
                    // Their beak and horn meet the exposed side of the guard.
                    goal-=(Vector3.Cross(direction,Vector3.up)*(face*.91f)+direction*.27f)*shoulder;
                }
                else if(actor.Slug=="sarakappa")shoulder=.76f;
            }
            // Approach the exposed shoulder when either silhouette would hide the other.
            // Feet follow a straight path. The strike still points at the centre of the target.
            if(shoulder>0)
            {
                side-=face*shoulder*1.21f;
                reach+=.42f*shoulder;
            }
            reach=Mathf.Clamp(reach,.45f,Vector3.Distance(start,end)-.14f);
            var stop=end-direction*reach+Vector3.Cross(direction,Vector3.up)*side;
            if(actor.Slug=="hushby")stop+=Vector3.up*guardHeight;
            if(shoulder>0)facing=Quaternion.Slerp(facing,Quaternion.LookRotation(end-stop),.64f);
            float disparity=Motion.Ease(Mathf.Abs(tall-attackerHeight),.5f,2.4f);
            float mass=Motion.Ease(Mathf.Max(tall,attackerHeight),2.3f,4.2f);
            float broadside=target && !ranged?Motion.Ease(Mathf.Abs(direction.z),.72f,.99f)*Mathf.Max(disparity,mass*.58f):0;
            float orbit=ranged?4:10+14*broadside;

            if(!spark)
            {
                spark=Plane("Contact",goal,1,1,Color.white);
                spark.sharedMaterial.shader=Resources.Load<Shader>("Impact");
                spark.enabled=false;
            }
            var mat=spark.sharedMaterial;
            mat.color=ColorUtility.TryParseHtmlString(actor.Data.Text("accent"),out var color)?color:Color.white;

            bool walking=!ranged && Length(unit,"walk",0)>0;
            float prepare=Motion.Windup(actor,walking);
            if(walking)Clip(unit,"walk",.62f,null);
            float swing=Motion.Strike(length,point);
            float hit=prepare+point*swing;
            float finish=prepare+swing+.16f;
            float guard=target?Mathf.Clamp(Length(target,"defend",2)*.83f,1.46f,2.02f):0;
            var window=rival?.Data.Map("clips").Map("defend").List("guard");
            float braceAt=window==null?.36f:Mathf.Lerp((float)(double)window[0],(float)(double)window[1],.34f)
                /Length(target,"defend",2);
            float brace=Mathf.Max(0,hit-guard*braceAt);
            finish=Mathf.Max(finish,brace+guard);
            bool stepsBack=!ranged && !attackerFalls && Length(unit,"back",0)>0;
            float backAt=prepare+swing*.94f;
            if(stepsBack)finish=backAt+Mathf.Clamp(Length(unit,"back",.84f)*.83f,.56f,.97f);
            guarded=other==1 && !ranged?e.Target??-1:-1;
            bool striking=false,touched=false,returning=false,braced=false;
            Coroutine down=null,lost=null;
            for(float t=0;t<finish;t+=Time.deltaTime)
            {
                float lean=Motion.Ease(t,0,hit)*(1-Motion.Ease(t,hit+.18f,finish));
                // Move the label into place before the shield comes up and the attacker arrives.
                guardLift=Motion.Ease(t,0,Mathf.Min(.42f,hit*.45f))*(1-Motion.Ease(t,finish-.42f,finish));
                Eye.transform.rotation=Quaternion.Euler(TableAngle+lean*(3+3*broadside),face*lean*orbit,0);
                FrameTable();
                if(!striking && t>=prepare){Clip(unit,"attack",swing);striking=true;}
                if(target && (!touched || !targetFalls))
                {
                    target.rotation=Quaternion.Slerp(rivalPose,Quaternion.LookRotation(-direction),lean);
                    if(!braced && t>=brace)
                    {
                        braced=true;
                        Clip(target,"defend",guard,Rest(target,e.Pos=="def"));
                    }
                    float shove=Motion.Ease(t,hit+.055f,hit+.24f)*(1-Motion.Ease(t,hit+.24f,hit+.69f));
                    target.position=end+direction*(shove*Mathf.Clamp(.51f/(tall+.48f),.10f,.37f));
                }
                if(!touched || !attackerFalls)
                {
                    float turn=Motion.Ease(t,0,prepare+.13f)*(1-Motion.Ease(t,finish-.42f,finish));
                    unit.rotation=Quaternion.Slerp(original,facing,turn)*Quaternion.Euler(
                        Mathf.Atan2(dip,reach)*Mathf.Rad2Deg*lean,0,0);
                    if(!ranged)
                    {
                        float advance=Motion.Ease(t,.055f,hit);
                        float retreat=Motion.Ease(t,hit+.18f,finish);
                        unit.position=Vector3.Lerp(start,stop,advance-retreat);
                        if(actor.Deck=="Topology")
                            unit.position+=Vector3.Cross(Vector3.up,direction)*Mathf.Sin((advance+retreat)*Mathf.PI)*.84f;
                        if(stepsBack && !returning && t>=backAt){returning=true;Clip(unit,"back",finish-t);}
                    }
                }
                if(t>=hit)
                {
                    if(!touched)
                    {
                        touched=true;
                        // Wheels tilt up and swimmers bank during a block. Anchor the cue at the
                        // guard pose just reached, before either rig starts its recoil.
                        if(guardPoint && (guardPoint.position-end).sqrMagnitude<16f)
                            goal=Vector3.Lerp(goal,guardPoint.position+Vector3.up*guardHeight,.81f);
                        contact(end);
                        if(target && targetFalls)
                        {
                            counters.Remove(other,e.Target.Value);
                            down=StartCoroutine(Knockout(target,direction));
                        }
                        else if(target)Clip(target,"hit",1.15f,Rest(target,e.Pos=="def"));
                        if(attackerFalls)
                        {
                            counters.Remove(p,e.Z.Value);
                            lost=StartCoroutine(Knockout(unit,-direction));
                        }
                    }
                    float k=Mathf.Clamp01((t-hit)/.47f);
                    mat.SetFloat(Burst,k);
                    spark.transform.SetPositionAndRotation(goal,Eye.transform.rotation);
                    spark.transform.localScale=Vector3.one*(Mathf.Clamp(tall*.65f,.84f,2.12f)+k);
                    spark.enabled=k<1;
                }
                yield return null;
            }
            guarded=-1;
            spark.enabled=false;
            foreach(var part in shot)if(part)part.SetPropertyBlock(null);
            if(target && !targetFalls)target.SetPositionAndRotation(end,rivalPose);
            if(!attackerFalls)unit.SetPositionAndRotation(start,original);
            DuelCamera();
            if(down!=null)yield return down;
            if(lost!=null)yield return lost;
        }
    }
}
