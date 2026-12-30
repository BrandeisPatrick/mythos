using System.Collections.Generic;
using Mythos.Rules;
using UnityEngine;

namespace Mythos
{
    public sealed partial class MythosGame
    {
        // Each Select() gets a fresh option list. Never carry aiming or payments across selections.
        List<Session.Option> actionList, payments;
        string actionTitle,actionHint,abilityLabel,abilityCost,thirdLabel,fighterLabel;
        (string text,bool risk)[] hitPreviews;
        bool risky;
        Session.Option primaryChoice, otherChoice;
        bool readingDetails, aiming;
        int selectedZone, targetCount;
        bool aimAtRival;
        bool warnBeforeBattle;
        static readonly string[] targetNames = { "target0", "target1", "target2", "target3", "target4" };

        bool CanOfferActions()
        {
            if(guided || selected == null || owner != 0 || busy || paused || log ||
               confirmEnd || fusion != null || tribute!=null || D.Ask != null || !match.Human || options.Count == 0) return false;
            if(actionList != options)
            {
                actionList = options;
                payments = null;
                actionTitle = Short(CardName(selected, mine));
                fighterLabel=null;
                if(selected.Token)actionTitle+="  ·  Token";
                readingDetails = aiming = risky = false;
                actionHint=null;
                abilityLabel=abilityCost=thirdLabel=null;
                primaryChoice = otherChoice = null;
                targetCount=0;
                warnBeforeBattle=false;
                selectedZone = System.Array.IndexOf(D.Me.Field, selected);
                if(selectedZone >= 0)
                {
                    foreach(var option in options)
                    {
                        if(option.Move.A!="attack")continue;
                        if(aimAtRival?option.Move.T.HasValue:focusTarget.HasValue && option.Move.T!=focusTarget)continue;
                        primaryChoice??=option;
                        targetCount++;
                    }
                    if(!aimAtRival && !focusTarget.HasValue && selected.Pos=="atk")otherChoice=options.Find(o=>o.Move.A=="turn");
                    if(primaryChoice!=null)
                    {
                        // A tall fighter's wide buttons can reach across an empty lane.
                        if(System.Array.Exists(D.Me.Field,ally=>ally!=null && ally!=selected))
                            fighterLabel=CardName(selected,mine);
                        warnBeforeBattle=D.Phase=="main" && D.Me.Hand.Exists(c=>D.CanSummon(c) && D.Openly(c));
                        if(aimAtRival)actionTitle="Direct attack";
                        else if(focusTarget is int target)
                        {
                            var defender=D.Foe.Field[target];
                            string name=defender?.Hidden==true?"face-down card":Short(match.Name(defender,1));
                            actionTitle="Attack "+name+"  ·  Zone "+(Rule.Zones-target);
                        }
                        else if(options.Exists(o=>o.Move.A=="power"))
                        {
                            var fx=D.Fx(selected);
                            abilityLabel=fx?.Deed switch {
                                "kill"=>"Destroy", "return"=>"Return foe", "mark"=>"Mark",
                                "draw"=>"Draw", "lift"=>"Fly", "spit"=>"Release",
                                "feud"=>"Force fight", "hide"=>"Hide", "grow"=>"+"+fx.N+" ATK",
                                "tire"=>"Disarm foe", "twice"=>"+1 attack", "weaken"=>"Weaken",
                                "row"=>"Hit back row", "veil"=>"Set target", "raise"=>"Revive",
                                "burn"=>"Deal "+fx.N, "drop"=>"Foe drops 1", "lock"=>"Take aim", _=>"Skill"
                            };
                            abilityCost=fx?.Cost switch {
                                "life"=>"Pay "+fx.Pay+" LP", "rest"=>"Spend attack", "give"=>"Tribute",
                                "card"=>"Discard 1", "part"=>fx.Pay+" part"+(fx.Pay==1?"":"s"), _=>null
                            };
                        }
                        else if(options.Exists(o=>o.Move.A=="wind"))abilityLabel="Wind";
                        else if(options.Exists(o=>o.Move.A=="split"))abilityLabel=mine=="Topology"?"Untie":"Split";
                        else if(options.Exists(o=>o.Move.A is not ("attack" or "turn")))abilityLabel="More";
                        if(targetCount>1)
                        {
                            // The last slot is the rival, when a direct attack can bypass defenders.
                            hitPreviews??=new (string,bool)[Rule.Zones+1];
                            actionHint="Attack › Choose 1 of "+targetCount;
                            foreach(var o in options)
                                if(o.Move.A=="attack")
                                {
                                    var preview=AttackPreview(o.Move.T,true);
                                    if(!o.Move.T.HasValue)preview.text="Direct · "+preview.text;
                                    hitPreviews[o.Move.T??Rule.Zones]=preview;
                                }
                        }
                        else
                        {
                            var targetZone=primaryChoice.Move.T;
                            (actionHint,risky)=AttackPreview(targetZone,false);
                            if(!aimAtRival && !focusTarget.HasValue)
                                actionHint=(targetZone.HasValue?"Attack › ":"Direct attack › ")+actionHint;
                        }
                    }
                }
                else if(!extra && D.Me.Hand.Contains(selected))
                {
                    primaryChoice = options.Find(o => o.Move.A == "summon" && !o.Move.Hidden);
                    otherChoice = options.Find(o => o.Move.A == "summon" && o.Move.Hidden);
                    if(primaryChoice == null) { primaryChoice = otherChoice; otherChoice = null; }
                    if(selected.Kind=="make" && Book.StyleOf(mine).Call=="fusion")
                    {
                        primaryChoice=options.Find(o=>o.Move.A=="play" && o.Move.As.HasValue);
                        otherChoice=options.Find(o=>o.Move.A=="set");
                        actionHint="Fuse from hand or field";
                    }
                    else if(selected.Kind!=null && !options.Exists(o=>o.Move.As.HasValue))
                    {
                        primaryChoice=options.Find(o=>o.Move.A=="play" &&
                            (!focusTarget.HasValue || TargetOf(o.Move)==focusTarget));
                        otherChoice=options.Find(o=>o.Move.A=="set");
                        if(primaryChoice==null && otherChoice!=null)
                        {
                            primaryChoice=otherChoice;
                            otherChoice=null;
                            actionHint=primaryChoice.Move.Rear.HasValue
                                ? "Set face down   ·   "+primaryChoice.Detail : "Set face down in your back row";
                        }
                        else if(primaryChoice!=null)
                        {
                            actionHint=SpellLabel(selected,mine);
                            if(!focusTarget.HasValue)targetCount=options.FindAll(o=>o.Move.A=="play").Count;
                            if(targetCount>1)actionHint=targetCount+" targets";
                            else if(primaryChoice.Move.At.HasValue || primaryChoice.Move.Z.HasValue)
                                actionHint=primaryChoice.Detail;
                            if(selected.Kind=="revive" && D.Lost(0) is { Count: > 0 } lost)
                                actionHint=Short(CardName(lost[0],mine))+" in defense";
                            if(match.SpellWarning(selected) is string warning)
                            {
                                if(targetCount<=1 && primaryChoice.Move.At is int lane)
                                    actionTitle+="   ·   Zone "+(Rule.Zones-lane);
                                actionHint=warning;
                                risky=true;
                            }
                            else if(selected.Kind=="smite")
                                actionHint+="  ·  Pay "+Book.Spells["smite"].N+" LP";
                        }
                    }
                    else if(primaryChoice!=null)
                    {
                        var m=Info(selected);
                        actionHint=WithLoops(m.Atk+" ATK   "+m.Defense+" DEF",selected);
                        if(!D.CanBattle())actionHint+="   ·   No attacks on turn 1";
                        if(primaryChoice.Move.To is int zone)actionTitle+="   /   Zone "+(zone+1);
                        var bonus=options.Find(o=>o.Move.A!="summon");
                        if(bonus!=null)thirdLabel=bonus.Move.A switch {
                            "wind"=>"Wind","dock"=>mine=="Candy"?"Stack":"Dock",_=>"More"
                        };
                    }
                }
            }
            return !readingDetails && primaryChoice != null;
        }

        (string text,bool risk) AttackPreview(int? target,bool compact)
        {
            // A previously seen monster can be face down again. Keep the hint and its colour neutral.
            if(target is int zone && D.Foe.Field[zone]?.Hidden==true)
                return (compact?"Unknown":"Outcome unknown",false);
            var hit=D.Forecast(selectedZone,target);
            if(hit==null || hit.Unknown)return (compact?"Unknown":"Outcome unknown",false);
            bool risk=hit.Me<0 || hit.Mine.Count>0;
            if(!compact)return (match.ForecastText(selectedZone,target),risk);

            // The life total caps the loss. Keep the full finishing blow from the public forecast.
            if(hit.Foe<=-D.Foe.Life)return (match.ForecastText(selectedZone,target).Replace(" damage",""),risk);
            if(hit.Me<0)return ((hit.Mine.Count>0?"Fall · −":"You −")+(-hit.Me)+" LP",risk);
            if(hit.Foe<0)
            {
                if(target is int slot && hit.Theirs.Contains(slot))return ("KO · −"+(-hit.Foe)+" LP",risk);
                return (target.HasValue?"Deal "+(-hit.Foe):(-hit.Foe).ToString(),risk);
            }
            if(hit.Theirs.Count>0)return (hit.Mine.Count>0?"Both fall":"Target falls",risk);
            return (hit.Mine.Count>0?"Your unit falls":"No damage",risk);
        }

        static string ActionKey(Session.Option option)
        {
            if(option == null) return "cancel";
            var m = option.Move;
            return m.A == "turn" ? "defend" : m.A == "summon" && m.Hidden ? "set" : m.A;
        }

        static string TargetKey(Move m) => (m.A=="play"?m.At:m.T) is int t ? targetNames[t] : "direct";

        // Resolve a current legal option, including its exact cost and target.
        bool UseAction(string key)
        {
            if(page != Page.Duel || !CanOfferActions()) return false;
            if(key == "source" || key == "cancel")
            {
                if(aiming) aiming = false;
                else ClearChoice();
            }
            else if(key == "details" || key == "ability" && abilityLabel!=null || key=="other" && thirdLabel!=null)
            {
                if(key=="ability" && abilityLabel=="Wind" || key=="other" && board.PreviewHour.HasValue)
                {
                    ReviewWind(selected);
                    return true;
                }
                // An active skill can have a cost or several legal targets. Show
                // those choices before committing and keep position changes available.
                if(key=="ability")
                {
                    payments=options.FindAll(o=>o.Move.A!="attack");
                    focusTarget=null;
                }
                if(key=="other")payments=options.FindAll(o=>o.Move.A!="summon");
                readingDetails = true;
                first = 0;
                Sound("tap");
            }
            else
            {
                Session.Option choice = null;
                if(aiming)
                {
                    foreach(var o in options)
                        if(o.Move.A == primaryChoice.Move.A && TargetKey(o.Move) == key) { choice = o; break; }
                }
                else if(key == ActionKey(primaryChoice)) choice = primaryChoice;
                else if(key == ActionKey(otherChoice)) choice = otherChoice;
                if(choice == null) return false;
                var move = choice.Move;
                if(move.A=="play" && move.As.HasValue && selected.Kind=="make")
                    OpenFusion();
                else if(!aiming && move.A=="play" && (selected.Kind=="bolt" || targetCount>1 &&
                    options.Exists(o=>o.Move.A=="play" && (TargetOf(o.Move) is not int t || t>=Rule.Zones))))
                {
                    payments=options.FindAll(o=>o.Move.A=="play");
                    readingDetails=true;
                    first=0;
                    Sound("tap");
                }
                else if(!aiming && move.A is "attack" or "play" && targetCount>1)
                {
                    aiming = true;
                    Sound("tap");
                }
                else if(move.A == "summon" && move.Tributes?.Count > 0)
                    OpenTribute(move);
                else StartCoroutine(Act(move));
            }
            return true;
        }

        bool TapAction(Rect hit,string key) => Tap(hit) && UseAction(key);

        float ActionSize()
        {
#if UNITY_WEBGL && !UNITY_EDITOR
            float logical=unit/Mathf.Max(1,MythosCanvasScale());
#else
            if(Application.isMobilePlatform)return 84;
            float logical=unit;
#endif
            return Mathf.Clamp(65*logical,48,74)/logical;
        }
#if UNITY_WEBGL && !UNITY_EDITOR
        [System.Runtime.InteropServices.DllImport("__Internal")]
        static extern float MythosCanvasScale();
#endif

        Rect ActionAnchor()
        {
            if(DropZone is int zone)return DropPrint(zone);
            if(selectedZone >= 0)
            {
                Vector2 at = At(0, selectedZone);
                float span = Mathf.Abs(At(0, 1).x - At(0, 0).x);
                float reach = board.Tall(0, selectedZone) ? .97f : .72f;
                return Rect.MinMaxRect(at.x - span * .48f, at.y - span * reach, at.x + span * .48f, at.y + span * .28f);
            }
            // Use the settled lift for hit geometry, even while the artwork is still rising.
            var hand = D.Me.Hand;
            var slot = HandPlace(0, hand, hand.IndexOf(selected));
            var anchor = slot.box;
            float lift=HandRaise(slot.box);
            anchor.y -= lift;
            anchor.x += Mathf.Sin(slot.angle * Mathf.Deg2Rad) * (slot.box.height * .5f + lift);
            return anchor;
        }

        (Rect primary,Rect secondary,Rect third,string left,string right) ActionRects(float d,Rect anchor)
        {
            string left = ActionKey(primaryChoice), right = abilityLabel==null?ActionKey(otherChoice):"ability";
            float gutter=d*(right=="cancel"?.24f:.13f),margin=.155f*d;
            bool field=selectedZone>=0;
            float firstWidth=d*(field?2.01f:left=="summon"?2.29f:left=="play"?2.21f:1.62f);
            float secondWidth=d*(right=="cancel"?1f:right=="ability"?2.14f:field?2.05f:1.52f);
            if(right=="set" && selected.Kind==null)secondWidth=2.07f*d;
            if(right=="ability" && abilityCost!=null)secondWidth=2.37f*d;
            if(left=="set" && selected.Kind==null)firstWidth=2.07f*d;
            if(field)
            {
                // Reserve the same side of a fighter on every board. Another
                // ally entering play must not put Defend under the Attack tap.
                var at=At(0,selectedZone);
                float step=Mathf.Abs(At(0,1).x-At(0,0).x);
                float above=At(1,0).y+step*.13f+42;
                float below=at.y+step*.13f-d-7;
                float row=Mathf.Min(below,Mathf.Max(above,h*.498f-d*.5f));
                if(fighterLabel!=null)
                {
                    // Center each command on a lane boundary. Both neighbouring
                    // figures and their stat plates stay available for switching.
                    float tile=Mathf.Clamp(step*.68f,d*.96f,d*1.16f);
                    var attackTile=new Rect(at.x+(step-tile)*.5f,row,tile,d);
                    var otherTile=new Rect(at.x-(step+tile)*.5f,row,tile,d);
                    return (attackTile,otherTile,default,left,right);
                }
                // Leave room for the prow or wings. Use a fixed footprint so idle poses never move a button.
                float clearance=step*(board.Tall(0,selectedZone)?1.14f:.56f);
                var strike=new Rect(Mathf.Min(at.x+clearance,w-firstWidth-margin),row,firstWidth,d);
                var alternate=new Rect(Mathf.Max(at.x-clearance-secondWidth,margin),row,secondWidth,d);
                return (strike,alternate,default,left,right);
            }
            float thirdWidth=thirdLabel==null?0:2.32f*d;
            float width=firstWidth+secondWidth+gutter+(thirdLabel==null?0:thirdWidth+gutter);
            float x=Mathf.Clamp(anchor.center.x-width*.5f,margin,w-margin-width);
            float y=anchor.yMin-margin-d;
            if(DropZone is int dropped)
            {
                y=Mathf.Max(y,Mathf.Min(DropActionsTop(dropped),anchor.yMin-d-4));
                if(y<h*.34f+78)x=Mathf.Min(x,w-171-width);
            }
            x=Mathf.Clamp(x,margin,w-margin-width);
            y=Mathf.Clamp(y,margin,h-margin-d);
            if(board.PreviewHour.HasValue)
            {
                var dial=ClockFace();
                if(new Rect(x,y,width,d).Overlaps(dial))
                    x=Mathf.Max(margin,dial.xMin-width-margin);
            }
            var primary=new Rect(x,y,firstWidth,d);
            var secondary=new Rect(primary.xMax+gutter,y,secondWidth,d);
            var third=new Rect(secondary.xMax+gutter,y,thirdWidth,d);
            return (primary,secondary,third,left,right);
        }

        void ActionPair()
        {
            float d = ActionSize();
            var anchor = ActionAnchor();
            var saved = GUI.color;
            float reveal = Motion.Ease(Time.unscaledTime - selectedAt, 0, .14f);
            // The previous inspector remains one tap away, including every skill, cost and forecast.
            string title = actionTitle;
            string prompt=primaryChoice.Move.A=="attack"?"Attack  ·  Choose target":
                risky?actionHint:"Activate  ·  Choose target";
            bool inHand=selectedZone<0;
            bool overflow=!inHand && abilityLabel!=null && !aiming;
            string skill=overflow && fighterLabel!=null && !string.IsNullOrEmpty(abilityCost)
                ? abilityLabel+"   ·   "+abilityCost : null;
            if(overflow)title+=otherChoice==null?"   /   More actions ›":"   /   Defend & more ›";
            float infoWidth=inHand?Mathf.Clamp(w*.275f,375,429):Mathf.Min(w*.256f,Mathf.Max(TextWidth(title,d*.31f,bold),
                TextWidth(targetCount>1?prompt:actionHint??"",d*.265f,bold))+d*1.13f);
            if(overflow)infoWidth=Mathf.Max(infoWidth,373);
            if(warnBeforeBattle)infoWidth=Mathf.Max(infoWidth,352);
            var details = new Rect(12, 9, infoWidth+18,d+7+(inHand?97:warnBeforeBattle?49:0)+(skill==null?0:34));
            details=ClearNeedleTargets(details);
            try
            {
                GUI.color = Opacity(saved, saved.a * reveal);
                Print(details,inHand?Cut.Panel:Cut.Tag,Pressed(details)?Opacity(Carbon,.77f):ReadingInk);
                if(string.IsNullOrEmpty(actionHint))Caption(details,title,Glyph.Info,d*.32f,White);
                else
                {
                    Mark(details.x+d*.43f,details.y+d*.56f,d*.36f,overflow?Glyph.Menu:Glyph.Info,overflow?Gold:White);
                    var line=new Rect(details.x+d*.72f,details.y+.114f*d,details.width-.82f*d,.435f*d);
                    string type=selected.Kind==null?"Level "+Info(selected).Level+" monster":Spell(selected,mine)?.Trap==true?"Trap":"Spell";
                    Text(line,inHand?title+"   /   "+type:title,d*.31f,White,TextAnchor.MiddleLeft,bold,single:true);
                    line.y+=d*.391f;
                    Text(line,aiming?prompt:actionHint,d*.263f,risky?new Color32(255,154,132,255):Gold,TextAnchor.MiddleLeft,bold,single:true);
                    if(inHand)
                    {
                        Fill(new Rect(details.x+17,details.y+d+3,details.width-34,1.4f),Line);
                        EffectCopy(new Rect(details.x+18,details.y+d+9,details.width-36,85),selected,mine);
                    }
                    else if(skill!=null)
                    {
                        Mark(details.x+d*.43f,details.y+d+16,22,Glyph.Magic,Ice);
                        Text(new Rect(line.x,details.y+d,line.width,32),skill,22,Ice,TextAnchor.MiddleLeft,bold,single:true);
                    }
                    if(warnBeforeBattle)
                    {
                        Text(new Rect(details.x+18,details.y+d+2+(skill==null?0:34),details.width-36,46),
                            "Monsters summoned from hand after this attack can’t attack this turn.",19,White,
                            TextAnchor.UpperLeft,normal,fit:true);
                    }
                }
                if(TapAction(details, "details")) return;

                if(fighterLabel!=null)FrameFighter(anchor);
                if(aiming)
                {
                    if(PickAttackTarget(d)) return;
                }
                else
                {
                    var (primary,secondary,third,left,right)=ActionRects(d,anchor);
                    float size=d*.331f, icon=d*.488f;
                    bool tower=thirdLabel=="Wind" && board.PreviewHour==FullHour;
                    if(LocalButton(primary, left, !tower, true, size, icon)) return;
                    if(LocalButton(secondary, right, false, right!="cancel", size, icon)) return;
                    if(thirdLabel!=null && LocalButton(third,"other",tower,true,size,icon))return;
                }

                // A dropped card can be picked up again before choosing Summon or Set.
                if((selectedZone>=0 || DropZone.HasValue) && SourceTap(anchor,selected,selectedZone<0))
                {UseAction("source");return;}
                if(Tap(new Rect(0, 0, w, h))) UseAction("cancel");
            }
            finally { GUI.color = saved; }
        }

        void FrameFighter(Rect anchor)
        {
            if(Event.current.type!=EventType.Repaint)return;
            float span=anchor.width/.96f;
            var at=At(0,selectedZone);
            var plate=StatPlate(0,selectedZone,at,span);
            var badge=new Rect(plate.x-3,plate.yMax,plate.width+6,27);
            Fill(badge,Gold,4);
            Text(Inset(badge,2),fighterLabel,21,Carbon,TextAnchor.MiddleCenter,bold,single:true);
            float top=at.y-span*.84f,bottom=plate.yMin-6;
            for(int pass=0;pass<2;pass++)
            {
                float b=pass==0?2:0;
                var ink=pass==0?Carbon:Gold;
                for(int i=0;i<2;i++)
                {
                    float side=i==0?anchor.xMin:anchor.xMax;
                    float start=i==0?side:side-19;
                    Fill(new Rect(start-b,top-b,19+2*b,5+2*b),ink);
                    Fill(new Rect(side-2.5f-b,top-b,5+2*b,20+2*b),ink);
                    Fill(new Rect(side-2.5f-b,bottom-19-b,5+2*b,19+2*b),ink);
                }
            }
        }

        static string ActionLabel(string key) => key switch {
            "summon" => "Summon", "play" => "Activate", "set" => "Set", "attack" => "Attack", "defend" => "Defend", _ => "Cancel"
        };

        static string CompactSkill(string action) => action switch
        {
            "Destroy" => "Break", "Return foe" => "Return", "Force fight" => "Duel",
            "Disarm foe" => "Disarm", "Hit back row" => "Strike", "Set target" => "Flip",
            "Foe drops 1" => "Discard", "+1 attack" => "Again", "Take aim" => "Aim",
            _ => action.StartsWith("Deal ") ? "Burn" : action.StartsWith("+") ? "Boost" : action
        };

        const float RiskText=.212f, RiskHeight=.30f;

        void FieldAction(Rect cell,string key,bool warning,Color ink)
        {
            if(Event.current.type!=EventType.Repaint)return;
            float d=cell.height,x=cell.center.x,y=cell.y;
            string detail=warning?"At risk":null;
            float symbol=d*(detail==null?.46f:.30f);
            float mid=y+d*(detail==null?.327f:.192f);
            if(key=="ability")Mark(x,mid,symbol,Glyph.Magic,ink);
            else
            {
                var old=GUI.color;
                GUI.color=Opacity(ink,old.a);
                GUI.DrawTexture(Square(x,mid,symbol),LocalGlyph(key=="attack"?2:3));
                GUI.color=old;
            }
            string action=key=="ability"?CompactSkill(abilityLabel):ActionLabel(key);
            var line=new Rect(cell.x+d*.045f,y+d*(detail==null?.54f:.329f),cell.width-d*.09f,d*.327f);
            Headline(line,action,.258f*d,ink,TextAnchor.MiddleCenter,bold);
            if(detail==null)return;
            line.y=y+.66f*d;
            line.height=d*RiskHeight;
            Text(line,detail,d*RiskText,ink,TextAnchor.MiddleCenter,bold,single:true);
        }

        bool LocalButton(Rect cell, string key, bool firstButton, bool named, float size, float icon)
        {
            float d = cell.height;
            bool down = Pressed(cell);
            bool warning=key=="attack" && risky;
            bool paper = (firstButton && !warning) != down;
            Color ink = paper ? Carbon : White;
            if(warning && !down)ink=new Color32(255,181,157,255);
            if(named)InkButton(cell,paper,down,Hover(cell));
            else
            {
                Fill(Inset(cell,d*.074f),Opacity(down?White:Carbon,down?.87f:.55f),d*.5f);
                Mark(cell.center.x,cell.center.y,d*.90f,Glyph.Ring,Opacity(ink,.61f));
            }
            if(named && selectedZone>=0 && fighterLabel!=null)
            {
                FieldAction(cell,key,warning,ink);
                return TapAction(cell,key);
            }
            float center = named ? cell.x + .19f * d + icon * .5f : cell.center.x;
            if(Event.current.type == EventType.Repaint)
            {
                var tint = GUI.color;
                if(key == "cancel") Mark(center, cell.center.y, icon * .89f, Glyph.Close, ink);
                else if(key=="other" && thirdLabel=="Wind" || key=="ability" && abilityLabel=="Wind")
                    Mark(center,cell.center.y,icon*.93f,Glyph.Hour,paper?ink:Gold);
                else if(key=="ability" || key=="play")Mark(center,cell.center.y,icon*.93f,Glyph.Magic,paper?ink:Ice);
                else if(key=="other")Mark(center,cell.center.y,icon*.93f,Glyph.Chain,paper?ink:Gold);
                else
                {
                    int index = key switch { "summon" => 0, "set" => 1, "attack" => 2, _ => 3 };
                    GUI.color = Opacity(ink, tint.a);
                    GUI.DrawTexture(Square(center, cell.center.y, icon), LocalGlyph(index));
                    GUI.color = tint;
                }
                if(named)
                {
                    var caption = cell;
                    caption.xMin = center + icon * .5f + .13f * d;
                    caption.xMax -= .12f * d;
                    string detail=warning?"At risk":key=="set" && selected.Kind==null?"Face down":
                        key=="summon" && D.Phase=="battle"?"No attack yet":key=="ability"?abilityCost:null;
                    if(key=="other" && thirdLabel=="Wind" && board.PreviewHour is int next)
                        detail=next==FullHour?"Summon boss":next<D.Me.Count?"Wrap to "+next:"To "+next+" / "+FullHour;
                    if(key=="summon" && thirdLabel=="Wind" && detail==null)detail=Short(CardName(selected,mine));
                    if(detail!=null)
                    {
                        Headline(new Rect(caption.x,cell.y+.10f*d,caption.width,.43f*d),key=="other"?thirdLabel:key=="ability"?abilityLabel:ActionLabel(key),size,ink,TextAnchor.MiddleLeft,bold);
                        Text(new Rect(caption.x,cell.y+.46f*d,caption.width,.38f*d),detail,.231f*d,
                            key=="ability" && !paper?Gold:ink,TextAnchor.MiddleLeft,bold,single:true);
                    }
                    else Headline(caption,key=="other"?thirdLabel:key=="ability"?abilityLabel:ActionLabel(key),size,ink,TextAnchor.MiddleLeft,bold);
                }
            }
            return TapAction(cell, key);
        }

        bool PickAttackTarget(float d)
        {
            float span = Mathf.Abs(At(1, 1).x - At(1, 0).x);
            foreach(var o in options)
            {
                var m = o.Move;
                if(m.A!=primaryChoice.Move.A)continue;
                if(TargetOf(m) is int t)
                {
                    var at = At(1, t);
                    float side = Mathf.Min(span * .94f, d * 1.2f);
                    var target = Square(at.x, at.y - span * .24f, side);
                    Mark(target.center.x, target.center.y, side, Glyph.Ring, Pressed(target) ? White : Gold);
                    Mark(at.x, target.y + side * .04f, side * .32f, Glyph.Ready, Gold);
                    var hit=Rect.MinMaxRect(at.x-span*.495f,Mathf.Min(target.yMin,at.y-span*.78f),
                        at.x+span*.495f,Mathf.Max(StatPlate(1,t,at,span).yMax+6,at.y+span*.36f));
                    if(m.A=="attack")
                    {
                        // Leave the space between fighters clear for a tall
                        // attacker. The preview itself belongs to the target.
                        bool high=board.Tall(0,selectedZone);
                        var result=new Rect(at.x-span*.483f,high?Mathf.Max(49,target.y-42):hit.yMax-3,span*.966f,36);
                        Print(result,Cut.Tag,ReadingInk);
                        Text(Inset(result,3),hitPreviews[t].text,20,hitPreviews[t].risk?
                            new Color32(255,179,159,255):Gold,single:true);
                        if(high)hit.yMin=Mathf.Min(hit.yMin,result.yMin);
                        else hit.yMax=result.yMax;
                    }
                    if(TapAction(hit, TargetKey(m))) return true;
                }
                else
                {
                    var direct = new Rect(w - 277 - 2.45f * d, 16, 2.3f * d, d);
                    Fill(direct, Opacity(White,.65f), d * .2f);
                    Caption(direct,m.A=="attack"?hitPreviews[Rule.Zones].text:"Direct",Glyph.Attack,d*.30f,Panel);
                    if(TapAction(direct, "direct")) return true;
                }
            }
            var back = new Rect(w - 2.65f * d, h * .49f, d * 2.45f, d);
            Fill(back, ReadingInk, d * .2f);
            Caption(back, "Cancel", Glyph.Close, d * .34f, White);
            return TapAction(back, "cancel");
        }

        static readonly Texture2D[] localGlyphs = new Texture2D[4];

        // White silhouette masks on a 32-unit grid, rasterized once at 4x for mipmapped edges.
        static Texture2D LocalGlyph(int key)
        {
            if (localGlyphs[key]) return localGlyphs[key];
            const int n = 128;
            var pixels = new Color32[n * n];
            for (int i = 0; i < pixels.Length; ++i) pixels[i] = new Color32(255, 255, 255, 0);
            void Shape(byte alpha, params int[] points)
            {
                var intersections = new float[points.Length / 2];
                for (int row = 0; row < n; ++row)
                {
                    float y = (row + .5f) / 4;
                    int count = 0;
                    for (int i = 0, j = points.Length - 2; i < points.Length; j = i, i += 2)
                    {
                        int a = points[j + 1], b = points[i + 1];
                        if ((a > y) == (b > y)) continue;
                        intersections[count++] = points[j] + (y - a) * (points[i] - points[j]) / (b - a);
                    }
                    System.Array.Sort(intersections, 0, count);
                    for (int i = 0; i + 1 < count; i += 2)
                    {
                        int start = Mathf.RoundToInt(intersections[i] * 4);
                        int end = Mathf.RoundToInt(intersections[i + 1] * 4);
                        for (int col = start; col < end; ++col)
                            pixels[(n - row - 1) * n + col] = new Color32(255, 255, 255, alpha);
                    }
                }
            }
            switch (key)
            {
                case 0: // A rising spearhead over two open wings.
                    Shape(255, 16,1, 27,14, 19,11, 19,21, 16,23, 13,21, 13,11, 5,14);
                    Shape(255, 1,15, 10,19, 10,22, 16,26, 22,22, 22,19, 31,15, 27,24, 16,31, 5,24);
                    break;
                case 1: // Foreshortened card back settling onto the field.
                    Shape(255, 7,6, 25,6, 31,23, 1,23);
                    Shape(0, 9,9, 23,9, 26,20, 6,20);
                    Shape(255, 16,10, 22,15, 16,19, 10,15);
                    Shape(255, 1,25, 31,25, 29,28, 3,28);
                    break;
                case 2: // Diagonal blade, crossguard and separate pommel.
                    Shape(255, 10,15, 21,4, 31,1, 28,11, 17,22);
                    Shape(0, 14,16, 26,6, 16,18);
                    Shape(255, 4,12, 10,17, 15,22, 20,28, 14,27, 10,23, 5,28, 4,24, 8,20, 5,17);
                    Shape(255, 0,27, 3,25, 7,29, 4,32);
                    break;
                default: // Kite shield with a cutaway facet.
                    Shape(255, 16,1, 29,6, 28,17, 25,23, 21,27, 16,31, 11,27, 7,23, 4,17, 3,6);
                    Shape(0, 16,5, 25,9, 24,16, 21,22, 16,26);
                    break;
            }
            var mask = new Texture2D(n, n, TextureFormat.RGBA32, true)
            {
                hideFlags = HideFlags.HideAndDontSave, wrapMode = TextureWrapMode.Clamp,
                filterMode = FilterMode.Trilinear, name = "Mythos action " + key
            };
            mask.SetPixels32(pixels);
            mask.Apply(true, true);
            return localGlyphs[key] = mask;
        }
    }
}
