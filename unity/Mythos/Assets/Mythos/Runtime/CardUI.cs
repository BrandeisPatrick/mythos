using System;
using System.Linq;
using System.Collections.Generic;
using Mythos.Rules;
using UnityEngine;

namespace Mythos
{
    public sealed partial class MythosGame
    {
        static Color Ice => Tint(new Color32(118,218,255,255),new Color32(36,98,164,255));
        static Color Deep => Tint(new Color32(10,16,30,246),Porcelain);
        static Color Muted => Tint(new Color32(155,178,208,255),MutedInk);
        static Color GradeColor(string grade) => grade switch {
            "Common"=>new Color32(222,186,153,255), "Rare"=>Ice,
            "Super Rare"=>new Color32(198,160,255,255), _=>Gold
        };
        static Monster Info(Card c) => Book.Monsters.Find(m => !m.Old && m.Slug == c.Slug);
        static Spell Spell(Card c,string deck) => Book.SpellOf(c.Kind,Book.StyleOf(deck)?.Key ?? deck);
        static string CardName(Card c,string deck) => c.Slug == null ? Spell(c,deck)?.Name ?? c.Kind : Short(Info(c).Name);
        static string LoopText(int count) => count+(count==1?" loop":" loops");
        string BaseStats(Monster m,int? seat=null)
        {
            int bonus=D.Bonus(seat.HasValue?D.Side[seat.Value]:D.Me);
            string printed="ATK "+m.Atk+"   DEF "+m.Defense;
            return bonus==0?printed:printed+"   +"+bonus+" field";
        }
        static string WithLoops(string label,Card card)
        {
            int count=Book.LoopsOf(card.Slug);
            return count==0?label:label+"  ·  "+LoopText(count);
        }
        static string SpellLabel(Card c,string deck) => c.Kind switch {
            "make"=>Method(deck), "field"=>"Field spell", "equip"=>"Equip spell",
            _ when Spell(c,deck)?.Trap==true=>"Reaction trap",
            _ when Spell(c,deck)?.Stay==true=>"Continuous spell",
            _ when Book.Answers.Contains(c.Kind) || c.Kind=="sign" && Deeds.Sign(deck)?.Answer!=null=>"Quick spell",
            _=>"One-use spell"
        };
        string Effect(Card c,string deck)
        {
            if (c.Slug!=null && match?.Game.LegacySkills==true && Book.EffectOf(c.Slug)?.Skill!=null)
                return "No special effect in this saved duel.";
            string value = c.Slug == null ? Spell(c,deck)?.Text : Info(c).Text;
            return string.IsNullOrEmpty(value) ? "No special effect." : value;
        }
        void EffectCopy(Rect r, Card c, string deck, bool album=false)
        {
            string description=Effect(c,deck);
            if(c.Token)description=(description=="No special effect."?"":description+" ")+"Tokens vanish when they leave the field.";
            int split=description.IndexOf(" · ",StringComparison.Ordinal);
            if(split>0)
            {
                Mark(r.x+11,r.y+13,22,Glyph.Magic,Ice);
                Text(new Rect(r.x+30,r.y,r.width-30,27),description[..split],21,Ice,TextAnchor.MiddleLeft,single:true);
                r.yMin+=29;
                description=description[(split+3)..];
            }
            Text(r,description,album?24:22,White,split>0||album?TextAnchor.UpperLeft:TextAnchor.MiddleLeft,normal,fit:true);
        }
        static bool Special(Card c) => c.Extra || c.Kind == "make" || c.Slug != null && (Info(c).Extra || Deck.IsAce(Info(c)));
        static Rect Inset(Rect r, float n) => new Rect(r.x+n,r.y+n,r.width-2*n,r.height-2*n);
        Material stock;
        Material CardStock
        {
            get
            {
                if(!stock)stock=new Material(Resources.Load<Shader>("CardStock"));
                return stock;
            }
        }
        void OnDestroy(){if(stock)Destroy(stock);}

        void PaintCard(Rect rect, Card card, string deck, bool chosen=false, float mute=0)
        {
            var texture = art.Face(card,deck,rect.width>=170 ? this : null);
            float u = rect.width/100;
            if(Event.current.type!=EventType.Repaint)return;
            var mat=CardStock;
            var mask=art.BindFrame(mat,card);
            var tint=GUI.color;
            if(chosen)
            {
                GUI.color=Opacity(White,tint.a);
                GUI.DrawTexture(Inset(rect,-Mathf.Max(3.3f,u*4.2f)),mask);
                GUI.color=tint;
            }
            mat.SetColor("_Tint",tint);
            mat.SetFloat("_Printed",1);
            mat.SetFloat("_World",0);
            mat.SetFloat("_Mute",mute);
            // Print the projecting artwork and the face in one pass. At half
            // opacity the overlap must let through just as much table as the rim.
            var cut=Vector4.zero;
            if(Art.HasCutout(card))
            {
                var key=Art.Key(card,deck);
                var over=Book.Data.Map("over").List(key);
                if(over!=null)
                {
                    float N(int i)=>(float)(double)over[i]*u;
                    float x=N(0),y=N(1),w=N(2),h=N(3);
                    cut=new Vector4(x/rect.width,1-(y+h)/rect.height,w/rect.width,h/rect.height);
                    mat.SetTexture("_Cut",art.Get("over/"+key));
                    rect=Rect.MinMaxRect(rect.x+Mathf.Min(x,0),rect.y+Mathf.Min(y,0),
                        rect.x+Mathf.Max(rect.width,x+w),rect.y+Mathf.Max(rect.height,y+h));
                }
            }
            mat.SetVector("_CutUV",cut);
            Graphics.DrawTexture(rect,texture,mat);
        }

        void Stats(Rect r,Card c,string deck, int seat)
        {
            if (c.Slug == null)
            {
                Text(r,SpellLabel(c,deck),22,Ice,TextAnchor.MiddleLeft);
                return;
            }
            var m = Info(c);
            bool active = match != null && D.Side[seat].Field.Contains(c);
            int atk = active ? D.Atk(seat,c) : m.Atk, def = active ? D.Def(seat,c) : m.Defense;
            Text(r,WithLoops("ATK  "+atk+"     DEF  "+def+"     LV  "+m.Level,c),22,Gold,TextAnchor.MiddleLeft,single:true);
        }

        void Detail(Rect r,Card c,string deck,int seat)
        {
            Text(new Rect(r.x,r.y,r.width,54),CardName(c,deck),42,White,TextAnchor.MiddleLeft,caps,single:true);
            Stats(new Rect(r.x,r.y+51,r.width,32),c,deck,seat);
            Fill(new Rect(r.x,r.y+92,r.width,2),Tone(deck));
            Text(new Rect(r.x,r.y+104,97,27),"EFFECT",19,Ice,TextAnchor.MiddleLeft);
            Text(new Rect(r.x+100,r.y+104,r.width-100,27),Art.Rarity(c)+(c.Slug!=null?"   /   Monster":Spell(c,deck)?.Trap==true?"   /   Trap":"   /   Spell"),20,GradeColor(Art.Rarity(c)),TextAnchor.MiddleRight);
            EffectCopy(new Rect(r.x,r.y+142,r.width,r.height-142),c,deck,true);
        }

        string albumDeck;
        DeckList album;
        List<DeckList.Entry> gallery;

        void OpenAlbum(string deck)
        {
            albumDeck=deck;
            album=ReadDeck(deck,ActiveSlot(deck))??new DeckList(deck);
            gallery=album.Cards.Where(e=>e.Count>0).OrderBy(e=>e.Section).ToList();
            page=Page.Album;albumCard=null;first=0;
        }

        void Album()
        {
            Backdrop(albumDeck);
            if(Plain(new Rect(15,8,125,73),"Back",Glyph.Back))
            { if(albumCard!=null)albumCard=null;else Home();return; }
            Crest(Square(192,42,56),albumDeck);
            if(Plain(new Rect(230,8,266,73),Title(albumDeck)+"   /   "+Method(albumDeck),Glyph.Down,24))
            {OpenDecks(Page.Browse);return;}
            if(Plain(new Rect(w-430,9,172,70),"Practice",Glyph.Practice))
            {StartGame(false,albumDeck);return;}
            if(Primary(new Rect(w-234,11,212,64),"Edit cards",albumDeck,23)){BeginEdit(albumDeck,ActiveSlot(albumDeck));return;}
            if(albumCard!=null)
            {
                int id=gallery.FindIndex(e=>e.Card==albumCard);
                float size=Mathf.Min(h*.64f/1.46f,w*.36f);
                PaintCard(new Rect(w*.275f-size/2,(h-size*1.46f)/2,size,size*1.46f),albumCard,albumDeck);
                var details=new Rect(w*.484f,h*.202f,w*.45f,308);
                Detail(details,albumCard,albumDeck,0);
                var e=gallery[id];
                string location=e.Card.Extra?"Extra Deck":"Main Deck";
                string related=MaterialNames(e.Card,albumDeck);
                Text(new Rect(details.x,details.yMax+9,details.width,38),location+"    ·    "+e.Count+(e.Count==1?" copy":" copies"),23,Gold,TextAnchor.MiddleLeft);
                Text(new Rect(details.x,details.yMax+50,details.width,71),related,21,Mist,TextAnchor.UpperLeft,normal,fit:true);
                int next=0;
                if(Plain(new Rect(25,h-83,185,74),"Previous",Glyph.Left))next=-1;
                if(Plain(new Rect(w-210,h-83,185,74),"Next",Glyph.Right))next=1;
                if(next!=0)
                {
                    id=(id+next+gallery.Count)%gallery.Count;albumCard=gallery[id].Card;
                    first=id/14*14;
                }
                Text(new Rect(w*.3f,h-83,w*.4f,74),(id+1)+" / "+gallery.Count,22,White);
                return;
            }
            Text(new Rect(65,78,w-130,60),DeckPlan(albumDeck),24,Mist,TextAnchor.MiddleCenter,normal,fit:true);
            int cols=7,per=cols*2;
            float dx=(w-52)/cols,dy=(h-229)/2,cw=Mathf.Min(dx*.76f,(dy-68)/1.46f);
            for(int n=0;n<per && first+n<gallery.Count;n++)
            {
                var e=gallery[first+n];
                float x=26+dx*(n%cols+.5f),y=147+dy*(n/cols);
                var r=new Rect(x-cw*.5f,y,cw,cw*1.46f);
                var tile=new Rect(x-dx*.48f,y-3,dx*.96f,dy);
                PaintCard(r,e.Card,albumDeck,Hover(tile));
                Text(new Rect(tile.x,r.yMax+4,tile.width,29),Short(e.Name),20,White,single:true);
                Text(new Rect(tile.x,r.yMax+31,tile.width,27),(e.Card.Extra?"Extra":"Main")+"  ×"+e.Count,18,e.Card.Extra?Gold:Mist);
                if(Tap(tile)){albumCard=e.Card;return;}
            }
            int pages=Mathf.Max(1,(gallery.Count+per-1)/per);
            if(pages>1)
            {
                if(Plain(new Rect(17,h-80,157,70),"Previous",Glyph.Left,21))first=first==0?(pages-1)*per:first-per;
                if(Plain(new Rect(w-170,h-80,155,70),"Next",Glyph.Right,21))first=first+per>=gallery.Count?0:first+per;
            }
            Text(new Rect(184,h-80,w-368,70),"Main "+album.Main+"    ·    Extra "+album.Extra+"         /         "+(first/per+1)+" of "+pages,22,Mist);
        }

        static string MaterialNames(Card card,string deck)
        {
            if(!card.Extra)return "";
            var parts=Info(card)?.Needs;
            if(parts==null)Book.Needs.TryGetValue(card.Slug,out parts);
            string make=Book.StyleOf(deck)?.Make?.Name;
            if(parts==null || parts.Count==0)return DeckPlan(deck);
            var labels=parts.Select(k=>Short(Book.Monsters.Find(m=>m.Slug==k)?.Name));
            return (make!=null?make+" + ":"")+string.Join(" + ",labels);
        }

        string finishReason,lastHit,finishPower;
        static string LogActor(Session s,int seat) =>
            seat==0?"You":s.Decks[0]==s.Decks[1]?"Rival":Title(s.Decks[1]);
        void Record(Ev e,int before,Card[] back,Session source=null,List<LogLine> restored=null,string outcome=null,bool announce=true)
        {
            source??=match;
            var game=source.Game;
            bool live=restored==null;
            int p = e.P ?? before;
            string actor=LogActor(source,p);
            void AddLine(string line,string material=null) =>
                LogLine.Add(restored??history,live,source,before,e,actor,line,material);
            bool covered=(e.E is "destroy" or "soar") && live && e.Z is int slot && shown?[p].Field[slot]?.Hidden==true;
            var material=LogLine.Material(source,p,e,covered);
            if(material!=null)
            {
                AddLine(actor+"   /   Materials",material);
                return;
            }
            string text = null;
            string zone=e.Z is int z?"Zone "+(p==0?z+1:5-z):"All units";
            string unitName=e.Slug==null?null:Short(game.Facts(e.Slug)?.Name);
            switch(e.E)
            {
                case "style" when e.Kind=="sign" && e.Z is int saved:
                    var protectedCard=game.Side[p].Field[saved];
                    text="Shields Up protected "+(protectedCard==null?zone:Short(source.Name(protectedCard,p)));
                    break;
                case "stopped":
                    string spellName=Book.SpellOf(e.Kind,game.Side[p].Style)?.Name;
                    string block=LogActor(source,1-p)+" countered "+spellName;
                    string detail=e.Kind=="draw"?"No cards drawn.":"The effect was cancelled.";
                    text=block+"   /   "+detail;
                    if(live)
                    {
                        effect=(block,detail);
                        effectStart=Time.time;
                        effectUntil=effectStart+2.1f;
                    }
                    break;
                case "gale":
                    string lost=p==0?string.Join(", ",e.AtList.Where(i=>back[i]!=null).Select(i=>CardName(back[i],source.Decks[0]))):"";
                    if(string.IsNullOrEmpty(lost))lost=e.N==1?(e.Ground?"a field spell":"a back-row card"):e.N+" cards";
                    string removal=actor+" lost "+lost;
                    text=removal;
                    if(live && announce)QueueEffect("Sent to the graveyard",removal);
                    break;
                case "draw":
                    if(e.FromZone.HasValue)
                    {
                        text=p==0?Short(source.Name(e.Card))+" returned to your hand":actor+" returned a card to hand";
                        break;
                    }
                    text=p==0?"You drew "+Short(source.Name(e.Card)):actor+" drew a card";
                    if(e.Help)text+="   /   Comeback draw · Empty field against a monster, no life lead";
                    break;
                case "drop": text=actor+(e.Own?" discarded a card":" lost a card from hand");break;
                case "set": text=actor+" set a card   /   "+zone;break;
                case "boost": text=actor+"   /   "+zone+"   /   ATK "+(e.By>0?"+":"")+e.By;break;
                case "dock": text=actor+(game.Side[p].Style=="Candy"?" added a tier":" docked a machine")+"   /   "+unitName+"   /   "+zone;break;
                case "shed": text=actor+" spent "+unitName+"   /   "+zone;break;
                case "offer": text=actor+" offered "+unitName;break;
                case "hush": text=actor+"   /   Battle cancelled";break;
                case "aim": text=actor+" marked a target";break;
                case "tire": text=actor+"   /   "+zone+" cannot attack";break;
                case "bell": text=actor+"   /   The bell rang";break;
                case "coin": text=actor+"   /   "+(e.Heads?"Heads":"Tails");break;
                case "count": text=actor+"   /   "+(e.Out?"Clock reset to 0":"Clock at "+e.Now);break;
                case "position": text=actor+"   /   "+zone+"   /   "+(e.Hidden?"Face down":e.Pos=="atk"?"Attack position":"Defense position");break;
                case "destroy":
                    string reason=e.Why switch {
                        "return"=>e.Token?"Token left play":"returned", "tribute"=>"tributed", "fuse"=>"used as material",
                        "split"=>game.Side[p].Style=="Topology"?"untied":"split", _=>"destroyed"
                    };
                    text=actor+"   /   "+((e.Hidden || covered) && p==1?"Face-down monster":unitName)+"   /   "+reason;
                    break;
            }
            if (e.E=="wrap") text="Zone "+(p==0?e.Z+1:5-e.Z)+" blocked by a mummy.";
            if (e.E=="soar") text=LogLine.Flight(source,e,covered);
            if (e.E=="alight") text=unitName+" returned.";
            if (e.E=="turn") text="Turn " + game.Turn + "   /   " + actor;
            if (e.E=="life") text=actor+"  "+(e.By>0?"+":"")+e.By+" LP";
            if (e.E is "battle" or "feud")
            {
                string target=e.Foe==null?"directly":Short(game.Facts(e.Foe)?.Name);
                if(e.Flipped)
                {
                    AddLine("Revealed   /   "+RevealedStats(e,game));
                    // The compact label was already shown at the edge of the flip.
                }
                text=e.E=="feud"?EffectText.ForcedAttack(source,e,past:true):
                    unitName+" attacked "+target+(e.Pos=="def"?" in defense":"");
            }
            if(live && e.E=="battle")
            {
                lastHit=text;
                if(D.Winner.HasValue)
                {
                    bool struck=e.P==D.Winner;
                    string finisher=struck?e.Slug:e.Foe;
                    if(!string.IsNullOrEmpty(finisher))
                    {
                        decisive=new Card{Type="monster",Slug=finisher};
                        int? force=struck?e.Atk:e.Against;
                        finishPower=force.HasValue?force+(!struck && e.Pos=="def"?" DEF":" ATK"):null;
                    }
                }
            }
            if(live && e.E=="life" && e.Now<=0)
            {
                if(e.Src?.Kind!=null || e.Src?.Slug!=null)finishPower=null;
                if(e.Src?.Kind!=null)decisive=new Card{Type="spell",Kind=e.Src.Kind};
                else if(e.Src?.Slug!=null)decisive=new Card{Type="monster",Slug=e.Src.Slug};
                string by=e.Src?.Kind!=null ? Book.SpellOf(e.Src.Kind,D.Side[e.Src.P].Style)?.Name :
                    e.Src?.Slug!=null ? Short(D.Facts(e.Src.Slug)?.Name) : lastHit;
                finishReason=(by??actor)+"   ·   "+(outcome??Mathf.Abs(e.By??0)+" damage");
            }
            if(e.E=="win")
            {
                text=actor+" won";
                if(FriendEnd(e.Why) is string end)
                {
                    text+="   /   "+end;
                    if(live)
                    {
                        finishPower=null;
                        decisive=null;
                        finishReason=end;
                    }
                }
                if(e.Why=="deck")
                {
                    var ending=p==0?"Your rival ran out of cards.":"You ran out of cards.";
                    text+="   /   "+ending;
                    if(live)
                    {
                        finishPower=null;
                        decisive=null;
                        finishReason=ending;
                    }
                }
            }
            if (e.E=="summon" || e.E=="rise")
            {
                text=actor+(e.Hidden?" set a monster":"   /   "+(e.Fuse?Method(source.Decks[p])+"   ":"")+unitName);
                if(e.Token && !e.Hidden)text+=e.Pos=="atk"?"   /   Token in attack":"   /   Token in defense";
                if(LogLine.Arrival(game,e) is string origin)text+="   /   "+origin;
            }
            if (e.E=="spell" || e.E=="snare" || e.E=="effect")
            {
                var spell = e.Kind == null ? null : Book.SpellOf(e.Kind,game.Side[p].Style);
                var m=e.Slug==null?null:game.Facts(e.Slug);
                string report=spell==null?EffectText.Triggered(source,e):
                    EffectText.Spell(source,e,live?shown?[p].Field:game.Side[p].Field,actor);
                var body = report ?? spell?.Text ?? m?.Text;
                if (!string.IsNullOrEmpty(body))
                {
                    string title=actor+"   /   "+(spell?.Name ?? Short(m?.Name));
                    text=title+"   /   "+body;
                    // Keep the log readable after a reload. The animation can also name the paid cards.
                    if(outcome!=null)body=outcome;
                    if(live && (e.E=="spell" || e.E=="snare"))
                    {
                        // A new animation takes over the caption. The full sequence stays in the log.
                        var key=(game.Turn,p,e.Kind);
                        effect=(previousCast==key?title+"   ·   Again":title,body);
                        previousCast=key;
                        effectStart=Time.time;
                        effectUntil=Time.time+2.1f;
                    }
                    else if(live && announce)QueueEffect(title,body);
                }
            }
            if (!string.IsNullOrEmpty(text)) AddLine(text);
        }

        (int turn,int owner,string kind) previousCast;
        float revealUntil,effectStart;
        bool sideCaption;
        float anchoredAt=-1,cornerWidth;
        // Outcomes can outlive the casting animation and its placement flags.
        void QueueEffect(string title,string body) => effects.Enqueue(((title,body),sideCaption));
        string revealLine;

        string RevealedStats(Ev e,Duel game=null)
        {
            var target=Short((game??D).Facts(e.Foe)?.Name);
            return (e.P==0?"Your ":"Rival’s ")+e.Atk+" ATK   vs   "+target+"   "+e.Against+(e.Pos=="def"?" DEF":" ATK");
        }

        void RevealCaption(Ev e,string reason=null)
        {
            // Reveal and attack belong to the same instant. The victim may
            // already have left the field in the resolved game.
            if(shown!=null && e.P is int p && e.Z is int lane && e.Atk is int force)
                shown[p].Attack[lane]=force;
            revealLine=RevealedStats(e);
            if(!string.IsNullOrEmpty(reason))revealLine=reason+"\n"+revealLine;
            revealUntil=Time.time+2.35f;
            PlaceRevealValues(e);
        }

        // The left rail can be too narrow for a counter, even at minimum type
        // size. Let the title wrap and reserve its lines before placing the result.
        (float title,float height) SideNotice(string name,string body,float width)
        {
            float Lines(string value,Font font,int points)
            {
                label.font=font;
                label.fontSize=Pixels(points);
                label.wordWrap=true;
                return Mathf.Ceil(label.CalcHeight(new GUIContent(value),(width-26)*unit)/unit);
            }
            float title=Mathf.Clamp(Lines(name,bold,21)+4,31,80);
            return (title,Mathf.Clamp(title+Lines(body,normal,20)+21,94,244));
        }

        void ShowEffects()
        {
            if(Time.time<revealUntil)
            {
                float span=Mathf.Min(w-559,526);
                int split=revealLine.IndexOf('\n');
                var caption=new Rect((w-span)*.5f,53,span,split<0?42:64);
                Fill(caption,Deep,5);
                if(split<0)Text(Inset(caption,5),revealLine,21,Gold,single:true);
                else
                {
                    Text(new Rect(caption.x+6,caption.y+3,span-12,29),revealLine[..split],21,Gold,single:true);
                    Text(new Rect(caption.x+6,caption.y+32,span-12,29),revealLine[(split+1)..],21,White,single:true);
                }
                return;
            }
            if(Time.time<effectStart)return;
            bool atSide=sideCaption;
            if(Time.time>=effectUntil)
            {
                if(effects.Count==0) return;
                (effect,atSide)=effects.Dequeue();
                effectStart=Time.time;
                effectUntil=Time.time+(effects.Count>0?2.1f:3.5f);
            }
            // Leave both pile counts and the complete discard path visible.
            if(anchoredAt!=effectStart)
            {
                // A side-on attack moves the projected pile. Keep the words
                // on their original lines until this notice ends.
                anchoredAt=effectStart;
                cornerWidth=atSide?Mathf.Clamp(MapPosition(Board.Pile(1,false)).x-74,204,344):0;
            }
            if(cornerWidth>0)
            {
                float edge=cornerWidth;
                var (title,total)=SideNotice(effect.name,effect.text,edge);
                var corner=new Rect(12,playingRival?162:88,edge,total);
                PanelBox(corner,Gold);
                Text(new Rect(corner.x+12,corner.y+5,edge-24,title),effect.name,21,Gold,TextAnchor.MiddleLeft,fit:true);
                Text(new Rect(corner.x+12,corner.y+title+8,edge-24,total-title-15),effect.text,20,White,TextAnchor.UpperLeft,normal,fit:true);
                if(Tap(corner))effectUntil=0;
                return;
            }
            float width=Mathf.Min(w-558,750,w-2*(MapPosition(Board.Pile(1,false)).x+47));
            float height=TextWidth(effect.text,20,normal)<width-82?74:105;
            var box=new Rect((w-width)/2,50,width,height);
            PanelBox(box,Gold);
            Mark(box.x+26,box.center.y,27,Glyph.Magic,Gold);
            Text(new Rect(box.x+51,box.y+5,box.width-72,30),effect.name,21,Gold,TextAnchor.MiddleLeft,single:true);
            Text(new Rect(box.x+51,box.y+37,box.width-76,box.height-38),effect.text,20,White,TextAnchor.UpperLeft,normal,fit:true);
            if(Tap(box))effectUntil=0;
        }

        void LogPanel()
        {
            Fill(new Rect(0,0,w,h),Shade);
            float width=Mathf.Clamp(w*.71f,848,996),x=(w-width)/2;
            var box=new Rect(x,14,width,h-28);
            float button=Mathf.Clamp(ActionSize(),74,86);
            Fill(box,Tint(Opacity(Carbon,.85f),Porcelain),9);
            Mark(x+47,box.y+button*.5f,32,Glyph.Log,Gold);
            Headline(new Rect(x+76,box.y,318,button),"DUEL LOG",30,White,TextAnchor.MiddleLeft);
            if (Key(new Rect(box.xMax-176,box.y,152,button),"Back") || OutsidePopup(box))
            { log=false; return; }
            float top=box.y+button,available=box.height-2*button-6;
            int rows=Mathf.Max(1,(int)(available/76));
            float pitch=available/rows;
            // A resize keeps the previously topmost item on the visible page.
            scroll=Mathf.Clamp(scroll,0,Mathf.Max(0,history.Count-1))/rows*rows;
            for(int i=0;i<rows && i+scroll<history.Count;i++)
            {
                int at=i+scroll;
                var line=history[at];
                var r=new Rect(x+24,top+i*pitch,width-48,pitch);
                bool first=i==0 || history[at-1].Turn!=line.Turn;
                Color accent=line.Player==0?Gold:Ice;
                if(first)
                {
                    Fill(new Rect(r.x,r.y,r.width,2),Opacity(accent,.42f));
                    Headline(new Rect(r.x,r.center.y-32,119,36),"TURN "+line.Turn,21,accent);
                    Text(new Rect(r.x+4,r.center.y,111,31),LogActor(match,line.Player),20,White,single:true);
                }
                Fill(new Rect(r.x+119,r.y,3,r.height),Opacity(accent,.63f));
                if(i%2==0)Fill(new Rect(r.x+122,r.y+2,r.width-122,r.height-2),Opacity(Panel,.62f));
                Text(new Rect(r.x+141,r.y+4,r.width-153,r.height-6),line.Text,
                    23,line.Payment?Gold:White,TextAnchor.MiddleLeft,normal,fit:true);
            }
            if(history.Count==0)Text(new Rect(x,box.center.y-25,width,50),"Moves will appear here",24,Mist);
            if(history.Count<=rows)return;
            float y=box.yMax-button;
            Text(new Rect(x,y,width,button),(scroll/rows+1)+"   /   "+((history.Count+rows-1)/rows),22,Mist);
            if(scroll>0 && TableKey(new Rect(x+22,y,170,button),"Newer",Glyph.Left))scroll-=rows;
            if(scroll+rows<history.Count && TableKey(new Rect(box.xMax-192,y,170,button),"Older",Glyph.Right))scroll+=rows;
        }
    }
}
