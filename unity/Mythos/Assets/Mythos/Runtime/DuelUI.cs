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
        const float Travel=.61f, CountTime=.54f;
        int DisplayLife(int p) => Mathf.RoundToInt(Mathf.SmoothStep(lastLife[p],targetLife[p],(Time.time-lifeAt[p])/CountTime));

        void LifeChange(Ev e, Vector3? point=null)
        {
            if(e.P is not int p || e.Now is not int next || next==targetLife[p]) return;
            lastLife[p]=DisplayLife(p);
            targetLife[p]=next;
            blow[p]=e.By??0;
            blowAt[p]=point??new Vector3(0,0,p==0?-2.7f:2.7f);
            lifeAt[p]=Time.time+Travel;
            showUntil=0;
        }

        void LifeNumbers()
        {
            for(int p=0;p<2;p++)
            {
                float left=lifeAt[p]-Time.time;
                if(left<=0 || blow[p]==0) continue;
                float t=Mathf.SmoothStep(0,1,(Travel-left-.19f)/(Travel-.19f));
                var start=MapPosition(blowAt[p]+Vector3.up*1.46f);
                var dest=p==0?new Vector2(59,h-61):new Vector2(w-226,61);
                var center=Vector2.Lerp(start,dest,t);
                center.y-=Mathf.Sin(t*Mathf.PI)*39;
                var r=new Rect(center.x-62,center.y-28,124,56);
                string amount=(blow[p]>0?"+":"")+blow[p];
                float scale=39-10*t;
                float opacity=1-Motion.Ease(t,.72f,1);
                Text(new Rect(r.x+1,r.y+2,r.width,r.height),amount,scale,Opacity(Ink,opacity));
                Text(r,amount,scale,Opacity(blow[p]>0?Ice:Gold,opacity));
            }
        }

        void Life(int p)
        {
            int value=DisplayLife(p);
            string deck=match.Decks[p];
            var winner=shown==null?D.Winner:null;
            bool lost=winner!=null && winner!=p;
            bool active=winner==p || winner==null && D.Player==p;
            var accent=lost?new Color(.95f,.19f,.17f):Tone(deck);
            float x=p==0?16:w-269,y=p==0?h-106:16;
            var strip=new Rect(x+30,y+4,222,82);
            Fill(strip,Night,9);
            var badge=Square(x+43,y+45,79);
            Fill(Inset(badge,-4),Night,44);
            Crest(Inset(badge,7),deck);
            if(lost)Fill(badge,new Color(.13f,.05f,.06f,.65f),45);
            Mark(x+43,y+45,86,Glyph.Ring,active?White:Edge);
            Text(new Rect(x+94,y+6,144,26),Title(deck).ToUpperInvariant(),19,active?White:Mist,TextAnchor.MiddleLeft,single:true);
            Text(new Rect(x+94,y+33,32,36),"LP",18,active?Gold:Mist,TextAnchor.MiddleLeft);
            Text(new Rect(x+130,y+26,110,43),value.ToString(),35,lost?accent:
                Time.time>=lifeAt[p] && Time.time-lifeAt[p]<CountTime?Gold:White,TextAnchor.MiddleLeft);
            var bar=new Rect(x+94,y+71,139,6);
            Fill(bar,Panel,3);
            bar.width*=Mathf.Clamp01(value/(float)Rule.Life);
            if(bar.width>0) Fill(bar,accent,3);
        }

        void TurnControl(bool input)
        {
            bool answer=!busy && D.Ask!=null && match.Human;
            string phase=D.Phase=="battle"?"Battle":"Main";
            float x=w-87,y=h*.34f;
            var tab=Square(x,y,144);
            bool warn=input && confirmEnd;
            bool ending=input && !guided;
            bool filled=ending&&!hasMove;
            Color ink=filled?Night:White;
            Fill(tab,filled?White:input && Hover(tab)?Panel:Night,72);
            Mark(x,y,149,Glyph.Ring,filled?Panel:answer||input?Gold:Edge);
            Text(new Rect(x-54,y-49,108,25),"TURN "+D.Turn,17,filled?Panel:Mist);
            Text(new Rect(x-60,y-23,120,32),phase.ToUpperInvariant(),21,filled?Ink:Gold);
            string text=busy?"Resolving":answer?"Respond":input?guided?"Guide":"End turn":D.Player==0?"Your turn":"Rival turn";
            Fill(new Rect(x-43,y+13,86,1.45f),filled?Ink:Line);
            Text(new Rect(x-58,y+18,116,33),text,21,ink,single:true);
            if(!input)return;
            if(warn)
            {
                var box=new Rect(w-483,h*.5f-73,451,165);
                PanelBox(box,Gold);
                Text(new Rect(box.x+15,box.y+11,box.width-30,56),freeAttackText,23,White,TextAnchor.MiddleCenter,normal,fit:true);
                if(Key(new Rect(box.x+17,box.y+82,202,66),"Keep playing",true,21,Glyph.Back))confirmEnd=false;
                if(Key(new Rect(box.x+231,box.y+82,202,66),"End anyway",false,21,Glyph.End))
                    StartCoroutine(Act(new Move{A="finish"}));
                return;
            }
            if(!Tap(tab))return;
            if(guided)Select(guideCard);
            else if(FreeAttack())confirmEnd=true;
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

        bool confirmEnd, hasMove;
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

        void Available()
        {
            if(previous==match && evaluated==match.Steps) return;
            available.Clear();
            reserve.Clear();
            foreach(var c in D.Side[0].Hand.Concat(D.Side[0].Extra))
            {
                var move=match.Options(c).FirstOrDefault();
                if(move==null)continue;
                available.Add(c.Id);
                if(move.Move.A=="set")reserve.Add(c.Id);
            }
            hasMove=available.Count>0 || D.Side[0].Field.Concat(D.Side[0].Back).Any(c=>c!=null && match.Options(c).Any());
            previous=match;
            evaluated=match.Steps;
        }

        Rect FlyingBounds()
        {
            var card=board.MovingCard;
            if(!card)return default;
            var pt=MapPosition(card.position);
            var r=new Rect(pt,Vector2.zero);
            for(int i=0;i<4;i++)
            {
                var c=MapPosition(card.TransformPoint(new Vector3((i&1)-.5f,(i>>1)-.5f,0)));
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
            board.Frame(w,h);
            if (Time.unscaledTime<meetingUntil){ Matchup(); return; }
            if(openingTable)
            {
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
                return;
            }
            if (fusion!=null) { FusionChoice(); return; }
            TableControls();
            if(sceneCover && Time.unscaledTime-fanStart<.24f)
                TableCover(1-Motion.Ease(Time.unscaledTime-fanStart,0,.24f));
        }

        void TableControls()
        {
            bool drawer = selected!=null || (!busy && D.Ask!=null);
            bool inspect=!paused && !drawer && !busy && !log && !confirmEnd;
            bool input=inspect && match.Human;
            if(!busy && !paused && D.Ask==null)Available();
            hoverTarget=null;
            if((busy || D.Ask?.Ids==null) && !discarding)Life(0);
            Life(1);
            if (inspect)
            {
                if (Key(new Rect(16,17,112,52),"Menu",false,21)) { paused=true; return; }
                if (Key(new Rect(139,17,85,52),"Log",false,21)) { log=true; scroll=0; return; }
            }
            var flying=FlyingBounds();
            var rivalHand=shown?[1].Hand??D.Side[1].Hand;
            for(int i=0;i<rivalHand.Count && (busy || D.Ask==null) && !guided;i++)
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
                    float offset=p==0 && tall?.269f:p==1?Mathf.Lerp(.13f,.045f,board.TallClearance(4-z)):.13f;
                    var stats=unknown ? Square(pt.x,pt.y-step*.065f,33) :
                        new Rect(pt.x-step*.48f,pt.y+step*offset,step*.96f,31);
                    if(busy)stats.y-=board.RaiseLabel(p,z)*Mathf.Min(.86f*step,Mathf.Max(0,stats.y-98));
                    float reach=tall && p==0?step*.97f:step*(m.Hidden?.32f:.72f);
                    var hit=Rect.MinMaxRect(pt.x-step*.48f,pt.y-reach,pt.x+step*.48f,
                        Mathf.Max(stats.yMax,pt.y+step*.28f));
                    if(p==0 && tall)
                    {
                        if(z>0 && D.Vacant(p,z-1))hit.xMin-=step*.46f;
                        if(z<4 && D.Vacant(p,z+1))hit.xMax+=step*.46f;
                    }
                    var tint=GUI.color;
                    if(busy)GUI.color=Opacity(tint,tint.a*Mathf.Min(ClearOf(flying,stats),board.LabelWeight(p,z)));
                    if(GUI.color.a<.01f){GUI.color=tint;continue;}
                    Fill(stats,p==0 && inspectNext==m.Id?Panel:Deep,5);
                    if(unknown) Text(stats,"?",22,White);
                    else
                    {
                        float size=Mathf.Min(20,step*.145f);
                        bool attack=m.Pos=="atk";
                        var half=new Rect(stats.x+size*1.12f,stats.y,stats.width*.5f-size,stats.height);
                        Mark(stats.x+size*.63f,stats.center.y,size*.99f,Glyph.Attack,attack?Gold:Dim);
                        Text(half,(view?.Attack[z]??D.Atk(p,m)).ToString(),size,attack?Gold:Mist,TextAnchor.MiddleLeft);
                        half.x+=stats.width*.5f;
                        Mark(stats.center.x+size*.63f,stats.center.y,size*.99f,Glyph.Guard,attack?Dim:Ice);
                        Text(half,(view?.Defense[z]??D.Def(p,m)).ToString(),size,attack?Mist:Ice,TextAnchor.MiddleLeft);
                        if(p==0 && input && (D.CanAttack(z) || D.CanStart(z)))
                        {
                            bool attackReady=D.CanAttack(z);
                            var accent=attackReady?Gold:Ice;
                            var key=Square(stats.center.x,stats.yMax+13,31);
                            Fill(new Rect(stats.x+4,stats.yMax-3,stats.width-8,3),accent);
                            Fill(key,Night,16);
                            Mark(key.center.x,key.center.y,24,attackReady?Glyph.Attack:Glyph.Magic,accent);
                            hit.yMax=Mathf.Max(key.yMax,hit.yMax);
                        }
                    }
                    GUI.color=tint;
                    if(inspect && Tap(hit)){Select(m,p);return;}
                    if(p==0 && QueueInspect && Tap(hit)){inspectNext=m.Id;return;}
                    if(p==1 && !busy && selected!=null && owner==0 && D.Ask==null && !log && !paused)
                    {
                        int target=z;
                        int found=options.FindIndex(o=>o.Move.A=="attack" && o.Move.T==target);
                        if(found>=0 && (DrawerRight?hit.xMax<w-DrawerWidth-12:hit.x>DrawerWidth+12))
                        {
                            if(Hover(hit))hoverTarget=target;
                            if(Tap(hit))
                            {
                                focusTarget=target;
                                int shown=Mathf.Clamp(Mathf.FloorToInt((h-(DrawerRight?110:14)-172-268)/66),2,4);
                                first=(found/shown)*shown;
                                Sound("tap");
                                return;
                            }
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
                    if(inspect && Tap(r)) { Select(b,p); return; }
                }
            }
            for(int p=0;p<2;p++)
            {
                var ground=MapPosition(Board.GroundSlot(p));
                if(inspect && D.Side[p].Ground!=null && Tap(new Rect(ground.x-53,ground.y-32,106,64)))
                { Select(D.Side[p].Ground,p);return; }
                var pile=MapPosition(Board.Pile(p,false));
                var yard=MapPosition(Board.Grave(p));
                var countBox=new Rect(pile.x-26,pile.y-19,52,30);
                Fill(countBox,Deep,4);Text(countBox,(shown?[p].Deck??D.Side[p].Deck.Count).ToString(),18,White);
                int inYard=shown?[p].Grave??D.Side[p].Grave.Count;
                if(inYard>0)
                {
                    bool nearDial=D.Side[p].Style=="Clockwork" || D.Side[p].Style=="Trooper";
                    var grave=new Rect(yard.x-30+(nearDial?17:0)*(p==0?1:-1),yard.y+(nearDial?-15:5),60,31);
                    Fill(grave,Deep,4);
                    Text(grave,inYard.ToString(),18,Mist);
                    if(inspect && Tap(new Rect(yard.x-49,yard.y-54,98,91))){Select(D.Side[p].Grave.Last(),p);return;}
                }
            }
            if(!drawer || D.Ask!=null || !DrawerRight)TurnControl(input||confirmEnd);
            float by=h*.622f;
            if(inspect && (D.Side[0].Extra.Count>0 || extra) && Key(new Rect(14,by,155,57),extra?"Hand":"Extra   "+D.Side[0].Extra.Count,false,22,extra?Glyph.Hand:Glyph.Decks))
                extra=!extra;
            if(!drawer && !paused && !log)
            {
                if(!guided && ace==null)ShowEffects();
                if(Time.unscaledTime<showUntil && !string.IsNullOrEmpty(note) && Time.time>=effectUntil)
                {
                    var msg=new Rect(w*.32f,h*.442f-19,w*.36f,38);
                    Fill(msg,Deep,5); Text(msg,note,19,White);
                }
                Hand(inspect);
                LifeNumbers();
            }
            if(drawer && !busy)
            {
                if(selected!=null && D.Ask==null) Hand(true);
                if(selected!=null || D.Ask!=null) Drawer();
            }
            if(guided && !busy && !paused && !log) Guide();
            if(log) LogPanel();
            if(paused)
            {
                Fill(new Rect(0,0,w,h),Shade);
                if(Key(new Rect(w/2-188,h/2-81,376,69),"Continue",true)) paused=false;
                if(Practicing && Key(new Rect(w/2-188,h/2+99,376,69),"Restart practice")) { StartGame(false,mine); return; }
                if(Key(new Rect(w/2-188,h/2+9,376,69),Practicing?"Leave practice":"Save and leave")) { Persist(); Home(); }
            }
        }

        readonly System.Collections.Generic.HashSet<int> available = new(),reserve=new();
        Session previous;
        int evaluated = -1;
        float DrawerWidth => Mathf.Clamp(w*.328f,396,468);
        bool QueueInspect => busy && ace==null && !guided && D.Winner==null && D.Ask==null && match.Human;
        void Hand(bool input)
        {
            var hand=extra?D.Side[0].Extra:shown?[0].Hand??D.Side[0].Hand;
            for(int i=0;i<hand.Count;i++)
            {
                var c=hand[i];
                if(shown?[0].Flying==c.Id)continue;
                var (rect,angle)=HandPlace(0,hand,i);
                if(rect.y>=h+55)continue;
                float size=rect.width;
                bool ready=input && available.Contains(c.Id) && (!guided||guideCard==c);
                var matrix=GUI.matrix;
                var pivot = new Vector3(rect.center.x, rect.yMax, 0);
                GUI.matrix=Tilt(matrix,pivot,angle);
                var picture=rect;
                if(selected==c)picture.y-=22*Motion.Ease(Time.unscaledTime-selectedAt,0,.16f);
                else if(inspectNext==c.Id || (busy && held==c.Id))picture.y-=22;
                if(ready && selected!=c)
                {
                    if(reserve.Contains(c.Id))
                    {
                        var marker=Square(rect.center.x,rect.y-13,27);
                        Fill(marker,Night,6);Symbol(Inset(marker,2),Glyph.Set,Mist);
                    }
                    else Fill(new Rect(rect.x+size*.20f,rect.y-8,size*.6f,6),Ice,3);
                }
                PaintCard(picture,c,mine,selected==c || inspectNext==c.Id,ready);
                if(selected==c)rect.yMin-=22;
                if(i+1<hand.Count)rect.width=HandPlace(0,hand,i+1).box.x-rect.x;
                bool pick=(input || QueueInspect) && Tap(rect);
                GUI.matrix=matrix;
                if(!pick)continue;
                if(busy)inspectNext=c.Id;
                else Select(c);
                return;
            }
        }

        string incomingTitle,incomingEffect;
        int answerIndex;
        bool discarding;
        bool AnswerButton(Rect r,string title,string result,Glyph icon)
        {
            ButtonFace(r,Panel);
            Mark(r.x+32,r.center.y,29,icon,Ice);
            Text(new Rect(r.x+57,r.y+3,r.width-63,34),title,24,White,TextAnchor.MiddleLeft,single:true);
            Text(new Rect(r.x+15,r.y+36,r.width-25,29),result,18,Mist,TextAnchor.MiddleLeft,normal,single:true);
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
                CardChoice(options,q.When=="draft"?"Draft a player":"Add to hand",q.When=="draft"?"Draft player":"Choose card");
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
            Text(new Rect(left,y+55,room,72),Effect(card,mine),21,White,TextAnchor.UpperLeft,normal,fit:true);
            var pass=options[^1];
            bool discard=card.Kind=="deny";
            var use=options.First(o=>o.Move.Z==z);
            if(AnswerButton(new Rect(left,y+135,room*.5f-6,70),"Pass",pass.Detail,Glyph.Skip))
            {StartCoroutine(Act(pass.Move));return;}
            if(AnswerButton(new Rect(left+room*.5f+6,y+135,room*.5f-6,70),discard?"Choose cost":"Use",discard?"Discard one card":use.Detail,Glyph.Magic))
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
            Fill(new Rect(0,y,w,h-y),Night);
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

        static Glyph ActionIcon(Move m) => m.A switch {
            "attack"=>Glyph.Attack, "summon" when !m.Hidden=>Glyph.Summon, "summon" or "set"=>Glyph.Set,
            "turn"=>Glyph.Guard, "wind"=>Glyph.Again, "dock"=>Glyph.Chain,
            "call"=>Glyph.Summon, "split"=>Glyph.Cards, _=>Glyph.Magic
        };

        bool ActionButton(Rect r, Session.Option option,bool main)
        {
            var move=option.Move;
            string title=move.As.HasValue?option.Title.Replace("Call",Method(mine)):option.Title;
            bool detail=!string.IsNullOrEmpty(option.Detail);
            Color ink=main?Ink:White;
            var face=ButtonFace(r,main?White:Panel,main);
            Mark(face.x+31,face.center.y,31,ActionIcon(move),ink);
            float left=face.x+54,room=face.width-84;
            Text(new Rect(left,face.y+(detail?1:0),room,detail?31:face.height),title,
                detail?22:23,ink,TextAnchor.MiddleLeft,null,single:true);
            if(detail) Text(new Rect(left,face.y+29,room+10,26),option.Detail,20,main?Panel:Mist,TextAnchor.MiddleLeft,normal,single:true);
            bool chosen=move.A=="attack" && move.T.HasValue && focusTarget==move.T;
            if(chosen)Fill(new Rect(face.x+6,face.y+7,5,face.height-14),Brass,3);
            Mark(face.xMax-23,face.center.y,chosen?25:19,chosen?Glyph.Check:Glyph.Right,main?Ink:Dim);
            return Tap(r);
        }

        int? focusTarget, hoverTarget;
        bool DrawerRight
        {
            get
            {
                if(selected==null || D.Ask!=null)return false;
                int z=Array.IndexOf(D.Side[owner].Field,selected);
                return z>=0 && At(owner,z).x<w*.43f;
            }
        }

        void Drawer()
        {
            if(D.Ask!=null){ Response();return; }
            bool right=DrawerRight;
            float width=DrawerWidth,x=right?w-width-14:14,y=right?110:14;
            bool f=selected.Kind=="make" && Book.StyleOf(mine).Call=="fusion";
            bool isFusion=f && options.Any(o=>o.Move.As.HasValue);
            int count=isFusion?options.Count(o=>!o.Move.As.HasValue)+1:options.Count;
            float line=66;
            int shown=Mathf.Clamp(Mathf.FloorToInt((h-y-172-268)/line),2,4);
            int pages=Mathf.Max(1,(count+shown-1)/shown);
            bool secret=owner==1 && selected.Hidden;
            if(!isFusion && owner==0 && D.Ask==null && options.Count>0 && options[0].Payment is Recipe bill)
                SummonPreview(bill);
            bool reserveOnly=count==1 && !isFusion && options[0].Move.A=="set";
            float height=secret?171:count==0?375:274+Mathf.Min(shown,count)*line+(reserveOnly?62:0);
            var pane=new Rect(x,y,width,height);
            PanelBox(pane,Tone(match.Decks[owner]));
            if(Plain(new Rect(pane.xMax-58,y+4,53,56),"",Glyph.Close))
            {ClearChoice();return;}
            string ownDeck=match.Decks[owner];
            string seat=owner==1?"RIVAL":D.Side[0].Field.Contains(selected)||D.Side[0].Ground==selected?"FIELD":
                D.Side[0].Extra.Contains(selected)?"EXTRA":D.Side[0].Hand.Contains(selected)?"HAND":
                D.Side[0].Grave.Contains(selected)?"GRAVE":"BACK ROW";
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
            Text(new Rect(left,y+7,room-(pages>1?163:49),34),pages>1?seat:seat+"  /  "+Title(ownDeck).ToUpperInvariant(),17,Mist,leftAlign,single:true);
            Text(new Rect(left,y+39,room,48),name,35,White,leftAlign,caps,single:true);
            var finish=GradeColor(grade);
            Mark(left+8,y+100,16,Glyph.Gem,finish);
            Text(new Rect(left+24,y+84,room-20,32),grade+(monster?"   /   Monster":""),19,finish,leftAlign,single:true);
            if(monster)
            {
                var m=Info(selected);
                bool boardCard=D.Side[owner].Field.Contains(selected);
                int atk=boardCard?D.Atk(owner,selected):m.Atk,def=boardCard?D.Def(owner,selected):m.Defense;
                void Stat(float start,float space,Glyph sign,int value,Color color)
                {
                    Mark(left+start+12,y+141,23,sign,color);
                    Text(new Rect(left+start+28,y+118,space-28,46),value.ToString(),24,White,leftAlign,single:true);
                }
                Stat(0,room*.39f,Glyph.Attack,atk,Gold);
                Stat(room*.39f,room*.39f,Glyph.Guard,def,Ice);
                Stat(room*.78f,room*.22f,Glyph.Level,m.Level,Gold);
            }
            else
            {
                Mark(left+12,y+141,25,Glyph.Magic,Ice);
                Text(new Rect(left+32,y+119,room-34,42),type,22,Ice,leftAlign,single:true);
            }
            EffectCopy(new Rect(x+19,y+169,width-36,93),selected,ownDeck);
            if(count==0)
            {
                var hint=new Rect(x+20,y+274,width-40,88);
                Fill(new Rect(hint.x,hint.y-4,hint.width,1.5f),Line);
                Mark(hint.x+16,hint.center.y,29,owner==1?Glyph.Info:Glyph.Lock,owner==1?Mist:Gold);
                Text(new Rect(hint.x+44,hint.y+4,hint.width-44,hint.height-8),owner==1?"Rival's card":Reason(),
                    21,owner==1?White:Gold,leftAlign,normal,fit:true);
                return;
            }
            if(pages>1)
            {
                if(Plain(new Rect(pane.xMax-165,y+4,104,54),(first/shown+1)+" / "+pages,Glyph.Right,20))
                {first=first+shown>=count?0:first+shown;return;}
            }
            if(reserveOnly)
            {
                string how=Spell(selected,mine)?.Trap==true?"Activate in response on your rival’s turn.":Reason();
                Text(new Rect(x+20,pane.yMax-70,width-40,62),how,20,Mist,TextAnchor.MiddleLeft,normal,fit:true);
            }
            int index=0;
            bool offered=false;
            foreach(var option in options)
            {
                bool summon=isFusion && option.Move.As.HasValue;
                if(summon&&offered)continue;
                if(summon)offered=true;
                if(index>=first && index<first+shown)
                {
                    var r=new Rect(x+15,y+263+line*(index-first),width-30,61);
                    if(summon)
                    {
                        if(Key(r,"Choose summon",true,23,Glyph.Chain))
                        {fusion=new Fusion(D,selected);first=0;Sound("tap");return;}
                    }
                    else
                    {
                        var m=option.Move;
                        bool aiming=m.A=="attack" && m.T!=null;
                        if(aiming && (Hover(r)||Pressed(r)))hoverTarget=m.T;
                        bool light=aiming && focusTarget.HasValue?focusTarget==m.T:index==first;
                        if(ActionButton(r,option,light))
                        {StartCoroutine(Act(option.Move));return;}
                    }
                }
                index++;
            }
            if((hoverTarget??focusTarget) is int target && D.Foe.Field[target]!=null)
            {
                var spot=At(1,target);
                float size=Mathf.Abs(At(1,1).x-At(1,0).x);
                bool aimed=focusTarget==target;
                // Leave the numbers beneath a face-up target unobstructed, even on touch-down.
                float top=D.Foe.Field[target].Hidden?.28f:.50f;
                Symbol(new Rect(spot.x-size*.46f,spot.y-size*top,size*.92f,size*.51f),Glyph.Ring,aimed?Gold:White);
                if(aimed)
                {
                    var lockOn=Square(spot.x+size*.31f,spot.y-size*.27f,38);
                    Fill(lockOn,Gold,19);
                    Mark(lockOn.center.x,lockOn.center.y,26,Glyph.Check,Ink);
                }
            }
        }

        void SummonPreview(Recipe bill)
        {
            foreach(var material in bill.Of)
            {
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
                float left=x+125,room=width-143;
                Text(new Rect(left,22,room,42),CardName(bill.Card,mine),31,White,TextAnchor.MiddleLeft,caps,single:true);
                Text(new Rect(left,65,room,30),"ATK  "+m.Atk+"    DEF  "+m.Defense,20,Gold,TextAnchor.MiddleLeft,single:true);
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
            var panel=new Rect(x,13,width,100);
            PanelBox(panel,Ice);
            string verb=stack?"Stack beneath ":mine=="Clockwork"?"Strike twelve with ":"Combine for ";
            Text(new Rect(x+20,20,width-40,32),verb+CardName(bill.Card,mine),22,Ice,TextAnchor.MiddleLeft,single:true);
            Text(new Rect(x+20,52,width-40,54),line,20,White,TextAnchor.UpperLeft,normal,fit:true);
        }

        string Reason()
        {
            if(guided && selected!=guideCard)return "Select "+CardName(guideCard,mine)+" to continue.";
            if(!match.Human) return "Wait for your turn.";
            if(D.Side[0].Grave.Contains(selected))return "In your graveyard.";
            if(D.Side[0].Ground==selected || selected.Up)return "Active on your field.";
            int z=Array.IndexOf(D.Me.Field,selected);
            if(z>=0)
            {
                var why=Why.Of(D,z);
                if(selected.Late==D.Turn && !selected.Attacked)return "This monster can attack from your next turn.";
                if(why.By.HasValue)return "Blocked by the monster directly opposite.";
                return why.Attack?.Say ?? why.Turn?.Say ?? why.Power?.Say ?? "Wait for your next turn.";
            }
            string missingMaterial=match.MissingMaterials(selected);
            if(missingMaterial!=null)return missingMaterial;
            if(D.Me.Extra.Contains(selected))
            {
                var r=D.Recipe(selected);
                var missing=Why.Of(D,r).Call?.Say;
                if(!string.IsNullOrEmpty(missing)) return missing;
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
