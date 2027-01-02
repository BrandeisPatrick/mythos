using UnityEngine;

namespace Mythos
{
    public sealed partial class MythosGame
    {
        // Sprite order follows unity/tools/controls.mjs. Wide buttons preserve their two ends.
        enum Glyph
        {
            Brand, Duel, Story, Practice, Sound, Muted, Cards, Decks,
            Rivals, Friends, Back, Left, Right, Go, Menu, Log,
            Check, Close, Play, Again, Home, Attack, Guard, Level,
            Magic, Summon, Set, Hand, Chain, Info, End, Lock,
            Arrow, Trophy, Heart, Marker, Gem, Skip, Sun, Focus,
            MenuCut, ButtonCut, Corner, Ring, Hour, Edit, Plus, Minus,
            Undo, Redo, Search, Save, Tip, TrophyStar, Sort, Down,
            Eye, Ready, Slash, Chevron, Copy, Pause, Aim, None
        }
        static readonly Color Edge = new Color32(86,106,137,255);
        static Color Dim => Tint(new Color32(145,164,192,255),new Color32(150,161,176,255));
        static Rect Square(float x,float y,float d) => new Rect(x-d/2,y-d/2,d,d);
        static bool Hover(Rect r) => r.Contains(Event.current.mousePosition) && !Application.isMobilePlatform;
        static bool Pressed(Rect r) => r.Contains(Event.current.mousePosition) && Input.GetMouseButton(0);
        static bool Tap(Rect r) => GUI.Button(r, GUIContent.none, GUIStyle.none);

        void Symbol(Rect r,Glyph icon,Color tint)
        {
            if(icon==Glyph.None || Event.current.type!=EventType.Repaint)return;
            var atlas=art.Get("Controls");
            var before=GUI.color;
            tint.a*=before.a;
            GUI.color=tint;
            int i=(int)icon;
            const float tile=1f/8f, pad=.72f/768;
            float x=i%8*tile+pad,y=1-(i/8+1)*tile+pad,t=tile-pad*2;
            if(icon==Glyph.Slash || icon==Glyph.MenuCut || icon==Glyph.ButtonCut)
            {
                float end=Mathf.Min(r.width*.44f,r.height*.42f);
                float first=icon==Glyph.Slash?0:end;
                if(first>0)GUI.DrawTextureWithTexCoords(new Rect(r.x,r.y,first,r.height),atlas,new Rect(x,y,t*.42f,t));
                GUI.DrawTextureWithTexCoords(new Rect(r.x+first-(first>0?1.6f:0),r.y,r.width-first-end+(first>0?3.2f:1.6f),r.height),atlas,new Rect(x+t*.42f,y,t*.16f,t));
                GUI.DrawTextureWithTexCoords(new Rect(r.xMax-end,r.y,end,r.height),atlas,new Rect(x+t*.58f,y,t*.42f,t));
            }
            else GUI.DrawTextureWithTexCoords(r,atlas,new Rect(x,y,t,t));
            GUI.color=before;
        }

        void Mark(float x,float y,float size,Glyph icon,Color? tint=null) => Symbol(Square(x,y,size),icon,tint??White);

        void PanelBox(Rect r,Color accent,bool west=true)
        {
            if(page==Page.Duel)
            {
                Print(r,Cut.Panel,ReadingInk);
                Fill(new Rect(west?r.x:r.xMax-4,r.y+13,4,r.height-26),accent);
                return;
            }
            Fill(r,page==Page.Island?Opacity(Carbon,.72f):Deep,11);
            float x=west?r.x:r.xMax-4;
            Fill(new Rect(x,r.y+13,4,r.height-26),accent,2);
        }

        static Glyph Icon(string label) => label switch {
            "Back" or "Previous" or "Older" => Glyph.Back,
            "Next" or "Newer" or "More" or "More choices" => Glyph.Right,
            "Home" or "Save and leave" => Glyph.Home,
            "Continue" or "Resume duel" => Glyph.Play,
            "Rematch" or "Restart practice" or "Try again" => Glyph.Again,
            "Log" or "Duel log" => Glyph.Log,
            "Menu" => Glyph.Menu,
            "Follow" or "Close" or "Zoom" or "Wide" => Glyph.Focus,
            "Cancel" or "Leave practice" => Glyph.Close,
            "All 23 decks" or "Decks" => Glyph.Decks,
            "Island" or "Resume island" or "Map" => Glyph.Story,
            "Enter the island" or "Return to island" => Glyph.Marker,
            "Summon practice" or "Learn & practice" or "Guided duel" => Glyph.Practice,
            "Deck editor" or "Edit cards" => Glyph.Edit,
            "Choose summon" => Glyph.Chain,
            "Keep playing" => Glyph.Back,
            "Play a duel" => Glyph.Duel,
            "Practice again" => Glyph.Again,
            "Save & equip" => Glyph.Save,
            "Sound" => Glyph.Sound, "Muted" => Glyph.Muted,
            "Rivals" => Glyph.Rivals, "Cards" => Glyph.Cards,
            "Friend" or "Friends" => Glyph.Friends, "Hand" => Glyph.Hand,
            "Pass" => Glyph.Skip, "Use" or "Choose card" or "Draft player" => Glyph.Check,
            "Confirm F Summon" => Glyph.Check,
            _ => Glyph.None
        };

        static Color ButtonColor(Color color,bool filled,bool over,bool down) =>
            down ? Color.Lerp(color,Ink,filled?.085f:.19f) :
            over ? Color.Lerp(color,White,filled?.05f:.09f) : color;

        Rect ButtonFace(Rect r,Color color,bool filled=false,bool strong=false)
        {
            bool down=Pressed(r),over=Hover(r);
            var fill=ButtonColor(color,filled,over,down);
            if(page==Page.Island)fill.a=Mathf.Min(fill.a,filled?.84f:.66f);
            if(page==Page.Duel && !strong)
            {
                if(filled)InkButton(r,true,down,over);
                else
                {
                    Print(r,Cut.Key,Opacity(down?pale?Panel:Edge:over?pale?Panel:Slate:Carbon,pale?.93f:down?.75f:over?.64f:.49f));
                    Print(r,Cut.Chips,Opacity(pale?Signal:Ice,down?.88f:.50f));
                }
                return r;
            }
            if(strong)
            {
                Symbol(r,Glyph.Slash,fill);
                if(over || down)Fill(new Rect(r.x+3,r.y+6,4,r.height-12),White,2);
            }
            else
            {
                Fill(r,fill,9);
                if(over||down) Fill(new Rect(r.x+14,r.yMax-4,r.width-28,3),filled?Ink:Gold,2);
            }
            return r;
        }

        void Caption(Rect r,string title,Glyph icon,float size,Color ink,Font font=null)
        {
            if(Event.current.type!=EventType.Repaint)return;
            if(icon==Glyph.None) { Text(Inset(r,3),title,size,ink,TextAnchor.MiddleCenter,font,single:true);return; }
            if(string.IsNullOrEmpty(title)){Mark(r.center.x,r.center.y,Mathf.Min(36,r.height*.57f),icon,ink);return;}
            float textWidth=TextWidth(title,size,font);
            float dimension=Mathf.Min(r.height*.57f,size*1.24f);
            float gap=Mathf.Min(12,r.width*.059f);
            if(r.width<textWidth+dimension+gap+12) { gap*=.65f; dimension*=.9f; }
            if(r.width<textWidth*.82f+dimension+gap+12)
            { Text(Inset(r,3),title,size,ink,TextAnchor.MiddleCenter,font,single:true);return; }
            float start=Mathf.Max(7,(r.width-textWidth-dimension-gap)*.5f);
            Mark(r.x+start+dimension*.5f,r.center.y,dimension,icon,ink);
            float left=r.x+start+dimension+gap;
            Text(new Rect(left,r.y,r.xMax-left-7,r.height),title,size,ink,TextAnchor.MiddleLeft,font,single:true);
        }

        bool Key(Rect r,string text,bool main=false,float size=23,Glyph glyph=Glyph.None)
        {
            var icon=glyph!=Glyph.None?glyph:Icon(text);
            if(!main && (text=="Back" || text=="Next" || text=="Previous" || text=="Cancel" || text=="More"))
                return Plain(r,text,icon,size);
            var face=ButtonFace(r,main?White:Panel,main);
            Caption(face,text,icon,size,main?Ink:White);
            return Tap(r);
        }

        bool Primary(Rect r,string caption,string deck,float size=26,Glyph glyph=Glyph.None)
        {
            var face=ButtonFace(r,Tone(deck),true,true);
            face.xMax-=r.height*.25f;
            Caption(face,caption,glyph!=Glyph.None?glyph:Icon(caption),size,Contrast(deck));
            return Tap(r);
        }

        bool Plain(Rect r,string caption,Glyph icon,float size=23,bool selected=false)
        {
            bool on=selected||Hover(r)||Pressed(r);
            if(on)Fill(r,new Color(1,1,1,Pressed(r)?.15f:.065f),7);
            Caption(r,caption,icon,size,on?Gold:White);
            return Tap(r);
        }

        bool RoundKey(float x,float y,float d,Glyph icon,bool selected=false)
        {
            var r=Square(x,y,d);
            bool on=selected||Hover(r)||Pressed(r);
            Fill(r,on?Panel:Deep,d*.5f);
            Mark(x,y,d*.51f,icon,on?Gold:White);
            return Tap(r);
        }

        void Wordmark(float left,float y)
        {
            Mark(left+24,y,54,Glyph.Brand,Gold);
            Text(new Rect(left+59,y-33,223,66),"MYTHOS",43,White,TextAnchor.MiddleLeft,caps);
        }
    }
}
