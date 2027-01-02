using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using Mythos.Rules;

namespace Mythos
{
    public sealed partial class MythosGame
    {
        const int SlotCount=3;
        const int NewCopy=-2;
        const int EditorColumns=6, PerPage=2*EditorColumns;
        const int EditorNameSize=19, EditorCountSize=18;
        const float EditorLeft=25;
        int focusSlot, editSlot, editorPage, editorFilter, changeSlot;
        bool inList, sortByName, slotsVisible, discardingEdits, saveAs;
        string savedCards, editName, originalName, search, editProblem;
        DeckList draft;
        DeckList.Entry highlight;
        Card recipeFor;
        string recipeCopy, recipeMethod, recipeGrade;
        List<DeckList.Entry> visible;
        Page editorOrigin;
        readonly string[] filters={ "All", "Monsters", "Spells", "Traps", "Extra" };
        GUIStyle inputStyle;

        static string Shelf(string deck) => "mythos.cards.1."+deck;
        static string ListKey(string deck,int slot) => Shelf(deck)+"."+slot;
        static string SlotName(string deck,int slot) => slot==0?"Starter":PlayerPrefs.GetString(ListKey(deck,slot)+".name","Build "+slot);
        static int ActiveSlot(string deck)
        {
            int slot=PlayerPrefs.GetInt(Shelf(deck));
            return slot>0 && slot<=SlotCount && PlayerPrefs.HasKey(ListKey(deck,slot)) ? slot : 0;
        }
        static string SavedList(string deck,int slot) => slot==0?null:PlayerPrefs.GetString(ListKey(deck,slot));
        static string EquippedList(string deck) => SavedList(deck,ActiveSlot(deck));
        void CheckLoadout()
        {
            int slot=ActiveSlot(mine);
            if(slot==0 || ReadDeck(mine,slot)!=null)return;
            // Keep the damaged slot available for inspection. Only change which list is active.
            Equip(mine,0);
            Notice("Could not read the custom deck. Starter equipped.");
        }
        static DeckList ReadDeck(string deck,int slot)
        {
            if(slot==0 || !PlayerPrefs.HasKey(ListKey(deck,slot)))return new DeckList(deck);
            try { return DeckList.Open(deck,SavedList(deck,slot)); }
            catch(FormatException) { return null; }
        }

        void Equip(string deck,int slot)
        {
            mine=deck;
            PlayerPrefs.SetInt(Shelf(deck),slot);
            PlayerPrefs.SetString("deck",deck);
            PlayerPrefs.Save();
        }
        int NextSlot(string family,int current,bool includeEmpty)
        {
            for(int step=1;step<=SlotCount;step++)
            {
                int next=(current+step)%(SlotCount+1);
                if(next==0 || includeEmpty || PlayerPrefs.HasKey(ListKey(family,next)))return next;
            }
            return current;
        }

        void BeginEdit(string deck,int slot)
        {
            if(page!=Page.Editor)editorOrigin=page;
            draft=ReadDeck(deck,slot);
            bool corrupt=draft==null;
            draft??=new DeckList(deck);
            editProblem=corrupt?"This build could not be read. The starter is shown.":"";
            if(corrupt)slot=0;
            editSlot=slot;
            savedCards=draft.Save();
            editName=originalName=slot==0?"":SlotName(deck,slot);
            page=Page.Editor;
            slotsVisible=discardingEdits=saveAs=sortByName=inList=false;
            editorFilter=editorPage=0;
            search="";
            highlight=null;
            RefreshCards();
            Sound("tap");
        }

        void RefreshCards()
        {
            editedCards=draft.Problem!=null || draft.Save()!=savedCards;
            string term=search.Trim();
            var list=draft.Cards.Where(entry=>
                (editorFilter==0 || (int)entry.Section==editorFilter-1) &&
                (!inList || entry.Count!=0) &&
                (term.Length==0 || entry.Name.Contains(term,StringComparison.OrdinalIgnoreCase) ||
                  entry.Text.Contains(term,StringComparison.OrdinalIgnoreCase)));
            visible=(sortByName?list.OrderBy(c=>c.Name,StringComparer.OrdinalIgnoreCase):
                list.OrderBy(c=>c.Section).ThenBy(c=>c.Level)).ToList();
            editorPage=Math.Min(editorPage,Math.Max(0,(visible.Count-1)/PerPage));
            var slice=visible.Skip(editorPage*PerPage).Take(PerPage);
            if(!slice.Contains(highlight))highlight=slice.FirstOrDefault();
        }

        bool editedCards;
        bool Edited => editedCards || editName!=originalName;
        void LeaveEditor(int next=-1)
        {
            if(Edited)
            {
                changeSlot=next;
                discardingEdits=true;
                slotsVisible=saveAs=false;
                return;
            }
            FinishEditing(next);
        }
        void FinishEditing(int next)
        {
            if(next==NewCopy)
            {
                // Work on a separate copy. Only Save & equip can write a slot.
                BeginEdit(draft.Family,0);
                draft.TryBuild();
                RefreshCards();
                return;
            }
            if(next>=0){BeginEdit(draft.Family,next);return;}
            focusDeck=draft.Family;
            draft=null;highlight=null;visible=null;
            page=editorOrigin;
            if(page==Page.Album){if(album==null)OpenAlbum(focusDeck);}
            else if(page==Page.Home)Home();
            else focusSlot=ActiveSlot(focusDeck);
            Sound("tap");
        }
        void SaveBuild()
        {
            if(draft.Problem!=null)return;
            int slot=editSlot;
            if(slot==0 && (!draft.Original || !string.IsNullOrWhiteSpace(editName)))
            {
                slot=Enumerable.Range(1,SlotCount).FirstOrDefault(i=>!PlayerPrefs.HasKey(ListKey(draft.Family,i)));
                if(slot==0){slotsVisible=saveAs=true;return;}
            }
            StoreBuild(slot);
        }
        void StoreBuild(int slot)
        {
            if(slot!=0)
            {
                string title=editName.Trim();
                if(title.Length==0)title=draft.Suggested?draft.BuildName:"Build "+slot;
                string key=ListKey(draft.Family,slot);
                PlayerPrefs.SetString(key,draft.Save());
                PlayerPrefs.SetString(key+".name",title);
            }
            Equip(draft.Family,slot);
            draft=null;highlight=null;visible=null;slotsVisible=saveAs=false;
            Sound("tap"); Home();
            Notice(SlotName(mine,slot)+" equipped");
        }

        string WriteIn(Rect rect,string value,string hint,string id,int length)
        {
            inputStyle??=new GUIStyle(GUI.skin.textField) {
                alignment=TextAnchor.MiddleLeft,font=normal,fontSize=22,wordWrap=false,
                padding=new RectOffset(9,5,1,2),border=new RectOffset(),margin=new RectOffset()
            };
            foreach(var style in new[]{inputStyle.normal,inputStyle.hover,inputStyle.active,inputStyle.focused})
            {style.textColor=White;style.background=null;}
            GUI.SetNextControlName(id);
            string next=GUI.TextField(rect,value,length,inputStyle);
            bool focused=GUI.GetNameOfFocusedControl()==id;
            Fill(new Rect(rect.x,rect.yMax-3,rect.width,focused?3:1.5f),focused?Gold:Line);
            if(next.Length==0 && !focused)
                Text(new Rect(rect.x+8,rect.y,rect.width-10,rect.height),hint,21,Mist,TextAnchor.MiddleLeft,normal,single:true);
            return next;
        }

        bool ToolButton(Rect r,Glyph icon,bool ready,string label="")
        {
            if(r.y<76)
            {
                if(ready)return PaperAction(r,label,icon);
                Caption(r,label,icon,21,Opacity(Slate,.33f));
                return false;
            }
            if(ready)return Plain(r,label,icon,21);
            Caption(r,label,icon,21,Opacity(Mist,.38f));
            return false;
        }

        float EditorSide => Mathf.Clamp(w*.326f,383,478);
        float EditorSpan => w-EditorSide-2*EditorLeft;

        (Rect tile,Rect print,Rect name,Rect count) EditorCell(int i)
        {
            float row=Mathf.Min(270,(h-251)*.5f),dx=EditorSpan/EditorColumns;
            float top=169+Mathf.Max(0,(h-260-2*row)/2);
            float cx=EditorLeft+dx*(i%EditorColumns+.5f),y=top+row*(i/EditorColumns);
            var tile=new Rect(cx-dx*.49f,y,dx*.98f,row-3);
            // Leave room for two lines, the copy count and the selected print's rim.
            float size=Mathf.Min(dx*.795f,(row-92)/1.46f);
            var print=new Rect(cx-size/2,y+4,size,size*1.46f);
            var name=new Rect(tile.x+4,print.yMax+7,tile.width-8,49);
            var count=new Rect(tile.x,name.yMax+1,tile.width,24);
            return (tile,print,name,count);
        }

        string EditorName(string title,float width)
        {
            string name=Short(title);
            int split=name.IndexOf(' ');
            if(split<0 || TextWidth(name,EditorNameSize,bold)<=width)return name;
            // Balance the two lines at a word boundary using the rendered widths.
            float best=float.PositiveInfinity;
            for(int i=split;i>=0;i=name.IndexOf(' ',i+1))
            {
                float longest=Mathf.Max(TextWidth(name[..i],EditorNameSize,bold),
                    TextWidth(name[(i+1)..],EditorNameSize,bold));
                if(longest<best){best=longest;split=i;}
            }
            return name[..split]+"\n"+name[(split+1)..];
        }

        static string EditorQuantity(bool extra,int count) => count==0?"Available":(extra?"Extra  ":"")+"×"+count;

        void EditDeck()
        {
            string deck=draft.Family;
            Backdrop(deck);
            Fill(new Rect(0,0,w,h),Tint(new Color(.02f,.04f,.09f,.48f),Opacity(Porcelain,.35f)));
            if(confirmSlot){ConfirmOverwrite();return;}
            if(discardingEdits || slotsVisible){EditorPrompt();return;}
            float side=EditorSide,divide=w-side;
            float left=EditorLeft,span=EditorSpan;
            Fill(new Rect(divide,85,side,h-85),Night);
            Fill(new Rect(-area.x/unit,(area.yMax-Screen.height)/unit,Screen.width/unit,85+(Screen.height-area.yMax)/unit),Porcelain);
            if(PaperAction(new Rect(7,0,136,81),"Back",Glyph.Back)){LeaveEditor();return;}
            Crest(Square(180,42,54),deck);
            Text(new Rect(223,6,w-938,68),Title(deck).ToUpperInvariant(),35,Slate,TextAnchor.MiddleLeft,menuFont,single:true);
            bool edited=Edited;
            string listTitle=editSlot==0 && draft.Suggested?draft.BuildName:SlotName(deck,editSlot);
            if(PaperAction(new Rect(w-704,8,194,65),listTitle,Glyph.Down))
            {slotsVisible=true;return;}
            if(ToolButton(new Rect(w-502,9,65,65),Glyph.Undo,draft.CanUndo)){draft.Undo();RefreshCards();return;}
            if(ToolButton(new Rect(w-434,9,65,65),Glyph.Redo,draft.CanRedo)){draft.Redo();RefreshCards();return;}
            if(ToolButton(new Rect(w-364,8,116,65),Glyph.Again,!draft.Original,"Reset"))
            {draft.Reset();RefreshCards();return;}
            var save=new Rect(w-240,11,218,61);
            string problem=draft.Problem;
            string saveLabel=edited || (editSlot>0&&!PlayerPrefs.HasKey(ListKey(deck,editSlot))) ? "Save & equip":"Use deck";
            if(problem==null)
            {
                if(Primary(save,saveLabel,deck,22,edited?Glyph.Save:Glyph.Check)){SaveBuild();return;}
            }
            else Caption(save,saveLabel,Glyph.Lock,22,MutedInk);

            float nav=Mathf.Min(span*.585f,500);
            for(int i=0;i<filters.Length;i++)
            {
                float step=nav/5;
                var r=new Rect(left+i*step,94,step-3,58);
                if(Plain(r,filters[i],Glyph.None,21,i==editorFilter))
                {editorFilter=i;editorPage=0;GUI.FocusControl(null);RefreshCards();return;}
                if(i==editorFilter)Fill(new Rect(r.x+12,r.yMax-3,r.width-24,3),Gold,1.5f);
            }
            float start=left+nav+12;
            Mark(start+14,123,27,Glyph.Search,Mist);
            string word=WriteIn(new Rect(start+31,97,span-nav-91,52),search,"Name or effect","card-search",46);
            if(search.Length>0 && Plain(new Rect(divide-72,89,69,69),"",Glyph.Close))word="";
            if(word!=search){search=word;editorPage=0;RefreshCards();}
            if(visible.Count==0)
            {
                Text(new Rect(left,h*.43f,span,60),"No matching cards",31,White);
                if(Key(new Rect(left+span/2-100,h*.43f+73,200,63),"Clear filters"))
                {editorFilter=0;search="";inList=false;RefreshCards();return;}
            }
            for(int i=0;i<PerPage && editorPage*PerPage+i<visible.Count;i++)
            {
                var entry=visible[editorPage*PerPage+i];
                var (tile,print,name,count)=EditorCell(i);
                bool current=entry==highlight;
                if(current || Hover(tile))Fill(tile,Opacity(Panel,current?.85f:.55f),9);
                PaintCard(print,entry.Card,deck,current);
                if(Event.current.type==EventType.Repaint)
                {
                    Text(name,EditorName(entry.Name,name.width),EditorNameSize,current?Gold:White,fit:true);
                    bool extra=entry.Card.Extra;
                    Text(count,EditorQuantity(extra,entry.Count),EditorCountSize,entry.Count==0?Dim:extra?Ice:Mist,single:true);
                }
                if(Tap(tile)){highlight=entry;Sound("tap");GUI.FocusControl(null);return;}
            }
            float foot=h-72;
            if(Plain(new Rect(left,foot,143,62),"In deck",inList?Glyph.Check:Glyph.Decks,21,inList))
            {inList=!inList;editorPage=0;RefreshCards();return;}
            if(Plain(new Rect(left+148,foot,141,62),sortByName?"A to Z":"By type",Glyph.Sort,21))
            {sortByName=!sortByName;editorPage=0;RefreshCards();return;}
            if(Plain(new Rect(left+294,foot,176,62),"Builds",Glyph.Copy,22))
            {slotsVisible=true;return;}
            int pages=Math.Max(1,(visible.Count+PerPage-1)/PerPage);
            if(ToolButton(new Rect(divide-237,foot-7,80,76),Glyph.Left,pages>1))
            {editorPage=(editorPage+pages-1)%pages;RefreshCards();return;}
            Text(new Rect(divide-164,foot,72,62),(editorPage+1)+" / "+pages,22,Mist);
            if(ToolButton(new Rect(divide-99,foot-7,81,76),Glyph.Right,pages>1))
            {editorPage=(editorPage+1)%pages;RefreshCards();return;}
            DeckDetails(divide+23,side-46,problem);
        }

        void DeckDetails(float x,float width,string problem)
        {
            var left=TextAnchor.MiddleLeft;
            string deck=draft.Family;
            Mark(x+15,120,27,Glyph.Edit,Gold);
            string hint=draft.Suggested?draft.BuildName:editSlot==0?"Name your copy":"Build "+editSlot;
            editName=WriteIn(new Rect(x+40,95,width-40,47),editName,hint,"list-title",18)
                .Replace("\n","").Replace("\r","");
            float pad=Mathf.Max(0,(h-680)*.24f);
            float y=160+pad;
            if(highlight!=null)
            {
                var item=highlight;
                var c=item.Card;
                var r=new Rect(x,y,96,140);
                PaintCard(r,c,deck);
                string name=Short(item.Name);
                string grade=Art.Rarity(c);
                if(c.Extra)
                {
                    if(recipeFor!=c)
                    {
                        recipeFor=c;
                        recipeMethod=Method(deck)+"  ·  "+SummonGuide.Action(deck);
                        recipeGrade=grade+(SummonGuide.FromSecondTurn(deck,c)?"  ·  Your 2nd turn+":"");
                        recipeCopy=SummonGuide.Cost(deck,c);
                    }
                    Text(new Rect(x+114,y-4,width-114,42),name,31,White,left,caps,single:true);
                    Text(new Rect(x+114,y+35,width-114,29),recipeGrade,19,GradeColor(grade),left,single:true);
                    Text(new Rect(x+114,y+65,width-114,31),recipeMethod,21,Ice,left,single:true);
                }
                else
                {
                    Text(new Rect(x+114,y-4,width-114,68),name,31,White,left,caps,fit:true);
                    Text(new Rect(x+114,y+63,width-114,34),WithLoops(grade,c),21,GradeColor(grade),left,single:true);
                }
                if(c.Slug!=null)
                {
                    var m=Info(c);
                    Mark(x+124,y+119,21,Glyph.Attack,Gold);
                    Text(new Rect(x+140,y+98,67,41),m.Atk.ToString(),22,White,left);
                    Mark(x+214,y+119,21,Glyph.Guard,Ice);
                    Text(new Rect(x+228,y+98,65,41),m.Defense.ToString(),22,White,left);
                    Mark(x+296,y+119,20,Glyph.Level,Gold);
                    Text(new Rect(x+309,y+98,width-308,41),m.Level.ToString(),22,White,left,single:true);
                }
                else Text(new Rect(x+114,y+96,width-114,42),SpellLabel(c,deck),21,Ice,left,single:true);
                float controls=h-224-pad;
                if(c.Extra)
                {
                    float top=y+146, room=controls-top-8;
                    float costHeight=room*.49f;
                    string effect=Effect(c,deck);
                    const string paid="Costs a card from your hand. ";
                    if(effect.StartsWith(paid,StringComparison.Ordinal) && Book.EffectOf(c.Slug)?.Cost=="card")
                        effect=effect[paid.Length..];
                    Text(new Rect(x,top,width,costHeight),recipeCopy,21,Ice,left,normal,fit:true);
                    Text(new Rect(x,top+costHeight+3,width,room-costHeight),effect,22,White,left,normal,fit:true);
                }
                else EffectCopy(new Rect(x,y+157,width,controls-y-164),c,deck);
                bool change=false;
                if(CounterKey(x,controls,Glyph.Minus,item.Count>0))
                    change=draft.Change(item,-1);
                if(CounterKey(x+width-70,controls,Glyph.Plus,item.Count<item.Limit))
                    change=draft.Change(item,1);
                Text(new Rect(x+71,controls,width-142,35),item.Count+" / "+item.Limit,28,White);
                Text(new Rect(x+72,controls+34,width-144,28),c.Extra?"Extra copies":"Main copies",18,Mist);
                if(change){GUI.FocusControl(null);Sound("tap");RefreshCards();}
            }
            Fill(new Rect(x,h-143,width,1.5f),Line);
            Text(new Rect(x,h-137,width*.54f,42),"Main  "+draft.Main+" / "+draft.MainSize,24,draft.Main==draft.MainSize?White:Gold,left);
            Text(new Rect(x+width*.54f,h-137,width*.46f,42),"Extra  "+draft.Extra+" / "+draft.ExtraSize,23,
                draft.Extra>draft.ExtraSize?Gold:White,TextAnchor.MiddleRight);
            string Total(DeckList.Group category,string noun)
            {
                int n=draft.Total(category);
                return n+" "+noun+(n==1?"":"s");
            }
            var totals=Total(DeckList.Group.Monster,"monster")+"    "+Total(DeckList.Group.Spell,"spell")+"    "+Total(DeckList.Group.Trap,"trap");
            Text(new Rect(x,h-94,width,29),totals,19,Mist,left,normal,single:true);
            string warning=problem;
            if(!string.IsNullOrEmpty(editProblem))warning=editProblem;
            if(warning==null && draft.Extra>0)
            {
                var spell=draft.Cards.FirstOrDefault(e=>e.Card.Kind=="make");
                if(spell?.Count==0)warning="No "+spell.Name+" for "+Method(deck)+".";
            }
            Text(new Rect(x,h-64,width,55),warning??(draft.Starters+" starters    ·    "+(Edited?"Unsaved edits":"Ready to play")),20,warning==null?Ice:Gold,left,normal,fit:true);
        }

        bool CounterKey(float x,float y,Glyph glyph,bool can)
        {
            var r=Square(x+35,y+32,72);
            bool active=can&&(Hover(r)||Pressed(r));
            Fill(Inset(r,1),can?(active?Gold:Porcelain):Panel,35);
            Mark(x+35,y+32,35,glyph,can?Slate:Dim);
            return can&&Tap(Inset(r,-6));
        }

        void EditorPrompt()
        {
            Fill(new Rect(0,0,w,h),Shade);
            if(discardingEdits)
            {
                var rect=new Rect(w/2-276,h/2-111,552,222);
                if(OutsidePopup(rect)){discardingEdits=false;return;}
                PanelBox(rect,Gold);
                Text(new Rect(rect.x+22,rect.y+20,508,68),"Discard unsaved changes?",36,White,TextAnchor.MiddleCenter,caps,single:true);
                Text(new Rect(rect.x+20,rect.y+84,512,36),"Your last saved list will stay intact.",22,Mist,TextAnchor.MiddleCenter,normal);
                if(CancelKey(new Rect(rect.x+25,rect.y+137,243,62),"Keep editing",Glyph.Edit)){discardingEdits=false;return;}
                if(Key(new Rect(rect.x+284,rect.y+137,243,62),"Discard",false,23,Glyph.Close))
                {discardingEdits=false;FinishEditing(changeSlot);}
                return;
            }
            var box=saveAs?new Rect(w/2-290,h/2-228,580,456):new Rect(w/2-319,h/2-278,638,556);
            if(OutsidePopup(box)){slotsVisible=saveAs=false;return;}
            PanelBox(box,Tone(draft.Family));
            Text(new Rect(box.x+25,box.y+15,425,60),saveAs?"Replace a saved build":"Choose a build",35,White,TextAnchor.MiddleLeft,caps,single:true);
            if(Plain(new Rect(box.xMax-97,box.y+1,92,80),"",Glyph.Close)){slotsVisible=saveAs=false;return;}
            for(int i=0;i<=SlotCount;i++)
            {
                bool present=i==0||PlayerPrefs.HasKey(ListKey(draft.Family,i));
                string title=present?SlotName(draft.Family,i):"New build "+i;
                var r=new Rect(box.x+22,box.y+86+i*82,box.width-44,73);
                if(saveAs && i==0)
                {
                    Text(r,"All three builds are in use. Choose one to replace.",21,Gold);
                    continue;
                }
                if(i==editSlot || Hover(r))Fill(r,Panel,6);
                Mark(r.x+35,r.center.y,30,present?Glyph.Decks:Glyph.Plus,Gold);
                Text(new Rect(r.x+64,r.y,r.width-220,r.height),title,24,White,TextAnchor.MiddleLeft,single:true);
                string state=saveAs?"Overwrite":i==ActiveSlot(draft.Family)?"Equipped":i==editSlot?"Editing":present?"Open":"Create";
                Text(new Rect(r.xMax-147,r.y,127,r.height),state,20,saveAs?Gold:Mist,TextAnchor.MiddleRight);
                if(!Tap(r))continue;
                if(saveAs) {replaceSlot=i;confirmSlot=true;slotsVisible=false;return;}
                slotsVisible=false;
                if(i!=editSlot || (i==0 && draft.Suggested))LeaveEditor(i);
                return;
            }
            if(saveAs)return;
            var trial=new Rect(box.x+22,box.y+426,box.width-44,105);
            Fill(trial,Hover(trial)||Pressed(trial)?Panel:Night,6);
            Mark(trial.x+34,trial.center.y,32,Glyph.Copy,Gold);
            Text(new Rect(trial.x+66,trial.y+5,320,37),draft.BuildName,25,Gold,TextAnchor.MiddleLeft,single:true);
            Text(new Rect(trial.x+66,trial.y+42,trial.width-91,60),draft.Plan,20,Mist,TextAnchor.UpperLeft,normal,fit:true);
            Text(new Rect(trial.xMax-202,trial.y+5,180,35),"Try a copy",21,White,TextAnchor.MiddleRight);
            if(Tap(trial)){slotsVisible=false;LeaveEditor(NewCopy);}
        }

        int replaceSlot;
        bool confirmSlot;
        void ConfirmOverwrite()
        {
            var box=new Rect(w/2-253,h/2-109,506,218);
            if(OutsidePopup(box)){confirmSlot=saveAs=false;return;}
            PanelBox(box,Gold);
            Text(new Rect(box.x+26,box.y+17,454,58),"Replace "+SlotName(draft.Family,replaceSlot)+"?",36,White,TextAnchor.MiddleCenter,caps,single:true);
            Text(new Rect(box.x+26,box.y+80,454,40),"This replaces the saved card counts.",22,Mist);
            if(CancelKey(new Rect(box.x+26,box.y+133,216,62),"Cancel",Glyph.Back)){confirmSlot=saveAs=false;return;}
            if(Key(new Rect(box.x+264,box.y+133,216,62),"Replace",false,23,Glyph.Save))
            {confirmSlot=false;StoreBuild(replaceSlot);}
        }

        void EditorBack()
        {
            if(confirmSlot || slotsVisible || discardingEdits){confirmSlot=slotsVisible=discardingEdits=saveAs=false;return;}
            LeaveEditor();
        }
    }
}
