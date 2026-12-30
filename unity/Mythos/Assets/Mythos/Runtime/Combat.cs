using System.Collections;
using Mythos.Rules;
using UnityEngine;

namespace Mythos
{
    internal static class Motion
    {
        // Preserve the individual tempo and the exact point of contact within each imported clip.
        public const float PlaceCard=.46f, FormCard=.32f, Seat=.19f;
        public static float Entrance(float length) => Mathf.Clamp(.77f*length,1.53f,2.46f);
        public static float Windup(Monster actor,bool walking)
        {
            // A tall stack takes more time to shift its weight than a single ingredient.
            int layers=actor.Deck=="Kitchen"?actor.Needs?.Count??1:1;
            return (walking?.19f:.15f)+Mathf.Clamp(layers-1,0,4)*.049f;
        }
        // Fit preparation and recovery around the strike frame in each source take.
        public static float Strike(float length,float point) =>
            Mathf.Max(Mathf.Clamp(.78f*length*point,.71f,1.08f)/point,.81f/(1-point));
        public static float Drive(float elapsed,float start,float contact)
        {
            float t=Mathf.InverseLerp(start,contact,elapsed);
            // Unlike a smooth step the tip is still moving into the guard at contact.
            return t*t*(2.1f-1.1f*t);
        }
        public static float Ease(float at,float start,float end) =>
            Mathf.SmoothStep(0,1,Mathf.InverseLerp(start,end,at));
    }

    public sealed partial class Board
    {
        // Keep each shooter's own arrow, beam or breath. Map only the flight beyond its muzzle.
        static Renderer[] Aim(Transform unit,Monster actor,Vector3 direction,Vector3 goal,out SolidShot solid)
        {
            solid=null;
            var path=actor.Data.Map("shot");
            if(path==null)return System.Array.Empty<Renderer>();
            float k=unit.localScale.y;
            float from=(float)path.Number("from")*k, end=(float)path.Number("end")*k;
            var origin=unit.position;
            var offset=goal-origin-direction*end-Vector3.up*(float)path.Number("high")*k;
            float inverse=1/Mathf.Max(.15f,end-from);
            float groundScale=path.Yes("planted")?1/k:0;
            solid=SolidShot.Aim(unit,path,direction,offset,from,inverse,groundScale);
            var flight=new MaterialPropertyBlock();
            flight.SetVector("_ShotStart",new Vector4(origin.x,origin.y,origin.z,from));
            flight.SetVector("_ShotDirection",new Vector4(direction.x,direction.y,direction.z,inverse));
            flight.SetVector("_ShotCorrection",new Vector4(offset.x,offset.y,offset.z,groundScale));
            var parts=unit.GetComponentsInChildren<Renderer>(true);
            foreach(var part in parts) part.SetPropertyBlock(flight);
            return parts;
        }


        int sourceSeat=-1;
        float combatOpacity=1;
        internal float CombatLabel => sourceSeat>=0?combatOpacity:1;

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

        // A hidden material changes from a world tile to a moving back in one frame.
        internal CardPose TakeSetMaterial(int p,int z)
        {
            var tile=tiles[p,z,0];
            var pose=new CardPose(tile.transform);
            counters.Remove(p,z);
            covered[p,z]=null;
            tile.enabled=false;
            return pose;
        }

        public IEnumerator Leave(Ev e,bool swallowed=false,Card recall=null,Ev firstPart=null)
        {
            if(e.Z is not int z || e.P is not int p)yield break;
            counters.Remove(p,z);
            if(covered[p,z]!=null)
            {
                var tile=tiles[p,z,0];
                var start=new CardPose(tile.transform);
                tile.enabled=false;
                covered[p,z]=null;
                // The offering leaves this zone for the seal in Arrival.
                if(e.Why=="return" || e.Why=="fuse" && !e.Wind)yield break;
                yield return Travel(null,p,start,Yard(p),true,true,.64f,consume:true);
                yield break;
            }
            var unit=standing[p,z];
            if(!unit || !unit.gameObject.activeSelf || unit.name!=e.Slug)yield break;
            // A late rig can finish loading just before this unit is paid again.
            // Let the transfer finish writing its materials before fading it out.
            float deadline=Time.time+.75f;
            while(unit && unit.childCount>0 && forming[p,z]==unit && Time.time<deadline)yield return null;
            if(!unit || !unit.gameObject.activeSelf || standing[p,z]!=unit)yield break;
            var print=MountPrint(p,z,reserveSlot:firstPart?.Z==z);
            if(print.InUse)Pieces.HoldMonsters=true;
            else tiles[p,z,0].enabled=false;
            Renderer receipt=null;
            if(recall!=null && !print.InUse)
            {
                // A recall folds the figure back into the card that flies out.
                // Keep rival cards concealed, even before the lift.
                receipt=tiles[p,z,0];
                var to=Slot(p,z);
                receipt.transform.SetPositionAndRotation(to.Point,to.Rotation);
                SetPrint(receipt,recall,p,p==1,false);
                receipt.sharedMaterial.SetFloat(Departing,1);
                receipt.enabled=true;
            }
            // Let the first returning ingredient form beneath the opening dish.
            // The same surface then flies out, even if its model is still loading.
            Renderer unfolding=null;
            if(e.Why=="split" && firstPart is {Hidden:false,Z:int lane})
            {
                unfolding=tiles[p,lane,0];
                unfolding.enabled=false;
                Paper(unfolding,-.23f,inPlace:true);
                SetPrint(unfolding,new Card{Slug=firstPart.Slug},p,false,true);
                // Rise events omit the stance inherited from the dish or knot.
                bool defending=duel.Side[p].Field[lane]?.Pos=="def";
                unfolding.transform.SetPositionAndRotation(Spot(p,z)+Vector3.up*.32f,Flat(defending));
            }
            try { yield return Depart(unit,swallowed?"pit":e.Why,Vector3.zero,recall:receipt,unfolding:unfolding); }
            finally
            {
                if(receipt)
                {
                    receipt.sharedMaterial.SetFloat(Departing,0);
                    receipt.enabled=false;
                }
                if(print.InUse)
                {
                    print.Restore(true);
                    Pieces.HoldMonsters=false;
                }
            }
        }

        // Some rigs have a full defeat, split or binding take. Give the others a weight shift
        // and a grounded departure, keeping rigid pieces intact throughout.
        IEnumerator Depart(Transform body,string why,Vector3 push,System.Action scatter=null,Renderer recall=null,Renderer unfolding=null)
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
            seconds*=payment?1.13f:1.09f;
            if(why=="pit")seconds=.69f;
            if(take!=null)Clip(body,take,seconds,null);
            var start=body.position;
            var original=body.rotation;
            var size=body.localScale;
            var parts=body.GetComponentsInChildren<Renderer>(true);
            var fade=new MaterialPropertyBlock();
            var actor=duel.Facts(body.name);
            float tall=Mathf.Max(.65f,(float)(double)actor.Data.List("max")[2]*size.y);
            bool fallen=why=="battle" && take!=null;
            bool marked=false;
            if(push.sqrMagnitude<.1f)push=-body.forward;
            for(float t=0;t<seconds;t+=Time.deltaTime)
            {
                float f=t/seconds;
                float dissolve=Motion.Ease(f,payment?.18f:fallen?.63f:take!=null?.68f:.56f,1);
                if(unfolding)
                {
                    dissolve=Motion.Ease(t,seconds-.53f,seconds);
                    if(t>=seconds-.36f)
                    {
                        unfolding.enabled=true;
                        Paper(unfolding,t-seconds+.13f,inPlace:true);
                    }
                }
                float recoil=payment?0:Motion.Ease(f,0,why=="battle"?.14f:.31f);
                float lift=payment?Mathf.Sin(Mathf.PI*f)*.52f:Mathf.Sin(Mathf.PI*recoil)*.11f;
                body.position=start+push*((take==null?.56f:.25f)*recoil)+Vector3.up*lift;
                if(recall)
                {
                    float fold=Motion.Ease(f,.08f,.9f);
                    recall.sharedMaterial.SetFloat(Departing,1-Motion.Ease(f,.19f,.73f));
                    body.position=start+Vector3.up*(.13f*Mathf.Sin(f*Mathf.PI));
                    body.localScale=size*(1-.86f*fold);
                    dissolve=Motion.Ease(f,.48f,.91f);
                }
                else if(why=="pit")
                {
                    // The jaws carry the body below the board before they open.
                    float sink=Motion.Ease(f,.045f,.78f);
                    body.position=start-Vector3.up*((tall+1.2f)*sink);
                    dissolve=Motion.Ease(f,.12f,.86f);
                }
                else if(take==null && !payment)
                {
                    float topple=Motion.Ease(f,.06f,.56f);
                    body.rotation=Quaternion.AngleAxis(16*recoil+57*topple,Vector3.Cross(Vector3.up,push))*original;
                    body.position-=Vector3.up*(.13f*topple);
                }
                // Keep the rig full size through contact with the floor. A defeated
                // guard gives way first, leaving the falling body in view.
                float guard=payment?dissolve:Motion.Ease(f,0,.16f);
                fade.SetVector(Dissolve,new Vector4(dissolve,1/tall,guard,0));
                foreach(var part in parts)if(part)part.SetPropertyBlock(fade);
                if(!recall && !marked && f>=(payment?.24f:fallen?.59f:.53f))
                {
                    marked=true;
                    scatter?.Invoke();
                    var ground=body.position;
                    ground.y=.14f;
                    Scatter(new Finish(actor),ground,payment?Vector3.up*1.2f:push*.58f,.82f,payment?6:11,true);
                }
                yield return null;
            }
            foreach(var part in parts)if(part)part.SetPropertyBlock(null);
            body.gameObject.SetActive(false);
            body.SetPositionAndRotation(start,original);
            body.localScale=size;
        }

        // Hold the point of contact for a beat. Push the body before its fall starts.
        IEnumerator Knockout(Transform body,Vector3 direction,System.Action scatter)
        {
            var origin=body.position;
            for(float t=0;body && t<.145f;t+=Time.deltaTime)
            {
                float f=Mathf.Clamp01((t-.043f)/.102f);
                body.position=origin+direction*(.38f*f*(2-f));
                yield return null;
            }
            if(body)yield return Depart(body,"battle",direction,scatter);
        }

        // A stalled download leaves a physical card in the correct slot. Mount it
        // on the same root for the exchange, then restore the permanent table tile.
        readonly struct PrintedFighter
        {
            readonly Transform host,slot;
            readonly CardPose pose;
            readonly Renderer tile;
            public bool InUse => tile;
            public PrintedFighter(Renderer surface,Transform actor)
            {
                tile=surface;
                host=actor;
                slot=surface.transform.parent;
                pose=new CardPose(surface.transform);
                surface.transform.SetParent(host,true);
            }
            public void Restore(bool lost)
            {
                if(!tile || !slot)return;
                tile.transform.SetParent(slot,false);
                tile.transform.SetPositionAndRotation(pose.Point,pose.Rotation);
                tile.transform.localScale=pose.Scale;
                tile.enabled=!lost;
            }
        }

        Renderer departingDish;
        PrintedFighter MountPrint(int seat,int z,bool reserveSlot=false)
        {
            var piece=standing[seat,z];
            var tile=tiles[seat,z,0];
            if(!piece || piece.childCount!=0 || !tile.enabled || covered[seat,z]!=null)return default;
            // A delayed model can still own a print using the formation shader.
            // Finish the handoff before giving its surface to the combat animation.
            EndPaper(seat,z,true);
            if(reserveSlot)
            {
                // On a full row the first ingredient needs this very tile while
                // the unloaded dish is still lifting away as a print.
                var at=tile.transform;
                if(!departingDish)departingDish=Plane("Splitting dish",at.position,1,1,Color.white);
                departingDish.transform.SetPositionAndRotation(at.position,at.rotation);
                departingDish.transform.localScale=at.localScale;
                departingDish.sharedMaterial.CopyPropertiesFromMaterial(tile.sharedMaterial);
                tile.enabled=false;
                tile=departingDish;
                tile.enabled=true;
            }
            return new PrintedFighter(tile,piece);
        }

        public IEnumerator Battle(Ev e,System.Action<Vector3> contact,bool attackerFalls=false,bool targetFalls=false,
            System.Action swing=null,System.Action fall=null,System.Action windup=null)
        {
            int seat=e.P.Value,opponent=e.E=="feud"?seat:1-seat;
            bool Emerging(int p,int z)=>forming[p,z] && forming[p,z].childCount>0;
            float deadline=Time.time+.75f;
            while(Time.time<deadline && (Emerging(seat,e.Z.Value) || e.Target is int zone && Emerging(opponent,zone)))
                yield return null;
            var source=MountPrint(seat,e.Z.Value);
            var guard=e.Target is int t?MountPrint(opponent,t):default;
            Pieces.HoldMonsters=source.InUse || guard.InUse;
            try { yield return Exchange(e,contact,attackerFalls,targetFalls,source.InUse,swing,fall,windup); }
            finally
            {
                sourceSeat=-1;
                source.Restore(attackerFalls);
                guard.Restore(targetFalls);
                Pieces.HoldMonsters=false;
            }
        }
        IEnumerator Exchange(Ev e,System.Action<Vector3> contact,bool attackerFalls,bool targetFalls,bool printed,
            System.Action swingCue,System.Action fall,System.Action windup)
        {
            int p=e.P.Value, other=e.E=="feud"?p:1-p;
            var unit=standing[p,e.Z.Value];
            var target=e.Target.HasValue?standing[other,e.Target.Value]:null;
            var end=target?target.position:e.Target.HasValue?Spot(other,e.Target.Value):new Vector3(0,.08f,other==1?6:-6);
            if(!unit){contact(end);yield break;}
            var actor=duel.Facts(e.Slug);
            var start=unit.position;
            bool ranged=!printed && actor.Data.Text("range")=="ranged";
            var force=new Finish(actor);
            var weapon=Weapon(unit,actor);
            var attack=actor.Data.Map("clips").Map("attack");
            float length=Length(unit,"attack",(float)attack.Number("seconds"));
            float point=Mathf.Clamp((float)attack.Number("hit")/length,.21f,.78f);
            var original=unit.rotation;
            var direction=(end-start).normalized;
            var facing=Quaternion.LookRotation(direction);
            var rival=target?duel.Facts(target.name):null;
            var material=new Finish(rival);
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
            SolidShot solid=null;
            // Traps grow under the defender. An ordinary shot stops at its guard.
            var landing=ranged && actor.Data.Map("shot")?.Yes("planted")==true?goal+direction*rim:goal;
            var shot=ranged?Aim(unit,actor,direction,landing,out solid):System.Array.Empty<Renderer>();
            var rivalPose=target?target.rotation:Quaternion.identity;
            // An unbroken guard stops the tip. Against a falling giant even a small attacker
            // must stay outside its body. A few measured poses need to lean into a thin target.
            float tip=(float)look.Number("tip")*scale;
            float depth=(float)look.Number("deep")*scale;
            float body=(float)look.Number("body")*scale+depth*.30f;
            bool slim=target && targetFalls && tall<1.9f;
            float side=slim?(float)(strike?.Number("side")??0)*scale:0;
            float dip=target && tall<1.9f?Mathf.Max(0,(float)(strike?.Number("dip")??0)-tall*.4f):0;
            float close=(float)((strike?.Number("depth")??0)+(slim?strike?.Number("close")??0:0))*scale;
            bool wraps=(strike?.Number("wrap")??0)>0;
            // A loop closes around the defender. Its outer edge travels past
            // the target, unlike a blade or an attack on the empty lane.
            float loop=(float)actor.Data.Number("reach")*scale;
            float reach=wraps?(target && loop>0?loop:tip):target && !targetFalls?Mathf.Max(tip+shield*.82f,body+shield*.76f):
                Mathf.Max(tip-.06f,body)+bigger*rim*.86f-close;
            float face=direction.x*direction.z<0?1:-1;
            float wide=(float)look.Number("wide")*scale;
            // A straight view down a long spine hides the open jaw. The next
            // lane already gives a side view, so stay quiet on diagonal runs.
            float profile=ranged || printed || wraps ? 0 :
                Motion.Ease(depth,3.5f,5.6f)*Motion.Ease(depth/Mathf.Max(.5f,wide),1.9f,3.1f)*
                Motion.Ease(Mathf.Abs(direction.z),.86f,.995f);
            if(profile>.24f && Mathf.Abs(direction.x)<.08f)
                face=Vector3.Cross(direction,unit.forward).y<0?1:-1;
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
                    "kernelith" or "hardknock" when targetFalls=>.58f,
                    "quickstep" when p==0=>.49f,
                    _=>0
                };
                // The jaws move forward within the final stride. Let the teeth
                // close on the front of the guard from either seat.
                if(!printed && actor.Slug=="regnath")
                    reach=targetFalls?Mathf.Max(reach,tip+.57f*rim-.12f):Mathf.Min(reach,tip+.91f*rim);
                if(!printed && actor.Slug=="megalorn" && targetFalls)reach+=.28f;
                if(p==0)shoulder=Motion.Ease(wide,2.06f,3.65f)*Motion.Ease(Mathf.Abs(direction.z),.65f,.97f);
                else if(actor.Slug=="lodegar")shoulder=1.34f*Motion.Ease(tall,2,3.7f);
                else if(actor.Slug is "rondivane" or "domelet")
                {
                    shoulder=1.10f*Motion.Ease(tall,2,3.7f);
                    // Their beak and horn meet the exposed side of the guard.
                    goal-=(Vector3.Cross(direction,Vector3.up)*(face*.91f)+direction*.27f)*shoulder;
                }
                else if(actor.Slug=="sarakappa")shoulder=.76f;
                // Shift the striking arm to the edge of a shield where a direct
                // line would hide one of the two faces behind the other.
                float clear=actor.Slug switch {
                    "snaptome" when p==1 && targetFalls=>1.12f,
                    "crostaceus" or "filandrel" when p==1 && targetFalls=>.97f,
                    "rotorix" when p==0 && targetFalls=>1.31f,
                    "pipraptor" when p==0 && targetFalls=>.63f,
                    "kernelith" or "hardknock" when p==0 && targetFalls=>.71f,
                    "skyhook" or "ovember" when p==0=>.92f,
                    "quickstep" or "lamnette" when p==0=>.68f,
                    "gelbit" when p==1 && targetFalls=>.64f,
                    _=>0
                };
                shoulder=Mathf.Max(shoulder,clear);
            }
            // Approach the exposed shoulder when either silhouette would hide the other.
            // Feet follow a straight path. The strike still points at the centre of the target.
            if(shoulder>0)
            {
                side-=face*shoulder*1.21f;
                reach+=.42f*shoulder;
            }
            bool tyrant=!printed && actor.Slug=="regnath";
            bool shark=!printed && actor.Slug=="megalorn";
            reach=Mathf.Clamp(reach,.45f,Vector3.Distance(start,end)-.14f);
            var strikeAxis=direction;
            if(target && profile>.01f && shoulder<=0)
            {
                // A straight line to an open shoulder keeps the jaws and the
                // defender visible together. Pivot around the bite, keeping reach.
                var row=duel.Side[p].Field;
                int zone=e.Z.Value;
                bool crowded=zone>0 && row[zone-1]!=null || zone+1<Rule.Zones && row[zone+1]!=null;
                float angle=(crowded?9:p==0?23:17)*profile;
                strikeAxis=Quaternion.AngleAxis(-face*angle,Vector3.up)*direction;
                facing=Quaternion.LookRotation(strikeAxis);
            }
            var stop=end-strikeAxis*reach+Vector3.Cross(strikeAxis,Vector3.up)*side;
            if(actor.Slug=="hushby")stop+=Vector3.up*guardHeight;
            if(shoulder>0)facing=Quaternion.Slerp(facing,Quaternion.LookRotation(end-stop),.64f);
            float mass=Motion.Ease(Mathf.Max(tall,attackerHeight),2.3f,4.2f);

            if(!spark)
            {
                spark=Plane("Contact",goal,1,1,Color.white);
                spark.sharedMaterial.shader=Resources.Load<Shader>("Impact");
                spark.enabled=false;
            }
            var mat=spark.sharedMaterial;
            mat.color=Color.Lerp(force.tone,material.tone,.25f);

            bool walking=!ranged && Length(unit,"walk",0)>0;
            float prepare=Motion.Windup(actor,walking);
            if(walking)Clip(unit,"walk",.60f,null);
            float swing=Motion.Strike(length,point);
            float hit=prepare+point*swing;
            float rush=Mathf.Min((hit-prepare)*.68f,Mathf.Clamp(.35f+.017f*Vector3.Distance(start,stop),.36f,.52f));
            // An aligned jaw is nearly a full row long. Get behind the toes
            // before turning into the defender and close the last gap in one snap.
            if(tyrant)rush*=.81f;
            float launch=hit-rush;
            float load=tyrant?Mathf.Lerp(.85f,1.48f,profile):Mathf.Min(.24f,Vector3.Distance(start,stop)*.12f);
            float finish=prepare+swing+.18f;
            float guard=target?Mathf.Clamp(Length(target,"defend",2)*.72f,1.25f,1.77f):0;
            var window=rival?.Data.Map("clips").Map("defend").List("guard");
            float braceAt=window==null?.36f:Mathf.Lerp((float)(double)window[0],(float)(double)window[1],.34f)
                /Length(target,"defend",2);
            float brace=Mathf.Max(0,hit-guard*braceAt);
            finish=Mathf.Max(finish,brace+guard);
            bool stepsBack=!ranged && !attackerFalls && Length(unit,"back",0)>0;
            float backAt=prepare+swing*.84f;
            if(stepsBack)finish=Mathf.Max(finish,backAt+Mathf.Clamp(Length(unit,"back",.84f)*.82f,.56f,.92f));
            float release=hit+.21f;
            bool circle=shark && !attackerFalls;
            if(circle)finish+=.27f;
            float bankSide=direction.x*direction.z<0?-1:1;
            var across=Vector3.Cross(Vector3.up,direction)*bankSide;
            float curve=shark && target?Motion.Ease(Mathf.Abs(direction.x),.24f,.77f):0;
            float turnIn=Mathf.Lerp(prepare+.13f,launch-.04f,profile);
            float turnOut=Mathf.Lerp(finish-.42f,Mathf.Max(release,backAt-.19f),profile);
            sourceSeat=p;
            bool striking=false,touched=false,returning=false,braced=false,gathered=false,released=false;
            Coroutine down=null,lost=null;
            // On a trade the first body to shed fragments supplies one shared cue.
            void ScatterOnce(){fall?.Invoke();fall=null;}
            for(float t=0;t<finish;t+=Time.deltaTime)
            {
                // Ease the guard and the attacker into the strike together.
                float lean=Motion.Ease(t,0,launch+.09f+.10f*profile)*(1-Motion.Ease(t,release,finish));
                combatOpacity=1-Motion.Ease(t,0,.18f)*(1-Motion.Ease(t,finish-.21f,finish));
                if(!striking && t>=prepare)
                {
                    striking=true;
                    if(Clip(unit,"attack",swing) && !printed && t<hit-.23f)windup?.Invoke();
                }
                if(!gathered && t>=(ranged?hit-.44f:launch))
                {
                    gathered=true;
                    if(!printed)PrepareBlow(force,weapon,unit,direction,ranged);
                }
                if(!target && t>=hit-.47f && t<hit+.47f)Ward(other,goal,direction,t-hit);
                if(!released && t>=hit-.23f)
                {
                    released=true;
                    if(!printed && t<hit)
                    {
                        swingCue?.Invoke();
                        if(actor.Slug=="drakhavn" && weapon && hit-t>.065f)
                            SailLight(weapon.position,goal,direction,hit-t);
                        if(actor.Slug=="cinderin" && weapon && hit-t>.05f)
                            EmberTrail(weapon.position,goal,hit-t);
                    }
                }
                if(target && (!touched || !targetFalls))
                {
                    target.rotation=Quaternion.Slerp(rivalPose,Quaternion.LookRotation(-direction),lean);
                    if(!braced && t>=brace)
                    {
                        braced=true;
                        Clip(target,"defend",guard,Rest(target,e.Pos=="def"));
                    }
                    float shove=Motion.Ease(t,hit+.04f,hit+.168f)*(1-Motion.Ease(t,hit+.235f,hit+.64f));
                    target.position=end+direction*(shove*Mathf.Clamp(.91f/(tall+.48f),.17f,.53f));
                }
                if(!touched || !attackerFalls)
                {
                    float turn=Motion.Ease(t,0,turnIn)*(1-Motion.Ease(t,turnOut,finish));
                    unit.rotation=Quaternion.Slerp(original,facing,turn)*Quaternion.Euler(
                        Mathf.Atan2(dip,reach)*Mathf.Rad2Deg*lean,0,0);
                    if(!ranged)
                    {
                        float advance=Motion.Drive(t,launch,hit);
                        if(tyrant)advance*=.38f+.62f*advance;
                        float plant=Motion.Ease(t,.022f,tyrant?launch*.58f:launch)*(1-advance);
                        float recoil=Motion.Ease(t,hit+.043f,hit+.17f)*(1-Motion.Ease(t,release,finish));
                        float retreat=Motion.Ease(t,stepsBack?backAt-.22f:release,finish);
                        unit.position=Vector3.Lerp(start,stop,advance-retreat)
                            -direction*(load*plant+(targetFalls?.052f:.17f)*recoil);
                        if(actor.Deck=="Topology")
                            unit.position+=Vector3.Cross(Vector3.up,direction)*Mathf.Sin((advance+retreat)*Mathf.PI)*.84f;
                        if(curve>0 && t<hit)
                        {
                            // Approach a far target from its own lane, outside the row of bystanders.
                            float sweep=curve*Motion.Ease(t,0,launch)*(1-advance*advance);
                            unit.position+=across*(1.15f*sweep);
                            unit.rotation*=Quaternion.Euler(0,bankSide*32*sweep,-13*sweep*bankSide);
                        }
                        if(circle && t>release)
                        {
                            // Follow the bite into a bank, swim home head first and
                            // turn again just before reaching the resting position.
                            float s=Mathf.InverseLerp(release,finish,t);
                            float home=Motion.Ease(s,.09f,.93f);
                            float arc=Mathf.Sin(Mathf.PI*home);
                            float outTurn=Motion.Ease(s,.01f,.36f),inTurn=Motion.Ease(s,.64f,1);
                            var course=Quaternion.AngleAxis(172*bankSide*outTurn,Vector3.up)*facing;
                            float roll=bankSide*(Mathf.Sin(Mathf.PI*outTurn)*22-Mathf.Sin(Mathf.PI*inTurn)*17);
                            unit.rotation=Quaternion.Slerp(course,original,inTurn)*Quaternion.Euler(-6*arc,0,roll);
                            unit.position=Vector3.Lerp(stop,start,home)+across*(1.17f*arc)+Vector3.up*(.43f*arc)
                                -direction*((targetFalls?.052f:.17f)*recoil);
                        }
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
                        // The kingfisher stops at the near rim of a water shield.
                        // A flash at the centre would leave daylight at its beak.
                        if(weapon && actor.Slug=="alcyrix" && guardHeight>0 && !targetFalls)
                            goal=Vector3.Lerp(goal,weapon.position+direction*(.76f*scale),.87f);
                        BreakGuard(force,material,goal,direction,mass,targetFalls || !target,!target);
                        contact(end);
                        if(target && targetFalls)
                        {
                            counters.Remove(other,e.Target.Value);
                            down=StartCoroutine(Knockout(target,direction,ScatterOnce));
                        }
                        else if(target)Clip(target,"hit",1.15f,Rest(target,e.Pos=="def"));
                        if(attackerFalls)
                        {
                            counters.Remove(p,e.Z.Value);
                            lost=StartCoroutine(Knockout(unit,-direction,ScatterOnce));
                        }
                    }
                    float k=Mathf.Clamp01((t-hit)/.39f);
                    mat.SetFloat(Burst,k);
                    float slash=Mathf.Atan2(Vector3.Dot(direction,Eye.transform.up),Vector3.Dot(direction,Eye.transform.right));
                    spark.transform.SetPositionAndRotation(goal,Eye.transform.rotation*Quaternion.Euler(0,0,slash*Mathf.Rad2Deg));
                    spark.transform.localScale=Vector3.one*((1.55f+.65f*mass)+k);
                    spark.enabled=k<1 && !force.quiet;
                }
                yield return null;
            }
            sourceSeat=-1;
            spark.enabled=false;
            if(ward)ward.enabled=false;
            foreach(var part in shot)if(part)part.SetPropertyBlock(null);
            if(solid)solid.enabled=false;
            if(target && !targetFalls)target.SetPositionAndRotation(end,rivalPose);
            if(!attackerFalls)unit.SetPositionAndRotation(start,original);
            if(down!=null)yield return down;
            if(lost!=null)yield return lost;
        }
    }
}
