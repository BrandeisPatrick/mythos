using UnityEngine;
using Mythos.Rules;

namespace Mythos
{
    public sealed partial class MythosGame
    {
        // Shared masks for the duel's ink, edge and paper grain.
        enum Cut { Key, Edge, Life, Gauge, Flag, Tail, Tab, Tag, Arrow, Stub, Slash, Chips, Panel, Solid, Tip, Grain }
        static Color Carbon => Tint(new Color32(9,12,23,255),Porcelain);
        static Color Signal => Tint(new Color32(251,70,71,255),new Color32(217,163,58,255));
        // Tint only the backing. Icons and type keep their full contrast above the moving field.
        static Color ReadingInk => Glass(.64f);
        // White glass needs more body than dark glass over a bright table.
        static Color Glass(float alpha) => Opacity(Carbon,pale?1-(1-alpha)*(1-alpha):alpha);

        void Print(Rect rect,Cut cut,Color color)
        {
            if(Event.current.type!=EventType.Repaint || rect.width<=0 || rect.height<=0)return;
            var before=GUI.color;
            color.a*=before.a;
            GUI.color=color;
            int index=(int)cut;
            GUI.DrawTextureWithTexCoords(rect,art.Get("DuelPrint"),
                new Rect(((index%4)*264+4)/1056f,(328-(index/4)*108)/432f,256/1056f,100/432f));
            GUI.color=before;
        }

        // Keep the glyphs rasterized at device resolution, even on the slanted headings.
        void Headline(Rect r,string text,float size,Color color,TextAnchor align=TextAnchor.MiddleCenter,Font face=null)
        {
            if(Event.current.type!=EventType.Repaint)return;
            var pixels=new Rect(Mathf.Round(area.x+unit*r.x),Mathf.Round(Screen.height-area.yMax+unit*r.y),
                Mathf.Round(r.width*unit),Mathf.Round(r.height*unit));
            var content=new GUIContent(text);
            label.normal.textColor=color;
            label.alignment=align;
            Typeset(pixels,content,size,face?face:menuFont,false,true);
            var old=GUI.matrix;
            var slant=Matrix4x4.identity;
            slant.m01=-.115f;
            slant.m03=.115f*pixels.center.y;
            GUI.matrix=slant;
            GUI.Label(pixels,content,label);
            GUI.matrix=old;
        }

        void InkButton(Rect r,bool light,bool pressed,bool hot,Color? accent=null)
        {
            var shadow=r;
            shadow.position+=new Vector2(pressed?1:4,pressed?1:5);
            Print(shadow,Cut.Edge,light?accent??Signal:Glass(.56f));
            Color face=light?White:Carbon,ink=light?Carbon:White;
            Print(r,Cut.Key,Opacity(face,pressed?.83f:hot?.72f:light?pale?.94f:.61f:pale?.84f:.56f));
            Print(new Rect(r.x+r.width*.058f,r.y+r.height*.13f,r.width*.42f,r.height*.71f),Cut.Grain,Opacity(ink,.08f));
            if(pressed||hot)Print(r,Cut.Chips,light?Signal:Gold);
        }

        bool TableKey(Rect hit,string title,Glyph icon,bool light=false,string hint=null)
        {
            bool down=Pressed(hit);
            bool bright=down!=light;
            var face=hit;
            face.y+=5;
            face.height-=10;
            InkButton(face,bright,down,Hover(hit));
            var ink=bright?Carbon:White;
            float x=hit.x+hit.width*.21f;
            Mark(x,hit.center.y,hit.height*.39f,icon,ink);
            var text=new Rect(x+hit.height*.27f,hit.y,hit.xMax-x-hit.height*.40f,hit.height);
            if(hint==null)Headline(text,title,22,ink,TextAnchor.MiddleLeft,bold);
            else
            {
                text.yMin+=8;
                text.height=31;
                Headline(text,title,23,ink,TextAnchor.MiddleLeft,bold);
                text.y+=26;
                Text(text,hint,19,ink,TextAnchor.MiddleLeft,bold,single:true);
            }
            return Tap(hit);
        }

        string LifeTitle(string deck,int p,bool mirror)
        {
            string name=Title(deck).ToUpperInvariant();
            if(!mirror)return name;
            string side=p==0?"YOU":"RIVAL";
            return TextWidth("RIVAL · "+name,16,menuFont)<=141?side+" · "+name:side;
        }

        void ShowLife(Rect rect,string name,int value,Color accent,bool active,bool lost,SideStatus status,int p)
        {
            float x=rect.x,y=rect.y,lift=status.Active?12:0;
            float fraction=Mathf.Clamp01(value/(float)Rule.Life);
            var baseInk=new Rect(x+3,y-4-lift*.65f,rect.width+5,100+lift);
            Print(baseInk,Cut.Life,Glass(.57f));
            Print(new Rect(x+18,y+4,111,76),Cut.Grain,Opacity(White,.07f));
            var badge=Square(x+44,y+44,84);
            Print(Inset(badge,-4),Cut.Tip,active?White:Glass(.81f));
            Print(badge,Cut.Tip,Carbon);
            Crest(Inset(badge,8),name);
            if(lost)Print(badge,Cut.Tip,Glass(.55f));
            float since=Time.time-lifeAt[p];
            bool counting=blow[p]!=0 && since>=0 && since<CountTime+.26f;
            var title=counting?(blow[p]>0?"+":"")+blow[p]+" LP":LifeTitle(name,p,match.Decks[0]==match.Decks[1]);
            var accentInk=counting?blow[p]>0?Ice:Gold:active?White:Mist;
            Headline(new Rect(x+93,y+4-lift*.7f,143,29),title,counting?24:20,accentInk,TextAnchor.MiddleLeft);
            Text(new Rect(x+92,y+31-lift,31,36),"LP",19,active?Gold:Mist,TextAnchor.MiddleLeft);
            var ink=lost?accent:counting?accentInk:White;
            Headline(new Rect(x+125,y+23-lift,106,50),value.ToString(),38,ink,TextAnchor.MiddleLeft);
            var bar=new Rect(x+88,y+67-lift,143,13);
            Print(bar,Cut.Gauge,Opacity(White,.23f));
            bar.width*=fraction;
            Print(bar,Cut.Gauge,Color.Lerp(accent,White,.13f));
            if(!status.Active)return;
            var tint=status.Shield?Ice:Gold;
            Mark(x+96,y+79,22,status.Shield?Glyph.Guard:Glyph.Lock,tint);
            Text(new Rect(x+110,y+65,123,27),status.Label,20,tint,TextAnchor.MiddleLeft,single:true);
        }

        void ChangeSpeed(bool attack)
        {
            if(attack)fastAttack=!fastAttack;
            else fastRival=!fastRival;
            if(!preview)
            {
                PlayerPrefs.SetInt(attack?"attack.speed":"rival.speed",(attack?fastAttack:fastRival)?1:0);
                PlayerPrefs.Save();
            }
            Sound("tap");
        }

        Rect TurnFlag(bool input,bool answer)
        {
            // Leave the visiting duelist's face and shoulders visible beside the street.
            bool compact=board.IslandFight;
            float x=w-(compact?149:181),y=compact?110:h*.34f-72;
            if(!compact && mine=="Clockwork")y-=15;
            var hit=new Rect(x,y,w-x,compact?89:147);
            bool end=input && !guided;
            Color stamp=end && !hasMove && !pale?Signal:White;
            var top=new Rect(x+14,y,hit.width-10,compact?43:93);
            Print(top,Cut.Flag,Glass(.58f));
            Print(new Rect(x+40,y+6,hit.width-61,compact?26:67),Cut.Grain,Opacity(White,.07f));
            var lower=new Rect(x,y+(compact?34:77),hit.width+4,compact?51:66);
            // Leave the turn number and phase informational. Give the action
            // its own full thumb target, biased toward the open edge below it.
            var action=new Rect(x,lower.y-4,hit.width,Mathf.Max(80,lower.height+13));
            bool quiet=end && hasMove;
            bool held=input && Pressed(action);
            bool hot=held || input && Hover(action);
            if(input)
            {
                var under=lower;
                under.position+=new Vector2(5,6);
                Print(under,Cut.Edge,quiet && !hot?Opacity(Mist,.32f):end?Signal:Gold);
            }
            bool light=input && (!quiet || held);
            Print(lower,Cut.Tail,Opacity(light?hot?Gold:stamp:Carbon,pale?.92f:hot?.80f:light?.66f:.53f));
            bool bonus=Time.time<comebackUntil;
            string phase=bonus?"+1 DRAW":D.Phase=="battle"?"BATTLE":"MAIN";
            if(compact)Headline(new Rect(x+18,y+1,129,34),bonus?"COMEBACK +1":"T"+D.Turn+"  /  "+phase,19,bonus?Gold:White);
            else
            {
                Text(new Rect(x+34,y+8,133,30),bonus?"COMEBACK":"TURN "+D.Turn,19,bonus?Gold:Mist);
                Headline(new Rect(x+28,y+31,141,45),phase,bonus?25:30,bonus?Gold:White);
            }
            string text=answer?"Your choice":!busy && FriendAnswers?"Friend decides":input?guided?"Guide":"End turn":
                drawing?"Drawing":busy && !playingRival?"Resolving":D.Player==0?"Your turn":"Rival turn";
            Color ink=answer?Gold:light?Carbon:White;
            Headline(new Rect(x+18,lower.y+4,hit.width-(input?56:28),lower.height-8),text,compact?22:26,ink,TextAnchor.MiddleCenter,bold);
            if(input)Mark(w-26,lower.center.y,22,Glyph.Chevron,ink);
            return action;
        }
    }
}
