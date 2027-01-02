using System;
using System.Linq;
using Mythos.Rules;
using UnityEngine;

namespace Mythos
{
    public sealed partial class MythosGame
    {
        static Color Ink => Tint(new Color32(15, 20, 34, 255),Porcelain);
        static Color Panel => Tint(new Color32(29, 43, 67, 255),new Color32(224,230,237,255));
        static Color Mist => Tint(new Color32(197, 210, 232, 255),MutedInk);
        static Color Gold => Tint(new Color32(255, 214, 139, 255),new Color32(150,98,28,255));
        static Color White => Tint(new Color32(249, 246, 238, 255),Slate);
        static Color Shade => Tint(new Color(0.015f,.024f,.06f,.67f),new Color32(30,47,74,120));
        // A light page swaps the dark glass for ivory and the light letters for navy. Only the lands ask for it.
        static bool pale;
        static Color Tint(Color color,Color light) => pale?light:color;
        static Color Lettering => Tint(Porcelain,Slate);
        partial void Daylight(ref bool on);
        float w, h, unit;
        Rect area;
        bool replaceDuel;
#if UNITY_WEBGL && !UNITY_EDITOR
        [System.Runtime.InteropServices.DllImport("__Internal")]
        static extern void MythosShowDownloads(int visible);
        bool? downloadsVisible;
#endif
        GUIStyle label;
        void OnGUI()
        {
#if DEVELOPMENT_BUILD || UNITY_EDITOR
            if (scanning) return;
#endif
            if (!board || decks == null || page==Page.Away || Returned) return;
#if UNITY_WEBGL && !UNITY_EDITOR
            bool offer=page==Page.Home && !replaceDuel && Screen.width>=Screen.height;
            if(downloadsVisible!=offer)
            {
                downloadsVisible=offer;
                MythosShowDownloads(offer?1:0);
            }
#endif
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
            Daylight(ref pale);
            switch (page)
            {
                case Page.Home: Cover(false); break;
                case Page.Player: case Page.Rival: case Page.Browse: case Page.PracticeDeck: Pick(); break;
                case Page.Duel: Table(); break;
                case Page.Editor: EditDeck(); break;
                case Page.Album: Album(); break;
                case Page.Island: IslandHud(); break;
                case Page.Lessons: Lessons(); break;
                case Page.Result: Cover(true); break;
            }
            pale=false;
            GUI.matrix = matrix;
        }

        static void Fill(Rect r, Color c, float radius = 0)
        {
            // The rounded overload uses an explicit colour. Inherit the group's fade as labels do.
            c.a*=GUI.color.a;
            GUI.DrawTexture(r, Texture2D.whiteTexture, ScaleMode.StretchToFill, true, 0, c, 0, radius);
        }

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
            label.wordWrap = !single;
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
        static Color Tone(string deck) => Hue(deck,false) ?? Hex(DeckInfo(deck).Text("color"));
        static Color Contrast(string deck) => Hue(deck,true) ?? Hex(DeckInfo(deck).Text("contrast"));
        static string Method(string deck) => DeckInfo(deck).Text("summon");
        void Crest(Rect rect,string deck) => GUI.DrawTexture(rect,art.Get("crest_" + deck.ToLowerInvariant()),ScaleMode.ScaleToFit);
        void Backdrop(string deck,bool mutedArt=true,bool previewOnly=false)
        {
            if(Papered(!mutedArt))return;
            var key="lit_"+deck.ToLowerInvariant();
            var screen=new Rect(-area.x/unit,(area.yMax-Screen.height)/unit,Screen.width/unit,Screen.height/unit);
            GUI.DrawTexture(screen,previewOnly?art.Get(key):art.Large(key,this),ScaleMode.ScaleAndCrop);
            if(mutedArt) Fill(screen,Tint(new Color(.022f,.036f,.079f,.73f),Opacity(Porcelain,.88f)));
        }

        void Lessons()
        {
            var back=new Rect(-area.x/unit,(area.yMax-Screen.height)/unit,Screen.width/unit,Screen.height/unit);
            if(!Papered(false))
            {
                GUI.DrawTexture(back,art.Get("Horizon"),ScaleMode.ScaleAndCrop);
                Dusk(new Rect(back.x,h*.3f,back.width,back.yMax-h*.3f),1,true);
                Fill(new Rect(back.x,back.y,back.width,90-back.y),Porcelain);
            }
            if(PaperAction(new Rect(18,9,135,71),"Back",Glyph.Back)){Home();return;}
            var guide=new Rect(155,11,200,65);
            Symbol(guide,Glyph.Slash,Hover(guide)?MutedInk:Slate);
            Caption(Inset(guide,6),"First duel",Glyph.Play,24,pale?Porcelain:White);
            if(Tap(guide)){guided=true;StartGame(false,"Dragon");return;}
            Text(new Rect(359,3,w-715,51),"SUMMON PRACTICE",32,Slate,TextAnchor.MiddleCenter,menuFont,single:true);
            Text(new Rect(359,48,w-715,31),"Slide across your hand to read. Drag up to aim.",20,MutedInk,TextAnchor.MiddleCenter,bold,single:true);
            if(PaperAction(new Rect(w-267,8,247,72),decks.Count==23?"All 23 decks":"All decks",Glyph.Decks))
            {OpenDecks(Page.PracticeDeck);return;}

            float step=Mathf.Min(372,(w-48)/4);
            float tall=Mathf.Min(h-333,step*1.04f);
            for(int i=0;i<4;i++)
            {
                string deck=Practice.Examples[i];
                float mid=w/2+(i-1.5f)*step;
                var hit=new Rect(mid-step/2+7,106,step-14,h-146);
                var hero=art.Get("lobby/"+deck.ToLowerInvariant());
                float ground=h-218;
                var portrait=new Rect(mid-step*.49f,ground-tall,step*.98f,tall);
                GUI.DrawTexture(portrait,hero,ScaleMode.ScaleToFit);
                Crest(Square(mid,ground+10,60),deck);
                Text(new Rect(mid-step/2,ground+41,step,48),Title(deck),33,White,TextAnchor.MiddleCenter,caps,single:true);
                string how=PracticeLine(deck) ?? i switch {
                    0=>"Fuse a rider and a dragon.",
                    1=>"Add levels to reach 7.",
                    2=>"Stack two monsters.",
                    _=>"Offer two to call a ship."
                };
                Text(new Rect(hit.x+7,h-133,hit.width-14,52),how,21,White,TextAnchor.UpperCenter,normal,fit:true);
                var action=new Rect(mid-step*.416f,h-86,step*.832f,60);
                Symbol(action,Glyph.Slash,Pressed(hit)||Hover(hit)?Tone(deck):pale?Slate:Porcelain);
                var button=action;button.xMax-=12;
                Caption(button,Method(deck),Glyph.Summon,23,Pressed(hit)||Hover(hit)?Contrast(deck):pale?Porcelain:Slate);
                if(Tap(hit)){StartGame(false,deck);return;}
            }
        }

        bool PaperAction(Rect r,string text,Glyph glyph)
        {
            if(Pressed(r)||Hover(r))Fill(r,Opacity(Mist,.62f),6);
            Caption(r,text,glyph,24,Slate);
            return Tap(r);
        }
    }
}
