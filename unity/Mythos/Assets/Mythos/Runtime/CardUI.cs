using System;
using System.Linq;
using System.Collections.Generic;
using Mythos.Rules;
using UnityEngine;

namespace Mythos
{
    public sealed partial class MythosGame
    {
        static readonly Color Ice = new Color32(118,218,255,255);
        static readonly Color Deep = new Color32(10,16,30,246);
        static readonly Color Muted = new Color32(155,178,208,255);
        static Color GradeColor(string grade) => grade switch {
            "Common"=>new Color32(222,186,153,255), "Rare"=>Ice,
            "Super Rare"=>new Color32(198,160,255,255), _=>Gold
        };
        static Monster Info(Card c) => Book.Monsters.Find(m => !m.Old && m.Slug == c.Slug);
        static Spell Spell(Card c,string deck) => Book.SpellOf(c.Kind,Book.StyleOf(deck)?.Key ?? deck);
        static string CardName(Card c,string deck) => c.Slug == null ? Spell(c,deck)?.Name ?? c.Kind : Short(Info(c).Name);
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
        void PaintCard(Rect rect, Card card, string deck, bool chosen=false, bool ready=false)
        {
            var texture = art.Face(card,deck,rect.width>=170 ? this : null);
            var key = Art.Key(card,deck);
            float u = rect.width/100;
            float radius=card.Slug==null ? 13*u : 5*u;
            Fill(Inset(rect,chosen ? -5 : -2),chosen ? White : ready ? Ice : Ink,radius+2);
            Fill(rect,Ink,radius);
            GUI.DrawTexture(Inset(rect,2.7f*u),texture,ScaleMode.ScaleAndCrop,true,0,Color.white,0,radius);
            GUI.DrawTexture(rect,art.Frame(card));
            var over = Book.Data.Map("over").List(key);
            if (over != null)
            {
                float N(int i) => (float)(double)over[i]*u;
                GUI.DrawTexture(new Rect(rect.x+N(0),rect.y+N(1),N(2),N(3)),art.Get("over/"+key));
            }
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
            Text(r,"ATK  "+atk+"     DEF  "+def+"     LV  "+m.Level,22,Gold,TextAnchor.MiddleLeft,single:true);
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

        void Album()
        {
            Backdrop(mine);
            if (Key(new Rect(23,21,104,52),"Back")) { if (albumCard != null) albumCard=null; else Home(); return; }
            Crest(new Rect(w*.5f-167,15,61,61),mine);
            Text(new Rect(w*.5f-98,12,330,62),Title(mine)+"   /   "+Method(mine),25,White,TextAnchor.MiddleLeft);
            var units = Book.Monsters.FindAll(m=>!m.Old && m.Deck==mine && m.Role!="token");
            var cards = units.Select(m=>new Card { Slug=m.Slug, Extra=m.Extra }).ToList();
            cards.AddRange(Deck.Build(units,mine).Where(c=>c.Kind!=null).GroupBy(c=>c.Kind).Select(g=>g.First()));
            if (albumCard != null)
            {
                int index = cards.FindIndex(c=>c.Kind==albumCard.Kind && c.Slug==albumCard.Slug);
                float size = Mathf.Min(h*.67f/1.46f, w*.36f);
                PaintCard(new Rect(w*.29f-size/2,(h-size*1.46f)/2,size,size*1.46f),albumCard,mine);
                var details = new Rect(w*.49f,h*.21f,w*.43f,299);
                Detail(details,albumCard,mine,0);
                Text(new Rect(details.x,details.yMax,details.width,90),DeckInfo(mine).Text("story"),22,Mist,TextAnchor.UpperLeft,normal,fit:true);
                if (Key(new Rect(28,h-81,142,54),"Previous")) albumCard=cards[(index+cards.Count-1)%cards.Count];
                if (Key(new Rect(w-170,h-81,142,54),"Next")) albumCard=cards[(index+1)%cards.Count];
                Text(new Rect(w*.3f,h-81,w*.4f,54),(index+1)+" / "+cards.Count,22,White);
                return;
            }
            Text(new Rect(38,81,w-76,61),DeckInfo(mine).Text("story"),22,Mist,TextAnchor.MiddleCenter,normal);
            int cols=8, rows=2;
            float dx=(w-48)/cols,dy=(h-218)/rows,cw=Mathf.Min(dx*.85f,dy*.565f);
            for (int n=0; n<cols*rows && first+n<cards.Count;n++)
            {
                var r = new Rect(24+dx*(n%cols+.5f)-cw*.5f,155+dy*(n/cols),cw,cw*1.46f);
                PaintCard(r,cards[first+n],mine);
                if (Tap(r)) albumCard=cards[first+n];
            }
            if (cards.Count>cols*rows && Key(new Rect(w*.4f,h-68,w*.20f,46),first==0?"More":"Previous")) first=first==0?cols*rows:0;
        }

        string finishReason,lastHit;
        void Record(Ev e,int before,Card[] back)
        {
            int p = e.P ?? before;
            string actor = p == 0 ? "You" : Title(theirs);
            string text = null;
            string zone=e.Z is int z?"Zone "+(p==0?z+1:5-z):"All units";
            string unitName=e.Slug==null?null:Short(D.Facts(e.Slug)?.Name);
            switch(e.E)
            {
                case "stopped":
                    string spellName=Book.SpellOf(e.Kind,D.Side[p].Style)?.Name;
                    string block=(p==0?Title(theirs):"You")+" countered "+spellName;
                    string detail=e.Kind=="draw"?"No cards drawn.":"The effect was cancelled.";
                    text=block+"   /   "+detail;
                    effects.Enqueue((block,detail));
                    break;
                case "gale":
                    string lost=p==0?string.Join(", ",e.AtList.Where(i=>back[i]!=null).Select(i=>CardName(back[i],mine))):"";
                    if(string.IsNullOrEmpty(lost))lost=e.N==1?(e.Ground?"a field spell":"a back-row card"):e.N+" cards";
                    string removal=actor+" lost "+lost;
                    text=removal;
                    effects.Enqueue(("Sent to the graveyard",removal));
                    break;
                case "draw":
                    text=p==0?"You drew "+Short(match.Name(e.Card)):actor+" drew a card";
                    if(e.Help)text+="   /   Comeback draw";
                    break;
                case "drop": text=actor+(e.Own?" discarded a card":" lost a card from hand");break;
                case "set": text=actor+" set a card   /   "+zone;break;
                case "boost": text=actor+"   /   "+zone+"   /   ATK "+(e.By>0?"+":"")+e.By;break;
                case "dock": text=actor+(D.Side[p].Style=="Candy"?" added a tier":" docked a machine")+"   /   "+unitName+"   /   "+zone;break;
                case "shed": text=actor+" spent "+unitName+"   /   "+zone;break;
                case "offer": text=actor+" offered "+unitName;break;
                case "hush": text=actor+"   /   Battle cancelled";break;
                case "aim": text=actor+" marked a target";break;
                case "tire": text=actor+"   /   "+zone+" cannot attack";break;
                case "bell": text=actor+"   /   The bell rang";break;
                case "coin": text=actor+"   /   "+(e.Heads?"Heads":"Tails");break;
                case "count": text=actor+"   /   Clock at "+(e.Now==0?12:e.Now);break;
                case "position": text=actor+"   /   "+zone+"   /   "+(e.Hidden?"Face down":e.Pos=="atk"?"Attack position":"Defense position");break;
                case "destroy":
                    string reason=e.Why switch {
                        "return"=>"returned", "tribute"=>"tributed", "fuse"=>"used as material",
                        "split"=>"split", _=>"destroyed"
                    };
                    text=(e.Hidden && p==1?"Face-down monster":unitName)+"   /   "+reason;
                    break;
            }
            if (e.E=="wrap") text="Zone "+(p==0?e.Z+1:5-e.Z)+" blocked by a mummy.";
            if (e.E=="soar") text=Short(D.Facts(e.Slug)?.Name)+" took flight.";
            if (e.E=="alight") text=Short(D.Facts(e.Slug)?.Name)+" returned.";
            if (e.E=="turn") text="Turn " + D.Turn + "   /   " + actor;
            if (e.E=="life") text=actor+"  "+(e.By>0?"+":"")+e.By+" LP";
            if (e.E=="battle")
            {
                string target=e.Direct?"directly":Short(D.Facts(e.Foe)?.Name);
                if(e.Flipped)
                {
                    string values="ATK "+e.Atk+"   vs   "+(e.Pos=="def"?"DEF ":"ATK ")+e.Against;
                    history.Insert(0,target+" revealed   /   "+values);
                    effects.Enqueue((target+" revealed",values));
                }
                text=unitName+" attacked "+target;
            }
            if(e.E=="battle") lastHit=text;
            if(e.E=="life" && e.Now<=0)
            {
                string by=e.Src?.Kind!=null ? Book.SpellOf(e.Src.Kind,D.Side[e.Src.P].Style)?.Name :
                    e.Src?.Slug!=null ? Short(D.Facts(e.Src.Slug)?.Name) : lastHit;
                finishReason=(by??actor)+"   ·   "+Mathf.Abs(e.By??0)+" damage";
            }
            if(e.E=="win" && e.Why=="deck") finishReason=D.Winner==0?"Your rival ran out of cards.":"You ran out of cards.";
            if (e.E=="summon" || e.E=="rise")
                text=actor+(e.Hidden?" set a monster":"   /   "+(e.Fuse?Method(match.Decks[p])+"   ":"")+Short(D.Facts(e.Slug)?.Name));
            if (e.E=="spell" || e.E=="snare" || e.E=="effect")
            {
                var spell = e.Kind == null ? null : Book.SpellOf(e.Kind,D.Side[p].Style);
                var m=e.Slug==null?null:D.Facts(e.Slug);
                var body = spell?.Text ?? m?.Text;
                if (!string.IsNullOrEmpty(body))
                {
                    string title=actor+"   /   "+(spell?.Name ?? Short(m?.Name));
                    text=title+"   /   "+body;
                    if(e.Kind!="deny")effects.Enqueue((title,body));
                }
            }
            if (!string.IsNullOrEmpty(text)) history.Insert(0,text);
        }

        void ShowEffects()
        {
            if(Time.time>=effectUntil)
            {
                if(effects.Count==0) return;
                effect=effects.Dequeue();
                effectUntil=Time.time+(effects.Count>0?2.1f:3.5f);
            }
            float width=Mathf.Min(w-558,750);
            var box=new Rect((w-width)/2,6,width,110);
            Symbol(box,Glyph.MenuCut,Deep);
            Mark(box.x+26,box.center.y,27,Glyph.Magic,Gold);
            Text(new Rect(box.x+51,box.y+5,box.width-72,30),effect.name,21,Gold,TextAnchor.MiddleLeft,single:true);
            Text(new Rect(box.x+51,box.y+37,box.width-76,67),effect.text,20,White,TextAnchor.UpperLeft,normal,fit:true);
        }

        void LogPanel()
        {
            Fill(new Rect(0,0,w,h),Shade);
            float width=Mathf.Min(700,w-44),x=(w-width)/2;
            Fill(new Rect(x,26,width,h-52),Deep,9);
            Text(new Rect(x+25,44,340,55),"Duel log",34,White,TextAnchor.MiddleLeft,display);
            if (Key(new Rect(x+width-139,41,112,55),"Back")) { log=false; return; }
            int rows=(int)((h-232)/88);
            for(int i=0;i<rows && i+scroll<history.Count;i++)
            {
                var r=new Rect(x+24,114+i*88,width-48,85);
                if (i%2==0) Fill(r,Panel,4);
                Text(Inset(r,6),history[i+scroll],19,White,TextAnchor.MiddleLeft,normal,fit:true);
            }
            if (history.Count==0) Text(new Rect(x,155,width,48),"Waiting for the first move",22,Mist);
            if (scroll>0 && Key(new Rect(x+24,h-101,155,53),"Newer")) scroll-=rows;
            if (scroll+rows<history.Count && Key(new Rect(x+width-179,h-101,155,53),"Older")) scroll+=rows;
        }
    }
}
