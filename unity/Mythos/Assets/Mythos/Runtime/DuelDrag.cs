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
            public bool Hand, Moving, Scanning, Cancelled, Inspect, OverDial, Direct, OverRival;
            public float Began, ReadAt;
            public Vector2 Start, Point;
            public Rect Frame, Print;
            public int? Zone, Wind, SpellTarget;
            public System.Collections.Generic.List<int> NeedleSlots, SpellTargets;
        }

        CardPress cardPress;
        Vector2 pressPoint;
        int readEndedFrame=-10;
        bool Dragging => cardPress?.Moving==true;
        bool CanReadFan => cardPress is { Hand:true, Moving:false } &&
            (selected==null || selectedZone<0 && actionList==options && !readingDetails && !aiming && !DropZone.HasValue);
        bool ReadingAnother => CanReadFan && handPreview!=null && handPreview!=selected;
        float FanReveal => cardPress==null?0:Motion.Ease(Time.unscaledTime-cardPress.ReadAt,0,.10f);

        void ReadHeldCard()
        {
            if(!ReadingAnother || Event.current.type!=EventType.Repaint)return;
            var card=handPreview;
            var panel=HandPreviewBox;
            panel.xMin-=54;
            float rise=FanReveal;
            var ink=GUI.color;
            GUI.color=Opacity(ink,ink.a*rise);
            panel.y+=12*(1-rise);
            float x=panel.x,y=panel.y;
            Print(panel,Cut.Panel,Opacity(Carbon,.78f));
            PaintCard(new Rect(x+16,y+11,63,92),card,mine);
            string type=card.Kind==null?"Monster":Spell(card,mine)?.Trap==true?"Trap":"Spell";
            Text(new Rect(x+94,y+8,306,25),type,19,Mist,TextAnchor.MiddleLeft);
            Text(new Rect(x+94,y+31,306,39),CardName(card,mine),29,White,TextAnchor.MiddleLeft,caps,single:true);
            Stats(new Rect(x+94,y+69,306,34),card,mine,0);
            EffectCopy(new Rect(x+17,y+109,382,111),card,mine);
            GUI.color=ink;
        }
        int? DropZone => selected!=null && actionList==options && primaryChoice?.Move.A=="summon"
            ? primaryChoice.Move.To : null;
        int? heldZone;

        // A rear slot and a monster can have the same number. Only the
        // matching spell option may spend the card, after a separate tap.
        void ReviewNeedle(int slot)
        {
            var plays=options.FindAll(o=>o.Move.A=="play");
            int index=plays.FindIndex(o=>o.Move.At==slot);
            if(index<0)return;
            CanOfferActions();
            payments=plays;
            readingDetails=true;
            focusTarget=slot;
            first=index/RowsInDrawer*RowsInDrawer;
            Sound("tap");
        }

        Rect NeedleHit(int slot) => Inset(CardBounds(slot==Rule.Zones ? board.FieldSlot(1) : board.Slot(1,slot,true)),-10);

        int? NeedleAt(CardPress press)
        {
            foreach(int slot in press.NeedleSlots)
                if(NeedleHit(slot).Contains(press.Point))return slot;
            return null;
        }

        Rect RearHit(int slot) => Inset(CardBounds(board.Slot(0,slot,true)),-9);

        int? RearSlotAt(CardPress press)
        {
            if(!press.Hand || !D.Answers(press.Card) || press.SpellTarget.HasValue || press.OverDial)return null;
            // Exclude the resting fan where it overlaps the near edge of the row.
            int count=D.Me.Hand.Count;
            if(press.Point.y>=HandSlot(0,count,count/2).box.y || (press.Point-press.Start).sqrMagnitude<30*30)return null;
            for(int slot=0;slot<Rule.Zones;slot++)
                if(RearHit(slot).Contains(press.Point))return slot;
            return null;
        }

        void ReviewSet(Card card,int slot)
        {
            string place="Back row "+(slot+1);
            if(D.Me.Back[slot]!=null)
            {
                Notice(place+" is occupied.");
                return;
            }
            Select(card);
            var choice=options.Find(o=>o.Move.A=="set");
            if(choice==null){ClearChoice();return;}
            // A dual-use spell dropped here offers Set and Cancel. Its other
            // use is still available on a fresh tap or a drop on a target.
            choice.Move.Rear=slot;
            options.Clear();
            options.Add(new Session.Option(choice.Title,choice.Move,place));
        }

        // Only offer drops when each legal activation identifies one distinct
        // monster. Keep rear cards, summon payments and untargeted spells separate.
        System.Collections.Generic.List<int> SpellTargets(Card card)
        {
            if(card.Kind is null or "bolt" or "make")return null;
            System.Collections.Generic.List<int> targets=null;
            foreach(var option in match.Options(card))
            {
                if(option.Move.A!="play")continue;
                if(match.TargetOf(card,option.Move) is not int key)return null;
                targets??=new();
                if(targets.Contains(key))return null;
                targets.Add(key);
            }
            return targets;
        }

        int? SpellTargetAt(CardPress press)
        {
            if(OverHand() || LifePlate(1).Contains(press.Point) || LifePlate(0).Contains(press.Point))return null;
            foreach(int key in press.SpellTargets)
            {
                int p=key<Rule.Zones?1:0,z=key%Rule.Zones;
                var card=D.Side[p].Field[z];
                if(card==null)continue;
                var at=At(p,z);
                float step=Mathf.Abs(At(p,1).x-At(p,0).x);
                // A face-down rival has only the footprint of its back.
                if((p==0 || !card.Hidden) && StatPlate(p,z,at,step).Contains(press.Point))return key;
                float reach=card.Hidden?.36f:board.Tall(p,z)?.96f:.78f;
                if(Mathf.Abs(press.Point.x-at.x)<step*.49f &&
                    press.Point.y>=at.y-step*reach && press.Point.y<=at.y+step*.38f)return key;
            }
            return null;
        }

        void NeedleRing(int slot,bool active,bool confirm=false)
        {
            if(Event.current.type!=EventType.Repaint)return;
            var r=NeedleHit(slot);
            Symbol(r,Glyph.Ring,active?Gold:Opacity(White,.56f));
            if(!confirm)return;
            var check=Square(r.xMax-9,r.yMin+11,34);
            Fill(check,Gold,17);
            Mark(check.center.x,check.center.y,24,Glyph.Check,Ink);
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
            bool attack=false,direct=false;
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
                attack=D.CanAttack(z);
                direct=attack && D.Direct(z);
                if(!attack && !wind.HasValue)return tapped;
            }
            cardPress=new CardPress { Card=card, Hand=hand, Control=GUIUtility.hotControl, Began=Time.unscaledTime, Direct=direct,
                Wind=wind, Inspect=hand ? card.Kind!=null || !D.CanSummon(card) || !D.Free(0).HasValue : !attack,
                NeedleSlots=hand && card.Kind=="bolt"?D.Marks(card):null,
                Start=pressPoint, Point=pressPoint, Frame=area, Print=print };
            return tapped;
        }

        void OnApplicationFocus(bool focused)
        {
            if(focused)return;
            CancelStoryInput();
            handPreview=null;
            if(cardPress!=null)cardPress.Cancelled=true;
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
                if(press.Scanning || press.Hand && handPreview!=null)readEndedFrame=Time.frameCount;
                if(press.Hand)handPreview=null;
                cardPress=null;
                return;
            }
            if(CanReadFan && handPreview==null && e.type==EventType.Repaint && Time.unscaledTime-press.Began>=.30f)
            {
                press.ReadAt=press.Began+.30f;
                handPreview=press.Card;
            }
            if(e.button!=0 || e.type is not (EventType.MouseDrag or EventType.MouseUp))return;
            bool release=e.type==EventType.MouseUp;
            press.Point=e.mousePosition;
            float threshold=Mathf.Clamp(ActionSize()*.19f,11,19);
            var travel=press.Point-press.Start;
            bool still=travel.sqrMagnitude<threshold*threshold;
            // Keep the original source for an upward drag, even after a hold.
            // Once a sideways sweep reaches a neighbour, its release only closes the read.
            bool sideways=!still && Mathf.Abs(travel.y)<=Mathf.Max(.92f*threshold,.20f*Mathf.Abs(travel.x));
            if(CanReadFan && (press.Scanning || sideways || still && handPreview!=null))
            {
                var card=still && !press.Scanning?press.Card:HandAtPointer(handPreview??press.Card);
                if(card!=null || press.Scanning)
                {
                    if(handPreview==null)press.ReadAt=Time.unscaledTime;
                    handPreview=card??handPreview;
                    press.Scanning|=handPreview!=press.Card;
                    e.Use();
                    if(release)
                    {
                        GUIUtility.hotControl=0;
                        readEndedFrame=Time.frameCount;
                        handPreview=null;
                        cardPress=null;
                    }
                    return;
                }
            }
            if(!press.Moving && still)
            {
                if(release)cardPress=null;
                return; // Leave an ordinary tap to its original button.
            }
            if(press.Hand)handPreview=null;
            if(press.Hand && !press.Moving)press.SpellTargets=SpellTargets(press.Card);
            press.Moving=true;
            press.OverDial=mine=="Clockwork" && (OnDial(ClockFace(),press.Point) || WindButton.Contains(press.Point));
            press.Zone=press.OverDial?null:DragTarget(press);
            press.SpellTarget=press.OverDial || press.SpellTargets==null?null:SpellTargetAt(press);
            // The visible plate takes priority, but its invisible padding must
            // never steal the outside edge of a real defender on a short screen.
            press.OverRival=!press.Hand && !press.Inspect && !press.OverDial &&
                (LifePlate(1).Contains(press.Point) || !press.Zone.HasValue && OverRival(press.Point));
            if(press.OverRival)press.Zone=null;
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
            if(press.OverRival)
            {
                // Like a drop on a monster, this only previews a legal attack.
                if(!press.Direct)
                {
                    Notice("Attack a defending monster first.");
                    return;
                }
                Select(press.Card);
                aimAtRival=true;
                return;
            }
            if(press.Inspect)
            {
                if(RearSlotAt(press) is int rear)
                {
                    ReviewSet(press.Card,rear);
                    return;
                }
                if(press.NeedleSlots?.Count>0)
                {
                    if(NeedleAt(press) is int slot)
                    {
                        Select(press.Card);
                        ReviewNeedle(slot);
                    }
                    return;
                }
                if(press.SpellTargets!=null)
                {
                    if(press.SpellTarget is not int target)return;
                    Select(press.Card);
                    // A drop marks the same pending choice as a tap on the
                    // monster. Only Activate can spend the spell or its cost.
                    if(options.Exists(o=>o.Move.A=="play" && TargetOf(o.Move)==target))focusTarget=target;
                    else ClearChoice();
                    return;
                }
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

        Rect RivalFigure()
        {
            var seat=island.Rival;
            var foot=MapPosition(seat.position);
            float height=IslandView.WalkerHeight*seat.lossyScale.y/IslandView.WalkerScale;
            var head=MapPosition(seat.position+Vector3.up*height);
            float half=Mathf.Max(45,(foot.y-head.y)*.44f);
            return Rect.MinMaxRect(foot.x-half,head.y-20,foot.x+half,foot.y+20);
        }

        bool OverRival(Vector2 point) =>
            Inset(LifePlate(1),-14).Contains(point) || board.IslandFight && island && RivalFigure().Contains(point);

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
            bool aimed=active && (p==1 || cardPress?.SpellTargets!=null);
            if(aimed)
            {
                Symbol(Inset(ring,-2.7f),Glyph.Aim,Opacity(Carbon,.91f));
                Symbol(ring,Glyph.Aim,Gold);
            }
            else Symbol(ring,Glyph.Ring,Opacity(White,active?.96f:.39f));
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
                    if(!press.Inspect && !press.OverDial && (press.Direct || press.OverRival))
                    {
                        var badge=LifePlate(1);
                        var tint=press.OverRival?(press.Direct?Gold:Signal):White;
                        Mark(badge.x+44,badge.y+44,98,Glyph.Ring,tint);
                        if(board.IslandFight && island)
                        {
                            var actor=RivalFigure();
                            Symbol(actor,Glyph.Ring,tint);
                        }
                        var hint=new Rect(badge.x-280,badge.y+17,268,57);
                        Print(hint,Cut.Tag,Opacity(Carbon,.82f));
                        Text(Inset(hint,7),press.Direct?"Direct attack":"Target a monster first",22,tint,single:true);
                    }
                    return;
                }
                var from=press.Print;
                var to=DropPrint(press.Zone??2);
                float f=Motion.Ease((press.Point-press.Start).magnitude,0,from.height*.66f);
                var print=new Rect(Vector2.zero,Vector2.Lerp(from.size,to.size,f));
                print.center=press.Point+(from.center-press.Start)*(1-f);
                if(press.Zone.HasValue)print.center=Vector2.Lerp(print.center,to.center,.59f);
                bool needle=press.NeedleSlots?.Count>0 && !press.OverDial;
                int? aimed=needle?NeedleAt(press):press.SpellTarget;
                if(needle)foreach(int slot in press.NeedleSlots)NeedleRing(slot,aimed==slot);
                if(press.SpellTargets!=null && !press.OverDial)
                    foreach(int key in press.SpellTargets)ZoneRing(key<Rule.Zones?1:0,key%Rule.Zones,aimed==key);
                var rear=RearSlotAt(press);
                if(D.Answers(press.Card) && !press.OverDial)
                    for(int z=0;z<Rule.Zones;z++)
                        if(z==rear || D.Me.Back[z]==null)
                            Symbol(RearHit(z),Glyph.Ring,z!=rear?Opacity(White,.44f):D.Me.Back[z]==null?Gold:Signal);
                PaintCard(print,press.Card,mine);
                if(press.Inspect && !press.OverDial)
                {
                    string action=rear is int place ? (D.Me.Back[place]==null?"Review Set":"Occupied")+"  ·  Back row "+(place+1) :
                        needle || press.SpellTargets!=null ? (aimed.HasValue?"Release to review":"Aim at a marked card") :
                        InsideTable(press)?"Release to inspect":"Drag onto the field";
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
            else if(selected!=null && actionList==options && primaryChoice?.Move.A=="set" && primaryChoice.Move.Rear is int back)
                Symbol(RearHit(back),Glyph.Ring,Gold);
            else if(focusTarget is int target && actionList==options && !readingDetails && selected!=null)
                ZoneRing(target<Rule.Zones?1:0,target%Rule.Zones,true);
        }
    }
}
