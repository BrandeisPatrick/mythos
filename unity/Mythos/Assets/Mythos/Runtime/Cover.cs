using System;
using System.Linq;
using UnityEngine;
using Mythos.Rules;

namespace Mythos
{
    public sealed partial class MythosGame
    {
        static string DeckPlan(string deck) => Book.StyleOf(deck).Win ?? DeckInfo(deck).Text("say");
        string focusDeck;
        float meetingUntil;
        Card decisive;

        static readonly Color Line = new Color32(129,151,181,102);
        static readonly Color Night = new Color32(7,13,27,250);
        static Color Opacity(Color color,float alpha) => new Color(color.r,color.g,color.b,alpha);

        // The two masks darken the landscape where the words land. Controls stay flat.
        void Dusk(Rect rect,float opacity,bool up=false)
        {
            if(Event.current.type!=EventType.Repaint)return;
            var matrix=GUI.matrix;
            if(up)
            {
                GUI.matrix=matrix*Matrix4x4.TRS(new Vector3(rect.x,rect.yMax),Quaternion.Euler(0,0,-90),Vector3.one);
                rect=new Rect(0,0,rect.height,rect.width);
            }
            GUI.DrawTexture(rect,art.Get("LineOfDusk"),ScaleMode.StretchToFill,true,0,Opacity(Night,opacity),0,0);
            GUI.matrix=matrix;
        }

        void StageLight(string deck)
        {
            if(!board.LobbyVisible)Backdrop(deck,false,true);
            var matrix=GUI.matrix;
            GUI.matrix=matrix*Matrix4x4.TRS(new Vector3(w,0),Quaternion.Euler(0,0,90),Vector3.one);
            Dusk(new Rect(0,0,144,w),.82f);
            GUI.matrix=matrix;
            Dusk(new Rect(0,h*.43f,w,h*.57f),.98f,true);
            Dusk(new Rect(0,0,w*.405f,h),.85f);
            GUI.matrix=matrix*Matrix4x4.TRS(new Vector3(w,h),Quaternion.Euler(0,0,180),Vector3.one);
            Dusk(new Rect(0,0,w*.36f,h),.72f);GUI.matrix=matrix;
        }

        static readonly Color Brass = new Color32(234,190,123,255);
        // Rendered orthographic controls share one atlas. Letters and hit targets stay live.
        enum Badge { Duel, Deck, Chronicle, Learn, Gallery, Collection, Sound, Muted, Enemy }
        static readonly Color Slate = new Color32(30,47,74,255);
        static readonly Color MutedInk = new Color32(62,86,116,255);
        static readonly Color Porcelain = new Color32(255,252,244,255);
        static readonly Color Ochre = new Color32(185,126,46,255);
        Font menuFont;
        void BadgeArt(float x,float y,float size,Badge badge)
        {
            if(Event.current.type!=EventType.Repaint)return;
            int id=(int)badge;
            GUI.DrawTextureWithTexCoords(Square(x,y,size),art.Get("Insignia"),
                new Rect(id%3/3f,(2-id/3)/3f,1/3f,1/3f));
        }

        void Orbit()
        {
            var screen=new Rect(-area.x/unit,(area.yMax-Screen.height)/unit,Screen.width/unit,Screen.height/unit);
            float height=Mathf.Max(screen.height,screen.width/2.4f);
            float cx=screen.center.x+screen.width/6;
            GUI.DrawTexture(new Rect(cx-1.6f*height,screen.center.y-.5f*height,2.4f*height,height),art.Get("Pearl"));
            string slug=mine.ToLowerInvariant();
            var pose=art.Large("lobby/"+slug,this);
            float span=Mathf.Min(h*.802f,w*.578f);
            float center=Mathf.Max(h*.512f,span*.5f+92);
            var r=Square(cx,center,span);
            GUI.DrawTexture(r,pose,ScaleMode.ScaleToFit);
        }

        bool Utility(float x,string label,Badge tile,float width=104)
        {
            var r=new Rect(x-width/2,6,width,78);
            bool hover=Hover(r)||Pressed(r);
            if(hover)Fill(r,Opacity(Color.white,.67f),12);
            BadgeArt(x,35,49,tile);
            Text(new Rect(r.x,54,r.width,29),label,18,Slate,single:true);
            return Tap(r);
        }

        bool Mode(Rect r,string label,Badge icon,bool main=false)
        {
            bool hot=Hover(r)||Pressed(r);
            var tone=Tone(mine);
            var left=r.x;
            var ink=Slate;
            if(main)
            {
                var face=new Rect(left-108,r.y+2,r.width+108,r.height-4);
                var underlay=face;
                underlay.x+=12;
                Symbol(underlay,Glyph.Slash,tone);
                Symbol(face,Glyph.Slash,hot?Slate:Porcelain);
                if(hot)ink=Porcelain;
                Mark(r.xMax-58,r.center.y,31,Glyph.Go,hot?Brass:Slate);
            }
            else if(hot)
            {
                Symbol(new Rect(left-12,r.y+4,r.width+12,r.height-8),Glyph.Slash,Opacity(White,.94f));
                Mark(r.xMax-59,r.center.y,24,Glyph.Right,MutedInk);
            }
            float n=main?82:60;
            if(main&&hot) Fill(Square(left+38,r.center.y,n-7),White,40);
            BadgeArt(left+38,r.center.y,n,icon);
            float t=main?93:91;
            Text(new Rect(left+t,r.y+2,r.width-t-(main?87:64),r.height-3),label,
                main?label=="DUEL"?66:43:37,ink,TextAnchor.MiddleLeft,menuFont,single:true);
            return Tap(r);
        }

        static Matrix4x4 Tilt(Matrix4x4 basis,Vector3 pivot,float angle) =>
            basis*Matrix4x4.TRS(pivot,Quaternion.Euler(0,0,angle),Vector3.one)*Matrix4x4.Translate(-pivot);

        bool Opponent(Rect r)
        {
            bool hot=Hover(r)||Pressed(r);
            var face=new Rect(r.x+9,r.y+12,r.width-5,r.height-22);
            Symbol(face,Glyph.MenuCut,hot?White:Opacity(Porcelain,.90f));
            var matrix=GUI.matrix;
            var card=new Rect(r.x+19,r.center.y-57,75,109);
            GUI.matrix=Tilt(matrix,card.center,-9);
            PaintCard(card,AceOf(theirs),theirs);
            GUI.matrix=matrix;
            BadgeArt(r.x+132,r.y+38,30,Badge.Enemy);
            Text(new Rect(r.x+154,r.y+22,r.width-181,33),"CHANGE RIVAL",18,MutedInk,TextAnchor.MiddleLeft,menuFont,single:true);
            Text(new Rect(r.x+117,r.y+47,r.width-166,55),Title(theirs),32,Slate,TextAnchor.MiddleLeft,single:true);
            Mark(r.xMax-32,r.y+74,25,Glyph.Right,hot?Slate:MutedInk);
            return Tap(r);
        }

        bool Profile(Rect r)
        {
            bool hot=Hover(r)||Pressed(r);
            if(hot)Symbol(r,Glyph.Slash,Opacity(White,.83f));
            float x=r.x+41,y=r.center.y;
            Crest(Square(x,y,75),mine);
            string active=ActiveSlot(mine)>0?SlotName(mine,ActiveSlot(mine)):Method(mine);
            float left=r.x+93;
            Text(new Rect(left,r.y-4,r.width-103,28),"YOUR DECK",17,MutedInk,TextAnchor.MiddleLeft,menuFont,single:true);
            string title=Title(mine);
            float labelWidth=Mathf.Min(TextWidth(title,33,menuFont)+3,r.width-144);
            Text(new Rect(left,r.y+16,labelWidth,45),title,33,Slate,TextAnchor.MiddleLeft,menuFont,single:true);
            Mark(left+labelWidth+20,r.y+37,23,Glyph.Right,hot?Slate:MutedInk);
            Text(new Rect(left,r.y+54,r.width-107,31),active,20,MutedInk,TextAnchor.MiddleLeft,single:true);
            return Tap(r);
        }

        void Cover(bool result)
        {
            if(result){ResultScreen();return;}
            Orbit();
            bool saved=PlayerPrefs.HasKey(SaveKey);
            if(replaceDuel)
            {
                Fill(new Rect(0,0,w,h),Shade);
                float width=497,x=w/2-width/2;
                var box=new Rect(x,h*.5f-130,width,260);
                PanelBox(box,Tone(mine));
                Text(new Rect(x+26,box.y+18,width-36,61),"Replace saved duel?",38,White,TextAnchor.MiddleLeft,caps,single:true);
                Text(new Rect(x+26,box.y+79,width-33,68),"Starting a new duel will end your unfinished match.",23,Mist,TextAnchor.MiddleLeft,normal,fit:true);
                float half=(box.width-60)/2;
                if(Key(new Rect(x+24,box.y+164,half,68),"Keep save",true,23,Glyph.Back))replaceDuel=false;
                if(Key(new Rect(x+36+half,box.y+164,half,68),"New duel",false,23,Glyph.Duel))
                {replaceDuel=false;StartGame();}
                return;
            }

            float left=w*.037f, span=Mathf.Min(w*.321f,432);
            var profile=new Rect(left,22,span-20,87);
            if(Profile(profile)){OpenDecks(Page.Player);return;}
            if(Utility(w-257,"Collection",Badge.Collection,117)){OpenAlbum(mine);return;}
            if(Utility(w-146,"Gallery",Badge.Gallery,96)){OpenArtGallery();return;}
            if(Utility(w-55,muted?"Muted":"Sound",muted?Badge.Muted:Badge.Sound,81))
            {muted=!muted;PlayerPrefs.SetInt("quiet",muted?1:0);PlayerPrefs.Save();if(muted) Hush(); else Sound("tap");}
            float baseY=h*.5f-(saved?199:185);
            float pitch=76;
            string story=PlayerPrefs.HasKey(IslandKey)?"CONTINUE STORY":"STORY";
            if(Mode(new Rect(left,baseY,span,104),saved?"RESUME":"DUEL",Badge.Duel,true))
            {Sound("tap");StartGame(saved);return;}
            if(Mode(new Rect(left,baseY+110,span,pitch),"DECKS",Badge.Deck)){OpenDecks(Page.Player);return;}
            if(Mode(new Rect(left,baseY+110+pitch,span,pitch),story,Badge.Chronicle)){Story();return;}
            if(Mode(new Rect(left,baseY+110+pitch*2,span,pitch),"PRACTICE",Badge.Learn)){PracticeHub();return;}
            if(saved)
            {
                var newKey=new Rect(left+17,baseY+111+pitch*3,span-83,55);
                if(Hover(newKey)||Pressed(newKey))Fill(newKey,White,7);
                Mark(newKey.x+21,newKey.center.y,24,Glyph.Plus,Slate);
                Text(new Rect(newKey.x+73,newKey.y,newKey.width-73,newKey.height),"NEW DUEL",24,Slate,TextAnchor.MiddleLeft,menuFont,single:true);
                if(Tap(newKey)){replaceDuel=true;Sound("tap");return;}
            }
            if(Opponent(new Rect(left-9,h-141,span-42,119))){OpenDecks(Page.Rival);return;}
            Mark(w-185,h-39,39,Glyph.Brand,Ochre);
            Text(new Rect(w-158,h-66,153,54),"MYTHOS",30,Slate,TextAnchor.MiddleLeft,caps);
            if(!string.IsNullOrWhiteSpace(note) && (note.StartsWith("This save") || Time.unscaledTime<showUntil))
            {
                var toast=new Rect(w/2-227,99,454,54);
                Fill(toast,Night,8);Text(toast,note,20,Gold,TextAnchor.MiddleCenter,normal,fit:true);
            }
        }


        static void OpenArtGallery() => Application.OpenURL("https://brandeispatrick.github.io/mythos/art/");
        void PracticeHub(){ page=Page.Lessons;Sound("tap"); }

        void OpenDecks(Page next)
        {
            page=next;
            glide=dragBy=0;
            focusDeck=next==Page.Rival?theirs:next==Page.Browse?albumDeck:mine;
            focusSlot=ActiveSlot(focusDeck);
            Sound("tap");
        }

        void PreviewDeck(string key)
        {
            if(key==focusDeck)return;
            focusDeck=key;
            focusSlot=ActiveSlot(key);
            Sound("tap");
        }

        void ShiftDeck(int delta)
        {
            glide=Mathf.Clamp(delta+FanOffset(),-4,4);
            released=Time.unscaledTime;
            dragBy=0;
            PreviewDeck(decks[(decks.IndexOf(focusDeck)+decks.Count+delta)%decks.Count]);
        }

        Card AceOf(string key) => new Card{Type="monster",Extra=true,Slug=DeckInfo(key).Text("ace")};

        void ChooseDeck()
        {
            if(page==Page.PracticeDeck){StartGame(false,focusDeck);return;}
            if(page==Page.Browse){OpenAlbum(focusDeck);return;}
            if(page==Page.Player)
            {
                if(focusSlot!=0 && ReadDeck(focusDeck,focusSlot)==null)
                {BeginEdit(focusDeck,focusSlot);return;}
                Equip(focusDeck,focusSlot);
            }
            else {theirs=focusDeck;PlayerPrefs.SetString("rival",theirs);PlayerPrefs.Save();}
            Sound("tap");Home();
        }
        void Pick()
        {
            bool lesson=page==Page.PracticeDeck, player=page==Page.Player, browsing=page==Page.Browse;
            string equipped=page==Page.Rival?theirs:browsing?albumDeck:mine;
            StageLight(focusDeck);
            if(Plain(new Rect(19,9,133,74),"Back",Glyph.Back)){ClosePicker();return;}
            string heading=lesson?"Summon practice":browsing?"Collection":player?"My decks":"Choose rival";
            Text(new Rect(w*.27f,5,w*.46f,73),heading.ToUpperInvariant(),36,Porcelain,TextAnchor.MiddleCenter,menuFont,single:true);
            if(!lesson)
            {
                Crest(Square(w-265,44,53),equipped);
                if(player)
                {
                    Text(new Rect(w-226,9,209,36),"Using "+Title(equipped),24,White,TextAnchor.MiddleLeft,single:true);
                    Text(new Rect(w-226,43,209,31),SlotName(equipped,ActiveSlot(equipped)),21,Gold,TextAnchor.MiddleLeft,single:true);
                }
                else Text(new Rect(w-226,13,209,66),"Current "+Title(equipped),22,White,TextAnchor.MiddleLeft,single:true);
            }
            bool variants=player && NextSlot(focusDeck,focusSlot,false)!=focusSlot;
            string preview=variants?SlotName(focusDeck,focusSlot):Title(focusDeck);
            bool current=player && focusDeck==mine && focusSlot==ActiveSlot(mine);
            string action=lesson?"Practice":browsing?"View cards":current?"Done":player?"Use "+preview:"Choose rival";
            float y=h*.32f-56,width=w*.255f,x=w*.04f;
            Crest(Square(x+38,y+40,75),focusDeck);
            Text(new Rect(x+92,y-2,width-76,35),Method(focusDeck).ToUpperInvariant(),19,Gold,TextAnchor.MiddleLeft);
            Text(new Rect(x+92,y+27,width-76,62),Title(focusDeck),45,Porcelain,TextAnchor.MiddleLeft,menuFont,single:true);
            Text(new Rect(x,y+105,width+22,120),DeckPlan(focusDeck),23,White,TextAnchor.UpperLeft,normal,fit:true);
            float k=w-310, ky=h*.46f-56;
            var choose=new Rect(k,ky,265,73);
            bool hot=Hover(choose)||Pressed(choose);
            Symbol(new Rect(k+10,ky,choose.width,choose.height),Glyph.Slash,Tone(focusDeck));
            Symbol(choose,Glyph.Slash,hot?Slate:Porcelain);
            Caption(new Rect(k+2,ky,choose.width-21,choose.height),action,current?Glyph.Check:Glyph.Go,24,hot?Porcelain:Slate,menuFont);
            if(Tap(choose)){ChooseDeck();return;}
            if(player && Plain(new Rect(k,ky+80,254,66),"Edit cards",Glyph.Edit,24)){BeginEdit(focusDeck,focusSlot);return;}
            if(variants && Plain(new Rect(k,ky-66,254,58),preview,Glyph.Down,21))
                focusSlot=NextSlot(focusDeck,focusSlot,false);
            DeckFan(equipped);
        }

        float dragStart,dragBy,released,glide;
        float FanOffset()=>dragBy+glide*(1-Motion.Ease(Time.unscaledTime-released,0,.23f));
        void DeckFan(string equipped)
        {
            int center=decks.IndexOf(focusDeck);
            int count=w>=1340?3:4;
            float step=Mathf.Min((w-216)/(2*count+1),count==3?166:137);
            float rowHeight=Mathf.Min(124,step*.94f)*1.46f+93;
            var row=new Rect(w*.5f-(count+.5f)*step,h-rowHeight,(count*2+1)*step,rowHeight);
            int next=0, id=GUIUtility.GetControlID(9711,FocusType.Passive);
            var e=Event.current;
            if(e.type==EventType.MouseDown && e.button==0 && row.Contains(e.mousePosition))
            {
                GUIUtility.hotControl=id;
                dragStart=e.mousePosition.x;
                dragBy=0;
                e.Use();
            }
            else if(GUIUtility.hotControl==id)
            {
                if(e.type==EventType.MouseDrag)
                {
                    dragBy=Mathf.Clamp((e.mousePosition.x-dragStart)/step,-count,count);
                    e.Use();
                }
                else if(e.type==EventType.MouseUp)
                {
                    if(Mathf.Abs(dragBy)>.22f)
                        next=-(int)Mathf.Sign(dragBy)*Mathf.Max(1,Mathf.RoundToInt(Mathf.Abs(dragBy)));
                    else if(row.Contains(e.mousePosition))next=Mathf.RoundToInt((dragStart-w*.5f)/step);
                    if(next==0){glide=FanOffset();released=Time.unscaledTime;dragBy=0;}
                    GUIUtility.hotControl=0;
                    e.Use();
                }
            }
            else dragBy=0;
            if(e.type==EventType.ScrollWheel && row.Contains(e.mousePosition))
            {
                next=(int)Mathf.Sign(e.delta.y+e.delta.x);
                e.Use();
            }
            float phase=FanOffset();
            int around=Mathf.RoundToInt(-phase);
            for(int i=around-count;i<=around+count;i++)
            {
                float pos=i+phase;
                float scale=Mathf.Clamp01(1-Mathf.Abs(pos));
                string name=decks[(center+decks.Count+i)%decks.Count];
                float x=w*.5f+pos*step, size=Mathf.Min(107+17*scale,step*(.785f+scale*.155f));
                float height=size*1.458f;
                float y=h-height-76-13*scale-Mathf.Abs(pos)*.58f;
                var r=new Rect(x-size/2,y,size,height);
                var matrix=GUI.matrix;
                GUI.matrix=Tilt(matrix,r.center,pos*1.68f);
                PaintCard(r,AceOf(name),name,i==0);
                if(name==equipped && page!=Page.PracticeDeck)
                {
                    var at=new Vector2(r.xMax-7,r.yMax-13);
                    Fill(Square(at.x,at.y,36),Ink,18);
                    Mark(at.x,at.y,26,Glyph.Check,Gold);
                }
                GUI.matrix=matrix;
                Text(new Rect(x-step*.49f,h-50,step*.98f,36),Title(name),i==0?24:21,i==0?Gold:Porcelain,single:true);
            }
            float line=h-140;
            if(Plain(Square(61,line,78),"",Glyph.Left))next=-1;
            if(Plain(Square(w-61,line,78),"",Glyph.Right))next=1;
            if(next!=0)ShiftDeck(next);
        }
        void ClosePicker()
        {
            if(page==Page.PracticeDeck)page=Page.Lessons;
            else if(page==Page.Browse)page=Page.Album;
            else Home();
        }
    }
}
