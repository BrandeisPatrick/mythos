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

        Renderer travelling,cutout,landing;
        internal Transform MovingCard => travelling && travelling.enabled?travelling.transform:null;
        int entrySeat=-1,entryZone=-1;
        float entryTime;
        int guarded=-1;
        float guardLift;

        internal float RaiseLabel(int seat,int zone)=>seat==1 && zone==guarded?guardLift:0;

        // Anchor the rig's own initial offset at the card while the body leaves the zone.
        // Scale its container uniformly so joints, weapons and counterweights stay attached.
        static IEnumerator Emerge(Transform body,Transform model,Vector3 zone,float length,float highUntil)
        {
            while(model.parent!=body && model.parent)model=model.parent;
            var size=model.localScale;
            var end=model.localPosition;
            var start=body.InverseTransformPoint(zone);
            for(float t=0;model && t<Mathf.Max(length,highUntil+.42f);t+=Time.deltaTime)
            {
                float f=Motion.Ease(t,0,length);
                // Stay folded at the top of a long spiral or assembly. Finish opening on the descent.
                if(highUntil>0)f*=Mathf.Lerp(.57f,1,Motion.Ease(t,highUntil,highUntil+.42f));
                model.localScale=size*Mathf.Lerp(.085f,1,f);
                model.localPosition=Vector3.Lerp(start,end,f);
                yield return null;
            }
            if(!model)yield break;
            model.localScale=size;
            model.localPosition=end;
        }

        internal float LabelWeight(int seat,int zone)
        {
            // Only the new arrival fades in. Keep the opposing values readable throughout.
            return seat==entrySeat && zone==entryZone?Motion.Ease(entryTime,.10f,.26f):1;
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
            if(hidden)return;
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

        void Ring(Vector3 at,float progress)
        {
            if(!landing)
            {
                landing=Plane("Landing",at,3.12f,3.12f,Color.white);
                landing.sharedMaterial.shader=Resources.Load<Shader>("Landing");
            }
            landing.transform.position=at+Vector3.up*.036f;
            landing.sharedMaterial.SetFloat(Progress,progress);
            landing.enabled=progress>0 && progress<1;
        }

        // Turn a concealed card edge-on before exchanging textures. Opposing draws and sets never need a face.
        internal IEnumerator Travel(Card card,int p,CardPose from,CardPose to,bool backAtStart,bool backAtEnd,
            float duration,bool mark=false,bool consume=false)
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
            float bank=Mathf.Clamp(Vector3.Dot(to.Point-from.Point,Eye.transform.right)*-1.32f,-9,9);
            float height=Mathf.Clamp(Vector3.Distance(from.Point,to.Point)*.16f,1.4f,2.8f);
            for(float time=0;time<duration;time+=Time.deltaTime)
            {
                float t=time/duration;
                float f=Mathf.SmoothStep(0,1,t);
                float lift=4*f*(1-f);
                if(mark && t>.45f)Ring(to.Point,(t-.45f)*.73f);
                float turn=flip?Mathf.SmoothStep(0,1,(t-.14f)/.60f):0;
                if(!swapped && turn>=.5f)
                {
                    swapped=true;
                    FlightPrint(card,p,backAtEnd);
                }
                var rotation=Quaternion.Slerp(from.Rotation,to.Rotation,f);
                piece.SetPositionAndRotation(Vector3.Lerp(from.Point,to.Point,f)+Vector3.up*(height*lift),
                    rotation*Quaternion.Euler(-13*lift,180*(turn-(swapped?1:0)),bank*lift));
                float scale=1+.12f*lift;
                if(consume)scale*=1-Mathf.SmoothStep(0,1,(t-.69f)/.31f);
                piece.localScale=Vector3.Lerp(from.Scale,to.Scale,f)*scale;
                yield return null;
            }
            travelling.enabled=cutout.enabled=false;
        }

        internal void Lift(int p,int z,bool rear) => tiles[p,z,rear?1:0].enabled=false;

        internal void LandSpell(int p,int z,Card card)
        {
            var slot=z==Rule.Zones?grounds[p]:tiles[p,z,1];
            SetPrint(slot,card,p,z!=Rule.Zones && !card.Up && p==1,true);
            slot.enabled=true;
        }

        internal IEnumerator LandMonster(int p,int z,Card card,bool intro)
        {
            entrySeat=p;
            entryZone=z;
            // A revealed defender already has a readable plate from the turn of the card.
            entryTime=intro?0:1;
            var tile=tiles[p,z,0];
            tile.transform.rotation=Flat(card.Pos=="def");
            SetPrint(tile,card,p,card.Hidden,true);
            tile.enabled=true;
            covered[p,z]=card.Hidden?card:null;
            if(!card.Hidden)Place(p,z,card,intro);
            var body=card.Hidden?null:standing[p,z];
            // A still-loading piece keeps its print. The first actual rig frame retires the print.
            float deadline=Time.time+4f;
            while(body && !loaded.Contains(card.Id) && Time.time<deadline)yield return null;
            float length=card.Hidden?.30f:.67f;
            if(body)
            {
                var animation=body.GetComponentInChildren<Animation>();
                if(intro && animation && animation["summon"]!=null)
                    length=Motion.Entrance(animation["summon"].length);
            }
            for(float time=0;time<length;time+=Time.deltaTime)
            {
                if(intro)entryTime=time/length;
                if(time<.70f)Ring(Spot(p,z),Mathf.Min(1,.4f+.6f*time/Mathf.Min(length,.7f)));
                yield return null;
            }
            entrySeat=-1;
            Ring(Spot(p,z),1);
        }
    }
}
