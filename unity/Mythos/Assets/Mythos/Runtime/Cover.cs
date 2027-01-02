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
        bool lookingAtBox;
        float meetingUntil;
        Card decisive;

        static Color Line => Tint(new Color32(129,151,181,102),new Color32(30,47,74,70));
        static Color Night => Tint(new Color32(7,13,27,250),Porcelain);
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
            if(Papered(true,deck))return;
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

        bool Mode(Rect r,string label,Badge icon,bool main=false,string detail=null)
        {
            var hit=r;
            if(main)hit.xMin=0;
            bool hot=Hover(hit)||Pressed(hit);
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
            float heading=detail==null?r.height-3:r.height*.59f;
            Text(new Rect(left+t,r.y+2,r.width-t-(main?87:64),heading),label,
                main?label=="DUEL"?66:43:37,ink,TextAnchor.MiddleLeft,menuFont,single:true);
            if(detail!=null)
                Text(new Rect(left+t,r.y+heading,r.width-t-47,r.height-heading-4),detail,21,
                    main&&hot?Porcelain:MutedInk,TextAnchor.MiddleLeft,single:true);
            return Tap(hit);
        }

        static Matrix4x4 Tilt(Matrix4x4 basis,Vector3 pivot,float angle) =>
            basis*Matrix4x4.TRS(pivot,Quaternion.Euler(0,0,angle),Vector3.one)*Matrix4x4.Translate(-pivot);

        bool Opponent(Rect r)
        {
            bool hot=Hover(r)||Pressed(r);
            var face=new Rect(r.x+9,r.y+12,r.width-5,r.height-22);
            Symbol(face,Glyph.MenuCut,hot?White:Opacity(Porcelain,.90f));
            DeckBox(new Rect(r.x+13,r.center.y-61,93,122),theirs);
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

        // Resume can point to a different matchup or list than the active profile.
        // Read the headers once per visit without replaying a duel on the home screen.
        bool savedLabelsReady;
        string savedMatch,savedRun;
        void ReadSavedLabels(bool duel,bool story)
        {
            savedLabelsReady=true;
            savedMatch=savedRun=null;
            if(duel)
            {
                using var header=new System.IO.StringReader(PlayerPrefs.GetString(SaveKey));
                header.ReadLine();
                string player=header.ReadLine(), rival=header.ReadLine();
                if(decks.Contains(player) && decks.Contains(rival))
                    savedMatch=Title(player)+" vs "+Title(rival);
            }
            if(!story)return;
            Campaign run;
            try { run=JsonUtility.FromJson<Campaign>(PlayerPrefs.GetString(IslandKey)); }
            catch(ArgumentException) { return; }
            if(run==null || !decks.Contains(run.Player))return;
            string list="Starter";
            if(!string.IsNullOrEmpty(run.PlayerList))
            {
                // A slot can be edited after the run starts. Only name an exact, unique match.
                list="Custom";
                int found=0;
                for(int i=1;i<=SlotCount;i++)
                    if(SavedList(run.Player,i)==run.PlayerList)
                    {
                        if(found!=0){found=0;break;}
                        found=i;
                    }
                if(found!=0)list=SlotName(run.Player,found);
            }
            savedRun=Title(run.Player)+"  ·  "+list;
        }

        // A backdrop click can only dismiss. The press and release must both miss the panel.
        bool OutsidePopup(Rect box) =>
            Tap(new Rect(0,0,w,box.y)) || Tap(new Rect(0,box.yMax,w,h-box.yMax)) ||
            Tap(new Rect(0,box.y,box.x,box.height)) || Tap(new Rect(box.xMax,box.y,w-box.xMax,box.height));

        bool CancelKey(Rect face,string title,Glyph glyph)
        {
            Caption(ButtonFace(face,White,true),title,glyph,23,Ink);
            return Tap(Inset(face,-8));
        }

        void Cover(bool result)
        {
            if(result){ResultScreen();return;}
            Orbit();
            bool saved=PlayerPrefs.HasKey(SaveKey);
            bool onIsland=PlayerPrefs.HasKey(IslandKey);
            if(!savedLabelsReady)ReadSavedLabels(saved,onIsland);
            if(replaceDuel)
            {
                Fill(new Rect(0,0,w,h),Shade);
                float width=497,x=w/2-width/2;
                var box=new Rect(x,h*.5f-130,width,260);
                if(OutsidePopup(box)){replaceDuel=false;return;}
                PanelBox(box,Tone(mine));
                Text(new Rect(x+26,box.y+18,width-36,61),"Replace saved duel?",38,White,TextAnchor.MiddleLeft,caps,single:true);
                Text(new Rect(x+26,box.y+79,width-33,68),"Starting a new duel will end your unfinished match.",23,Mist,TextAnchor.MiddleLeft,normal,fit:true);
                float half=(box.width-60)/2;
                if(CancelKey(new Rect(x+24,box.y+164,half,68),"Keep save",Glyph.Back)){replaceDuel=false;return;}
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
            string islandMode=onIsland?"RESUME ISLAND":"ISLAND";
            if(Mode(new Rect(left,baseY,span,104),saved?"RESUME":"DUEL",Badge.Duel,true,savedMatch))
            {Sound("tap");StartGame(saved);return;}
            if(Mode(new Rect(left,baseY+110,span,pitch),"DECKS",Badge.Deck)){OpenDecks(Page.Player);return;}
            if(Mode(new Rect(left,baseY+110+pitch,span,pitch),islandMode,Badge.Chronicle,detail:savedRun)){Story();return;}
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
            lookingAtBox=false;
            page=next;
            lastFanOffset=glide=dragBy=0;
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
            lastFanOffset=Mathf.Repeat(lastFanOffset+delta+decks.Count*.5f,decks.Count)-decks.Count*.5f;
            glide=Mathf.Clamp(delta+FanOffset(),-4,4);
            released=Time.unscaledTime;
            dragBy=0;
            PreviewDeck(decks[(decks.IndexOf(focusDeck)+decks.Count+delta)%decks.Count]);
        }

        Card AceOf(string key) => new Card{Type="monster",Extra=true,Slug=DeckInfo(key).Text("ace")};

        int FanRadius => w>=1340?3:4;
        string warmingDeck;
        int fanImage;
        float fanAfter;

        // One embedded preview per quiet frame, starting with the backdrop and
        // centre box. The 3D scene still waits until the player opens the picker.
        void WarmDeckFan()
        {
            if(page is not (Page.Home or Page.Lessons) || preview || busy || replaceDuel || w<=0)
            {
                warmingDeck=null;
                return;
            }
            if(warmingDeck!=mine)
            {
                warmingDeck=mine;
                fanImage=0;
                fanAfter=Time.unscaledTime+.3f;
            }
            if(fanImage>2*FanRadius+1 || Time.unscaledTime<fanAfter || Time.unscaledDeltaTime>.035f ||
                art.Loading || board.Pieces.Active!=0 || Input.GetMouseButton(0) || Input.GetMouseButtonUp(0) ||
                Input.touchCount>0)return;
            int i=fanImage++;
            if(i==0){art.Get("lit_"+mine.ToLowerInvariant());return;}
            int offset=i%2==0?-(i/2):i/2;
            string deck=decks[(decks.IndexOf(mine)+offset+decks.Count)%decks.Count];
            art.Get("boxes/"+deck.ToLowerInvariant());
        }

        void DeckBox(Rect r,string deck)
        {
            if(Event.current.type==EventType.Repaint)
                GUI.DrawTexture(r,art.Get("boxes/"+deck.ToLowerInvariant()),ScaleMode.ScaleToFit);
        }

        // Only a deliberate second tap opens a pack at reading size. No deck is equipped here.
        void ReadBox()
        {
            var window=new Rect((w-953)*.5f,h*.5f-260,953,520);
            Fill(new Rect(0,0,w,h),Opacity(Night,.56f));
            var info=new Rect(window.x+424,window.y+14,529,492);
            Fill(info,Opacity(Night,.72f),11);
            DeckBox(new Rect(window.x,window.y,397,520),focusDeck);
            float x=info.x+33,y=info.y+18,span=info.width-66;
            var ace=AceOf(focusDeck);
            Crest(Square(x+35,y+44,72),focusDeck);
            Text(new Rect(x+88,y+4,span-131,31),Method(focusDeck).ToUpperInvariant(),20,Gold,TextAnchor.MiddleLeft);
            Text(new Rect(x+87,y+31,span-131,55),Title(focusDeck),42,White,TextAnchor.MiddleLeft,menuFont,single:true);
            if(Plain(new Rect(info.xMax-78,info.y+1,77,82),"",Glyph.Close) || OutsidePopup(window))
            {lookingAtBox=false;return;}
            Text(new Rect(x,y+95,span,78),DeckPlan(focusDeck),25,White,TextAnchor.UpperLeft,normal,fit:true);
            Fill(new Rect(x,y+181,span,3),Tone(focusDeck));
            Text(new Rect(x,y+197,span,46),CardName(ace,focusDeck),35,White,TextAnchor.MiddleLeft,caps,single:true);
            Stats(new Rect(x,y+245,span,32),ace,focusDeck,0);
            Text(new Rect(x,y+287,span,94),SummonGuide.Cost(focusDeck,ace),22,White,TextAnchor.UpperLeft,normal,fit:true);
            if(Plain(new Rect(x-17,y+380,132,83),"Prev box",Glyph.Left,20))ShiftDeck(-1);
            if(Plain(new Rect(x+span-115,y+380,132,83),"Next box",Glyph.Right,20))ShiftDeck(1);
            if(Key(new Rect(x+128,y+385,span-256,73),"Back",true,24,Glyph.Back))lookingAtBox=false;
        }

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
            if(lookingAtBox){ReadBox();return;}
            if(Plain(new Rect(12,2,147,88),"Back",Glyph.Back)){ClosePicker();return;}
            string heading=lesson?"Summon practice":browsing?"Collection":player?"My decks":"Choose rival";
            Text(new Rect(w*.27f,5,w*.46f,73),heading.ToUpperInvariant(),36,Lettering,TextAnchor.MiddleCenter,menuFont,single:true);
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
            Text(new Rect(x+92,y-2,width-76,35),Method(focusDeck).ToUpperInvariant()+"   /   "+SummonGuide.Action(focusDeck),19,Gold,TextAnchor.MiddleLeft,single:true);
            Text(new Rect(x+92,y+27,width-76,62),Title(focusDeck),45,Lettering,TextAnchor.MiddleLeft,menuFont,single:true);
            Text(new Rect(x,y+100,width+22,90),DeckPlan(focusDeck),23,White,TextAnchor.UpperLeft,normal,fit:true);
            if(Plain(new Rect(x-11,y+185,187,65),"View box",Glyph.Focus,22))
            {lookingAtBox=true;Sound("tap");return;}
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

        Vector2 dragStart;
        float dragBy,released,glide,pressedOffset,lastFanOffset;
        float FanOffset()=>dragBy+glide*(1-Motion.Ease(Time.unscaledTime-released,0,.23f));
        void DeckFan(string equipped)
        {
            int center=decks.IndexOf(focusDeck);
            int count=FanRadius;
            float step=Mathf.Min((w-216)/(2*count+1),count==3?166:137);
            float rowHeight=Mathf.Min(124,step*.94f)*1.46f+93;
            var row=new Rect(w*.5f-(count+.5f)*step,h-rowHeight,(count*2+1)*step,rowHeight);
            int next=0, id=GUIUtility.GetControlID(9711,FocusType.Passive);
            var e=Event.current;
            if(e.type==EventType.MouseDown && e.button==0 && GUIUtility.hotControl==0 && row.Contains(e.mousePosition))
            {
                GUIUtility.hotControl=id;
                // Catch the box that was actually visible when the finger touched down.
                // Hold the glide at that position until this press ends.
                dragStart=e.mousePosition;
                dragBy=pressedOffset=lastFanOffset;
                glide=0;
                e.Use();
            }
            else if(GUIUtility.hotControl==id)
            {
                var travel=e.mousePosition-dragStart;
                if(e.type==EventType.Ignore || Input.touchCount>1 ||
                    (Input.touchCount==1 && Input.GetTouch(0).phase==TouchPhase.Canceled) ||
                    (e.type==EventType.Repaint && Input.touchCount==0 && !Input.GetMouseButton(0) && !Input.GetMouseButtonUp(0)))
                {
                    glide=dragBy;
                    dragBy=0;
                    released=Time.unscaledTime;
                    GUIUtility.hotControl=0;
                }
                else if(e.type==EventType.MouseDrag)
                {
                    dragBy=pressedOffset+Mathf.Clamp(travel.x/step,-count,count);
                    e.Use();
                }
                else if(e.type==EventType.MouseUp && e.button==0)
                {
                    if(Mathf.Abs(travel.x)>.22f*step && Mathf.Abs(travel.x)>Mathf.Abs(travel.y))
                    {
                        dragBy=pressedOffset+Mathf.Clamp(travel.x/step,-count,count);
                        next=Mathf.RoundToInt(-dragBy);
                        if(next==Mathf.RoundToInt(-pressedOffset))next-=(int)Mathf.Sign(travel.x);
                    }
                    else if(travel.magnitude<=step*.26f && row.Contains(e.mousePosition))
                    {
                        int middle=Mathf.RoundToInt(-pressedOffset);
                        next=Mathf.Clamp(Mathf.RoundToInt((dragStart.x-w*.5f)/step-pressedOffset),middle-count,middle+count);
                        if(next==0 && Mathf.Abs(pressedOffset)<.1f)
                        {lookingAtBox=true;Sound("tap");}
                    }
                    if(next==0){glide=FanOffset();released=Time.unscaledTime;dragBy=0;}
                    GUIUtility.hotControl=0;
                    e.Use();
                }
            }
            else dragBy=0;
            if(e.type==EventType.ScrollWheel && GUIUtility.hotControl==0 && row.Contains(e.mousePosition))
            {
                next=(int)Mathf.Sign(e.delta.y+e.delta.x);
                e.Use();
            }
            float phase=FanOffset();
            if(e.type==EventType.Repaint)lastFanOffset=phase;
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
                GUI.matrix=Tilt(matrix,r.center,pos*.94f);
                bool usingDeck=name==equipped && page!=Page.PracticeDeck;
                if(i==0 && !usingDeck)
                    Fill(new Rect(x-step*.31f,h-65,step*.62f,4),Gold,2);
                DeckBox(Inset(r,-size*.044f),name);
                if(usingDeck)
                {
                    var at=new Vector2(r.xMax-7,r.yMax-13);
                    Fill(Square(at.x,at.y,36),Ink,18);
                    Mark(at.x,at.y,26,Glyph.Check,Gold);
                }
                GUI.matrix=matrix;
                if(usingDeck)
                {
                    var badge=new Rect(x-step*.414f,h-72,step*.828f,26);
                    Fill(badge,Ink,4);
                    Text(badge,page==Page.Browse?"OPEN":"IN USE",17,Gold,TextAnchor.MiddleCenter,menuFont,single:true);
                }
                Text(new Rect(x-step*.49f,h-50,step*.98f,36),Title(name),i==0?24:21,i==0?Gold:Lettering,single:true);
            }
            float line=h-140;
            if(Plain(Square(61,line,88),"",Glyph.Left))next=-1;
            if(Plain(Square(w-61,line,88),"",Glyph.Right))next=1;
            if(next!=0)ShiftDeck(next);
        }
        void ClosePicker()
        {
            if(lookingAtBox){lookingAtBox=false;return;}
            if(page==Page.PracticeDeck)page=Page.Lessons;
            else if(page==Page.Browse)page=Page.Album;
            else Home();
        }
    }
}
