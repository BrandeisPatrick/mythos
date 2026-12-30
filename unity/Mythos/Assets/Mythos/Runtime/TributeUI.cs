using System.Linq;
using Mythos.Rules;
using UnityEngine;

namespace Mythos
{
    public sealed partial class MythosGame
    {
        Tribute tribute;
        string tributeTitle,tributeNames;

        // The inspector and the quick controls lead to the same decision on the field.
        void GroupTributes()
        {
            bool open=false,hidden=false;
            for(int i=0;i<options.Count;i++)
            {
                var choice=options[i];
                var move=choice.Move;
                if(move.A!="summon" || !(move.Tributes?.Count>0))continue;
                if(move.Hidden?hidden:open)
                {
                    options.RemoveAt(i--);
                    continue;
                }
                if(move.Hidden)hidden=true;
                else open=true;
                options[i]=new Session.Option(choice.Title,move,D.Cost(selected)==1?"Choose a tribute":"Choose tributes");
            }
        }

        void OpenTribute(Move move)
        {
            tribute=new Tribute(match,selected,move);
            TributePrompt();
            Sound("tap");
        }

        void BackFromTribute()
        {
            tribute=null;
            Sound("tap");
        }

        void TributePrompt()
        {
            int cost=tribute.Cost;
            int paid=Mathf.Min(cost,tribute.Chosen.Sum(z=>D.Weight(D.Me.Field[z])));
            tributeTitle=(tribute.Full?"Ready to tribute":cost==1?"Choose a tribute":"Choose tributes")+"   ·   "+paid+" / "+cost;
            tributeNames=paid==0?"Tap a monster or its stats on your field.":
                string.Join("  +  ",tribute.Chosen.Select(z=>CardName(D.Me.Field[z],mine)+" (Zone "+(z+1)+")"));
        }

        void TributeChoice()
        {
            Fill(new Rect(0,0,w,h),Opacity(Carbon,.07f));
            Life(0);
            Life(1);
            Hand(false);
            DrawDuelDrag();

            bool full=tribute.Full,hidden=tribute.Hidden;
            float left=Mathf.Min(w*.30f,408);
            var info=new Rect(13,13,left-13,121);
            var prompt=new Rect(left+14,13,w-left-302,121);
            PanelBox(info,Tone(mine));
            PanelBox(prompt,full?Gold:Ice);
            string action=hidden?"SET IN DEFENSE":"SUMMON";
            if(tribute.To is int lane)action+="   /   ZONE "+(lane+1);
            Headline(new Rect(32,20,left-45,32),action,20,Gold,TextAnchor.MiddleLeft);
            Text(new Rect(32,50,left-45,40),CardName(selected,mine),30,White,TextAnchor.MiddleLeft,caps,single:true);
            Text(new Rect(32,89,left-45,34),BaseStats(Info(selected)),21,White,TextAnchor.MiddleLeft,single:true);
            Text(new Rect(prompt.x+15,21,prompt.width-30,47),tributeTitle,28,White,single:true);
            Text(new Rect(prompt.x+15,68,prompt.width-30,54),tributeNames,22,full?Gold:Ice,TextAnchor.MiddleCenter,bold,fit:true);

            float step=Mathf.Abs(At(0,1).x-At(0,0).x);
            for(int z=0;z<Rule.Zones;z++)
            {
                var card=D.Me.Field[z];
                if(card==null)continue;
                var point=At(0,z);
                var plate=StatPlate(0,z,point,step);
                bool offered=tribute.Offered(z),picked=tribute.Chosen.Contains(z);
                if(offered)
                {
                    var ring=new Rect(point.x-step*.47f,point.y-step*.50f,step*.94f,step*.58f);
                    Symbol(ring,Glyph.Ring,picked?Gold:Opacity(White,.69f));
                }
                if(picked)Fill(Inset(plate,-3),Gold,5);
                Fill(plate,Opacity(Carbon,.75f),3);
                BattleStats(plate,card,D.Atk(0,card),D.Def(0,card),false,false,Glyph.None,D.Me.Shield);
                if(!offered)continue;
                var badge=Square(point.x+step*.32f,point.y-step*.48f,47);
                Print(badge,Cut.Tip,picked?Gold:Carbon);
                Mark(badge.center.x,badge.center.y,30,picked?Glyph.Check:tribute.Fits(z)?Glyph.Plus:Glyph.Again,picked?Carbon:Ice);
                if(tribute.Cost>1 && D.Weight(card)>1)
                {
                    var value=Square(point.x-step*.32f,badge.center.y,47);
                    Print(value,Cut.Tip,Carbon);
                    Text(value,"×2",22,Gold);
                }
                // A tall figure may move its plate sideways to make room for the tail.
                float top=point.y-step*(board.Tall(0,z)?.98f:.81f);
                var hit=Rect.MinMaxRect(Mathf.Min(plate.x,point.x-step*.5f),top,
                    Mathf.Max(plate.xMax,point.x+step*.5f),plate.yMax+9);
                if(Tap(hit))
                {
                    tribute.Toggle(z);
                    TributePrompt();
                    Sound("card_pick");
                    return;
                }
            }

            // Keep both keys below even the tallest unit's plate on a full board.
            var back=new Rect(w-270,h-106,84,86);
            var confirm=new Rect(w-178,h-106,166,86);
            InkButton(Inset(back,5),Pressed(back),Pressed(back),Hover(back));
            Mark(back.center.x,back.center.y,36,Glyph.Left,Pressed(back)?Carbon:White);
            if(Tap(back)){BackFromTribute();return;}
            string title=hidden?"Set":"Summon";
            if(full)
            {
                string wait=!hidden && D.Phase=="battle"?"No attack yet":null;
                if(TableKey(confirm,title,hidden?Glyph.Set:Glyph.Summon,true,wait))
                {StartCoroutine(Act(tribute.Confirm()));return;}
            }
            else
            {
                Print(confirm,Cut.Key,Opacity(Carbon,.55f));
                Caption(Inset(confirm,8),title,Glyph.Lock,23,Mist);
                Tap(confirm);
            }
            Tap(info);
            Tap(prompt);
            if(Tap(new Rect(0,0,w,h)))BackFromTribute();
        }
    }
}
