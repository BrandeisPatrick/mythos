using System;
using System.Linq;
using UnityEngine;
using Mythos.Rules;

namespace Mythos
{
    public sealed partial class MythosGame
    {
        Card[] results;
        bool MultipleResults=>results!=null && results.Length>1;

        // A single legal outcome goes straight to the payment step. No move is
        // committed until the player approves the exact set of cards below.
        void OpenFusion()
        {
            fusion=new Fusion(D,selected);
            results=fusion.Targets.GroupBy(c=>c.Slug).Select(g=>g.First()).ToArray();
            first=0;
            if(results.Length==1)ChooseResult(results[0]);
            else Sound("tap");
        }

        void ChooseResult(Card card)
        {
            fusion.Choose(card);
            // Mark a forced recipe for review. Copies in different places
            // still need the player to choose which one to spend.
            fusion.PreviewRequiredSet();
            art.Face(card,mine,this);
            board.Pieces.Prepare("monsters/"+card.Slug);
            first=0;
            Sound("tap");
        }

        void BackFromFusion()
        {
            first=0;
            if(fusion.Target!=null && MultipleResults)fusion=new Fusion(D,fusion.Spell);
            else fusion=null;
            Sound("tap");
        }

        void FusionChoice()
        {
            Fill(new Rect(0,0,w,h),Opacity(Carbon,.07f));
            Life(1);
            if(fusion.Target!=null)Life(0);
            if(fusion.Target==null)FusionTargets();
            else FusionMaterials();
        }

        string Price(Card c) => Price(D,c,options.FirstOrDefault(o=>o.Move.As==c.Id)?.Detail??"");

        static string Price(Duel game,Card c,string parts)
        {
            int loops=Book.LoopsOf(c.Slug);
            if(loops>0)parts="Any mix totaling "+LoopText(loops);
            if(game.Asks(c))parts+="  +  discard 1";
            if(game.Fee(c)>0)parts+="  +  "+game.Fee(c)+" LP";
            return parts;
        }

        void FusionTargets()
        {
            const int pageSize=3;
            int count=Math.Min(results.Length-first,pageSize);
            float pitch=Mathf.Min(432,(w-40)/count);
            // Keep the heading and Back in place, even on a one-card last page.
            float width=Mathf.Min(w-12,Mathf.Max(944,pitch*count+28));
            var tray=new Rect((w-width)*.5f,h-332,width,319);
            PanelBox(tray,Tone(mine));
            float y=tray.y;
            Headline(new Rect(tray.x+32,y+4,180,38),"F SUMMON",24,Gold,TextAnchor.MiddleLeft);
            Text(new Rect(tray.x+32,y+39,183,30),"Uses "+CardName(fusion.Spell,mine),20,Ice,TextAnchor.MiddleLeft,single:true);
            Text(new Rect(w*.5f-248,y+4,496,65),mine=="Topology"?"Match the loops of an Extra Deck dragon":
                "Choose a monster from your Extra Deck",25,White,single:true);
            if(Plain(new Rect(tray.xMax-162,y+1,149,72),"Back",Glyph.Left,23))
            {BackFromFusion();return;}
            Fill(new Rect(tray.x+19,y+74,width-38,1.5f),Line);
            for(int i=0;i<count;i++)
            {
                var c=results[first+i];
                var m=D.Info(c);
                var cell=new Rect(w*.5f+(i-count*.5f)*pitch,y+83,pitch-5,220);
                bool hot=Pressed(cell) || Hover(cell);
                if(hot)Print(cell,Cut.Panel,Opacity(White,.14f));
                if(i!=0)Fill(new Rect(cell.x-3,y+91,1.6f,197),Line);
                PaintCard(new Rect(cell.x+17,y+108,111,162),c,mine,hot);
                float x=cell.x+148,room=cell.width-156;
                Mark(cell.xMax-16,y+107,22,Glyph.Chevron,Gold);
                Text(new Rect(x,y+82,room-26,45),WithLoops(CardName(c,mine),c),29,White,TextAnchor.MiddleLeft,caps,single:true);
                Text(new Rect(x,y+124,room,33),BaseStats(m),21,Gold,TextAnchor.MiddleLeft,single:true);
                Text(new Rect(x,y+156,room,51),Price(c),20,Ice,TextAnchor.MiddleLeft,null,fit:true);
                Text(new Rect(x,y+210,room,86),Effect(c,mine),20,White,TextAnchor.UpperLeft,normal,fit:true);
                if(Tap(cell)){ChooseResult(c);return;}
            }
            if(results.Length>pageSize)
            {
                var more=new Rect(w*.5f-124,y-83,248,78);
                if(TableKey(more,"More monsters",Glyph.Right))
                {first=first+pageSize>=results.Length?0:first+pageSize;return;}
            }
            if(OutsidePopup(tray))BackFromFusion();
        }

        string ReviewPrice()
        {
            var target=fusion.Target;
            bool form=D.Info(target).Role=="form";
            string Describe(IGrouping<(string name,bool field),Card> group)
            {
                var (name,field)=group.Key;
                string where=field?"Zone ":"Hand ";
                string indices=string.Join(", ",group.Select(c=>1+(field?Array.IndexOf(D.Me.Field,c):D.Me.Hand.IndexOf(c))).OrderBy(n=>n));
                string verb=form?(field?"Transform ":"Discard "):group.Count()>1?group.Count()+"× ":"";
                return verb+name+" ("+where+indices+")";
            }
            var sets=fusion.Chosen.GroupBy(c=>(CardName(c,mine),fusion.Field(c)));
            string payment=string.Join("  +  ",sets.Select(Describe));
            int fee=D.Fee(target);
            return payment+(fee>0?"  +  "+fee+" LP":"");
        }

        string MissingPrice(System.Collections.Generic.List<Card> missing)
        {
            bool form=D.Info(fusion.Target).Role=="form";
            string Name(Card c) => form ?
                fusion.Field(c)?"Transform "+CardName(c,mine):"Discard 1 from hand" : CardName(c,mine);
            string line=string.Join("  +  ",missing.GroupBy(Name).Select(g=>
                g.Count()>1?g.Count()+"× "+g.Key:g.Key));
            int fee=D.Fee(fusion.Target);
            return line+(fee>0?"  +  "+fee+" LP":"");
        }

        void ToggleMaterial(Card c)
        {
            fusion.Toggle(c);
            Sound("card_pick");
        }

        // During payment each monster is selectable in its own zone. Hand and field
        // copies of the same card keep their distinct identities through confirmation.
        void FusionMaterials()
        {
            var target=fusion.Target;
            var m=D.Info(target);
            var chosen=fusion.Chosen;
            bool full=fusion.Full;
            var missing=full?null:fusion.Missing();
            int need=missing?.Count??0;
            float left=Mathf.Min(w*.302f,426);
            var info=new Rect(13,13,left-13,226);
            PanelBox(info,Tone(mine));
            PaintCard(new Rect(34,32,79,115),target,mine);
            Text(new Rect(134,24,left-151,37),"F SUMMON   /   Uses "+CardName(fusion.Spell,mine),
                22,Gold,TextAnchor.MiddleLeft,bold,single:true);
            Text(new Rect(133,58,left-150,45),CardName(target,mine),30,White,TextAnchor.MiddleLeft,caps,single:true);
            Text(new Rect(134,104,left-150,36),BaseStats(m),22,Gold,TextAnchor.MiddleLeft,single:true);
            Text(new Rect(31,154,left-46,74),Effect(target,mine),21,White,TextAnchor.UpperLeft,normal,fit:true);

            var prompt=new Rect(left+14,13,w-left-302,118);
            PanelBox(prompt,full?Gold:Ice);
            string step=full?"Ready to fuse":need==1?"Choose 1"+(chosen.Count>0?" more":"")+" material":
                "Choose "+need+(chosen.Count>0?" more":"")+" materials";
            int loops=Book.LoopsOf(target.Slug);
            string payment=full?ReviewPrice():MissingPrice(missing);
            if(loops>0)
            {
                int paid=chosen.Sum(c=>Book.LoopsOf(c.Slug));
                step=(full?"Ready to fuse":"Choose materials")+"   ·   "+paid+" / "+loops+" loops";
                if(!full)payment="Add exactly "+LoopText(loops-paid)+" from hand or field";
            }
            Text(new Rect(prompt.x+18,20,prompt.width-36,46),step,29,White,single:true);
            Text(new Rect(prompt.x+18,66,prompt.width-36,55),payment,
                23,full?Gold:Ice,TextAnchor.MiddleCenter,bold,fit:true);

            // The top edge of a raised hand label belongs to that ingredient.
            float handTop=FusionSlot(D.Me.Hand.Count,0,true,true).y-33;
            float stepX=Mathf.Abs(At(0,1).x-At(0,0).x);
            for(int z=0;z<Rule.Zones;z++)
            {
                var c=D.Me.Field[z];
                if(c==null || !fusion.Materials.Contains(c))continue;
                bool picked=chosen.Contains(c),fits=fusion.Fits(c);
                var center=At(0,z);
                float size=stepX*.94f;
                var top=board.Tall(0,z)?.94f:.76f;
                var hit=Rect.MinMaxRect(center.x-size*.5f,center.y-size*top,center.x+size*.5f,Mathf.Min(center.y+size*.47f,handTop));
                var color=picked?Gold:fits?Ice:Mist;
                Symbol(new Rect(center.x-size*.49f,center.y-size*.44f,size*.98f,size*.69f),Glyph.Ring,color);
                float lowest=handTop-48;
                var tag=new Rect(center.x-size*.5f,Mathf.Min(center.y+size*.13f,lowest),size,42);
                Print(tag,Cut.Tag,ReadingInk);
                Text(Inset(tag,3),WithLoops(CardName(c,mine),c),22,color,single:true);
                var badge=Square(center.x+size*.33f,center.y-size*.45f,48);
                Print(badge,Cut.Tip,picked?Gold:Carbon);
                Mark(badge.center.x,badge.center.y,30,picked?Glyph.Check:fits?Glyph.Plus:Glyph.Again,picked?Carbon:color);
                if(Tap(hit)){ToggleMaterial(c);return;}
            }

            var hand=D.Me.Hand;
            var original=GUI.color;
            for(int i=0;i<hand.Count;i++)
            {
                var c=hand[i];
                bool offered=fusion.Materials.Contains(c);
                bool picked=chosen.Contains(c),fits=offered && fusion.Fits(c);
                var box=FusionSlot(hand.Count,i,offered,picked);
                bool source=c==fusion.Spell;
                GUI.color=Opacity(original,original.a*(offered || source?1:.4f));
                PaintCard(box,c,mine,picked);
                GUI.color=original;
                if(!offered)continue;
                float mid=box.center.x;
                float tagWidth=MaterialTagWidth(hand.Count,box.width);
                var tag=new Rect(mid-tagWidth*.5f,box.y-33,tagWidth,38);
                var ink=picked?Gold:fits?Ice:Mist;
                Print(tag,Cut.Tag,ReadingInk);
                bool copies=hand.Exists(other=>other!=c && other.Slug==c.Slug);
                string title=loops>0?LoopText(Book.LoopsOf(c.Slug)):CardName(c,mine);
                Text(Inset(tag,3),MaterialLabel(title,copies,i+1,tagWidth-6),21,ink,single:true);
                var badge=Square(box.x+21,box.y+21,42);
                Print(badge,Cut.Tip,picked?Gold:Carbon);
                Mark(badge.center.x,badge.center.y,30,picked?Glyph.Check:fits?Glyph.Plus:Glyph.Again,picked?Carbon:ink);
                float half=hand.Count>1?FusionPitch(hand.Count,box.width)*.5f:box.width*.6f;
                if(Tap(Rect.MinMaxRect(mid-half,tag.y,mid+half,h))){ToggleMaterial(c);return;}
            }
            var back=new Rect(w-257,h-197,233,79);
            var confirm=new Rect(w-267,h-106,250,86);
            var replacement=chosen.Count==0?null:fusion.Materials.Find(c=>!chosen.Contains(c) && !fusion.Fits(c));
            // Another copy in the same row already has a full-card swap target.
            if(replacement!=null && !chosen.Any(c=>c.Slug==replacement.Slug && fusion.Field(c)==fusion.Field(replacement)))
            {
                var swap=new Rect(w-257,h-274,233,75);
                int zone=Array.IndexOf(D.Me.Field,replacement);
                string source=zone>=0?"Zone "+(zone+1):"Hand "+(D.Me.Hand.IndexOf(replacement)+1);
                if(TableKey(swap,"Swap in",Glyph.Again,hint:CardName(replacement,mine)+" · "+source))
                {ToggleMaterial(replacement);return;}
            }
            if(TableKey(back,MultipleResults?"Change result":"Back",Glyph.Left))
            {BackFromFusion();return;}
            if(full)
            {
                // Changing form preserves attacks spent. An arrival effect may change stance.
                string wait=D.Phase=="battle" && m.Role!="form"?"Attacks next turn":null;
                if(TableKey(confirm,"Summon",Glyph.Summon,true,wait))
                {StartCoroutine(Act(fusion.Confirm()));return;}
            }
            else
            {
                Print(confirm,Cut.Key,Opacity(Carbon,.55f));
                Caption(Inset(confirm,8),"Summon",Glyph.Lock,25,Mist);
                Tap(confirm);
            }
            // Touching the description or instruction keeps it open. Open
            // table space always dismisses the plan, without spending a card.
            Tap(info);
            Tap(prompt);
            if(Tap(new Rect(0,0,w,h))){ClearChoice();Sound("tap");}
        }

        float FusionPitch(int count,float width) =>
            Mathf.Min(width*1.045f,(w-548-width)/Mathf.Max(1,count-1));

        float MaterialTagWidth(int count,float width) => Mathf.Min(width+3,FusionPitch(count,width)-2);

        string MaterialLabel(string name,bool copies,int slot,float space)
        {
            // The price above the field keeps the full name and payment source.
            // Preserve the copy number on narrow prints, even in a large hand.
            string suffix=copies?" · "+slot:"";
            if(TextWidth(name+suffix,18,bold)<=space)return name+suffix;
            string compact=name switch
            {
                "Aged Cheddar"=>"Cheddar","Golden Bun"=>"Bun","Flame Patty"=>"Patty",_=>name
            };
            if(TextWidth(compact+suffix,16,bold)<=space)return compact+suffix;
            if(name.EndsWith("loop") || name.EndsWith("loops"))return name;
            return TextWidth("Hand "+slot,16,bold)<=space?"Hand "+slot:slot.ToString();
        }

        // Keep each chosen print at this exact position through the first frame of payment.
        Rect FusionSlot(int count,int index,bool offered,bool picked)
        {
            var box=HandSlot(0,count,index).box;
            box.x=w*.5f+(index-(count-1)*.5f)*FusionPitch(count,box.width)-box.width*.5f;
            if(!offered)return box;
            box.y=h-box.height+(picked?-8:13);
            return box;
        }

        Rect MaterialBox(Rect box,bool picked)
        {
            box.y=h-box.height+(picked?4:23);
            return box;
        }
    }
}
