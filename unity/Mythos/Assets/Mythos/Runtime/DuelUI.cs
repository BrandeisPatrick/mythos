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
        const float Travel=.39f;
        int DisplayLife(int p) => Mathf.RoundToInt(Mathf.SmoothStep(lastLife[p],targetLife[p],(Time.time-lifeAt[p])/.4f));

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
                float t=Mathf.SmoothStep(0,1,(Travel-left-.09f)/(Travel-.09f));
                var start=MapPosition(blowAt[p]+Vector3.up*1.46f);
                var dest=p==0?new Vector2(157,h-55):new Vector2(w-119,58);
                var center=Vector2.Lerp(start,dest,t);
                center.y-=Mathf.Sin(t*Mathf.PI)*39;
                var r=new Rect(center.x-62,center.y-28,124,56);
                string amount=(blow[p]>0?"+":"")+blow[p];
                float scale=39-10*t;
                Text(new Rect(r.x+1,r.y+2,r.width,r.height),amount,scale,Ink);
                Text(r,amount,scale,blow[p]>0?Ice:Gold);
            }
        }

        void Life(int p)
        {
            int value=DisplayLife(p);
            string deck=match.Decks[p];
            float x=p==0?15:w-264,y=p==0?h-100:15;
            bool lost=D.Winner!=null && D.Winner!=p;
            bool active=D.Winner==p || D.Winner==null && D.Player==p;
            Color accent=lost?new Color(.95f,.19f,.17f):Tone(deck);
            var plate=new Rect(x,y,249,85);
            Symbol(plate,Glyph.ButtonCut,active?White:Edge);
            Symbol(Inset(plate,2),Glyph.ButtonCut,Deep);
            var badge=new Rect(x+12,y+11,62,62);
            Crest(badge,deck);
            if(lost) Fill(Inset(badge,-2),new Color(.13f,.05f,.06f,.68f),34);
            Text(new Rect(x+86,y+5,131,24),Title(deck).ToUpperInvariant(),19,active?White:Mist,TextAnchor.MiddleLeft,single:true);
            Mark(x+96,y+48,21,Glyph.Heart,lost?accent:active?Gold:Mist);
            Text(new Rect(x+113,y+26,106,44),value.ToString(),33,lost?accent:
                Time.time>=lifeAt[p] && Time.time-lifeAt[p]<.4f?Gold:White,TextAnchor.MiddleLeft);
            Fill(new Rect(x+86,y+69,132,6),Panel,2);
            Fill(new Rect(x+86,y+69,132*Mathf.Clamp01(value/(float)Rule.Life),6),accent,2);
            if(active) Mark(x+227,y+21,17,Glyph.Gem,White);
        }

        void TurnControl(bool input)
        {
            bool human=D.Player==0;
            var style=Tone(match.Decks[D.Player]);
            string phase=D.Phase=="battle"?"BATTLE":"MAIN";
            var box=new Rect(w-176,h*.331f-50,165,input?125:99);
            Symbol(box,Glyph.MenuCut,style);
            Symbol(Inset(box,2),Glyph.MenuCut,Deep);
            Text(new Rect(box.x+2,box.y+5,box.width-4,37),"TURN "+D.Turn+"   /   "+phase,19,Mist,single:true);
            if(!input)
            {
                Caption(new Rect(box.x,box.y+36,box.width,50),human?"Your turn":"Rival turn",Glyph.Gem,21,White);
                return;
            }
            var end=new Rect(box.x+7,box.y+44,box.width-14,73);
            if(guided)
            {
                if(Key(end,"Guide",true,22,Glyph.Practice))Select(guideCard);
                return;
            }
            if(Key(end,confirmEnd?"Confirm":"End turn",!hasMove || confirmEnd,22,confirmEnd?Glyph.Check:Glyph.End))
            {
                if(!confirmEnd && FreeAttack())confirmEnd=true;
                else StartCoroutine(Act(new Move{A="finish"}));
                return;
            }
            if(confirmEnd)
            {
                var warning=new Rect(w-266,box.y-61,254,52);
                Symbol(warning,Glyph.MenuCut,Deep);
                Text(warning,"You can still attack",20,Gold);
            }
        }

        void Guide()
        {
            bool attack=guideCard.Kind==null;
            string name=CardName(guideCard,mine);
            if(selected==null && attack)
            {
                var spot=At(0,Array.IndexOf(D.Side[0].Field,guideCard));
                Mark(spot.x,spot.y+60,37,Glyph.Attack,Gold);
            }
            string line=selected!=guideCard?"Select "+name+" or tap Guide":
                attack?"Attack the monster with less ATK.":"Activate Bond to combine rider and dragon.";
            float start=selected!=null?DrawerWidth+34:260;
            var hint=new Rect(start,13,w-start-286,78);
            Symbol(hint,Glyph.MenuCut,Deep);
            Mark(start+31,hint.center.y,32,attack?Glyph.Attack:Glyph.Chain,Gold);
            Text(new Rect(start+57,hint.y+3,hint.width-72,31),attack?"2   /   ATTACK":"1   /   F SUMMON",18,Gold,TextAnchor.MiddleLeft);
            Text(new Rect(start+57,hint.y+31,hint.width-70,43),line,20,White,TextAnchor.MiddleLeft,normal,fit:true);
        }

        bool confirmEnd, hasMove;

        bool FreeAttack()
        {
            for(int z=0;z<Rule.Zones;z++)
            {
                if(!D.CanAttack(z)) continue;
                if(D.Direct(z)) return true;
                for(int t=0;t<Rule.Zones;t++)
                {
                    var v=D.Forecast(z,t);
                    if(v!=null && !v.Unknown && v.Me>=0 && v.Mine.Count==0 && (v.Foe<0 || v.Theirs.Count!=0))
                        return true;
                }
            }
            return false;
        }

        void Available()
        {
            if(previous==match && evaluated==match.Steps) return;
            available.Clear();
            foreach(var c in D.Side[0].Hand.Concat(D.Side[0].Extra))
                if(match.Options(c).Any()) available.Add(c.Id);
            hasMove=available.Count>0 || D.Side[0].Field.Concat(D.Side[0].Back).Any(c=>c!=null && match.Options(c).Any());
            previous=match;
            evaluated=match.Steps;
        }

        void Table()
        {
            board.Frame(w,h);
            if (ace!=null) { Summoning(); return; }
            if (fusion!=null) { FusionChoice(); return; }
            bool drawer = selected!=null || D.Ask!=null;
            bool inspect=!paused && !drawer && !busy && !log;
            bool input=inspect && match.Human;
            if(inspect) Available();
            Life(0); Life(1);
            if (!paused && !drawer && !busy && !log)
            {
                if (Key(new Rect(16,17,112,52),"Menu",false,21)) { paused=true; return; }
                if (Key(new Rect(139,17,85,52),"Log",false,21)) { log=true; scroll=0; return; }
            }
            int count=D.Side[1].Hand.Count;
            float pitch=Mathf.Min(34,(w-528)/Mathf.Max(1,count));
            for(int i=0;i<count && effects.Count==0 && Time.time>=effectUntil;i++)
                GUI.DrawTexture(new Rect(w/2+(i-count*.5f)*pitch-5,-23,47,69),art.Get("back"));

            for(int p=0;p<2;p++)
            for(int z=0;z<5;z++)
            {
                float step=Mathf.Abs(At(p,1).x-At(p,0).x);
                var m=D.Side[p].Field[z];
                if(m!=null)
                {
                    var pt=At(p,z);
                    bool tall=board.Tall(p,z),unknown=p==1 && m.Hidden;
                    float offset=p==0 && tall?.269f:p==1 && board.Tall(0,4-z)?.045f:.13f;
                    var stats=unknown ? Square(pt.x,pt.y-step*.065f,33) :
                        new Rect(pt.x-step*.48f,pt.y+step*offset,step*.96f,31);
                    float reach=tall && p==0?step*.97f:step*(m.Hidden?.32f:.72f);
                    var hit=Rect.MinMaxRect(pt.x-step*.48f,pt.y-reach,pt.x+step*.48f,
                        Mathf.Max(stats.yMax,pt.y+step*.28f));
                    if(p==0 && tall)
                    {
                        if(z>0 && D.Vacant(p,z-1))hit.xMin-=step*.46f;
                        if(z<4 && D.Vacant(p,z+1))hit.xMax+=step*.46f;
                    }
                    Fill(stats,Deep,5);
                    if(unknown) Text(stats,"?",22,White);
                    else
                    {
                        float size=Mathf.Min(20,step*.145f);
                        bool attack=m.Pos=="atk";
                        var half=new Rect(stats.x+size*1.12f,stats.y,stats.width*.5f-size,stats.height);
                        Mark(stats.x+size*.63f,stats.center.y,size*.99f,Glyph.Attack,attack?Gold:Dim);
                        Text(half,D.Atk(p,m).ToString(),size,attack?Gold:Mist,TextAnchor.MiddleLeft);
                        half.x+=stats.width*.5f;
                        Mark(stats.center.x+size*.63f,stats.center.y,size*.99f,Glyph.Guard,attack?Dim:Ice);
                        Text(half,D.Def(p,m).ToString(),size,attack?Mist:Ice,TextAnchor.MiddleLeft);
                        if(input && p==0 && D.CanAttack(z))
                            Fill(new Rect(stats.x+4,stats.yMax-3,stats.width-8,3),Gold);
                    }
                    if(inspect && Tap(hit)) { Select(m,p); return; }
                }
                if(D.Side[p].Tomb[z]!=null)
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
                Fill(countBox,Deep,4);Text(countBox,D.Side[p].Deck.Count.ToString(),18,White);
                if(D.Side[p].Grave.Count>0)
                {
                    bool nearDial=D.Side[p].Style=="Clockwork" || D.Side[p].Style=="Trooper";
                    var grave=new Rect(yard.x-30+(nearDial?17:0)*(p==0?1:-1),yard.y+(nearDial?-15:5),60,31);
                    Fill(grave,Deep,4);
                    Text(grave,D.Side[p].Grave.Count.ToString(),18,Mist);
                    if(inspect && Tap(new Rect(yard.x-49,yard.y-54,98,91))){Select(D.Side[p].Grave.Last(),p);return;}
                }
            }
            TurnControl(input);
            float by=h*.622f;
            if(inspect && (D.Side[0].Extra.Count>0 || extra) && Key(new Rect(14,by,155,57),extra?"Hand":"Extra   "+D.Side[0].Extra.Count,false,22,extra?Glyph.Hand:Glyph.Decks))
                extra=!extra;
            if(!drawer && !paused && !log)
            {
                if(!guided)ShowEffects();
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
                if(selected!=null && D.Ask==null) Hand(true,true);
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

        readonly System.Collections.Generic.HashSet<int> available = new();
        Session previous;
        int evaluated = -1;
        float DrawerWidth => Mathf.Min(510,w*.426f);
        void Hand(bool input,bool browsing=false)
        {
            var hand=extra?D.Side[0].Extra:D.Side[0].Hand;
            if (hand.Count==0) return;
            float right=w-224, left=DrawerWidth+68;
            float center=browsing?(left+right)*.5f:w*.5f;
            float span=browsing?right-left:w-536;
            float size=Mathf.Min(browsing?97:110,span*1.4f/hand.Count);
            float spacing=Mathf.Min(size*.93f,span/hand.Count);
            float baseY=h-size*1.30f;
            for(int i=0;i<hand.Count;i++)
            {
                float offset=i-(hand.Count-1)*.5f;
                var c=hand[i];
                var rect=new Rect(center+offset*spacing-size*.5f,baseY+offset*offset*1.8f-(selected==c?24:0),size,size*1.458f);
                bool ready=input && available.Contains(c.Id);
                var matrix=GUI.matrix;
                var pivot = new Vector3(rect.center.x, rect.yMax, 0);
                GUI.matrix = matrix * Matrix4x4.TRS(pivot,Quaternion.Euler(0,0,offset*3),Vector3.one) * Matrix4x4.Translate(-pivot);
                PaintCard(rect,c,mine,selected==c,!browsing && ready);
                rect.width=i==hand.Count-1?size:spacing;
                bool pick=input && Tap(rect);
                GUI.matrix=matrix;
                if(pick) { Select(c); return; }
            }
        }

        string incomingTitle,incomingEffect;
        int answerIndex;
        bool discarding;
        void Response()
        {
            var q=D.Ask;
            bool picking=q.Ids!=null;
            int count=picking?q.Ids.Count:q.May.Count;
            if(count==0 || !match.Human)return;
            if(!picking && !string.IsNullOrEmpty(incomingTitle))
            {
                float header=Mathf.Min(w-566,761);
                var topBox=new Rect((w-header)/2,6,header,118);
                PanelBox(topBox,Tone(theirs));
                Mark(topBox.x+33,topBox.center.y,35,q.When=="attack"?Glyph.Attack:Glyph.Chain,Gold);
                float start=topBox.x+65, span=topBox.width-84;
                Text(new Rect(start,10,span,39),incomingTitle,24,Gold,TextAnchor.MiddleLeft,null,fit:true);
                Text(new Rect(start,50,span,69),incomingEffect,19,White,TextAnchor.UpperLeft,normal,fit:true);
            }
            int index=answerIndex%count;
            int z=picking?-1:q.May[index];
            var card=picking?match.Find(q.Ids[index]):D.Side[0].Back[z];
            if(card==null)return;
            float width=Mathf.Min(w-530,868), x=(w-width)*.5f, y=h-232;
            var box=new Rect(x,y,width,221);
            PanelBox(box,Tone(mine));
            var artBox=new Rect(x+17,y+24,113,165);
            if(!picking)
            {
                var at=At(0,z,true);
                // Keep the card close to its slot, leaving both players' life totals visible.
                if(at.x>x+68 && at.x<box.xMax-68)
                    Fill(new Rect(at.x-33,y-5,66,7),Ice,3);
            }
            float left=x+146, room=width-164;
            if(discarding)
            {
                Text(new Rect(left,y+11,room,35),"Discard for "+CardName(card,mine),23,White,TextAnchor.MiddleLeft);
                var costs=options.Where(o=>o.Move.Z==z).ToArray();
                int pick=first%costs.Length;
                var pay=match.Find(costs[pick].Move.Id.Value);
                PaintCard(artBox,pay,mine);
                Text(new Rect(left,y+54,room,42),CardName(pay,mine),23,Gold,TextAnchor.MiddleLeft);
                Text(new Rect(left,y+99,room,42),"Choose a card to give up",18,Mist,TextAnchor.MiddleLeft);
                if(Key(new Rect(left,y+151,98,55),"Back",false,20)){ discarding=false; first=0; return; }
                if(Key(new Rect(left+107,y+151,153,55),"Next   "+(pick+1)+"/"+costs.Length,false,20)){ first++; return; }
                if(Key(new Rect(left+269,y+151,room-269,55),"Discard and use",true,18))
                    StartCoroutine(Act(costs[pick].Move));
                return;
            }
            PaintCard(artBox,card,mine);
            string prompt=q.When switch {
                "attack"=>"Attack", "open"=>"Chain", "summon"=>"Summon", "spell"=>"Spell", "fall"=>"Fallen ally",
                "draft"=>"Draft", "pick"=>"Choose", _=>"Respond"
            };
            string name=CardName(card,mine);
            Text(new Rect(left,y+9,room,39),prompt+"   /   "+name,22,White,TextAnchor.MiddleLeft,null,fit:true);
            if(card.Slug!=null)Stats(new Rect(left,y+44,room,29),card,mine,0);
            float top=card.Slug!=null?74:50;
            Text(new Rect(left,y+top,room,146-top),Effect(card,mine),20,Mist,TextAnchor.UpperLeft,normal,fit:true);
            float next=count>1?141:0;
            if(count>1 && Key(new Rect(left,y+151,132,55),"Next   "+(index+1)+"/"+count,false,19))
            { answerIndex++; return; }
            float space=room-next;
            if(picking)
            {
                if(Key(new Rect(left+next,y+151,space,55),q.When=="draft"?"Draft player":"Choose card",true,21))
                    StartCoroutine(Act(options[index].Move));
                return;
            }
            if(Key(new Rect(left+next,y+151,space*.5f-5,55),"Pass",false,21))
            { StartCoroutine(Act(options.Last().Move)); return; }
            if(Key(new Rect(left+next+space*.5f+5,y+151,space*.5f-5,55),card.Kind=="deny"?"Choose cost":"Use",false,21))
            {
                if(card.Kind=="deny") discarding=true;
                else StartCoroutine(Act(options.First(o=>o.Move.Z==z).Move));
            }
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
            float left=face.x+59,room=face.width-96;
            Text(new Rect(left,face.y+(detail?1:0),room,detail?31:face.height),title,
                detail?23:24,ink,TextAnchor.MiddleLeft,null,single:true);
            if(detail) Text(new Rect(left,face.y+29,room+10,26),option.Detail,20,main?Panel:Mist,TextAnchor.MiddleLeft,normal,single:true);
            Mark(face.xMax-23,face.center.y,19,Glyph.Right,main?Ink:Dim);
            return Tap(r);
        }

        void Drawer()
        {
            if(D.Ask!=null) { Response(); return; }
            float width=DrawerWidth,x=18,y=20;
            bool f=selected.Kind=="make" && Book.StyleOf(mine).Call=="fusion";
            int count=f && options.Any(o=>o.Move.As.HasValue)?1:options.Count;
            float actions=count>4?337:352;
            float height=count==0?555:Mathf.Min(h-40,actions+16+Mathf.Min(count,4)*63+(count>4?64:0));
            var pane=new Rect(x,y,width,height);
            PanelBox(pane,Tone(match.Decks[owner]));
            const int shown=4;
            if(Key(new Rect(pane.xMax-138,y+11,121,49),"Back",false,21)) { ClearChoice(); return; }
            string ownDeck=match.Decks[owner];
            bool secret=owner==1 && selected.Hidden;
            Crest(new Rect(x+20,y+12,45,45),ownDeck);
            string seat=owner==1?"RIVAL":D.Side[0].Field.Contains(selected) || D.Side[0].Ground==selected?"FIELD":
                D.Side[0].Extra.Contains(selected)?"EXTRA DECK":D.Side[0].Hand.Contains(selected)?"HAND":
                D.Side[0].Grave.Contains(selected)?"GRAVEYARD":"BACK ROW";
            Text(new Rect(x+76,y+15,width-229,40),seat+"    /    "+Title(ownDeck).ToUpperInvariant(),18,Mist,TextAnchor.MiddleLeft);
            if(secret) { Mark(pane.center.x,pane.center.y-52,52,Glyph.Lock,Dim); Text(pane,"Face down",28,White); return; }

            PaintCard(new Rect(x+23,y+74,111,162),selected,ownDeck);
            float left=x+162, room=width-180;
            string name=CardName(selected,ownDeck);
            bool unit=selected.Slug!=null;
            string type=unit?"Monster":Spell(selected,ownDeck)?.Trap==true?"Trap":"Spell";
            Text(new Rect(left,y+61,room,51),name,39,White,TextAnchor.MiddleLeft,caps,single:true);
            var grade=Art.Rarity(selected);
            var finish=GradeColor(grade);
            Mark(left+9,y+127,18,Glyph.Gem,finish);
            Text(new Rect(left+26,y+110,room-26,34),grade+"   /   "+type,21,finish,TextAnchor.MiddleLeft,single:true);
            if(unit)
            {
                var m=Info(selected);
                bool onBoard=D.Side[owner].Field.Contains(selected);
                int atk=onBoard?D.Atk(owner,selected):m.Atk, def=onBoard?D.Def(owner,selected):m.Defense;
                void Stat(int i,Glyph sign,string tag,int value,Color hue)
                {
                    float sx=left+i*room/3;
                    Mark(sx+10,y+166,22,sign,hue);
                    Text(new Rect(sx+25,y+152,room/3-25,28),tag,19,Mist,TextAnchor.MiddleLeft);
                    Text(new Rect(sx,y+177,room/3,46),value.ToString(),32,White,TextAnchor.MiddleLeft);
                }
                Stat(0,Glyph.Attack,"ATK",atk,Gold);
                Stat(1,Glyph.Guard,"DEF",def,Ice);
                Stat(2,Glyph.Level,"LV",m.Level,Gold);
            }
            else
            {
                Mark(left+14,y+190,29,Glyph.Magic,Ice);
                Text(new Rect(left+38,y+166,room-38,47),SpellLabel(selected,ownDeck),23,Ice,TextAnchor.MiddleLeft,single:true);
            }
            Fill(new Rect(left,y+230,room,1.5f),Edge);
            EffectCopy(new Rect(x+23,y+242,width-43,actions-247),selected,ownDeck);
            if(options.Count==0)
            {
                string reason=owner==1?"Opponent’s card":Reason();
                var hint=new Rect(x+19,y+352,width-38,107);
                Symbol(hint,Glyph.MenuCut,Panel);
                Mark(hint.x+33,hint.center.y,31,owner==1?Glyph.Info:Glyph.Lock,owner==1?Mist:Gold);
                Text(new Rect(hint.x+66,hint.y+6,hint.width-80,hint.height-12),reason,22,owner==1?White:Gold,TextAnchor.MiddleLeft,normal,fit:true);
                Text(new Rect(x+32,y+465,width-64,height-474),DeckInfo(ownDeck).Text("story"),21,Dim,TextAnchor.MiddleCenter,normal,fit:true);
                return;
            }
            int index=0;
            bool offered=false;
            foreach(var option in options)
            {
                if(f && option.Move.As.HasValue)
                {
                    if(offered) continue;
                    offered=true;
                    if(Primary(new Rect(x+18,y+actions+63*index,width-36,57),"Activate F Summon",mine,24,Glyph.Chain))
                    { fusion=new Fusion(D,selected); first=0; return; }
                }
                else if (index>=first && index<first+shown)
                {
                    if(ActionButton(new Rect(x+18,y+actions+63*(index-first),width-36,58),option,index==first))
                    { StartCoroutine(Act(option.Move)); return; }
                }
                index++;
            }
            if(index>shown && Key(new Rect(x+18,y+height-55,width-36,44),"More choices",false,19)) first=first+shown>=index?0:first+shown;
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

        void FusionChoice()
        {
            bool choose=fusion.Target==null;
            var list=choose?fusion.Targets:fusion.Materials;
            float width=Mathf.Min(w-32,1030),x=(w-width)/2;
            float height=Mathf.Min(580,h-38), y=(h-height)/2;
            Fill(new Rect(0,0,w,h),Shade);
            PanelBox(new Rect(x,y,width,height),Tone(mine));
            Fill(new Rect(x+20,y+84,width-40,2),Panel);
            Fill(new Rect(x+20,y+84,(width-40)*(choose?1f/3:fusion.Full?1:2f/3),3),Ice);
            if(choose) Crest(new Rect(x+24,y+12,64,64),mine);
            else PaintCard(new Rect(x+34,y+14,40,58),fusion.Target,mine);
            string title=choose?"Extra Deck":CardName(fusion.Target,mine);
            Text(new Rect(x+100,y+13,width-260,62),"F Summon   /   "+title,35,White,TextAnchor.MiddleLeft,caps);
            if(Key(new Rect(x+width-144,y+19,122,50),"Cancel",false,20)) { ClearChoice(); return; }
            const int across=5, shown=across;
            string line=choose?"Choose the monster to summon.":fusion.Full?"Materials ready":
                "Choose "+fusion.Remaining+(fusion.Chosen.Count>0?" more":"")+(fusion.Remaining==1?" material":" materials");
            Text(new Rect(x+25,y+85,width-50,43),line,23,Mist);
            float step=(width-52)/across,cw=choose?151:134;
            for(int i=0;i<shown && i+first<list.Count;i++)
            {
                var m=list[first+i];
                bool paid=fusion.Chosen.Contains(m);
                int n=Mathf.Min(across,list.Count-first);
                float left=x+width/2+(i%across-(n-1)*.5f)*step;
                var tile=new Rect(left-cw*.5f,y+139,cw,cw*1.458f);
                if(paid) tile.y-=10;
                bool fits=!choose&&fusion.Fits(m);
                PaintCard(tile,m,mine,paid,fits);
                if(!choose && !fits) Fill(tile,new Color(.025f,.04f,.1f,.35f),6);
                string from=choose?"ATK  "+D.Info(m).Atk+"   DEF  "+D.Info(m).Defense:fusion.Field(m)?"Field":"Hand";
                Text(new Rect(left-step*.5f,tile.yMax+8,step,33),CardName(m,mine),21,White,TextAnchor.MiddleCenter,null,fit:true);
                var tag=new Rect(left-step*.47f,tile.yMax+43,step*.94f,29);
                if(paid) Fill(tag,Tone(mine),4);
                Text(tag,paid?"Selected "+(fusion.Chosen.IndexOf(m)+1)+"   /   "+from:!choose&&!fits?"Switch   /   "+from:from,19,paid?Contrast(mine):Mist,single:true);
                if(Tap(new Rect(tile.x,tile.y,tile.width,tile.height+65)))
                {
                    if(choose) { fusion.Choose(m); art.Face(m,mine,this); first=0; } else fusion.Toggle(m);
                    Sound("tap");
                    return;
                }
            }
            if(choose)
            {
                float gap=(width-132)/3;
                for(int i=0;i<3;i++)
                {
                    var r=new Rect(x+66+i*gap,y+height-125,gap-9,59);
                    Symbol(r,Glyph.MenuCut,i==0?White:Panel);
                    Caption(r,i==0?"Extra Deck":i==1?"Materials":"Confirm",
                        i==0?Glyph.Decks:i==1?Glyph.Chain:Glyph.Check,23,i==0?Ink:Mist);
                }
                if(list.Count<=shown)Text(new Rect(x+34,y+height-63,width-68,43),"You can change your choices until you confirm.",21,Mist,TextAnchor.MiddleCenter,normal);
            }
            else
            {
                var stats=D.Info(fusion.Target);
                Text(new Rect(x+30,y+height-167,width-60,32),"ATK  "+stats.Atk+"     DEF  "+stats.Defense,19,Gold);
                Text(new Rect(x+28,y+height-137,width-56,58),Effect(fusion.Target,mine),22,White,TextAnchor.MiddleCenter,normal,fit:true);
                if(Key(new Rect(x+28,y+height-75,139,55),"Back")) { fusion=new Fusion(D,fusion.Spell); first=0; return; }
                if(fusion.Full)
                {
                    if(Primary(new Rect(x+width-267,y+height-75,239,55),"Confirm F Summon",mine,21))
                    { StartCoroutine(Act(fusion.Confirm())); return; }
                }
                else
                {
                    var hold=new Rect(x+width-267,y+height-75,239,55);
                    Symbol(hold,Glyph.MenuCut,Panel);
                    Caption(hold,"Confirm F Summon",Glyph.Lock,21,Dim);
                }
            }
            if(list.Count>shown && Key(new Rect(x+width*.42f,y+height-75,111,55),"More",false,18)) first=first+shown>=list.Count?0:first+shown;
        }
    }
}
