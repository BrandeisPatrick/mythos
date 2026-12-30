using UnityEngine;
using Mythos.Rules;

namespace Mythos
{
    public sealed partial class MythosGame
    {
        int pileSeat=-1;

        void EmptyDeck(int p)
        {
            if((shown?[p].Deck??D.Side[p].Deck.Count)>0)return;
            var point=MapPosition(Board.Pile(p,false));
            var box=new Rect(point.x-65,point.y-20,130,40);
            Print(box,Cut.Tag,Carbon);
            Text(box,"Deck empty",21,Gold,single:true);
        }

        void SwitchHand(bool? showExtra=null)
        {
            bool open=showExtra??!extra;
            LowerHand(false);
            extra=open;
            Sound("tap");
        }

        bool InspectPile(int p)
        {
            var side=D.Side[p];
            var main=MapPosition(Board.Pile(p,false));
            var reserve=MapPosition(Board.Pile(p,true));
            var yard=MapPosition(Board.Grave(p));
            float size=Mathf.Clamp(ActionSize()*1.33f,93,116);
            if(Tap(Square(main.x,main.y,size)))
            {
                pileSeat=p;
                Sound("tap");
                return true;
            }
            if(Tap(Square(yard.x,yard.y,size)))
            {
                if(side.Grave.Count==0){pileSeat=p;Sound("tap");}
                else Select(side.Grave[side.Grave.Count-1],p);
                return true;
            }
            if(Tap(Square(reserve.x,reserve.y,size)))
            {
                if(p==0 && (side.Extra.Count>0 || extra))SwitchHand();
                else {pileSeat=p;Sound("tap");}
                return true;
            }
            return false;
        }

        void PilePanel()
        {
            int p=pileSeat;
            var side=D.Side[p];
            float width=Mathf.Min(w*.51f,657);
            float x=(w-width)/2,y=h*.5f-115;
            var r=new Rect(x,y,width,230);
            PanelBox(r,Tone(match.Decks[p]));
            Crest(new Rect(x+22,y+17,55,55),match.Decks[p]);
            Headline(new Rect(x+92,y+8,width-180,69),p==0?"YOUR CARDS":"RIVAL CARDS",29,White,TextAnchor.MiddleLeft);
            if(Plain(new Rect(r.xMax-85,y,83,82),"",Glyph.Close) || OutsidePopup(r))
            {pileSeat=-1;return;}
            Fill(new Rect(x+20,y+82,width-40,1.6f),Line);
            float pitch=(width-22)/4;
            void Column(int col,string title,int value,bool active)
            {
                var hit=new Rect(x+11+col*pitch,y+89,pitch,128);
                if(active && (Hover(hit)||Pressed(hit)))Print(hit,Cut.Tag,Opacity(White,.12f));
                Headline(new Rect(hit.x,y+100,pitch,63),value.ToString(),46,active?Gold:White);
                Text(new Rect(hit.x,y+160,pitch,38),title,23,active?Gold:Mist,single:true);
                if(!active || !Tap(hit))return;
                pileSeat=-1;
                if(col==1 || col==2)SwitchHand(col==2);
                if(col==3)Select(side.Grave[side.Grave.Count-1],p);
            }
            Column(0,"Deck",side.Deck.Count,false);
            Column(1,"Hand",side.Hand.Count,p==0 && (extra || fieldVisible));
            Column(2,"Extra Deck",side.Extra.Count,p==0 && side.Extra.Count>0);
            Column(3,"Graveyard",side.Grave.Count,side.Grave.Count>0);
        }
    }
}
