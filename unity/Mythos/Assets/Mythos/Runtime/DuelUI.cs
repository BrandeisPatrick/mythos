using System;
using System.Linq;
using Mythos.Rules;
using UnityEngine;

namespace Mythos
{
    public sealed partial class MythosGame
    {
        Vector2 At(int p, int z, bool back = false)
        {
            var point = board.Eye.WorldToScreenPoint(Board.Spot(p,z,back));
            return new Vector2((point.x-area.x)/unit, (area.yMax-point.y)/unit);
        }

        readonly int[] lastLife=new int[2], targetLife=new int[2];
        readonly float[] lifeAt=new float[2];
        readonly Vector3[] blowAt=new Vector3[2];
        readonly int[] blow=new int[2];
        Vector2 rivalDamageOffset;
        const float Travel=.62f;
        const float CountTime=.58f;
        int DisplayLife(int p) => Mathf.RoundToInt(Mathf.SmoothStep(lastLife[p],targetLife[p],(Time.time-lifeAt[p])/CountTime));

        void LifeChange(Ev e, Vector3? point=null,int? amount=null)
        {
            if(e.P is not int p || e.Now is not int next || next==targetLife[p]) return;
            lastLife[p]=DisplayLife(p);
            targetLife[p]=next;
            blow[p]=amount??e.By??0;
            blowAt[p]=point??new Vector3(0,0,p==0?-2.7f:2.7f);
            if(p==1)rivalDamageOffset=point.HasValue && shown!=null && unit>0 ? ClearRearRow(DamageStart(p)) : default;
            lifeAt[p]=Time.time+Travel;
            showUntil=0;
        }

        Vector2 DamageStart(int p)
        {
            var start=MapPosition(blowAt[p]+Vector3.up*1.46f);
            float offset=Mathf.Min(w*.11f,h*.169f);
            start.x=Mathf.Clamp(start.x+(p==1?offset:-offset),91,w-91);
            start.y=Mathf.Clamp(start.y-20,p==0 && blow[p]<0?h*.48f:80,h-139);
            return start;
        }

        // Choose the path at contact. Rechecking a moving card edge during the flight can make the number jump.
        Vector2 ClearRearRow(Vector2 start)
        {
            var row=shown[1];
            var labelBox=new Rect(start.x-47,start.y-18,94,36);
            float lift=0;
            for(int z=0;z<=Rule.Zones;z++)
            {
                if(z<Rule.Zones && row.Back[z]==null)continue;
                var card=CardBounds(z==Rule.Zones?board.DeckTop(1,true):board.Slot(1,z,true));
                if(card.Overlaps(labelBox))lift=Mathf.Max(lift,labelBox.yMax+5-card.yMin);
            }
            if(lift<=0)return default;
            float towardHit=Mathf.Min(32,lift*.4f);
            if(row.Hand.Count>0)
            {
                bool right=start.x>=w*.5f;
                var edge=HandSlot(1,row.Hand.Count,right?row.Hand.Count-1:0).box;
                towardHit=right ? Mathf.Min(towardHit,start.x-edge.xMax-50) :
                    Mathf.Max(towardHit,start.x-edge.xMin+50);
            }
            return new Vector2(-towardHit,-lift);
        }

        void LifeNumbers()
        {
            for(int p=0;p<2;p++)
            {
                float left=lifeAt[p]-Time.time;
                if(left<=0 || blow[p]==0) continue;
                const float beat=.19f;
                float t=Mathf.SmoothStep(0,1,(Travel-left-beat)/(Travel-beat));
                var start=DamageStart(p);
                if(p==1)start+=rivalDamageOffset;
                start.y=Mathf.Max(30,start.y);
                var dest=p==0?new Vector2(170,h-89):new Vector2(w-271,54);
                var center=Vector2.Lerp(start,dest,t);
                float arc=p==1?Mathf.Min(50,(start.y+dest.y)*.5f-29):39;
                center.y-=Mathf.Sin(t*Mathf.PI)*arc;
                var r=new Rect(center.x-62,center.y-28,124,56);
                string amount=(blow[p]>0?"+":"")+blow[p];
                if(p==0 && blow[p]<0)
                    Print(Inset(r,-3),Cut.Tag,Glass(.77f*(1-Motion.Ease(t,.72f,1))));
                float scale=39-10*t;
                float opacity=1-Motion.Ease(t,.72f,1);
                Text(new Rect(r.x+1,r.y+2,r.width,r.height),amount,scale,Opacity(Ink,opacity));
                Text(r,amount,scale,Opacity(blow[p]>0?Ice:Gold,opacity));
            }
        }

        // A resolved spell can cover an entire side, including monsters that arrive later.
        readonly struct SideStatus
        {
            public readonly bool Shield,Hushed,Barred;
            public SideStatus(Side side) => (Shield,Hushed,Barred)=(side.Shield,side.Hushed,side.Barred);
            public bool Active => Shield || Hushed || Barred;
            public string Label => Hushed && Barred ? "No attacks · Set only" :
                Hushed ? (Shield?"Shield · No attacks":"No attacks") :
                Barred ? (Shield?"Shield · Set only":"Set only") : "Shields Up";

            public string Detail(int seat,int player)
            {
                string text=Shield?"Monsters cannot be destroyed until "+(seat==0?"your":"the rival’s")+" next turn.":"";
                if(!Hushed && !Barred)return text+" Battle damage still applies.";
                string rule=Hushed && Barred?"No attacks or face-up summons":Hushed?"No attacks":"No face-up summons";
                return text+(Shield?" ":"")+rule+(seat==player?" this turn.":" next turn.");
            }
        }

        string recalledStatus;

        Rect LifePlate(int p) => new Rect(p==0?16:w-269,p==0?h-106:16,252,91);

        void Life(int p,bool inspect=false)
        {
            int value=DisplayLife(p);
            string deck=match.Decks[p];
            var status=shown?[p].Status??new SideStatus(D.Side[p]);
            var winner=shown==null?D.Winner:null;
            bool lost=winner!=null && winner!=p;
            bool active=winner==p || winner==null && D.Player==p;
            var accent=lost?new Color(.95f,.19f,.17f):Tone(deck);
            var strip=LifePlate(p);
            ShowLife(strip,deck,value,accent,active,lost,status,p);
            if(!status.Active)return;
            if(inspect && !guided && Tap(strip))
            {
                recalledStatus=status.Detail(p,D.Player);
                effect=(p==0?"Your field":Title(deck)+"   /   Rival field",recalledStatus);
                effectStart=revealUntil=Time.time;
                effectUntil=effectStart+3.5f;
            }
        }

        void TurnControl(bool input)
        {
            bool answer=!busy && D.Ask!=null && match.Human;
            var tab=TurnFlag(input,answer);
            bool warn=input && confirmEnd;
            if(!input)return;
            if(warn)
            {
                var box=new Rect(w-483,h*.5f-73,451,165);
                PanelBox(box,Gold);
                Text(new Rect(box.x+15,box.y+11,box.width-30,56),freeAttackText,23,White,TextAnchor.MiddleCenter,normal,fit:true);
                if(Key(new Rect(box.x+17,box.y+82,202,66),"Keep playing",true,21,Glyph.Back) || OutsidePopup(box))
                {confirmEnd=false;return;}
                if(Key(new Rect(box.x+231,box.y+82,202,66),"End anyway",false,21,Glyph.End))
                    StartCoroutine(Act(new Move{A="finish"}));
                return;
            }
            if(!Tap(tab))return;
            if(guided)Select(guideCard);
            else if(FreeAttack())confirmEnd=true;
            else if(mine=="Clockwork" && extraReady)
            {
                freeAttackText="You can Wind to 12 and summon Campanorex. End anyway?";
                confirmEnd=true;
            }
            else if(extraReady && extra)
            {
                freeAttackText="You still have a "+Method(mine)+" available.";
                confirmEnd=true;
            }
            else if(!Practicing && hasMove && actedTurn!=D.Turn)
            {
                freeAttackText="You can still play. End the turn without making a move?";
                confirmEnd=true;
            }
            else StartCoroutine(Act(new Move{A="finish"}));
        }

        void Guide()
        {
            bool attack=guideCard.Kind==null;
            string name=CardName(guideCard,mine);
            if(selected==null && attack)
            {
                var spot=At(0,Array.IndexOf(D.Side[0].Field,guideCard));
                Mark(spot.x,spot.y-126,35,Glyph.Ready,Gold);
            }
            string line=selected!=guideCard?"Select "+name+" or tap Guide":
                attack?"Attack the weaker monster.":"Activate Bond to combine rider and dragon.";
            float start=selected!=null && !DrawerRight?DrawerWidth+34:254;
            var hint=new Rect(start,13,w-start-286,78);
            Symbol(hint,Glyph.MenuCut,Deep);
            Mark(start+31,hint.center.y,32,attack?Glyph.Attack:Glyph.Chain,Gold);
            Text(new Rect(start+57,hint.y+3,hint.width-72,31),attack?"2   /   ATTACK":"1   /   F SUMMON",18,Gold,TextAnchor.MiddleLeft);
            Text(new Rect(start+57,hint.y+31,hint.width-70,43),line,20,White,TextAnchor.MiddleLeft,normal,fit:true);
        }

        bool confirmEnd, hasMove, extraReady;
        int actedTurn;
        string freeAttackText;

        bool FreeAttack()
        {
            for(int z=0;z<Rule.Zones;z++)
            {
                if(!D.CanAttack(z)) continue;
                string name=CardName(D.Me.Field[z],mine);
                if(D.Direct(z))
                {
                    var forecast=D.Forecast(z);
                    freeAttackText=forecast!=null && !forecast.Unknown && forecast.Foe<=-D.Foe.Life?name+" has a lethal direct attack.":
                        forecast!=null && !forecast.Unknown && forecast.Foe<0
                        ? name+" can deal "+(-forecast.Foe)+" damage directly."
                        : name+" can still attack directly.";
                    return true;
                }
                for(int t=0;t<Rule.Zones;t++)
                {
                    var v=D.Forecast(z,t);
                    if(v!=null && !v.Unknown && v.Me>=0 && v.Mine.Count==0 && (v.Foe<0 || v.Theirs.Count!=0))
                    {
                        freeAttackText=name+" can still attack "+CardName(D.Foe.Field[t],theirs)+".";
                        return true;
                    }
                }
            }
            return false;
        }

        // Keep the last playable state through selection and playback, keyed to the visible card.
        readonly System.Collections.Generic.Dictionary<int,(bool attack,bool power)> fieldActions=new();

        void Available()
        {
            if(previous==match && evaluated==match.Steps) return;
            available.Clear();
            (wasDim,dim)=(dim,wasDim);
            dim.Clear();
            if(previous!=match)wasDim.Clear();
            handChangedAt=Time.unscaledTime;
            fieldActions.Clear();
            for(int z=0;z<Rule.Zones;z++)
            {
                var m=D.Side[0].Field[z];
                if(match.Human && m!=null && !m.Hidden && (!guided || guideCard==m))
                    fieldActions[m.Id]=(D.CanAttack(z),!guided && D.CanStart(z));
            }
            foreach(var c in D.Side[0].Hand.Concat(D.Side[0].Extra))
            {
                // Setting a card face down is a legal play too.
                bool playable=match.Options(c).Any();
                if(playable)available.Add(c.Id);
                if(match.Human && (!playable || guided && guideCard!=c))dim.Add(c.Id);
            }
            hasMove=available.Count>0 || D.Side[0].Field.Concat(D.Side[0].Back).Any(c=>c!=null && match.Options(c).Any());
            extraReady=D.Side[0].Extra.Any(c=>available.Contains(c.Id));
            previous=match;
            evaluated=match.Steps;
        }

        Rect FlyingBounds()
        {
            var card=board.MovingCard;
            return card?CardBounds(new Board.CardPose(card)):default;
        }

        Rect CardBounds(Board.CardPose card)
        {
            var pt=MapPosition(card.Point);
            var r=new Rect(pt,Vector2.zero);
            for(int i=0;i<4;i++)
            {
                var corner=new Vector3(((i&1)-.5f)*card.Scale.x,((i>>1)-.5f)*card.Scale.y,0);
                var c=MapPosition(card.Point+card.Rotation*corner);
                r=Rect.MinMaxRect(Mathf.Min(r.xMin,c.x),Mathf.Min(r.yMin,c.y),
                    Mathf.Max(r.xMax,c.x),Mathf.Max(r.yMax,c.y));
            }
            return r;
        }

        static float ClearOf(Rect card,Rect tag)
        {
            if(card.width<=0)return 1;
            var gap=card.center-tag.center;
            var radius=(card.size+tag.size)*.5f;
            return Motion.Ease(Mathf.Max(Mathf.Abs(gap.x)-radius.x,Mathf.Abs(gap.y)-radius.y),2,26);
        }

        int revealPlateId;
        Vector2 revealOffset;
        float[,] showPlateAfter;

        Rect StatPlate(int p,int z,Vector2 pt,float step)
        {
            float offset=p==0 ? (board.Tall(p,z)?.269f:.13f) :
                Mathf.Lerp(.13f,.045f,board.TallClearance(Rule.Zones-1-z));
            if(p==0)
            {
                var row=shown?[0].Field??D.Side[0].Field;
                // Leave the trailing ice vane visible when there is a free
                // shoulder. On a full row keep all five plates in their lanes.
                if(row[z]?.Slug=="glacendra" && !row[z].Hidden &&
                    (z==0 || row[z-1]==null) && (z==Rule.Zones-1 || row[z+1]==null))
                    pt.x+=(z>2?-.413f:.413f)*step;
            }
            return new Rect(pt.x-step*.468f,pt.y+step*offset,step*.936f,35);
        }

        static readonly Color Bronze=new Color32(78,53,37,255);
        static readonly Color Ocean=new Color32(18,69,96,255);

        static Color StatColor(int change,Color normal,bool light=false)
        {
            if(change==0)return normal;
            if(change>0)return light?new Color32(16,76,56,255):new Color32(142,243,189,255);
            return light?new Color32(119,29,31,255):new Color32(255,159,143,255);
        }

        void BattleStats(Rect plate, Card card, int atk, int def, bool ready, bool lowered, Glyph marker, bool shield)
        {
            if(Event.current.type!=EventType.Repaint)return;
            bool attacking=card.Pos=="atk";
            var printed=D.Info(card);
            float size=Mathf.Min(23,plate.width*(marker!=Glyph.None?.149f:.168f));
            float gap=marker!=Glyph.None?size*.98f:size*.30f;
            float width=(plate.width-gap)*.5f;
            var left=new Rect(plate.x,plate.y,width,plate.height);
            var right=new Rect(plate.xMax-width,plate.y,width,plate.height);
            Fill(attacking?left:right,ready?Gold:attacking?Bronze:Ocean,5);
            if(shield)Fill(new Rect(plate.x+4,plate.y,plate.width-8,2.5f),Ice,1);
            if(marker!=Glyph.None)Mark(plate.center.x,plate.center.y,gap,marker,marker==Glyph.Lock?Gold:Ice);
            else Fill(new Rect(plate.center.x-.85f,plate.y+4,1.7f,plate.height-8),Opacity(White,.36f));

            // The active stance uses the same solid silhouette as its action button.
            // A spent sword points down. The two values keep their left/right order.
            void Value(Rect cell,bool blade,bool active,int value)
            {
                float d=size*(active?.94f:.80f);
                // Four tabular digits take just under two em in Asap.
                float margin=(cell.width-d-size*1.96f)*.36f;
                float x=blade?cell.x+margin+d*.5f:cell.xMax-margin-d*.5f;
                var ink=!active?Mist:ready?Ink:blade?Gold:Ice;
                if(active)
                {
                    var tint=GUI.color;
                    var matrix=GUI.matrix;
                    if(blade && lowered)GUI.matrix=Tilt(matrix,new Vector3(x,cell.center.y,0),90);
                    GUI.color=Opacity(ink,tint.a);
                    GUI.DrawTexture(Square(x,cell.center.y,d),LocalGlyph(blade?2:3));
                    GUI.matrix=matrix;
                    GUI.color=tint;
                }
                else Mark(x,cell.center.y,d,blade?Glyph.Attack:Glyph.Guard,Dim);
                if(blade)cell.xMin=x+d*.5f;
                else cell.xMax=x-d*.5f;
                int change=value-(blade?printed.Atk:printed.Defense);
                Text(cell,value.ToString(),size,StatColor(change,ink,ready && active),single:true);
            }
            Value(left,true,attacking,atk);
            Value(right,false,!attacking,def);
        }

        void PlaceRevealValues(Ev e)
        {
            revealOffset=default;
            if(e.P!=0 || e.E=="feud" || e.Z is not int source || e.Target is not int target || shown==null || unit<=0)return;
            var field=shown[1].Field;
            var defender=field[target];
            if(defender==null || defender.Hidden)return;
            revealPlateId=defender.Id;
            float step=Mathf.Abs(At(1,1).x-At(1,0).x);
            var plate=StatPlate(1,target,At(1,target),step);
            // The far row runs right to left. Never displace a neighbour to make room.
            bool left=target+1<Rule.Zones && field[target+1]==null;
            bool right=target>0 && field[target-1]==null;
            revealOffset=board.RevealOffset(source,plate,step,left,right,area,unit);
        }

        bool openingTable,sceneCover;

        void TableCover(float alpha)
        {
            var original=GUI.color;
            GUI.color=Opacity(original,alpha);
            var rect=new Rect(0,0,w,h);
            GUI.DrawTexture(rect,art.BoardSky(mine),ScaleMode.ScaleAndCrop);
            Fill(rect,Shade);
            Crest(Square(w*.5f,h*.5f,114),mine);
            if(openingTable && Time.unscaledTime-fanStart>.85f)
                Text(new Rect(0,h*.5f+72,w,38),"Preparing the arena",23,White);
            GUI.color=original;
        }

        void Table()
        {
            board.Frame(area.width,area.height);
            if (Time.unscaledTime<meetingUntil){ Matchup(); return; }
            if(log){LogPanel();return;}
            if(openingTable)
            {
                if(board.IslandFight)Unfold(1);
                // Hold the existing sky and emblem until there is a surface below the pieces.
                // A slow or failed optional download must not block access to the duel.
                if(!board.HasSurface && board.Pieces.Active>0 && Time.unscaledTime-fanStart<4)
                {
                    sceneCover=true;
                    TableCover(1);
                    return;
                }
                openingTable=false;
                fanStart=selectedAt=Time.unscaledTime;
            }
            // Keep the rival controls in the same input order even when a
            // summon replaces the rest of the display between press and release.
            bool rival=!paused && !guided && !log && pileSeat<0 && !confirmEnd && !Dragging &&
                (busy?playingRival:!match.Human && selected==null && Asked==null);
            bool readHand=rival && D.Player==1 && ace==null && !extra && !fieldVisible;
            if(!readHand && !CanReadFan)handPreview=null;
            if(Event.current.type==EventType.MouseDown)pressedDuringRival=rival;
            if(rival)
            {
                if(TableKey(new Rect(7,5,128,76),"Menu",Glyph.Menu)){paused=true;return;}
                if(TableKey(new Rect(137,5,109,76),"Log",Glyph.Log)){log=true;scroll=0;return;}
                if(FoldKey())return;
                if(TableKey(new Rect(7,82,121,76),fastRival?"1.5×":"1×",Glyph.Skip) && pressedDuringRival)
                    ChangeSpeed(false);
            }
            if (ace!=null)
            {
                // Crossfade the original hand and status display under the ceremony.
                float veil=Motion.Ease(arrival,0,.12f)*(1-Motion.Ease(arrival,.88f,1));
                if(veil<1)
                {
                    var tint=GUI.color;
                    GUI.color=Opacity(tint,1-veil);
                    TableControls();
                    GUI.color=tint;
                }
                Summoning();
                if(paused)PauseOverlay();
                return;
            }
            if(windChoices!=null){ChooseGear();return;}
            if (fusion!=null) { FusionChoice(); return; }
            if (tribute!=null) { TributeChoice(); return; }
            TableControls(readHand);
            FriendNews();
            if(paused)PauseOverlay();
            if(sceneCover && Time.unscaledTime-fanStart<.24f)
                TableCover(1-Motion.Ease(Time.unscaledTime-fanStart,0,.24f));
        }

        bool fieldVisible;
        float fieldChanged=-1;
        void LowerHand(bool lower)
        {
            if(fieldVisible==lower)return;
            fieldVisible=lower;
            fieldChanged=Time.unscaledTime;
            extra=false;
        }

        // On compact screens the hand can overlap the rear slots. A visible
        // hand card owns its pixels, even when a spell is set directly behind it.
        bool OverHand() => HandAtPointer()!=null;
        Card HandAtPointer(Card reading=null)
        {
            if(fieldVisible || !Event.current.isMouse)return null;
            var hand=extra?D.Side[0].Extra:D.Side[0].Hand;
            var pointer=Event.current.mousePosition;
            Card hit=null;
            for(int i=0;i<hand.Count;i++)
            {
                var (slot,tilt)=HandPlace(0,hand,i);
                var pivot=new Vector2(slot.center.x,slot.yMax);
                Vector2 local=Quaternion.Euler(0,0,-tilt)*(pointer-pivot);
                // A tilted edge can expose the print beneath it. Choose the
                // topmost visible card first, then steady a read near a seam.
                if(selected==hand[i])slot.yMin-=SelectedLift(slot);
                if(reading!=null)
                {
                    slot.yMin-=8;
                    if(hand[i]==reading)
                    {
                        var stable=slot;
                        if(i+1<hand.Count)stable.width=HandPlace(0,hand,i+1).box.x-slot.x;
                        stable.xMin-=6;
                        stable.xMax+=6;
                        if(stable.Contains(local+pivot))return hand[i];
                    }
                }
                if(!slot.Contains(local+pivot))continue;
                if(selected==hand[i] && reading==null)return hand[i];
                hit=hand[i];
            }
            return hit;
        }

        bool pressedDuringRival;
        void TableControls(bool readHand=false)
        {
            TrackDuelDrag();
            bool quick = CanOfferActions();
            bool drawer = (selected!=null || !busy && Asked!=null) && !Dragging;
            bool clear=pileSeat<0 && !paused && !drawer && !log && !confirmEnd && !Dragging;
            bool inspect=clear && !busy && match.Human;
            bool input=inspect;
            if(!inspect && recalledStatus!=null)
            {
                if(effect.text==recalledStatus)effectUntil=0;
                recalledStatus=null;
            }
            if(!busy && !paused && D.Ask==null)Available();
            hoverTarget=null;
            if((busy || Asked?.Ids==null) && !discarding)Life(0,inspect);
            Life(1,inspect);
            // A resumed Story may open directly on a response or a mandatory
            // draft. Keep the menu available without answering on the player's behalf.
            bool storyQuestion=campaign!=null && !busy && !paused && D.Ask!=null && match.Human;
            if (inspect || storyQuestion)
            {
                if (TableKey(new Rect(7,5,128,76),"Menu",Glyph.Menu)) { paused=true; return; }
                if(!storyQuestion && TableKey(new Rect(137,5,109,76),"Log",Glyph.Log) && !pressedDuringRival)
                { log=true; scroll=0; return; }
                if(!storyQuestion && !pressedDuringRival && FoldKey())return;
            }
            bool handAbove=OverHand();
            // Claim the visible preview before any fighter behind it.
            if(QueueInspect && inspectNext is int queued && (shown?[0].Hand??D.Side[0].Hand).Exists(c=>c.Id==queued) &&
                Tap(QueuedPreviewBox))
            {inspectNext=null;return;}
            var pane=drawer && !quick && selected!=null && D.Ask==null?InspectorLayout().panel:default;
            Rect actionStrip=default,otherAction=default;
            bool Blocked(Vector2 pt)=>actionStrip.Contains(pt)||otherAction.Contains(pt);
            if(quick && !aiming)
            {
                var actions=ActionRects(ActionSize(),ActionAnchor());
                var last=thirdLabel==null?actions.secondary:actions.third;
                if(selectedZone>=0)
                {
                    actionStrip=actions.primary;
                    otherAction=actions.secondary;
                }
                else actionStrip=Inset(Rect.MinMaxRect(actions.primary.xMin,actions.primary.yMin,last.xMax,actions.secondary.yMax),-4);
            }
            // The clock shares the shelf with the rear row. A visible key or
            // dial must claim its own press before an adjacent card can take it.
            if(mine=="Clockwork" && !guided && !Dragging && !busy && !paused && !log && !confirmEnd &&
                pileSeat<0 && D.Ask==null && match.Human && (!quick || !aiming))
            {
                var face=ClockFace();
                var pointer=Event.current.mousePosition;
                bool canTouch=!pane.Contains(pointer) && !Blocked(pointer) && !handAbove;
                bool ownGear=owner==0 && selected?.Slug!=null && !ConfirmingWind &&
                    (D.Me.Hand.Contains(selected) || Array.IndexOf(D.Me.Field,selected)>=0);
                bool clearKey=!WindButton.Overlaps(pane) && !WindButton.Overlaps(actionStrip) && !WindButton.Overlaps(otherAction);
                bool command=(inspect || ownGear && clearKey) && WindKey();
                if(command || Tap(canTouch && OnDial(face,pointer)?face:default))
                {
                    if(ConfirmingWind)ClearChoice();
                    else ReviewWind(owner==0?selected:null);
                    return;
                }
            }
            var flying=FlyingBounds();
            bool showAllies=quick && selectedZone<0 && primaryChoice?.Move.A=="play" &&
                (selected.Kind=="field" || TargetOf(primaryChoice.Move) is int ally && ally>=Rule.Zones);
            if(drawer && owner==0 && selected?.Kind=="bolt" && !busy && !paused && !log && D.Ask==null)
            {
                // Claim the visible rear cards before the hit areas of tall monsters.
                foreach(var option in options)
                {
                    if(option.Move.A!="play" || option.Move.At is not int slot)continue;
                    var hit=NeedleHit(slot);
                    var pointer=Event.current.mousePosition;
                    if(pane.Contains(pointer) || Blocked(pointer))hit=default;
                    if(Hover(hit))hoverTarget=slot;
                    if(Tap(hit)){ReviewNeedle(slot);return;}
                    if(quick)NeedleRing(slot,hoverTarget==slot);
                }
            }
            if(shown==null)revealOffset=default;
            var rivalHand=shown?[1].Hand??D.Side[1].Hand;
            bool coveringHand=drawer && !quick && DrawerChoices.Count>0 && DrawerChoices[0].Payment!=null;
            if(!coveringHand && (busy || Asked==null) && !guided)
                for(int i=0;i<rivalHand.Count;i++)
                    if(shown?[1].Flying!=rivalHand[i].Id)GUI.DrawTexture(HandPlace(1,rivalHand,i).box,art.Get("back"));

            for(int p=0;p<2;p++)
            for(int z=0;z<5;z++)
            {
                float step=Mathf.Abs(At(p,1).x-At(p,0).x);
                var view=shown?[p];
                var m=view!=null?view.Field[z]:D.Side[p].Field[z];
                if(m!=null)
                {
                    var pt=At(p,z);
                    bool tall=board.Tall(p,z),unknown=p==1 && m.Hidden;
                    if(unknown && (busy && !board.FaceDown(p,z) || board.Casting && z==Rule.Zones/2))continue;
                    var stats=unknown ? Square(pt.x,pt.y-step*.065f,33) : StatPlate(p,z,pt,step);
                    // Leave Activate and Set by the raised card. Move obscured
                    // ally values above their figures while choosing a target.
                    if(showAllies && p==0 && actionStrip.Overlaps(stats))
                    {
                        stats.center=new Vector2(pt.x,pt.y-step*(tall?.88f:.65f)-stats.height*.5f);
                    }
                    float reach=tall && p==0?step*.97f:step*(m.Hidden?.32f:.72f);
                    var hit=Rect.MinMaxRect(pt.x-step*.48f,Mathf.Min(pt.y-reach,stats.yMin),pt.x+step*.48f,
                        Mathf.Max(stats.yMax,pt.y+step*.28f));
                    if(p==0 && tall)
                    {
                        if(z>0 && D.Vacant(p,z-1))hit.xMin-=step*.46f;
                        if(z<4 && D.Vacant(p,z+1))hit.xMax+=step*.46f;
                    }
                    var pointer=Event.current.mousePosition;
                    if(!busy && p==0 && !m.Hidden && !tall && Event.current.type==EventType.MouseDown &&
                        pointer.y<pt.y-step*.56f &&
                        hit.Contains(pointer) && !stats.Contains(pointer) &&
                        !board.ReachesPoint(p,z,pointer,step,area,unit))hit=default;
                    var tint=GUI.color;
                    if(busy)
                    {
                        if(view!=null && view.Committed.Contains(m.Id))continue;
                        float combat=board.CombatLabel;
                        if(p==1 && !unknown && m.Id==revealPlateId)
                        {
                            if(combat<.01f)revealOffset=default;
                            stats.position+=revealOffset*step;
                        }
                        float clearFlight=ClearOf(flying,stats);
                        if(clearFlight<.05f)showPlateAfter[p,z]=Time.unscaledTime+.17f;
                        float uncover=Motion.Ease(Time.unscaledTime-showPlateAfter[p,z],0,.14f);
                        float visible=combat*Mathf.Min(uncover,Mathf.Min(clearFlight,board.LabelWeight(p,z)));
                        if(visible>.01f)visible=Mathf.Min(visible,board.PlateVisibility(p,z,stats,step,area,unit));
                        if(view!=null && view.Leaving==z)visible*=1-Motion.Ease(Time.time-view.LeftAt,0,.24f);
                        GUI.color=Opacity(tint,tint.a*visible);
                    }
                    // A translucent button still needs a quiet area beneath the lettering.
                    bool covered=actionStrip.Overlaps(stats) || otherAction.Overlaps(stats);
                    if(covered)showPlateAfter[p,z]=Time.unscaledTime+.105f;
                    if(GUI.color.a>=.01f && !covered)
                    {
                        bool chosen=quick && p==0 && selected==m;
                        bool light=pale;
                        pale=false; // the numbers of a monster lie on the table and stay dark
                        if(chosen)
                        {
                            Mark(stats.center.x,stats.yMax+17,28,Glyph.Ready,Gold);
                            Fill(Inset(stats,-3),Gold,5);
                        }
                        Fill(stats,Opacity(chosen || p==0 && inspectNext==m.Id?Panel:Carbon,chosen?.93f:.68f),3);
                        if(unknown) Text(stats,"?",22,White);
                        else
                        {
                            bool attacking=m.Pos=="atk";
                            bool known=fieldActions.TryGetValue(m.Id,out var actions) && p==0 && !m.Hidden &&
                                D.Player==0 && D.Ask==null && previous==match;
                            bool ready=known && attacking && actions.attack;
                            bool power=known && actions.power;
                            var opposite=(shown?[1-p].Field??D.Side[1-p].Field)[Rule.Zones-1-z];
                            bool locked=!m.Hidden && (m.Stuck>0 || m.Column || D.Has(opposite,"face"));
                            var marker=locked?Glyph.Lock:power?Glyph.Magic:m.Twice?Glyph.Again:Glyph.None;
                            BattleStats(stats,m,view?.Attack[z]??D.Atk(p,m),view?.Defense[z]??D.Def(p,m),
                                ready,known && !ready,marker,view?.Status.Shield??D.Side[p].Shield);
                            if(input && (ready || power))
                            {
                                hit.yMax+=22;
                                float mid=stats.center.x;
                                if(ready)
                                {
                                    Print(new Rect(mid-23,stats.yMax-1,46,18),Cut.Stub,Carbon);
                                    Mark(mid,stats.yMax+6,21,Glyph.Ready,Gold);
                                }
                            }
                        }
                        pale=light;
                    }
                    GUI.color=tint;
                    if(inspect && (p==0?SourceTap(handAbove?default:hit,m,false):Tap(hit))){Select(m,p);return;}
                    if(p==0 && QueueInspect && Tap(hit)){inspectNext=m.Id;return;}
                    if(!busy && selected!=null && !Dragging && D.Ask==null && !log && !paused && !guided &&
                        !handAbove && (!quick || !aiming) &&
                        (!quick || m!=selected && (p!=0 || selectedZone>=0 || primaryChoice?.Move.A=="play")))
                    {
                        // Only the pixels under the controls are blocked. The rest of that
                        // figure and its stat plate can still be selected with a single tap.
                        if(Blocked(Event.current.mousePosition) || pane.Contains(Event.current.mousePosition))hit=default;
                        var offered=DrawerChoices;
                        int targetKey=p==0?Rule.Zones+z:z;
                        int found=owner==0?offered.FindIndex(o=>(!quick || o.Move.A==primaryChoice?.Move.A) &&
                            TargetOf(o.Move)==targetKey):-1;
                        if(quick && p==0 && selectedZone<0 && found<0)hit=default;
                        if(found>=0 && Hover(hit))hoverTarget=targetKey;
                        // A locked hand card has no target to pick. Let the player
                        // start an attack directly from the exposed part of the table.
                        bool changeSource=!quick && owner==0 && options.Count==0 && D.Me.Hand.Contains(selected);
                        bool canDrag=p==0 && (changeSource || m==selected && board.PreviewHour.HasValue);
                        if(canDrag ? SourceTap(hit,m,false) : Tap(hit))
                        {
                            if(found>=0)
                            {
                                // A drop or a first tap only aims. A second tap on the
                                // same marked defender confirms the displayed attack.
                                if(quick && p==1 && focusTarget==targetKey && actionList==options &&
                                    primaryChoice?.Move.A=="attack" && primaryChoice.Move.T==z &&
                                    UseAction("attack"))return;
                                focusTarget=targetKey;
                                aimAtRival=false;
                                if(quick)actionList=null;
                                else first=(found/RowsInDrawer)*RowsInDrawer;
                                Sound("tap");
                            }
                            else Select(m,p);
                            return;
                        }
                    }
                }
                if(!busy && D.Side[p].Tomb[z]!=null)
                {
                    var point=At(p,z);
                    Mark(point.x,point.y+step*.18f,25,Glyph.Lock,Gold);
                    if(inspect && Tap(new Rect(point.x-step*.45f,point.y-step*.6f,step*.9f,step*.91f)))
                    { Notice("Mummy   /   Zone blocked by Khepharon"); return; }
                }
                var b=D.Side[p].Back[z];
                if(b!=null && (p==0 || b.Up))
                {
                    var pt=At(p,z,true);
                    var r=new Rect(pt.x-step*.35f,pt.y-30,step*.70f,52);
                    if(p==0 && fieldVisible)r=Square(pt.x,pt.y,Mathf.Min(ActionSize(),step*.93f));
                    if(b.Up && b.Kind=="way")
                    {
                        float rear=Mathf.Abs(At(p,1,true).x-At(p,0,true).x);
                        r.xMin=Mathf.Min(r.xMin,pt.x-.44f*rear);
                        r.xMax=Mathf.Max(r.xMax,pt.x+.44f*rear);
                        r.yMin=Mathf.Min(r.yMin,pt.y-.54f*rear);
                        r.yMax=Mathf.Max(r.yMax,pt.y+.24f*rear);
                    }
                    if(inspect && Tap(p==0 && handAbove?default:r)) { Select(b,p); return; }
                }
            }
            for(int p=0;p<2;p++)
            {
                var ground=MapPosition(Board.GroundSlot(p));
                float step=Mathf.Abs(At(p,1).x-At(p,0).x);
                if(inspect && D.Side[p].Ground!=null && Tap(Rect.MinMaxRect(ground.x-53,ground.y-Mathf.Max(32,.37f*step),ground.x+53,ground.y+32)))
                { Select(D.Side[p].Ground,p);return; }
            }
            if(quick || !drawer || D.Ask!=null || !DrawerRight)TurnControl(input||confirmEnd);
            float by=board.IslandFight && w/h<1.82f?90:h*.622f-7;
            if(inspect && !guided && (D.Side[0].Extra.Count>0 || extra) &&
                TableKey(new Rect(8,by,extraReady&&!extra?225:199,76),extra?"Hand":"Extra Deck",
                    extra?Glyph.Hand:extraReady?Glyph.Summon:Glyph.Decks,extra||extraReady,
                    extraReady&&!extra?Method(mine)+" ready":null))
            {SwitchHand();return;}
            if(inspect && !guided && (fieldVisible || D.Side[0].Back.Any(c=>c!=null)) &&
                TableKey(new Rect(8,by+77,144,76),fieldVisible?"Hand":"Field",fieldVisible?Glyph.Hand:Glyph.Eye,fieldVisible))
            {LowerHand(!fieldVisible);return;}
            // On 4:3 and 16:9 screens the deck can lie behind a visible shortcut.
            // Let the shortcut claim the original press before the stack below it.
            if(inspect && !guided && !handAbove && (InspectPile(0) || InspectPile(1)))return;
            if(!drawer && !paused && !log)
            {
                if(!busy && pileSeat<0){EmptyDeck(0);EmptyDeck(1);}
                if(!guided && ace==null && pileSeat<0 && !confirmEnd)ShowEffects();
                if(Time.unscaledTime<showUntil && !string.IsNullOrEmpty(note) && Time.time>=effectUntil)
                {
                    var msg=new Rect(w*.32f,h*.442f-19,w*.36f,38);
                    Fill(msg,Deep,5); Text(msg,note,19,White);
                }
                Hand(inspect && !fieldVisible,readHand);
                if(flying.width>0 && (flying.yMax>h*.65f || (handPreview!=null || inspectNext.HasValue) && flying.Overlaps(HandPreviewBox)))
                    board.AboveHand(CardStock);
                LifeNumbers();
            }
            DrawDuelDrag();
            if(drawer && !busy && !paused)
            {
                if(quick)
                {
                    Hand(true);
                    // Hand() may have just dismissed the pair or selected a different card.
                    if(selected!=null && actionList==options && !ReadingAnother)ActionPair();
                }
                else if(selected!=null || D.Ask!=null) Drawer();
            }
            if(guided && !quick && !busy && !paused && !log) Guide();
            if(inspect || quick)ReadHeldCard();
            if(pileSeat>=0){PilePanel();return;}
            if(inspect && (extra || fieldVisible) && Tap(new Rect(0,0,w,h)))
            {LowerHand(false);extra=false;return;}
        }

        void PauseOverlay()
        {
            if(abandonRun){AbandonPrompt();return;}
            if(match.Friendly){FriendMenu();return;}
            Fill(new Rect(0,0,w,h),Opacity(Shade,.42f));
            if(Key(new Rect(w/2-188,h/2-267,376,80),fastAttack?"My attack animations   1.5×":"My attack animations   1×",false,23,Glyph.Attack))
            {ChangeSpeed(true);return;}
            if(Key(new Rect(w/2-188,h/2-177,376,80),fastRival?"Rival speed   1.5×":"Rival speed   1×",false,23,Glyph.Skip))
            {ChangeSpeed(false);return;}
            if(Key(new Rect(w/2-188,h/2-87,376,80),"Continue",true) ||
                OutsidePopup(new Rect(w/2-200,h/2-275,400,Practicing || campaign!=null?456:366)))
            {paused=false;return;}
            if(Practicing && Key(new Rect(w/2-188,h/2+93,376,80),"Restart practice")) { StartGame(false,mine); return; }
            if(campaign!=null && Key(new Rect(w/2-188,h/2+93,376,80),"Abandon run",false,23,Glyph.Close))
            {AskAbandonRun();return;}
            string exit=Practicing?"Leave practice":D.Winner.HasValue && campaign==null || Venue.Now!=null?"Leave duel":"Save and leave";
            if(Key(new Rect(w/2-188,h/2+3,376,80),exit)) { Persist(); Home(); }
        }

        readonly System.Collections.Generic.HashSet<int> available = new();
        System.Collections.Generic.HashSet<int> dim=new(),wasDim=new();
        float handChangedAt;
        Session previous;
        int evaluated = -1;
        float DrawerWidth => Mathf.Clamp(w*.328f,396,468);
        bool QueueInspect => busy && !paused && ace==null && !guided && D.Winner==null && D.Ask==null && match.Human;

        // Reading a print never selects a move or holds up the rival's next play.
        Card handPreview;
        Rect HandPreviewBox => new Rect(w-374,h-360,362,232);
        Rect QueuedPreviewBox => new Rect(w-374,h-360,362,270);
        void ShowHandPreview(Card card,bool queued=false)
        {
            var box=queued?QueuedPreviewBox:HandPreviewBox;
            float x=box.x,y=box.y;
            Print(box,Cut.Panel,Glass(.78f));
            PaintCard(new Rect(x+16,y+12,53,77),card,mine);
            Text(new Rect(x+82,y+11,224,42),CardName(card,mine),29,White,TextAnchor.MiddleLeft,caps,single:true);
            Mark(x+332,y+32,26,Glyph.Close,Mist);
            Stats(new Rect(x+82,y+52,266,35),card,mine,0);
            EffectCopy(new Rect(x+17,y+98,328,120),card,mine);
            if(queued)
            {
                Mark(x+31,y+241,27,Glyph.Hour,Gold);
                Text(new Rect(x+52,y+222,box.width-66,38),"Opens when this play ends",22,Gold,TextAnchor.MiddleLeft,bold,single:true);
            }
        }

        void Hand(bool input,bool readHand=false)
        {
            var hand=extra?D.Side[0].Extra:shown?[0].Hand??D.Side[0].Hand;
            var e=Event.current;
            bool press=readHand && e.type==EventType.MouseDown && e.button==0 && GUIUtility.hotControl==0 &&
                Input.touchCount<=1 && new Rect(0,0,w,h).Contains(e.mousePosition);
            bool visible=false;
            Card waiting=null;
            bool local=input && !busy && !extra && !fieldVisible;
            var front=local && e.type==EventType.MouseDown?HandAtPointer():null;
            // Suspend the original choice while inspecting another print. Release
            // returns to the same choice without arming either player's actions.
            bool browse=ReadingAnother;
            var focused=browse?handPreview:selected;
            int top=focused!=null?hand.IndexOf(focused):-1;
            float fade=Motion.Ease(Time.unscaledTime-handChangedAt,0,.16f);
            for(int order=0;order<hand.Count;order++)
            {
                // Raise the whole chosen print over both neighbours in a tight fan.
                int i=top<0 || order<top?order:order==hand.Count-1?top:order+1;
                var c=hand[i];
                if(shown?[0].Flying==c.Id || LiftedForDrag(c))continue;
                var (rect,angle)=HandPlace(0,hand,i);
                float lift=Motion.Ease(Time.unscaledTime-fieldChanged,0,.22f);
                rect.y+=Mathf.Lerp(0,h+70-rect.y,fieldVisible?lift:1-lift);
                if(rect.y>=h+55)continue;
                var matrix=GUI.matrix;
                var pivot = new Vector3(rect.center.x, rect.yMax, 0);
                GUI.matrix=Tilt(matrix,pivot,angle);
                var picture=rect;
                if(selected==c && !browse || (busy && held==c.Id && shown?[0].Offered.ContainsKey(c.Id)!=true))picture.y-=SelectedLift(rect);
                // During recovery a tap reads the print. Lift it once, when controls are ready.
                if(QueueInspect && inspectNext==c.Id)waiting=c;
                bool reading=(readHand || browse) && handPreview?.Id==c.Id;
                if(reading && !readHand)picture.y-=16*FanReveal;
                visible|=reading;
                bool examining=focused==c || inspectNext==c.Id || reading;
                float mute=examining || previous!=match ? 0 :
                    Mathf.Lerp(wasDim.Contains(c.Id)?.5f:0,dim.Contains(c.Id)?.5f:0,fade);
                PaintCard(picture,c,mine,examining,mute);
                if(selected==c)rect.yMin=picture.y;
                if(local && e.type==EventType.MouseDown && front!=c)rect=default;
                else if(!local && selected!=c && i+1<hand.Count)rect.width=HandPlace(0,hand,i+1).box.x-rect.x;
                // Use the tilted hit area on press. Leave no button armed for
                // a release that might fall over a newly arrived response.
                bool hit=press && rect.Contains(e.mousePosition);
                bool pick=!readHand && (input?SourceTap(rect,c,true):QueueInspect && Tap(rect));
                GUI.matrix=matrix;
                if(hit)
                {
                    // A copy keeps Stats on printed values even if the rules have moved the card.
                    handPreview=reading?null:c.Clone();
                    e.Use();
                    return;
                }
                if(!pick)continue;
                if(busy)inspectNext=c.Id;
                else Select(c);
                return;
            }
            if(waiting!=null && !readHand)
            {
                if(e.type==EventType.Repaint)ShowHandPreview(waiting,true);
                // An open spot or the close mark cancels only the pending inspection.
                if(Tap(new Rect(0,0,w,h)))inspectNext=null;
                return;
            }
            if(!readHand || handPreview==null)return;
            if(press){handPreview=null;e.Use();}
            else if(e.type==EventType.Repaint)
            {
                if(visible)ShowHandPreview(handPreview);
                else handPreview=null;
            }
        }

        string incomingTitle,incomingEffect;
        int answerIndex;
        bool discarding;
        bool AnswerButton(Rect r,string title,string result,Glyph icon)
        {
            ButtonFace(r,Panel);
            Mark(r.x+32,r.y+23,28,icon,Ice);
            Text(new Rect(r.x+57,r.y+5,r.width-63,36),title,25,White,TextAnchor.MiddleLeft,single:true);
            Text(new Rect(r.x+15,r.y+40,r.width-25,34),result,21,White,TextAnchor.MiddleLeft,normal,single:true);
            return Tap(r);
        }

        void IncomingPanel()
        {
            if(string.IsNullOrEmpty(incomingTitle))return;
            float header=Mathf.Min(w-567,744);
            var top=new Rect((w-header)/2,8,header,109);
            PanelBox(top,Tone(theirs));
            Mark(top.x+32,top.center.y,35,D.Ask.When=="attack"?Glyph.Attack:Glyph.Chain,Gold);
            float start=top.x+63,span=top.width-81;
            Text(new Rect(start,top.y+6,span,34),incomingTitle,23,Gold,TextAnchor.MiddleLeft,single:true);
            Text(new Rect(start,top.y+42,span,62),incomingEffect,20,White,TextAnchor.UpperLeft,normal,fit:true);
        }

        void Response()
        {
            var q=D.Ask;
            if(!match.Human || options.Count==0)return;
            if(q.Ids!=null)
            {
                if(q.When=="draft")CardChoice(options,"Draft a player","Draft player");
                else CardChoice(options,"Choose a defender","Place in defense");
                return;
            }
            IncomingPanel();
            int count=q.May.Count;
            int index=answerIndex%count,z=q.May[index];
            var card=D.Side[0].Back[z];
            if(discarding)
            {
                CardChoice(options.Where(o=>o.Move.Z==z).ToList(),"Discard for "+CardName(card,mine),"Discard and use");
                return;
            }
            float width=Mathf.Min(w-342,839),y=h-237;
            // Reserve the corner for LP and let the choice follow the active back row slot.
            float x=Mathf.Clamp(At(0,z,true).x-width/2,283,w-width-19);
            var box=new Rect(x,y,width,223);
            PanelBox(box,Tone(mine));
            var artBox=new Rect(x+22,y+24,114,166);
            PaintCard(artBox,card,mine);
            float left=x+162,room=width-184;
            Text(new Rect(left,y+8,room-153,45),CardName(card,mine),31,White,TextAnchor.MiddleLeft,caps,single:true);
            if(count>1)
            {
                if(Plain(new Rect(box.xMax-172,y+4,163,55),"Next  "+(index+1)+" / "+count,Glyph.Right,20))
                {answerIndex=(index+1)%count;Sound("tap");return;}
            }
            else Text(new Rect(box.xMax-147,y+11,125,39),"ZONE "+(z+1),18,Ice,TextAnchor.MiddleRight,menuFont);
            string warning=D.Me.Shield?EffectText.ShieldedTrap(card.Kind):null;
            Text(new Rect(left,y+55,room,warning==null?72:34),Effect(card,mine),21,White,TextAnchor.UpperLeft,normal,fit:true);
            if(warning!=null)
                Text(new Rect(left,y+88,room,34),warning,21,Gold,TextAnchor.UpperLeft,bold,single:true);
            var pass=options[^1];
            bool discard=card.Kind=="deny";
            var use=options.First(o=>o.Move.Z==z);
            if(AnswerButton(new Rect(left,y+126,room*.5f-6,84),"Pass",pass.Detail,Glyph.Skip))
            {StartCoroutine(Act(pass.Move));return;}
            if(AnswerButton(new Rect(left+room*.5f+6,y+126,room*.5f-6,84),discard?"Choose cost":"Use",discard?"Discard one card":use.Detail,Glyph.Magic))
            {
                if(discard){discarding=true;first=0;Sound("tap");}
                else StartCoroutine(Act(use.Move));
            }
        }

        // Draft picks and discard payments both present the actual candidate cards.
        void CardChoice(System.Collections.Generic.List<Session.Option> choices,string heading,string action)
        {
            int count=choices.Count;
            int index=first%count;
            var choice=choices[index];
            var card=match.Find(choice.Move.Id.Value);
            float y=h-311,wide=Mathf.Min(1480,w),x=(w-wide)/2;
            float details=408,right=x+wide-details;
            Fill(new Rect(0,y,w,h-y),ReadingInk);
            Fill(new Rect(0,y,w,3),Tone(mine));
            Text(new Rect(x+25,y+6,wide-details-202,50),heading,29,Gold,TextAnchor.MiddleLeft,single:true);
            int cols=Mathf.Clamp((int)((wide-details-46)/128),4,7);
            int page=index/cols,items=Mathf.Min(count-page*cols,cols);
            float step=Mathf.Min(165,(wide-details-42)/items);
            float mid=(x+right)*.5f;
            if(count>cols && Plain(new Rect(right-172,y+4,155,56),"More  "+(page+1)+"/"+((count+cols-1)/cols),Glyph.Right,19))
            {first=(page+1)*cols>=count?0:(page+1)*cols;return;}
            for(int i=0;i<items;i++)
            {
                int k=page*cols+i;
                float cx=mid+(i-(items-1)*.5f)*step;
                var c=match.Find(choices[k].Move.Id.Value);
                bool selectedNow=index==k;
                var hit=new Rect(cx-step*.49f,y+64,step*.98f,235);
                PaintCard(new Rect(cx-53,y+(selectedNow?74:85),106,155),c,mine,selectedNow);
                Text(new Rect(hit.x,y+246,hit.width,50),CardName(c,mine),21,selectedNow?Gold:Mist,TextAnchor.MiddleCenter,null,fit:true);
                if(!Tap(hit))continue;
                first=k;Sound("tap");return;
            }
            Fill(new Rect(right-11,y+25,1.5f,264),Line);
            float start=right+9,room=details-37;
            Text(new Rect(start,y+13,room,44),CardName(card,mine),31,White,TextAnchor.MiddleLeft,caps,single:true);
            Stats(new Rect(start,y+61,room,34),card,mine,0);
            EffectCopy(new Rect(start,y+102,room,102),card,mine);
            int gap=discarding?115:0;
            if(discarding && Plain(new Rect(start,y+222,108,69),"Back",Glyph.Left,20))
            {first=0;discarding=false;return;}
            if(Key(new Rect(start+gap,y+222,room-gap,69),action,true,22,Glyph.Check))
                StartCoroutine(Act(choice.Move));
        }

        Glyph ActionIcon(Move m) => m.A switch {
            "attack"=>Glyph.Attack, "summon" when !m.Hidden=>Glyph.Summon, "summon" or "set"=>Glyph.Set,
            "turn"=>selected?.Pos=="def"?Glyph.Attack:Glyph.Guard, "wind"=>Glyph.Hour, "dock"=>Glyph.Chain,
            "call"=>mine=="Clockwork"?Glyph.Hour:Glyph.Summon, "split"=>Glyph.Cards, _=>Glyph.Magic
        };

        bool ActionButton(Rect r, Session.Option option,bool main)
        {
            var move=option.Move;
            string title=move.As.HasValue?option.Title.Replace("Call",Method(mine)):option.Title;
            if(mine=="Clockwork" && move.A=="call")title="Wind to 12   ·   "+Method(mine);
            string detailText=option.Detail;
            if(D.Phase=="battle" && move.A=="split" && move.Z is int slot)
                detailText="Zone "+(slot+1)+" · "+D.Me.Field[slot].Of.Count+" parts · No attack yet";
            if(D.Phase=="battle" && move.A=="summon" && !move.Hidden && string.IsNullOrEmpty(detailText))
                detailText="Cannot attack this turn";
            bool detail=!string.IsNullOrEmpty(detailText);
            Color ink=main?Ink:White;
            var face=ButtonFace(r,main?White:Panel,main);
            Mark(face.x+31,face.center.y,31,ActionIcon(move),ink);
            float left=face.x+54,room=face.width-84;
            Text(new Rect(left,face.y+(detail?1:0),room,detail?31:face.height),title,
                detail?22:23,ink,TextAnchor.MiddleLeft,null,single:true);
            if(detail) Text(new Rect(left,face.y+29,room-8,26),detailText,20,main?Panel:Mist,TextAnchor.MiddleLeft,normal,single:true);
            bool chosen=focusTarget.HasValue && DrawerTarget(move)==focusTarget;
            if(chosen)Fill(new Rect(face.x+6,face.y+7,5,face.height-14),Brass,3);
            Mark(face.xMax-23,face.center.y,chosen?25:19,chosen?Glyph.Check:Glyph.Right,main?Ink:Dim);
            return Tap(r);
        }

        int? focusTarget, hoverTarget;
        bool ConfirmingWind => selected!=null && board.PreviewHour.HasValue && DrawerChoices.Count==1 &&
            DrawerChoices[0].Move.A=="wind";
        float WindHeight => !ConfirmingWind ? 0 : match.WindWarning(board.PreviewHour)==null ? 112 : 147;
        System.Collections.Generic.List<Session.Option> DrawerChoices =>
            actionList==options && payments!=null ? payments : options;
        int? TargetOf(Move move) => match.TargetOf(selected,move);
        int? DrawerTarget(Move move) => selected?.Kind=="bolt" && move.A=="play" ? move.At : TargetOf(move);

        Rect ClearNeedleTargets(Rect panel)
        {
            if(owner!=0 || selected?.Kind!="bolt")return panel;
            foreach(var option in options)
            {
                if(option.Move.A!="play" || option.Move.At is not int slot)continue;
                var hit=NeedleHit(slot);
                if(panel.Overlaps(hit))panel.y=Mathf.Min(h-panel.height-8,hit.yMax+4);
            }
            return panel;
        }

        int RowsInDrawer=>Mathf.Clamp(Mathf.FloorToInt((h-(DrawerRight?110:14)-172-268)/72),2,4);
        (Rect panel,bool fusionCard,int count,bool reserveOnly) InspectorLayout()
        {
            var choices=DrawerChoices;
            bool fusionCard=selected.Kind=="make" && Book.StyleOf(mine).Call=="fusion" && choices.Any(o=>o.Move.As.HasValue);
            int n=fusionCard?choices.Count(o=>!o.Move.As.HasValue)+1:choices.Count;
            bool reserveOnly=n==1 && !fusionCard && choices[0].Move.A=="set";
            bool recipe=owner==0 && selected.Extra && D.Me.Extra.Contains(selected);
            float height=owner==1 && selected.Hidden?171:n==0?(recipe?426:375):
                274+Mathf.Min(RowsInDrawer,n)*72+(reserveOnly?62:0)+WindHeight;
            bool right=DrawerRight;
            var panel=new Rect(right?w-DrawerWidth-14:14,right?110:14,DrawerWidth,height);
            return (ClearNeedleTargets(panel),fusionCard,n,reserveOnly);
        }

        bool DrawerRight
        {
            get
            {
                if(selected==null || D.Ask!=null || board.PreviewHour.HasValue)return false;
                if(DropZone is int zone)return At(0,zone).x<w*.43f;
                int z=Array.IndexOf(D.Side[owner].Field,selected);
                if(z>=0)return At(owner,z).x<w*.43f;
                if(owner!=0 || selected.Kind==null || selected.Up)return false;
                // Leave the legal allies and their stat plates exposed. The panel
                // must stay put when the player switches between those allies.
                int balance=0;
                foreach(var choice in DrawerChoices)
                    if(TargetOf(choice.Move) is int key && key>=Rule.Zones)
                        balance+=Rule.Zones/2-(key-Rule.Zones);
                return balance>0;
            }
        }

        // Compare the totals on the plate with the printed values, including auras and caps.
        string FieldNote(int p,int zone,int attackChange,int defenseChange)
        {
            var m=D.Side[p].Field[zone];
            string state=m.Column?"Carries the sun":m.Stuck>0?"Cannot attack":
                D.Faced(p,zone)?"Attack blocked":D.Marked(p,m)>0?"Marked":
                m.Twice?"Double attack":m.Past && !m.Attacked?"Direct attack":
                D.Side[p].Shield?"Shields Up":null;
            string Signed(int n) => n>0?"+"+n:"−"+(-n);
            string change=attackChange==0 && defenseChange==0?null:
                attackChange==defenseChange?Signed(attackChange)+" ATK & DEF":
                attackChange==0?Signed(defenseChange)+" DEF":
                Signed(attackChange)+" ATK"+(defenseChange==0?"":"  "+Signed(defenseChange)+" DEF");
            return state==null?change:change==null?state:state+" · "+change;
        }

        void Drawer()
        {
            if(D.Ask!=null){ Response();return; }
            var choices=DrawerChoices;
            var (pane,isFusion,count,reserveOnly)=InspectorLayout();
            float width=pane.width,x=pane.x,y=pane.y;
            const float line=72;
            int shown=RowsInDrawer;
            first=Mathf.Max(0,Mathf.Min(first,(count-1)/shown*shown)/shown*shown);
            int pages=Mathf.Max(1,(count+shown-1)/shown);
            bool secret=owner==1 && selected.Hidden;
            var bill=!isFusion && owner==0 && choices.Count>0?choices[0].Payment:null;
            float windHeight=WindHeight;
            if(bill!=null)SummonPreview(bill,pane);
            // An open inspector intercepts only its own rectangle. A card below it
            // is still visible and must be selectable without closing the panel.
            var current=selected;
            if((extra || mine=="Clockwork") && bill!=null && bill.Of.Any(q=>q.Id.HasValue && D.Me.Hand.Any(c=>c.Id==q.Id)))
                PaymentHand(bill,pane);
            else Hand(!pane.Contains(Event.current.mousePosition));
            if(selected!=current)return;
            PanelBox(pane,Tone(match.Decks[owner]));
            if(Plain(new Rect(pane.xMax-80,y,80,70),"",Glyph.Close))
            {ClearChoice();return;}
            string ownDeck=match.Decks[owner];
            string seat=owner==1?"RIVAL":D.Side[0].Field.Contains(selected)||D.Side[0].Ground==selected?"FIELD":
                D.Side[0].Extra.Contains(selected)?"EXTRA":D.Side[0].Hand.Contains(selected)?"HAND":
                D.Side[0].Grave.Contains(selected)?"GRAVE":selected.Up?"BACK ROW":"SET";
            if(OutsidePopup(pane)){ClearChoice();return;}
            int graveIndex=D.Side[owner].Grave.IndexOf(selected);
            if(graveIndex>=0)
            {
                var grave=D.Side[owner].Grave;
                seat="GRAVE  "+(graveIndex+1)+" / "+grave.Count;
                if(grave.Count>1)
                {
                    float navY=pane.yMax-82;
                    if(Plain(new Rect(x+12,navY,width*.46f,76),"Previous",Glyph.Left))
                    {Select(grave[(graveIndex+grave.Count-1)%grave.Count],owner);return;}
                    if(Plain(new Rect(x+width*.51f,navY,width*.46f,76),"Next",Glyph.Right))
                    {Select(grave[(graveIndex+1)%grave.Count],owner);return;}
                }
            }
            if(secret)
            {
                Mark(pane.center.x,y+55,41,Glyph.Lock,Dim);
                Text(new Rect(x,y+84,width,58),"Face down",30,White);
                return;
            }
            float left=x+130, room=width-146;
            var leftAlign=TextAnchor.MiddleLeft;
            var pic=new Rect(x+19,y+20,95,139);
            PaintCard(pic,selected,ownDeck);
            string name=CardName(selected,ownDeck),grade=Art.Rarity(selected);
            bool monster=selected.Slug!=null;
            string type=monster?"Monster":SpellLabel(selected,ownDeck);
            Text(new Rect(left,y+7,room-(pages>1?192:49),34),pages>1?seat:seat+"  /  "+Title(ownDeck).ToUpperInvariant(),17,Mist,leftAlign,single:true);
            Text(new Rect(left,y+39,room,48),name,35,White,leftAlign,caps,single:true);
            var finish=GradeColor(grade);
            Mark(left+8,y+100,16,Glyph.Gem,finish);
            int zone=monster?Array.IndexOf(D.Side[owner].Field,selected):-1;
            string fieldNote=null;
            if(monster)
            {
                var m=Info(selected);
                int atk=zone>=0?D.Atk(owner,selected):m.Atk,def=zone>=0?D.Def(owner,selected):m.Defense;
                if(zone>=0)fieldNote=FieldNote(owner,zone,atk-m.Atk,def-m.Defense);
                void Stat(float start,float space,Glyph sign,int value,Color color,int change=0)
                {
                    Mark(left+start+12,y+141,23,sign,color);
                    Text(new Rect(left+start+28,y+118,space-28,46),value.ToString(),24,StatColor(change,White),leftAlign,single:true);
                }
                Stat(0,room*.39f,Glyph.Attack,atk,Gold,atk-m.Atk);
                Stat(room*.39f,room*.39f,Glyph.Guard,def,Ice,def-m.Defense);
                Stat(room*.78f,room*.22f,Glyph.Level,m.Level,Gold);
            }
            else
            {
                Mark(left+12,y+141,25,Glyph.Magic,Ice);
                Text(new Rect(left+32,y+119,room-34,42),type,22,Ice,leftAlign,single:true);
            }
            string identity=selected.Token?"Token"+(fieldNote==null?"":"  ·  "+fieldNote):fieldNote??grade+(monster?"   /   Monster":"");
            Text(new Rect(left+24,y+84,room-24,32),WithLoops(identity,selected),
                19,fieldNote==null?finish:White,leftAlign,single:true);
            EffectCopy(new Rect(x+19,y+169,width-36,93),selected,ownDeck);
            if(windHeight>0)
            {
                int next=board.PreviewHour.Value;
                string title=match.ClockSum(Info(selected).Level,next);
                string result=match.WindResult(next);
                Fill(new Rect(x+19,y+263,width-38,1.5f),Line);
                Text(new Rect(x+19,y+269,width-38,37),title,24,Gold,leftAlign,single:true);
                Text(new Rect(x+19,y+306,width-38,61),result,22,White,leftAlign,normal,fit:true);
                if(match.WindWarning(board.PreviewHour) is string warning)
                {
                    Mark(x+32,y+386,23,Glyph.Lock,Gold);
                    Text(new Rect(x+52,y+368,width-71,36),warning,21,Gold,leftAlign,normal,single:true);
                }
            }
            if(count==0)
            {
                if(graveIndex>=0 && D.Side[owner].Grave.Count>1)return;
                var hint=new Rect(x+20,y+274,width-40,pane.height-287);
                Fill(new Rect(hint.x,hint.y-4,hint.width,1.5f),Line);
                Mark(hint.x+16,hint.center.y,29,owner==1?Glyph.Info:Glyph.Lock,owner==1?Mist:Gold);
                var status=new SideStatus(D.Side[owner]);
                string reason=owner==0?Reason():zone>=0 && status.Active?status.Detail(owner,D.Player):"Rival's card";
                Text(new Rect(hint.x+44,hint.y+4,hint.width-44,hint.height-8),reason,
                    21,owner==1?White:Gold,leftAlign,normal,fit:true);
                return;
            }
            if(pages>1)
            {
                if(Plain(new Rect(pane.xMax-212,y+2,132,65),"Page "+(first/shown+1)+"/"+pages,Glyph.Right,20))
                {focusTarget=null;first=first+shown>=count?0:first+shown;return;}
            }
            if(reserveOnly)
            {
                string how=choices[0].Move.Rear.HasValue?"Set face down in this slot.":
                    Spell(selected,mine)?.Trap==true?"Activate in response on your rival’s turn.":Reason();
                Text(new Rect(x+20,pane.yMax-70,width-40,62),how,20,Mist,TextAnchor.MiddleLeft,normal,fit:true);
            }
            int index=0;
            bool offered=false;
            foreach(var option in choices)
            {
                bool summon=isFusion && option.Move.As.HasValue;
                if(summon&&offered)continue;
                if(summon)offered=true;
                if(index>=first && index<first+shown)
                {
                    var r=new Rect(x+15,y+263+windHeight+line*(index-first),width-30,70);
                    if(summon)
                    {
                        if(Key(r,"Activate",true,23,Glyph.Chain))
                        {OpenFusion();return;}
                    }
                    else
                    {
                        var m=option.Move;
                        int? aimed=DrawerTarget(m);
                        if(aimed.HasValue && (Hover(r)||Pressed(r)))hoverTarget=aimed;
                        bool light=aimed.HasValue && focusTarget.HasValue?focusTarget==aimed:
                            index==first && (!aimed.HasValue || choices.Count==1);
                        if(ActionButton(r,option,light))
                        {
                            if(m.A=="summon" && m.Tributes?.Count>0)OpenTribute(m);
                            else if(m.A=="wind" && !ConfirmingWind)ReviewWind(selected);
                            else StartCoroutine(Act(option.Move));
                            return;
                        }
                    }
                }
                index++;
            }
            if(selected.Kind=="bolt")
            {
                foreach(var choice in choices)
                    if(choice.Move.A=="play" && choice.Move.At is int slot)
                        NeedleRing(slot,(hoverTarget??focusTarget)==slot,focusTarget==slot);
                return;
            }
            if((hoverTarget??focusTarget) is int target)
            {
                int targetSeat=target<Rule.Zones?1:0,slot=target%Rule.Zones;
                var marked=D.Side[targetSeat].Field[slot];
                if(marked==null)return;
                var spot=At(targetSeat,slot);
                float size=Mathf.Abs(At(targetSeat,1).x-At(targetSeat,0).x);
                bool aimed=focusTarget==target;
                // Leave the numbers beneath a face-up target unobstructed, even on touch-down.
                float top=marked.Hidden?.28f:.50f;
                Symbol(new Rect(spot.x-size*.46f,spot.y-size*top,size*.92f,size*.51f),Glyph.Ring,aimed?Gold:White);
                if(aimed)
                {
                    var lockOn=Square(spot.x+size*.31f,spot.y-size*.27f,38);
                    Fill(lockOn,Gold,19);
                    Mark(lockOn.center.x,lockOn.center.y,26,Glyph.Check,Ink);
                }
            }
        }

        void PaymentHand(Recipe bill,Rect pane)
        {
            // The inspector already shows the result. Show the real prices where they will lift.
            var hand=D.Me.Hand;
            var original=GUI.color;
            for(int pass=0;pass<2;pass++)
            for(int i=0;i<hand.Count;i++)
            {
                var c=hand[i];
                bool pay=bill.Of.Any(q=>q.Id==c.Id);
                if(pay!=(pass==1))continue;
                var slot=HandSlot(0,hand.Count,i,true);
                var box=pay?MaterialBox(slot.box,true):slot.box;
                var matrix=GUI.matrix;
                if(!pay)GUI.matrix=Tilt(matrix,new Vector2(box.center.x,box.yMax),slot.angle);
                GUI.color=Opacity(original,pay?original.a:.48f*original.a);
                PaintCard(box,c,mine,pay);
                GUI.color=original;
                GUI.matrix=matrix;
                if(!pay)continue;
                float mid=box.center.x;
                var tag=new Rect(mid-box.width*.43f,box.y-31,box.width*.86f,35);
                Print(tag,Cut.Tag,ReadingInk);
                Text(tag,"Hand "+(i+1),20,Gold,single:true);
                Print(Square(mid,h-29,45),Cut.Tip,Gold);
                Mark(mid,h-29,27,Glyph.Check,Ink);
                if(!pane.Contains(Event.current.mousePosition) && Tap(Rect.MinMaxRect(tag.x,tag.y,tag.xMax,h)) && mine=="Clockwork")
                {
                    ReviewWind(c);
                    return;
                }
            }
        }

        void SummonPreview(Recipe bill,Rect inspector)
        {
            var left=inspector.x+18;
            int graveCount=0;
            foreach(var material in bill.Of)
            {
                if(material.Id is int id)
                {
                    for(int p=0;p<2;p++)
                    {
                        var card=D.Side[p].Grave.Find(c=>c.Id==id);
                        if(card==null)continue;
                        var spot=MapPosition(Board.Grave(p));
                        if(!inspector.Contains(spot))Mark(spot.x,spot.y-13,108,Glyph.Ring,Ice);
                        // The rival grave normally sits under the inspector. Let players see
                        // exactly which print they are taking, even with the tray open.
                        var strip=new Rect(inspector.x,inspector.yMax+6,inspector.width,103);
                        if(graveCount==0)
                        {
                            PanelBox(strip,Ice);
                            Text(new Rect(strip.x+155,strip.y+8,strip.width-167,38),
                                p==0?"Your graveyard":"Rival graveyard",22,Ice,TextAnchor.MiddleLeft,bold,single:true);
                            Tap(strip);
                        }
                        PaintCard(new Rect(left+graveCount*66,strip.y+10,56,82),card,match.Decks[p]);
                        Text(new Rect(strip.x+155,strip.y+44+graveCount*26,strip.width-171,30),
                            CardName(card,match.Decks[p]),21,White,TextAnchor.MiddleLeft,bold,single:true);
                        graveCount++;
                    }
                }
                if(material.Z is not int z)continue;
                var point=At(0,z);
                var d=Square(point.x,point.y-28,86);
                Symbol(d,Glyph.Ring,Ice);
                Fill(Square(point.x+29,point.y-56,31),Night,16);
                Mark(point.x+29,point.y-56,25,Glyph.Chain,Ice);
            }
            bool spell=selected.Kind=="make";
            float x=DrawerWidth+28,width=Mathf.Min(533,w-x-291);
            var m=D.Info(bill.Card);
            if(spell)
            {
                var pane=new Rect(x,13,width,174);
                PanelBox(pane,Tone(mine));
                PaintCard(new Rect(x+21,34,87,127),bill.Card,mine);
                float room=width-143;
                left=x+125;
                Text(new Rect(left,22,room,42),CardName(bill.Card,mine),31,White,TextAnchor.MiddleLeft,caps,single:true);
                Text(new Rect(left,65,room,30),BaseStats(m),20,Gold,TextAnchor.MiddleLeft,single:true);
                Text(new Rect(left,100,room,79),Effect(bill.Card,mine),20,Mist,TextAnchor.UpperLeft,normal,fit:true);
                return;
            }
            string line=string.Join(" + ",bill.Of.Select(p=>{
                var c=p.Z is int zone?D.Me.Field[zone]:match.Find(p.Id.Value);
                string from=p.Z is int z?"Zone "+(z+1):"Hand "+(D.Me.Hand.IndexOf(c)+1);
                return CardName(c,mine)+" ("+from+")";
            }));
            if(line.Length==0)return;
            bool stack=Book.StyleOf(mine).Call=="stack";
            string warning=mine=="Clockwork"?match.WindWarning(FullHour):null;
            bool shield=mine=="Clockwork" && D.Foe.Shield;
            var panel=new Rect(x,13,width,100+(warning==null?0:43)+(shield?43:0));
            PanelBox(panel,Ice);
            string heading;
            if(mine=="Clockwork")
            {
                int full=Book.Styles[mine].N;
                heading=$"Wind  {D.Me.Count} + {full-D.Me.Count} = {full}  ·  {line}";
                line=SummonGuide.Cost(mine,bill.Card);
                if(shield)Text(new Rect(x+20,107,width-40,36),"Their shield protects their monsters.",21,Gold,TextAnchor.MiddleLeft,bold,single:true);
                if(warning!=null)Text(new Rect(x+20,shield?150:107,width-40,36),warning,21,Gold,TextAnchor.MiddleLeft,bold,single:true);
            }
            else heading=(stack?"Stack beneath ":"Combine for ")+CardName(bill.Card,mine);
            Text(new Rect(x+20,20,width-40,32),heading,22,Ice,TextAnchor.MiddleLeft,single:true);
            Text(new Rect(x+20,52,width-40,54),line,20,White,TextAnchor.UpperLeft,normal,fit:true);
        }

        string Reason()
        {
            if(guided && selected!=guideCard)return "Select "+CardName(guideCard,mine)+" to continue.";
            if(!match.Human) return "Wait for your turn.";
            if(D.Side[0].Grave.Contains(selected))return "In your graveyard.";
            if(selected.Kind=="way" && selected.Up && mine is "Kitchen" or "Topology")
            {
                if(D.Me.Pulled)return mine=="Kitchen"?"Already split a dish this turn.":"Already untied a dragon this turn.";
                if(mine=="Topology" && D.Free(0)==null)return "Free a monster zone to untie a dragon.";
                return mine=="Kitchen"?"Cook a dish first. You can split it even after attacking.":
                    "Tie a dragon first. You can untie it even after attacking.";
            }
            if(D.Side[0].Ground==selected || selected.Up)return "Active on your field.";
            int z=Array.IndexOf(D.Me.Field,selected);
            if(z>=0)
            {
                var why=Why.Of(D,z);
                if(selected.Late==D.Turn && !selected.Attacked)return "This monster can attack from your next turn.";
                if(why.By.HasValue)return "Blocked by the monster directly opposite.";
                return why.Attack?.Say ?? why.Turn?.Say ?? why.Power?.Say ?? "Wait for your next turn.";
            }
            if(mine=="Clockwork" && D.Me.Extra.Contains(selected))
            {
                int at=D.Me.Count;
                string why=match.WindLock()??(FullHour-at<3?"The next Wind passes 12 and wraps.":"Spend one monster each turn. Hit exactly 12 to summon.");
                return "Clock "+at+" / "+FullHour+"   ·   "+why;
            }
            string missingMaterial=match.MissingMaterials(selected);
            if(missingMaterial!=null)return missingMaterial;
            if(D.Me.Extra.Contains(selected))
            {
                var r=D.Recipe(selected);
                var missing=Why.Of(D,r).Call?.Say;
                if(!string.IsNullOrEmpty(missing))
                {
                    // Show what the player can save for a later summon.
                    if(r.Why=="turn" && Book.StyleOf(mine).Call=="fusion")
                        return missing+".\n"+SummonGuide.Cost(mine,selected);
                    return missing;
                }
                return "Activate "+Book.StyleOf(mine).Make?.Name+" to begin "+Method(mine)+".";
            }
            if(selected.Kind!=null && (D.Me.Hand.Contains(selected)||D.Me.Back.Contains(selected)))
                return Why.Of(D,selected).Play?.Say ?? "No effect to activate right now.";
            if(D.Me.Hand.Contains(selected) && selected.Slug!=null)
                return D.Me.Summoned?"You already summoned this turn.":D.Cost(selected)>0?"Tribute "+D.Cost(selected)+" monster"+(D.Cost(selected)>1?"s":"")+" from your field.":"You need an open zone.";
            return "No action available for this card.";
        }
    }
}
