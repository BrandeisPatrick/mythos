using System;
using System.Linq;
using Mythos.Rules;
using UnityEngine;

namespace Mythos
{
    public sealed partial class MythosGame
    {
        static readonly Color Ink = new Color32(15, 20, 34, 255);
        static readonly Color Panel = new Color32(32, 44, 66, 255);
        static readonly Color Mist = new Color32(197, 210, 232, 255);
        static readonly Color Gold = new Color32(255, 214, 139, 255);
        static readonly Color White = new Color32(249, 246, 238, 255);
        static readonly Color Shade = new Color(0.015f,.024f,.06f,.67f);
        float w, h, unit;
        Rect area;
        const int DeckColumns=4, DeckRows=3, DeckPageSize=DeckColumns*DeckRows;
        int deckPage;
        bool replaceDuel;
        GUIStyle label;
        void OnGUI()
        {
#if DEVELOPMENT_BUILD || UNITY_EDITOR
            if (scanning) return;
#endif
            if (!board || decks == null) return;
            area = Screen.safeArea;
            if (area.width <= 0 || area.height <= 0) return;
            unit = Mathf.Min(area.width / 1170, area.height / 680);
            w = area.width/unit; h = area.height/unit;
            var matrix = GUI.matrix;
            GUI.matrix = Matrix4x4.TRS(new Vector3(area.x,Screen.height-area.yMax,0),Quaternion.identity,Vector3.one * unit);
            label ??= new GUIStyle(GUI.skin.label) { padding = new RectOffset(), richText = false, wordWrap = true };
            if (Screen.height > Screen.width)
            {
                Fill(new Rect(0,0,w,h),Ink);
                Text(new Rect(0,h/2-125,w,115),"Mythos",93,White,TextAnchor.MiddleCenter,display);
                Text(new Rect(0,h/2,w,90),Application.isMobilePlatform ? "Turn your device sideways to play" : "Use a landscape window to play",43,Mist);
                GUI.matrix=matrix;
                return;
            }
            switch (page)
            {
                case Page.Home: Cover(false); break;
                case Page.Player: case Page.Rival: case Page.PracticeDeck: Pick(); break;
                case Page.Duel: Table(); break;
                case Page.Album: Album(); break;
                case Page.Island: IslandHud(); break;
                case Page.Lessons: Lessons(); break;
                case Page.Result: Cover(true); break;
            }
            GUI.matrix = matrix;
        }

        static void Fill(Rect r, Color c, float radius = 0) =>
            GUI.DrawTexture(r, Texture2D.whiteTexture, ScaleMode.StretchToFill, true, 0, c, 0, radius);

        // Lay out in game units, then rasterize the letters once at the actual display resolution.
        int Pixels(float size) => Mathf.Max(1,Mathf.RoundToInt(size*unit));
        float TextWidth(string text, float size, Font font)
        {
            label.font=font?font:bold;
            label.fontSize=Pixels(size);
            return label.CalcSize(new GUIContent(text)).x/unit;
        }

        void Text(Rect rect, string text, float size, Color color, TextAnchor align = TextAnchor.MiddleCenter, Font font = null, bool fit = false, bool single = false)
        {
            if (string.IsNullOrEmpty(text) || Event.current.type!=EventType.Repaint) return;
            var r = new Rect(Mathf.Round(area.x+rect.x*unit),Mathf.Round(Screen.height-area.yMax+rect.y*unit),
                Mathf.Round(rect.width*unit),Mathf.Round(rect.height*unit));
            label.normal.textColor = color;
            label.alignment = align;
            var content = new GUIContent(text);
            Typeset(r,content,size,font,fit,single);
            var matrix=GUI.matrix;
            GUI.matrix=Matrix4x4.identity;
            GUI.Label(r,content,label);
            GUI.matrix=matrix;
        }

        void Typeset(Rect r, GUIContent content, float size, Font font, bool fit, bool single)
        {
            label.font = font ? font : bold;
            label.fontSize = Pixels(size);
            if(single)
            {
                float width=label.CalcSize(content).x;
                if(width>r.width)label.fontSize=Mathf.Max(Pixels(15),Mathf.FloorToInt(label.fontSize*r.width/width));
            }
            if (fit || single)
            {
                int minimum=Pixels(15);
                while (label.fontSize>minimum && (label.CalcHeight(content,r.width)>r.height ||
                    single && label.CalcSize(content).x>r.width)) label.fontSize--;
            }
        }

        static Color Hex(string html) => ColorUtility.TryParseHtmlString(html, out var c) ? c : White;
        static Color Tone(string deck) => Hex(DeckInfo(deck).Text("color"));
        static Color Contrast(string deck) => Hex(DeckInfo(deck).Text("contrast"));
        static string Method(string deck) => DeckInfo(deck).Text("summon");
        void Crest(Rect rect,string deck) => GUI.DrawTexture(rect,art.Get("crest_" + deck.ToLowerInvariant()),ScaleMode.ScaleToFit);
        void Backdrop(string deck,bool mutedArt=true)
        {
            var key="lit_"+deck.ToLowerInvariant();
            var screen=new Rect(-area.x/unit,(area.yMax-Screen.height)/unit,Screen.width/unit,Screen.height/unit);
            GUI.DrawTexture(screen,art.Large(key,this),ScaleMode.ScaleAndCrop);
            if(mutedArt) Fill(screen,new Color(.022f,.036f,.079f,.73f));
        }

        void Cover(bool result)
        {
            string deck = result && D.Winner == 1 ? theirs : mine;
            string file = deck.ToLowerInvariant();
            Backdrop(deck,false);
            float x = w*.045f, width = Mathf.Min(560, w*.425f);
            float bottom=h-36;
            float y=bottom-372;
            var ace = art.Large("ace_" + file,this);
            float scale = Mathf.Min(w * .55f / ace.width, h*.93f / ace.height);
            float aw = ace.width * scale, ah = ace.height * scale;
            GUI.DrawTexture(new Rect(w*.716f-aw/2,h*.98f-ah,aw,ah),ace);
            var left = TextAnchor.MiddleLeft;
            Wordmark(x,54);
            if(result && log) { LogPanel(); return; }
            if(replaceDuel)
            {
                var box=new Rect(x,h*.5f-125,width,250);
                PanelBox(box,Tone(mine));
                Text(new Rect(x+26,box.y+18,width-48,61),"Replace saved duel?",39,White,left,caps,single:true);
                Text(new Rect(x+26,box.y+81,width-52,63),"Starting a new duel will end your unfinished match.",23,Mist,left,normal,fit:true);
                float half=(width-60)/2;
                if(Key(new Rect(x+24,box.y+164,half,62),"Keep save",true,23,Glyph.Back))replaceDuel=false;
                if(Key(new Rect(x+36+half,box.y+164,half,62),"New duel",false,23,Glyph.Duel))
                { replaceDuel=false; StartGame(); }
                return;
            }
            if (Key(new Rect(w-101,22,68,62),"",false,22,muted?Glyph.Muted:Glyph.Sound))
            {
                muted = !muted;
                PlayerPrefs.SetInt("quiet", muted ? 1 : 0);
                Sound("tap");
            }
            if (result)
            {
                if (Key(new Rect(x+258,23,165,62),"Duel log",false,23))
                { log=true;scroll=0;return; }
                bool won=guided||D.Winner==0;
                var theme=won?Gold:Mist;
                Mark(x+18,y-26,35,won?Glyph.Trophy:Glyph.Duel,theme);
                Text(new Rect(x+47,y-50,width-47,48),Title(mine)+"   VS   "+Title(theirs)+"      /      TURN "+D.Turn,21,theme,left);
                Text(new Rect(x,y-7,width+40,105),guided?"Lesson clear":won?"Victory":"Defeat",guided?71:90,White,left,caps);
                Text(new Rect(x,y+99,width,68),finishReason,25,White,TextAnchor.UpperLeft,normal,fit:true);
                if (campaign != null)
                {
                    Text(new Rect(x,y+164,width,55),IslandOutcome(),22,White,left);
                    if (Primary(new Rect(x,y+250,width,82),campaign.Over ? "Home" : "Return to island",mine))
                    {
                        if (campaign.Over) Home(); else EnterIsland();
                    }
                }
                else
                {
                    if (Primary(new Rect(x,y+190,width,80),Practicing?"Try again":"Rematch",mine)) { StartGame(false,Practicing?mine:null); return; }
                    if (Key(new Rect(x,y+282,width,64),"Home")) Home();
                }
                return;
            }
            if (Key(new Rect(x+257,23,205,62), PlayerPrefs.HasKey(IslandKey) ? "Resume story" : "Story mode",false,23))
            { Story(); return; }
            if (Key(new Rect(x+474,23,247,62),"Summon practice",false,23))
            { page=Page.Lessons; return; }
            bool saved = PlayerPrefs.HasKey(SaveKey);
            if (saved && Key(new Rect(x,y-79,width,60),"Resume duel",true,25)) { StartGame(true); return; }
            string method=Method(mine).ToUpperInvariant();
            Fill(new Rect(x,y+16,37,3),Gold,1);
            Mark(x+47,y+17,17,Glyph.Gem,Gold);
            Text(new Rect(x+68,y-3,210,40),method,20,Gold,left);
            Crest(new Rect(x,y+57,83,83),mine);
            string title=Title(mine);
            Text(new Rect(x+101,y+36,width-241,114),title,73,White,left,caps,single:true);
            if (Key(new Rect(x+width-126,y+62,57,59),"",false,23,Glyph.Left) ||
                Key(new Rect(x+width-58,y+62,57,59),"",false,23,Glyph.Right))
            {
                int step=Event.current.mousePosition.x<x+width-60?-1:1;
                mine=decks[(decks.IndexOf(mine)+step+decks.Count)%decks.Count];
                PlayerPrefs.SetString("deck",mine);
                art.Clear();
                Sound("tap");
                return;
            }
            Text(new Rect(x,y+142,width+12,45),DeckInfo(mine).Text("say"),27,White,left,normal,single:true);
            var duelKey=new Rect(x,y+201,width,92);
            var ink=Contrast(mine);
            var face=ButtonFace(duelKey,Tone(mine),true,true);
            Mark(face.x+51,face.center.y,49,Glyph.Duel,ink);
            Text(new Rect(face.x+92,face.y,width-310,face.height),saved?"New duel":"Duel",saved?36:47,ink,left,caps,single:true);
            Text(new Rect(face.xMax-211,face.y,128,face.height),"vs  "+Title(theirs),23,ink,TextAnchor.MiddleRight,normal,single:true);
            Crest(new Rect(face.xMax-77,face.y+15,61,61),theirs);
            if(Tap(duelKey))
            {
                Sound("tap");
                if(saved)replaceDuel=true;else StartGame();
                return;
            }
            float col=(width+9)/4;
            for(int i=0;i<4;i++)
            {
                var key=new Rect(x+i*col,y+306,col-9,66);
                if(!Key(key,i==0?"Cards":i==1?"Decks":i==2?"Rivals":"Friends",false,22)) continue;
                if (i==0) { page=Page.Album; albumCard=null; first=0; }
                if (i==1) OpenDecks(Page.Player);
                if (i==2) OpenDecks(Page.Rival);
                if (i==3) Application.OpenURL("https://brandeispatrick.github.io/mythos/?friends");
                return;
            }
            if (note != null && note.StartsWith("This save")) Text(new Rect(x,y-127,width,56),note,18,White);
        }

        void Lessons()
        {
            Backdrop(mine);
            if(Key(new Rect(26,25,119,57),"Back")) { Home(); return; }
            if(Key(new Rect(157,25,166,57),"First duel",true,22,Glyph.Play))
            { guided=true; StartGame(false,"Dragon"); return; }
            Text(new Rect(325,13,w-650,69),"Summon practice",47,White,TextAnchor.MiddleCenter,caps,fit:true);
            if (Key(new Rect(w-212,25,186,57),"All 23 decks",false,22))
            { OpenDecks(Page.PracticeDeck); return; }
            Text(new Rect(155,81,w-310,42),"Choose a ready hand. Practice keeps your saved duel intact.",22,Mist,TextAnchor.MiddleCenter,normal);
            float pitch=Mathf.Min(322,(w-56)/4);
            float height=Mathf.Min(h-178,592);
            for(int i=0;i<4;i++)
            {
                string deck=Practice.Examples[i];
                string file=deck.ToLowerInvariant();
                var r=new Rect(w*.5f+(i-2)*pitch+7,143,pitch-14,height);
                Fill(r,Hover(r)?Edge:Panel,8);
                GUI.DrawTexture(new Rect(r.x,r.y,r.width,height-189),art.Get("lit_"+file),ScaleMode.ScaleAndCrop);
                GUI.DrawTexture(new Rect(r.x+4,r.y+17,r.width-8,height-214),art.Get("ace_"+file),ScaleMode.ScaleToFit);
                Crest(new Rect(r.x+12,r.y+13,62,62),deck);
                Fill(new Rect(r.x,r.yMax-194,r.width,5),Tone(deck));
                Text(new Rect(r.x,r.yMax-182,r.width,52),Title(deck),35,White,TextAnchor.MiddleCenter,caps);
                string how=i==0?"Choose a rider and dragon to fuse.":i==1?"Add Levels 3 and 4 to reach 7.":i==2?"Stack two monsters under your ace.":"Offer two monsters to wake the ship.";
                Text(new Rect(r.x+12,r.yMax-134,r.width-24,57),how,20,Mist,TextAnchor.MiddleCenter,normal);
                var key=new Rect(r.x+12,r.yMax-72,r.width-24,60);
                ButtonFace(key,Tone(deck),true,true);
                Caption(key,Method(deck),Glyph.Summon,25,Contrast(deck));
                if(Tap(r)){ StartGame(false,deck);return; }
            }
        }

        void OpenDecks(Page next)
        {
            page = next;
            deckPage = decks.IndexOf(next == Page.Rival ? theirs : mine) / DeckPageSize;
            art.Clear();
        }

        void Pick()
        {
            bool player = page != Page.Rival, lesson = page==Page.PracticeDeck;
            Backdrop(player?mine:theirs);
            if (Key(new Rect(24,24,114,56),"Back")) { if (lesson) page=Page.Lessons; else Home(); return; }
            Text(new Rect(145,19,w-290,65),lesson ? "Practice a summon" : player ? "Your deck" : "Choose a rival",47,White,TextAnchor.MiddleCenter,caps);
            float span=Mathf.Min(1436,w-48);
            float width=span/DeckColumns, height=Mathf.Min(186,(h-187)/DeckRows);
            int offset=deckPage*DeckPageSize;
            for(int i=0;i<DeckPageSize && i+offset<decks.Count;i++)
            {
                string k=decks[i+offset];
                float top=(h-DeckRows*height)*.5f+9;
                int row=i/DeckColumns;
                int rowCount=Mathf.Min(DeckColumns,decks.Count-offset-row*DeckColumns);
                var r=new Rect((w-rowCount*width)*.5f+i%DeckColumns*width+6,top+row*height+6,width-12,height-12);
                bool active=!lesson && k==(player?mine:theirs);
                var face=ButtonFace(r,active?Tone(k):Panel,active);
                var color=active?Contrast(k):White;
                float d=Mathf.Min(face.height-7,face.width*.46f);
                var portrait=new Rect(face.x+4,face.center.y-d/2,d,d);
                GUI.DrawTexture(portrait,art.Get("face_"+k.ToLowerInvariant()),ScaleMode.ScaleToFit,true,0,Color.white,0,4);
                Fill(new Rect(portrait.xMax-3,portrait.y,4,d),active?color:Tone(k),1);
                float x=portrait.xMax+10, available=face.xMax-x-9;
                float size=Mathf.Min(50,face.height*.32f);
                if(active)
                {
                    Fill(Square(x+size/2,face.center.y-40,size+5),Ink,size);
                    Mark(face.xMax-25,face.y+23,25,Glyph.Check,color);
                }
                Crest(Square(x+size/2,face.center.y-40,size),k);
                string title=Title(k);
                Text(new Rect(x,face.center.y-16,available,49),title,33,color,TextAnchor.MiddleLeft,caps,single:true);
                Text(new Rect(x,face.center.y+28,available,34),Method(k),21,active?color:Mist,TextAnchor.MiddleLeft,normal,single:true);
                if (!Tap(r)) continue;
                Sound("tap");
                if (lesson) { StartGame(false,k); return; }
                if (player) { mine=k; PlayerPrefs.SetString("deck",k); } else theirs=k;
                Home();
                return;
            }
            if (Key(new Rect(33,h-72,155,55),"Previous")) deckPage = deckPage == 0 ? (decks.Count-1)/DeckPageSize : deckPage-1;
            Text(new Rect(w*.25f,h-72,w*.5f,55),(player?"23 decks":"Playing as "+Title(mine))+"      /      "+(deckPage+1)+" of "+((decks.Count+DeckPageSize-1)/DeckPageSize),22,Mist);
            if (Key(new Rect(w-188,h-72,155,55),"Next")) deckPage = (offset+DeckPageSize >= decks.Count) ? 0 : deckPage+1;
        }
    }
}
