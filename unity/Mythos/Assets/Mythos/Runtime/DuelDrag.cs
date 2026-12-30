using System;
using Mythos.Rules;
using UnityEngine;

namespace Mythos
{
    public sealed partial class MythosGame
    {
        sealed class CardPress
        {
            public Card Card;
            public int Control;
            public bool Hand, Moving, Cancelled, Inspect, OverDial;
            public float Began;
            public Vector2 Start, Point;
            public Rect Frame, Print;
            public int? Zone, Wind;
        }

        CardPress cardPress;
        Vector2 pressPoint;
        bool Dragging => cardPress?.Moving==true;
        void ReadHeldCard()
        {
            var press=cardPress;
            if(press==null || !press.Hand || press.Moving || Event.current.type!=EventType.Repaint)return;
            float t=Motion.Ease(Time.unscaledTime-press.Began,.30f,.43f);
            if(t<=0)return;
            var old=GUI.color;
            GUI.color=Opacity(old,old.a*t);
            var card=press.Card;
            float x=Mathf.Clamp(press.Start.x-313,16,w-631);
            float y=h-421+(1-t)*24;
            var panel=new Rect(x,y,615,246);
            Print(panel,Cut.Panel,Opacity(Carbon,.78f));
            PaintCard(new Rect(x+23,y+22,138,201),card,mine);
            Text(new Rect(x+190,y+16,395,49),CardName(card,mine),34,White,TextAnchor.MiddleLeft,caps,single:true);
            Stats(new Rect(x+190,y+65,395,35),card,mine,0);
            EffectCopy(new Rect(x+190,y+106,395,116),card,mine);
            GUI.color=old;
        }
        int? DropZone => selected!=null && actionList==options && primaryChoice?.Move.A=="summon"
            ? primaryChoice.Move.To : null;
        int? heldZone;

        // Project the same point as the 3D dial, including the camera's allowance for tall monsters.
        Rect ClockFace()
        {
            var spot=Board.DialSpot(0);
            var at=MapPosition(spot);
            float scale=MapPosition(spot+Vector3.right).x-at.x;
            return Square(at.x,at.y-.1f*scale,Mathf.Max(ActionSize(),2.42f*scale));
        }

        static bool OnDial(Rect face,Vector2 point) =>
            (point-face.center).sqrMagnitude<=face.width*face.width*.25f;

        string windHelp;
        void ReviewWind(Card gear)
        {
            bool pick=gear!=null && gear!=selected;
            if(pick)
            {
                ClearChoice();
                Select(gear);
            }
            if(gear!=null && owner==0 && options.Exists(o=>o.Move.A=="wind"))
            {
                // Initialize the same selection as a normal tap, then isolate its legal Wind move.
                CanOfferActions();
                payments=options.FindAll(o=>o.Move.A=="wind");
                primaryChoice=null;
                focusTarget=null;
                aiming=false;
                readingDetails=true;
                first=0;
                if(!pick)Sound("tap");
                return;
            }
            var side=D.Me;
            var clock=Book.Styles["Clockwork"];
            string aceName=Short(D.Facts(clock.Ace).Name);
            string reason=side.Pulled?"Already wound this turn.":side.Barred?"Winding is blocked this turn.":
                D.Stood(0)?aceName+" is already on your field.":side.Extra.Count==0?"Your Extra Deck is empty.":null;
            if(reason==null && gear?.Slug!=null && side.Hand.Contains(gear))
                reason=Why.Of(D,gear).Wind?.Say;
            if(reason==null && !side.Hand.Exists(c=>c.Slug!=null) && !Array.Exists(side.Field,c=>c!=null && !c.Token))
                reason="You need a gear in your hand or on your field.";
            ClearChoice();
            extra=false;
            windHelp=recalledStatus=reason??"Drag a gear here from hand or field. Confirm Wind to spend it and add its level once per turn.";
            effect=($"Clock   {side.Count}   /   {clock.N}    ·    Hit exactly {clock.N} to summon {aceName}",windHelp);
            effectStart=revealUntil=Time.time;
            effectUntil=effectStart+5;
            if(!pick)Sound("tap");
        }

        // Only the button that won the original press may start a drag. This includes
        // the rotation of the fan, the inspector and all controls above the board.
        bool SourceTap(Rect hit,Card card,bool hand)
        {
            var e=Event.current;
            bool down=e.type==EventType.MouseDown && e.button==0 && GUIUtility.hotControl==0;
            var local=e.mousePosition;
            bool tapped=Tap(hit);
            if(!down || GUIUtility.hotControl==0 || guided || busy || !match.Human ||
                D.Ask!=null || paused || log || confirmEnd || fusion!=null || tribute!=null)return tapped;

            Rect print=default;
            int? wind=null;
            bool attack=false;
            if(hand)
            {
                if(extra)return tapped;
                int index=D.Me.Hand.IndexOf(card);
                if(index<0)return tapped;
                wind=D.Winds(id:card.Id);
                if(card==selected && DropZone is int z)print=DropPrint(z);
                else
                {
                    var slot=HandPlace(0,D.Me.Hand,index);
                    print=slot.box;
                    print.y=hit.yMax-print.height;
                    var pivot=new Vector2(print.center.x,print.yMax);
                    float lift=card==selected?SelectedLift(slot.box):0;
                    print.y-=lift;
                    if(!print.Contains(local))return tapped;
                    print.center=pivot+(Vector2)(Quaternion.Euler(0,0,slot.angle)*
                        new Vector3(0,-print.height*.5f-lift,0));
                }
            }
            else
            {
                int z=Array.IndexOf(D.Me.Field,card);
                if(z<0)return tapped;
                wind=D.Winds(z);
                attack=D.CanAttack(z) && Array.Exists(D.Foe.Field,c=>c!=null);
                if(!attack && !wind.HasValue)return tapped;
            }
            cardPress=new CardPress { Card=card, Hand=hand, Control=GUIUtility.hotControl, Began=Time.unscaledTime,
                Wind=wind, Inspect=hand ? card.Kind!=null || !D.CanSummon(card) || !D.Free(0).HasValue : !attack,
                Start=pressPoint, Point=pressPoint, Frame=area, Print=print };
            return tapped;
        }

        void OnApplicationFocus(bool focused)
        {
            if(!focused && cardPress!=null)cardPress.Cancelled=true;
        }

        void TrackDuelDrag()
        {
            var e=Event.current;
            // Read in the table's safe-area coordinates before any per-card tilt.
            bool down=e.type==EventType.MouseDown && e.button==0;
            if(down)pressPoint=e.mousePosition;
            var press=cardPress;
            if(press==null)return;
            bool cancelled=press.Cancelled || press.Frame!=area || down || busy || paused || log ||
                Input.GetKeyDown(KeyCode.Escape) || Input.GetMouseButtonDown(1) ||
                D.Ask!=null || !match.Human || Input.touchCount>1 ||
                Input.touchCount==1 && Input.GetTouch(0).phase==TouchPhase.Canceled ||
                e.type==EventType.Repaint && Input.touchCount==0 && !Input.GetMouseButton(0) && !Input.GetMouseButtonUp(0);
            if(cancelled || GUIUtility.hotControl!=press.Control)
            {
                if(GUIUtility.hotControl==press.Control)GUIUtility.hotControl=0;
                cardPress=null;
                return;
            }
            if(e.button!=0 || e.type is not (EventType.MouseDrag or EventType.MouseUp))return;
            bool release=e.type==EventType.MouseUp;
            press.Point=e.mousePosition;
            float threshold=Mathf.Clamp(ActionSize()*.19f,11,19);
            if(!press.Moving && (press.Point-press.Start).sqrMagnitude<threshold*threshold)
            {
                if(release)cardPress=null;
                return; // Leave an ordinary tap to its original button.
            }
            press.Moving=true;
            press.OverDial=mine=="Clockwork" && OnDial(ClockFace(),press.Point);
            press.Zone=press.OverDial ? null : DragTarget(press);
            e.Use();
            if(!release)return;
            GUIUtility.hotControl=0;
            cardPress=null;
            if(press.OverDial)
            {
                ReviewWind(press.Card);
                return;
            }
            ClearChoice();
            if(press.Inspect)
            {
                // A picture can look like a monster even when it is a spell.
                // Open its legal plays, including targets and costs, from a drop.
                if(press.Hand && InsideTable(press))Select(press.Card);
                return;
            }
            if(press.Zone is not int zone)return;

            // A drop only selects. The next press still has to choose a move,
            // including the precise tribute combination where one is required.
            Select(press.Card);
            if(press.Hand)
            {
                foreach(var option in options)
                    if(option.Move.A=="summon")option.Move.To=zone;
            }
            else focusTarget=zone;
        }

        bool InsideTable(CardPress press) => press.Start.y-press.Point.y>30 &&
            press.Point.y>h*.12f && press.Point.y<h*.855f &&
            press.Point.x>w*.095f && press.Point.x<w*.905f && !OverHand();

        int? DragTarget(CardPress press)
        {
            if(press.Inspect || OverHand())return null;
            int p=press.Hand?0:1;
            var first=At(p,0);
            float pitch=At(p,1).x-first.x, step=Mathf.Abs(pitch);
            int z=Mathf.RoundToInt((press.Point.x-first.x)/pitch);
            if(z<0 || z>=Rule.Zones)return null;
            var at=At(p,z);
            float y=press.Point.y;
            if(press.Hand)
            {
                // The rear row never accepts a monster, even when both rows are empty.
                if(!D.Vacant(0,z) || y<at.y-step*.52f || y>(at.y+At(0,z,true).y)*.5f)return null;
            }
            else
            {
                var defender=D.Foe.Field[z];
                if(defender==null)return null;
                float top=at.y-step*(defender.Hidden?.36f:board.Tall(1,z)?.96f:.78f);
                float bottom=at.y+step*.38f;
                if(!defender.Hidden)bottom=Mathf.Max(bottom,StatPlate(1,z,at,step).yMax+6);
                if(y<top || y>bottom)return null;
            }
            return z;
        }

        float DropActionsTop(int zone)
        {
            int other=Rule.Zones-1-zone;
            float step=Mathf.Abs(At(1,1).x-At(1,0).x);
            return StatPlate(1,other,At(1,other),step).yMax+4;
        }

        // On a short phone make room for both action buttons below the far stats.
        // The same rectangle becomes the first frame of the actual 3D flight.
        Rect DropPrint(int zone)
        {
            float size=Mathf.Abs(At(0,1).x-At(0,0).x)*.46f;
            var rect=new Rect(0,0,size,size*1.458f);
            rect.center=At(0,zone);
            float room=h-194-rect.yMax; // Keep the full-size fan clear.
            rect.y+=Mathf.Max(0,Mathf.Min(room,DropActionsTop(zone)+ActionSize()+6-rect.y));
            return rect;
        }

        bool LiftedForDrag(Card c) => Dragging ? cardPress.Hand && cardPress.Card==c :
            busy ? heldZone.HasValue && held==c.Id : c==selected && DropZone.HasValue;

        void ZoneRing(int p,int z,bool active)
        {
            var at=At(p,z);
            float step=Mathf.Abs(At(p,1).x-At(p,0).x);
            if(D.Side[p].Field[z] is Card card && !card.Hidden)
                at.y=Mathf.Min(at.y-step*.21f,StatPlate(p,z,at,step).yMin-step*.29f-4);
            var ring=new Rect(at.x-step*.47f,at.y-step*.29f,step*.94f,step*.58f);
            Symbol(ring,Glyph.Ring,Opacity(active && p==1 && !Dragging?Gold:White,active?.96f:.39f));
        }

        void DrawDuelDrag()
        {
            if(Event.current.type!=EventType.Repaint)return;
            if(Dragging)
            {
                var press=cardPress;
                if(press.Wind is int next)
                {
                    var face=ClockFace();
                    Symbol(Inset(face,-6),Glyph.Ring,press.OverDial?Gold:Opacity(White,.73f));
                    var hint=new Rect(face.x-206,face.center.y-27,196,54);
                    Print(hint,Cut.Tag,Opacity(Carbon,.83f));
                    Text(Inset(hint,7),press.OverDial?"Review Wind to "+next:"Wind to "+next,22,press.OverDial?Gold:White,single:true);
                }
                for(int z=0;!press.Inspect && !press.OverDial && z<Rule.Zones;z++)
                    if(press.Hand?D.Vacant(0,z):D.Foe.Field[z]!=null)
                        ZoneRing(press.Hand?0:1,z,press.Zone==z);
                if(!press.Hand)
                {
                    ZoneRing(0,Array.IndexOf(D.Me.Field,press.Card),true);
                    return;
                }
                var from=press.Print;
                var to=DropPrint(press.Zone??2);
                float f=Motion.Ease((press.Point-press.Start).magnitude,0,from.height*.66f);
                var print=new Rect(Vector2.zero,Vector2.Lerp(from.size,to.size,f));
                print.center=press.Point+(from.center-press.Start)*(1-f);
                if(press.Zone.HasValue)print.center=Vector2.Lerp(print.center,to.center,.59f);
                PaintCard(print,press.Card,mine);
                if(press.Inspect && !press.OverDial)
                {
                    string action=InsideTable(press)?"Release to inspect":"Drag onto the field";
                    var r=new Rect(Mathf.Clamp(print.center.x-132,12,w-276),Mathf.Max(8,print.y-63),264,58);
                    Print(r,Cut.Tag,Opacity(Carbon,.75f));
                    Text(Inset(r,9),action,22,White,single:true);
                }
            }
            else if(busy && heldZone is int waiting && shown!=null)
            {
                // Tribute departures can precede the flight by several frames.
                var card=shown[0].Hand.Find(c=>c.Id==held);
                if(card!=null)PaintCard(DropPrint(waiting),card,mine);
            }
            else if(DropZone is int zone)
            {
                ZoneRing(0,zone,true);
                PaintCard(DropPrint(zone),selected,mine);
            }
            else if(focusTarget is int target && actionList==options && !readingDetails && selected!=null)
                ZoneRing(target<Rule.Zones?1:0,target%Rule.Zones,true);
        }
    }
}
