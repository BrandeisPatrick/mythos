using System.Collections;
using Mythos.Rules;
using UnityEngine;

namespace Mythos
{
    // A played card is a single 3D object. Both ends use the real camera, including its safe area.
    public sealed partial class Board
    {
        internal readonly struct CardPose
        {
            public readonly Vector3 Point, Scale;
            public readonly Quaternion Rotation;
            public CardPose(Vector3 point, Vector3 scale, Quaternion rotation)
            { Point=point; Scale=scale; Rotation=rotation; }
            public CardPose(Transform t) : this(t.position,t.localScale,t.rotation) {}
        }

        internal CardPose ScreenCard(Vector2 center,float width,float height,float tilt=0)
        {
            const float depth=23;
            float pixel=2*depth*Mathf.Tan(Eye.fieldOfView*Mathf.Deg2Rad*.5f)/Eye.pixelHeight;
            return new CardPose(Eye.ScreenToWorldPoint(new Vector3(center.x,center.y,depth)),
                new Vector3(width*pixel,height*pixel,1), Eye.transform.rotation*Quaternion.Euler(0,0,-tilt));
        }

        static Quaternion Flat(bool sideways) => Quaternion.Euler(0,sideways?90:0,0)*Quaternion.Euler(90,0,0);
        internal CardPose Slot(int p,int z,bool rear=false,bool sideways=false)
            => new CardPose(Spot(p,z,rear),tiles[p,z,rear?1:0].transform.localScale,Flat(sideways));
        internal CardPose DeckTop(int p,bool extra=false) => new CardPose(stacks[p,extra?1:0].transform);
        internal CardPose FieldSlot(int p) => new CardPose(grounds[p].transform);
        internal static CardPose Yard(int p) => new CardPose(Grave(p)+Vector3.up*.47f,new Vector3(.92f,1.32f,1),Flat(false));

        Renderer travelling,cutout,landing,outline;
        readonly Transform[,] forming=new Transform[2,Rule.Zones];
        readonly float[,] returningAt=new float[2,Rule.Zones];
        static readonly int Transfer=Shader.PropertyToID("_Transfer");
        static readonly int Impression=Shader.PropertyToID("_Impression");
        static readonly int Departing=Shader.PropertyToID("_Departing");
        Shader paper,painted;
        internal Transform MovingCard => travelling && travelling.enabled?travelling.transform:null;
        int entrySeat=-1,entryZone=-1;
        float entryTime,labelAfter;
        // Some authored run-ups begin behind the hand. Join at the last stride
        // into the print and give the remaining motion the full entrance time.
        // Moving the container backwards during a plant would slide the feet.
        static bool BeginInSlot(string slug,Animation animation)
        {
            // Frames in the original 30 Hz tracks, independent of display rate.
            int frame=slug switch {
                "tricerion"=>14, "ankylord"=>9, "pipraptor"=>8,
                "lodegar"=>23, "torquebull"=>16, "quartermane"=>9,
                "skirrow"=>11, "arcwright"=>11, "bastigon"=>24,
                "skaldvegg"=>14, "ursvald"=>14, "dawnkeel"=>34,
                "finnarel"=>10, "serrath"=>9, "lamnette"=>10, "aurippos"=>12,
                "corvantis"=>14, "polarion"=>8, "rotorix"=>16,
                "hardknock"=>14, "quickstep"=>19,
                // Take the kingfisher from underwater through the surface once.
                // Join descending machines when their fins clear the far rail.
                "alcyrix"=>21, "tytonelle"=>13, "hrafnor"=>9, "trochelios"=>13,
                "salvard"=>12, "coilopter"=>11, "behemotor"=>10,
                "catafalco"=>10, "foliander"=>10, "sondelle"=>14, "kartouche"=>14, _=>0
            };
            if(frame==0)return false;
            var clip=animation["summon"];
            float start=frame/30f;
            if(clip==null || clip.length<start+.65f)return false;
            clip.time=start;
            clip.speed=(clip.length-start)/Motion.Entrance(clip.length);
            animation.Sample();
            return true;
        }

        // Anchor the rig's own initial offset at the card while the body leaves the zone.
        // Scale its container uniformly so joints, weapons and counterweights stay attached.
        static IEnumerator Emerge(Transform body,Transform model,Vector3 zone,float length,float highUntil,float first,float rise)
        {
            // Preserve the two airborne aces' complete wing beats. Their launch
            // displacement lives on different joints, below differently scaled parents.
            Transform flight=null;
            AnimationState take=null;
            bool ship=body.name=="drakhavn";
            if(first>.5f && length>.32f && (ship || body.name=="glacendra"))
            {
                var animation=model.GetComponent<Animation>();
                if(animation && animation.IsPlaying("summon"))
                {
                    string joint=ship?"body":"root";
                    foreach(var bone in model.GetComponentsInChildren<Transform>(true))
                        if(bone.name==joint){flight=bone;break;}
                    if(flight)take=animation["summon"];
                }
            }
            while(model.parent!=body && model.parent)model=model.parent;
            var size=model.localScale;
            var end=model.localPosition;
            var start=body.InverseTransformPoint(zone);
            float span=Mathf.Max(length,highUntil+.42f);
            // Start the flagship at the bank in its flight. Lift its rigid
            // hull out of the print as the nose pitches toward the opponent.
            bool launch=body.name=="dawnkeel" && length>.32f;
            if(launch)span=Mathf.Max(span,.81f);
            float touchdown=ship?41/30f:24/30f;
            if(take!=null)span=Mathf.Max(span,touchdown/Mathf.Max(.1f,take.speed)+.04f);
            for(float t=0;model && t<span;t+=Time.deltaTime)
            {
                float f=Motion.Ease(t,0,length);
                // Stay folded at the top of a long spiral or assembly. Finish opening on the descent.
                if(highUntil>0)
                {
                    float opening=body.name is "campanorex" or "polarion" or "quadrixel"?.22f:body.name=="clubossus"?.33f:.57f;
                    f*=Mathf.Lerp(opening,1,Motion.Ease(t,highUntil,highUntil+.42f));
                }
                model.localScale=size*Mathf.Lerp(first,1,f);
                model.localPosition=Vector3.Lerp(start,end,f);
                // The same ground plane that carries the print occludes the rising body.
                // Move the complete skeleton so the silhouette and its shadow stay together.
                float up=Motion.Ease(t,0,.37f);
                model.position-=Vector3.up*(rise*(1-up));
                // A wake, a blade or an open jaw breaks the surface before the leap.
                if(length>.32f && body.name is "lamnette" or "finnarel" or "serrath")
                    model.position+=Vector3.up*(.39f*(1-Motion.Ease(t,.36f,.74f)));
                if(launch)model.position-=Vector3.up*(3.36f*(1-Motion.Ease(t,.05f,.81f)));
                if(flight && take!=null && take.enabled && take.time<touchdown)
                {
                    // Compress the long sideways approach and the high dive, leaving
                    // forward gliding, sail flex, rider and touchdown intact.
                    var rest=ship?new Vector3(0,1.1f,-.3f):Vector3.zero;
                    var offset=flight.parent.TransformVector(flight.localPosition-rest);
                    float fade=1-Motion.Ease(take.time,touchdown*.68f,touchdown);
                    offset.x*=ship?.94f:.62f;
                    offset.y=Mathf.Max(0,offset.y)*(ship?.42f:.57f);
                    offset.z=0;
                    model.position-=offset*fade;
                }
                yield return null;
            }
            if(!model)yield break;
            model.localScale=size;
            model.localPosition=end;
        }

        internal float LabelWeight(int seat,int zone)
        {
            if(returningAt[seat,zone]>0)return Motion.Ease(Time.time-returningAt[seat,zone],.20f,.49f);
            if(seat==veiledSeat && zone==veiledZone)return veilLabel;
            if(veiledSeat==0 && seat==1 && zone==Rule.Zones-1-veiledZone)return veilBehind;
            return seat==entrySeat && zone==entryZone?Motion.Ease(entryTime,labelAfter,labelAfter+.29f):1;
        }

        internal float TallClearance(int zone) => !Tall(0,zone)?0:
            entrySeat==0 && entryZone==zone?Motion.Ease(entryTime,0,.24f):1;
        static readonly int Progress=Shader.PropertyToID("_Progress");

        void SetPrint(Renderer tile,Card card,int p,bool concealed,bool pin)
        {
            var mat=tile.sharedMaterial;
            mat.color=concealed?back:Color.white;
            mat.mainTexture=concealed?art.Get("back"):pin?art.BoardFace(card,duel.Side[p].Style):art.Face(card,duel.Side[p].Style);
            FrameCard(mat,concealed?null:card);
        }

        void FlightPrint(Card card,int p,bool hidden)
        {
            SetPrint(travelling,card,p,hidden,false);
            cutout.enabled=false;
            if(hidden || !Art.HasCutout(card))return;
            var key=Art.Key(card,duel.Side[p].Style);
            var over=Book.Data.Map("over").List(key);
            if(over==null)return;
            float N(int i)=>(float)(double)over[i];
            var t=cutout.transform;
            t.localScale=new Vector3(N(2)/100,N(3)/145.8f,1);
            t.localPosition=new Vector3((N(0)+N(2)*.5f)/100-.5f,.5f-(N(1)+N(3)*.5f)/145.8f,-.008f);
            cutout.sharedMaterial.mainTexture=art.Get("over/"+key);
            cutout.enabled=true;
        }

        void Ring(Vector3 at,float progress,bool placing=false,Quaternion? face=null)
        {
            if(!landing)
            {
                landing=Plane("Landing",at,3.42f,3.42f,Color.white);
                landing.sharedMaterial.shader=Resources.Load<Shader>("Landing");
            }
            landing.transform.SetPositionAndRotation(at+Vector3.up*.008f,face??Flat(false));
            var mat=landing.sharedMaterial;
            int queue=placing?2002:3000;
            if(mat.renderQueue!=queue)mat.renderQueue=queue;
            mat.SetFloat(Progress,progress);
            landing.enabled=progress>0 && progress<1;
        }

        // Seconds relative to contact and amount handed over to the model.
        // Draw the print after the floor but before the monster and its shadow.
        void Paper(Renderer surface,float at,float lifted=0,bool inPlace=false)
        {
            var mat=surface.sharedMaterial;
            if(!paper)paper=Resources.Load<Shader>("Formation");
            if(mat.shader!=paper)mat.shader=paper;
            mat.SetVector(Impression,new Vector4(at,lifted,inPlace?1:0,0));
        }

        void EndPaper(int p,int z,bool keep)
        {
            forming[p,z]=null;
            var tile=tiles[p,z,0];
            if(paper && tile.sharedMaterial.shader==paper)
            {
                if(!painted)painted=Resources.Load<Shader>("Painted");
                var mat=tile.sharedMaterial;
                mat.shader=painted;
                mat.SetFloat("_Flat",1);
            }
            tile.enabled=keep;
        }

        bool StillForming(int p,int z,Card card)
        {
            var owner=forming[p,z];
            return owner && card!=null && !card.Hidden && units.TryGetValue(card.Id,out var go)
                && go && go.transform==owner && keys[card.Id]==card.Slug;
        }

        // A ready rig may still be under the floor or folded to a point. Sample the
        // moving skeleton rather than the import bounds, which include every pose.
        static Transform[] BodyBones(Renderer[] parts)
        {
            SkinnedMeshRenderer body=null;
            foreach(var part in parts)
                if(part is SkinnedMeshRenderer mesh && mesh.sharedMesh &&
                   (!body || mesh.sharedMesh.vertexCount>body.sharedMesh.vertexCount))body=mesh;
            if(!body)return System.Array.Empty<Transform>();
            return System.Array.FindAll(body.bones,b=>b && !b.name.StartsWith("fx"));
        }

        static bool AboveTable(Transform[] bones,float top,float size)
        {
            int needed=Mathf.Max(1,Mathf.CeilToInt(.22f*bones.Length));
            float floor=.10f+Mathf.Min(.52f,.11f*top);
            foreach(var bone in bones)
                if(bone && bone.position.y>floor && Mathf.Abs(bone.lossyScale.y)>.25f*size && --needed==0)
                    return true;
            return bones.Length==0;
        }

        // Each actual host takes ownership of its own print. A late import can
        // finish after another slot has begun its entrance, even for the same slug.
        IEnumerator TransferPrint(int p,int z,Transform owner,Animation animation,float top,bool summon)
        {
            var model=animation?animation.transform:owner;
            while(model!=owner && model.parent && model.parent!=owner)model=model.parent;
            var parts=model.GetComponentsInChildren<Renderer>(true);
            var ink=new MaterialPropertyBlock();
            bool unfolding=summon && owner.name is "regnath" or "glacendra";
            float form=unfolding?.39f:.29f,end=unfolding?.61f:.53f;
            var tile=tiles[p,z,0];
            var clip=summon && animation?animation["summon"]:null;
            var bones=clip==null?System.Array.Empty<Transform>():PlateBones(p,z,owner,parts);
            float limit=clip==null?0:Mathf.Min(1.48f,Motion.Entrance(clip.length)-end-.12f);
            float held=0;
            bool waiting=bones.Length>0;
            bool raised=false;
            for(float t=0;owner && forming[p,z]==owner;t+=Time.deltaTime)
            {
                if(waiting && t>0)
                {
                    waiting=t<limit && !AboveTable(bones,top,owner.localScale.y);
                    if(waiting)held=t;
                }
                float visible=t-held;
                if(visible>=end)break;
                if(summon && entrySeat==p && entryZone==z)entryTime=visible;
                if(!raised && visible>=.025f && !waiting)
                {
                    raised=true;
                    RiseEffects(owner,Spot(p,z),duel.Facts(owner.name),top);
                }
                float reveal=Mathf.Clamp01(Mathf.Min(t,.16f+visible)/form);
                ink.SetVector(Transfer,new Vector4(reveal,Mathf.Max(.18f,top*.22f),0,1));
                foreach(var part in parts)if(part)part.SetPropertyBlock(ink);
                Paper(tile,.36f+t,Motion.Ease(visible,.095f,end));
                yield return null;
            }
            foreach(var part in parts)if(part)part.SetPropertyBlock(null);
            if(owner && forming[p,z]==owner)
            {
                if(summon && entrySeat==p && entryZone==z)entryTime=end;
                EndPaper(p,z,false);
            }
        }

        // An out-of-frame cutout joins the face on the way down. The same UVs
        // and material parameters continue on the slot on the next frame.
        void Approach(Card card,int p,CardPose to,bool hidden,float at)
        {
            if(!outline)
            {
                outline=Plane("Card contact",to.Point,1,1,Color.white);
                outline.enabled=false;
            }
            if(!outline.enabled)
            {
                var t=outline.transform;
                t.SetPositionAndRotation(to.Point,to.Rotation);
                t.localScale=to.Scale;
                travelling.sharedMaterial.renderQueue=2006;
                cutout.sharedMaterial.renderQueue=2007;
                Paper(outline,at);
                SetPrint(outline,card,p,hidden,false);
                outline.enabled=true;
            }
            Paper(outline,at);
            travelling.sharedMaterial.SetFloat(Departing,Motion.Ease(at,-.016f,0));
            cutout.sharedMaterial.SetFloat(Departing,Motion.Ease(at,-.128f,-.022f));
        }

        // Turn a concealed card edge-on before exchanging textures. Opposing draws and sets never need a face.
        internal IEnumerator Travel(Card card,int p,CardPose from,CardPose to,bool backAtStart,bool backAtEnd,
            float duration,bool mark=false,bool consume=false,System.Action<string> land=null)
        {
            if(!travelling)
            {
                travelling=Plane("In flight",Vector3.zero,1,1,Color.white);
                cutout=Plane("Over the rim",Vector3.zero,1,1,Color.white);
                cutout.transform.SetParent(travelling.transform,false);
                cutout.transform.localRotation=Quaternion.identity;
            }
            var piece=travelling.transform;
            travelling.enabled=true;
            bool flip=backAtStart!=backAtEnd, swapped=false;
            FlightPrint(card,p,backAtStart);
            bool place=mark || land!=null;
            float startDepth=Eye.WorldToScreenPoint(from.Point).z;
            float endDepth=Eye.WorldToScreenPoint(to.Point).z;
            float bank=Mathf.Clamp(Vector3.Dot(to.Point-from.Point,Eye.transform.right)*-1.58f,-12,12);
            float height=Mathf.Clamp(Vector3.Distance(from.Point,to.Point)*.071f,.38f,1.1f);
            // The rival hand is already at the top edge. Pull the discard down into view.
            bool discard=p==1 && consume && backAtEnd;
            bool top=p==1 && Eye.WorldToViewportPoint(from.Point).y>.90f;
            var arc=discard?-Eye.transform.up*1.08f:top?-Eye.transform.up*.18f:Vector3.up*height;
            float cue=duration-(backAtEnd?.145f:.052f);
            for(float time=0;time<duration;time+=Time.deltaTime)
            {
                float t=time/duration;
                // Ease the projected path. A world-space lerp front-loads the
                // travel as soon as a card leaves the near plane of the hand.
                float progress=place?.64f*Motion.Ease(t,.115f,.875f)+.36f*t*t:
                    Mathf.SmoothStep(0,1,t);
                float f=progress*startDepth/Mathf.Lerp(endDepth,startDepth,progress);
                // Rock the leading edge first. The last rotation and height
                // come down together while the card still has forward speed.
                float lift=place?Motion.Ease(t,0,.30f)*(1-t*t*t):4*progress*(1-progress);
                if(land!=null && time>=cue)
                {
                    land(backAtEnd?"set":"card_down");
                    cue=float.PositiveInfinity;
                }
                float turn=flip?Mathf.SmoothStep(0,1,(t-.14f)/.60f):0;
                if(!swapped && turn>=.5f)
                {
                    swapped=true;
                    FlightPrint(card,p,backAtEnd);
                }
                var rotation=Quaternion.Slerp(from.Rotation,to.Rotation,f);
                // Finish a concealed turn before even looking up its artwork.
                if(mark && (!flip || swapped) && time>=duration-.23f)
                    Approach(card,p,to,backAtEnd,time-duration);
                var point=Vector3.Lerp(from.Point,to.Point,f)+arc*lift;
                if(mark && t>.11f)
                {
                    // Project onto the playing surface. The higher the stock,
                    // the wider and softer the shadow beneath its leading edge.
                    Vector3 ray=point-Eye.transform.position;
                    float plane=(to.Point.y-point.y)/Mathf.Min(-.01f,ray.y);
                    Vector3 floor=point+ray*plane;
                    floor+=new Vector3(.29f,0,-.65f)*lift;
                    Ring(floor,.40f*Mathf.InverseLerp(.11f,1,t),true,to.Rotation);
                }
                rotation*=Quaternion.Euler((place?-14:-8)*lift,0,bank*lift);
                float scale=1+(place?.068f:.025f)*lift;
                if(consume && !backAtEnd && card?.Kind!=null)
                {
                    // Preserve the screen-space arc while keeping a spent spell
                    // in front of the bodies it crosses on the way to the centre.
                    float nearer=1-.36f*Motion.Ease(t,.025f,.47f);
                    point=Vector3.Lerp(Eye.transform.position,point,nearer);
                    scale*=nearer;
                }
                piece.SetPositionAndRotation(point,flip?FlipAtEdge(rotation,point,turn,swapped):rotation);
                if(consume)scale*=1-Mathf.SmoothStep(0,1,(t-.69f)/.31f);
                piece.localScale=Vector3.Lerp(from.Scale,to.Scale,f)*scale;
                yield return null;
            }
            if(land!=null && !float.IsPositiveInfinity(cue))land(backAtEnd?"set":"card_down");
            if(mark)
            {
                Approach(card,p,to,backAtEnd,0);
                travelling.sharedMaterial.SetFloat(Departing,0);
                cutout.sharedMaterial.SetFloat(Departing,0);
                travelling.sharedMaterial.renderQueue=-1;
                cutout.sharedMaterial.renderQueue=-1;
            }
            travelling.enabled=cutout.enabled=false;
        }

        // A travelling card crosses the 3D table and then the last layer of the hand.
        // Reproject the same quad when it intersects the fan so a neighbour's cutout
        // cannot draw over it. The face and the cutout have different local transforms.
        internal void AboveHand(Material card)
        {
            if(Event.current.type!=EventType.Repaint || !MovingCard)return;
            var view=GL.GetGPUProjectionMatrix(Eye.projectionMatrix,false)*Eye.worldToCameraMatrix;
            void Layer(Renderer surface)
            {
                var mat=surface.sharedMaterial;
                var ink=mat.color;
                ink.a*=1-mat.GetFloat("_Departing");
                if(ink.a<=.001f || !mat.mainTexture)return;
                card.SetFloat("_World",1);
                card.SetMatrix("_Project",view*surface.localToWorldMatrix);
                card.SetColor("_Tint",ink);
                card.SetFloat("_Printed",mat.GetFloat("_Framed"));
                if(mat.GetFloat("_Framed")>.5f)
                {
                    card.SetTexture("_Frame",mat.GetTexture("_Frame"));
                    card.SetTexture("_Mask",mat.GetTexture("_Mask"));
                    card.SetVector(Art.PrintUV,mat.GetVector(Art.PrintUV));
                }
                Graphics.DrawTexture(new Rect(0,0,4,4),mat.mainTexture,card);
            }
            Layer(travelling);
            if(cutout && cutout.enabled)Layer(cutout);
        }

        internal void Lift(int p,int z,bool rear) => tiles[p,z,rear?1:0].enabled=false;

        internal void LandSpell(int p,int z,Card card) => SpellSlot(p,z,card,landing:true);

        // A split sends the original materials out from the same place.
        // Deal the longest paths first so the centre can settle between them.
        internal IEnumerator ReturnMaterials(int p,int from,System.Collections.Generic.List<(int zone,Card card)> parts,
            System.Action<int,Card> landed,System.Action<string> sound)
        {
            var origin=Spot(p,from);
            parts.Sort((a,b)=>{
                int longest=Mathf.Abs(b.zone-from).CompareTo(Mathf.Abs(a.zone-from));
                return longest==0?a.zone.CompareTo(b.zone):longest;
            });
            var lead=tiles[p,parts[0].zone,0];
            bool unfolded=lead.enabled && lead.sharedMaterial.shader==paper;
            const float travel=.58f,interval=.108f;
            float final=travel+interval*(parts.Count-1);
            int seated=0;
            var bypass=new float[parts.Count];
            for(int i=0;i<parts.Count;i++)
            {
                var (z,card)=parts[i];
                // Leave occupied lanes clear. Take the open strip between
                // the teams when a distant slot is the only place left.
                for(int k=Mathf.Min(from,z)+1;k<Mathf.Max(from,z);k++)
                    if(standing[p,k] || covered[p,k]!=null)bypass[i]=p==0?2.48f:-2.68f;
                var tile=tiles[p,z,0];
                covered[p,z]=null;
                if(i==0 && unfolded)continue;
                Paper(tile,-.23f,inPlace:true);
                SetPrint(tile,card,p,false,true);
                tile.enabled=false;
            }
            sound("unfold");
            for(float t=0;t<final+.74f || seated<parts.Count;t+=Time.deltaTime)
            {
                for(int i=seated;i<parts.Count;i++)
                {
                    var (z,card)=parts[i];
                    float elapsed=t-interval*i;
                    if(elapsed<0)break;
                    var tile=tiles[p,z,0];
                    var goal=Spot(p,z);
                    float f=Motion.Ease(elapsed,0,travel);
                    float arc=Mathf.Sin(f*Mathf.PI);
                    var pos=Vector3.Lerp(origin,goal,f)+Vector3.up*(arc*.66f+(1-f)*.32f);
                    pos.z+=bypass[i]*Mathf.Min(1,arc*1.37f);
                    var rot=Flat(card.Pos=="def")*Quaternion.Euler(-12*arc,0,Mathf.Sign(goal.x-origin.x)*arc*9);
                    tile.transform.SetPositionAndRotation(pos,rot);
                    Paper(tile,elapsed+(i==0 && unfolded?.13f:-.19f),inPlace:true);
                    tile.enabled=true;
                    if(elapsed<travel)continue;
                    tile.transform.SetPositionAndRotation(goal,Flat(card.Pos=="def"));
                    returningAt[p,z]=Time.time;
                    landed(z,card);
                    Place(p,z,card,false,fromSplit:true);
                    if(i==0 || i==parts.Count-1)sound("lay");
                    seated++;
                }
                yield return null;
            }
            foreach(var (z,_) in parts)returningAt[p,z]=0;
        }

        internal IEnumerator LandMonster(int p,int z,Card card,bool intro,System.Action<string> sound=null,bool callsToken=false)
        {
            entrySeat=p;
            entryZone=z;
            // A revealed defender already has a readable plate from the turn of the card.
            entryTime=intro?0:1;
            labelAfter=intro && !card.Hidden?card.Slug switch {
                "drakhavn"=>1.04f, "glacendra"=>.93f, _=>.38f
            }:.38f;
            var tile=tiles[p,z,0];
            tile.transform.rotation=Flat(card.Pos=="def");
            bool fromFlight=outline && outline.enabled;
            forming[p,z]=null;
            if(fromFlight)outline.enabled=false;
            Paper(tile,0);
            SetPrint(tile,card,p,card.Hidden,true);
            tile.enabled=true;
            covered[p,z]=card.Hidden?card:null;
            // Returns and tokens can arrive without a preceding flight.
            // A revealed defender's face was already readable during the flip.
            float start=fromFlight?0:intro?-Motion.FormCard:.10f;
            const float seated=Motion.Seat;
            for(float t=start;t<seated;t+=Time.deltaTime)
            {
                Paper(tile,t,inPlace:intro && !fromFlight);
                if(fromFlight || intro)
                    Ring(Spot(p,z),fromFlight?.40f+.60f*Motion.Ease(t,0,seated):Motion.Ease(t,start,seated),true,tile.transform.rotation);
                yield return null;
            }
            Paper(tile,.36f);
            Ring(Spot(p,z),1);
            if(card.Hidden)
            {
                EndPaper(p,z,true);
                SetPrint(tile,card,p,true,true);
                entrySeat=-1;
                yield break;
            }
            Place(p,z,card,intro);
            var body=standing[p,z];
            // Keep a complete print while the host is loading, even after the deadline.
            float deadline=Time.time+4f;
            while(body && !loaded.Contains(card.Id) && Time.time<deadline)yield return null;
            bool late=body && !loaded.Contains(card.Id);
            if(!late && intro)sound?.Invoke(DuelAudio.Arrival(duel.Facts(card.Slug)));
            float length=late?0:.61f;
            if(body)
            {
                var animation=body.GetComponentInChildren<Animation>();
                if(intro && animation && animation["summon"]!=null)
                    length=Motion.Entrance(animation["summon"].length);
            }
            for(float time=0;time<length;time+=Time.deltaTime)
            {
                if(intro && !forming[p,z])entryTime+=Time.deltaTime;
                // Let the first figure finish its clip while the second print
                // forms in its own lane. Never cut a creature out of its card.
                if(callsToken && !forming[p,z] && entryTime>=labelAfter+.29f && time>=length-Motion.FormCard)break;
                yield return null;
            }
            entrySeat=-1;
            Ring(Spot(p,z),1);
        }
    }
}
