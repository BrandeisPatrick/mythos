using UnityEngine;

namespace Mythos
{
    public sealed partial class MythosGame
    {
        // Leave the bottom strip free for the bakery and nearby encounters.
        const int NoStick=-2,MouseStick=-1;
        const float StickRadius=94,StickHit=102,StickTravel=62;
        Vector2 StickHome => new(154,h-218);
        Rect StickArea => Square(stickCentre.x,stickCentre.y,StickHit*2);
        Rect StickReach => new(8,h-376,310,252);
        int stickPointer=NoStick;
        Rect stickFrame;
        Vector2 stickAxis,stickOrigin,stickCentre;
        bool stickDragging,keyboardWalking,shoreTouch;
        float stickUntil;
        bool abandonRun,pressedAbandon;
        string pressedMarker;
        Vector2 markerOrigin;

        float StickVisibility => keyboardWalking?0:stickDragging?1:
            1-Mathf.SmoothStep(0,1,(Time.unscaledTime-stickUntil)/.28f);

        void GuideStick(bool show)
        {
            if(stickDragging)return;
            stickCentre=StickHome;
            stickUntil=show && !keyboardWalking?Time.unscaledTime+1.9f:-1;
        }

        void ReleaseStick()
        {
            if(stickDragging)stickUntil=Time.unscaledTime+.42f;
            stickDragging=false;
            stickPointer=NoStick;
            stickAxis=Vector2.zero;
        }

        void UseStoryKeys()
        {
            ReleaseStick();
            pressedMarker=null;
            keyboardWalking=true;
            stickUntil=-1;
        }

        void CancelStoryInput()
        {
            ReleaseStick();
            pressedAbandon=false;
            pressedVisit=-1;
            pressedRival=null;
            pressedMarker=null;
            waitForRelease=true;
        }

        // Badges identify rivals without rerouting the traveler. Follow the
        // original deck even when the marker moves between press and release.
        void ReadMarker()
        {
            int seat=campaign.Rivals.IndexOf(pressedMarker);
            if(seat<0 || ShowSafety || warnedSite>=0)return;
            var at=island.Heroes[seat+1].position;
            at.y=0;
            int region=island.Terrain.Region(at),count=island.Terrain.Centers.Length;
            var place=at.sqrMagnitude<16?"Island center":PlaceName(region%count,region>=count);
            string how=IslandView.AtStation(campaign)?"Use the arrows to choose":
                QuayOpen?"Meet at Duel station":"Approach to duel";
            Notice(Title(pressedMarker)+"   ·   "+place+"   ·   "+how);
            showUntil=Time.unscaledTime+2.6f;
        }

        void StoryPress(Vector2 point,int pointer)
        {
            pressedVisit=-1;
            pressedRival=null;
            pressedMarker=null;
            dismissingRisk=false;
            if(TidePress(point))return;
            if(point.y>=95 && point.y<h-112 && !ShowSafety)
            {
                if(island.Overview)
                    for(int i=0;i<MapSites;i++)if(SiteHit(i).Contains(point))return;
                int badge=RivalAt(point);
                if(badge>0)
                {
                    pressedMarker=campaign.Rivals[badge-1];
                    markerOrigin=point;
                }
            }
            if(!island.Overview && StickReach.Contains(point))
            {
                if(shoreHelp && StickVisibility<=0 && RivalAt(point)<0)shoreHelp=false;
                stickPointer=pointer;
                stickFrame=area;
                stickOrigin=point;
                return;
            }
            // Scenery, crests and the ends of map callouts are for looking.
            // Only a named destination or the safety button can start a route.
            pressedRival=island.Overview?null:CurrentRival;
            if(point.y>=95 && PressVisit(point))return;
            if(shoreHelp && point.y>=95 && point.y<h-126 && RivalAt(point)<0)
            {
                shoreHelp=false;
                GuideStick(false);
            }
        }

        void SteerStick(Vector2 point)
        {
            var delta=point-stickOrigin;
            delta.y=-delta.y;
            float length=delta.magnitude;
            if(!stickDragging)
            {
                // A touch anywhere in the resting area is harmless until it
                // moves. Keep the full circle above the visit and duel row.
                if(length<12)return;
                stickDragging=true;
                keyboardWalking=false;
                stickCentre=new Vector2(Mathf.Clamp(stickOrigin.x,StickHit,250),
                    Mathf.Clamp(stickOrigin.y,h-320,h-218));
            }
            stickAxis=length<12?Vector2.zero:delta.normalized*Mathf.Lerp(.29f,1,Mathf.InverseLerp(12,StickTravel,length));
        }

        Vector2 ReadStoryControls()
        {
            int touches=Input.touchCount;
            var touch=touches==1?Input.GetTouch(0):default;
            if(!Application.isFocused || unit<=0 || area!=Screen.safeArea || touches>1 ||
                touches==1 && touch.phase==TouchPhase.Canceled)
            {
                CancelStoryInput();
                return Vector2.zero;
            }
            int pointer=touches==1?touch.fingerId:MouseStick;
            Vector2 screen=touches==1?touch.position:(Vector2)Input.mousePosition;
            var point=new Vector2((screen.x-area.x)/unit,(area.yMax-screen.y)/unit);
            bool began=Input.GetMouseButtonDown(0) || touches==1 && touch.phase==TouchPhase.Began;
            bool held=touches==1?touch.phase!=TouchPhase.Ended:
                Input.GetMouseButton(0) && !Input.GetMouseButtonUp(0) &&
                new Rect(0,0,Screen.width,Screen.height).Contains(screen);

            if(stickPointer!=NoStick && (island.Overview || stickFrame!=area || pointer!=stickPointer || !held))
                ReleaseStick();
            if(began)StoryPress(point,pointer);
            if(pressedMarker!=null)
            {
                if((point-markerOrigin).sqrMagnitude>=12*12)pressedMarker=null;
                else if(!held)
                {
                    if(Input.GetMouseButtonUp(0) || touches==1 && touch.phase==TouchPhase.Ended)ReadMarker();
                    pressedMarker=null;
                }
            }
            if(!held)ReleaseStick();
            bool right=Input.GetKey(KeyCode.D)||Input.GetKey(KeyCode.RightArrow);
            bool left=Input.GetKey(KeyCode.A)||Input.GetKey(KeyCode.LeftArrow);
            bool up=Input.GetKey(KeyCode.W)||Input.GetKey(KeyCode.UpArrow);
            bool down=Input.GetKey(KeyCode.S)||Input.GetKey(KeyCode.DownArrow);
            if(right || left || up || down)
            {
                UseStoryKeys();
                return new Vector2((right?1:0)-(left?1:0),(up?1:0)-(down?1:0)).normalized;
            }
            if(stickPointer!=NoStick)SteerStick(point);
            return stickAxis;
        }

        // On a pitched orthographic camera a forward step projects shorter than
        // a sideways step. Match the visible heading while keeping ground speed.
        Vector3 WalkDirection(Vector2 axis)
        {
            var eye=board.Eye.transform;
            var right=Vector3.ProjectOnPlane(eye.right,Vector3.up).normalized;
            var forward=Vector3.Cross(right,Vector3.up);
            float pitch=Mathf.Max(.35f,Mathf.Abs(eye.forward.y));
            return (right*axis.x+forward*(axis.y/pitch)).normalized;
        }

        Vector3 ManualStep(Vector3 position,Vector3 direction)
        {
            // Stay on the open side of a wall when the thumb points along it.
            var next=position+direction*.24f;
            var x=new Vector3(next.x,0,position.z);
            var z=new Vector3(position.x,0,next.z);
            var terrain=island.Terrain;
            bool across=terrain.Open(x),ahead=terrain.Open(z);
            if(across && ahead && terrain.Open(next))return next;
            if(across && Mathf.Abs(direction.x)>.3f && (!ahead || Mathf.Abs(direction.x)>=Mathf.Abs(direction.z)))return x;
            if(ahead && Mathf.Abs(direction.z)>.3f)return z;
            return position;
        }

        bool CoversStick(Rect rect) => !island.Overview && StickVisibility>0 && StickArea.Overlaps(rect);

        Rect ClearStick(Rect crest,ref bool edge)
        {
            if(!CoversStick(crest))return crest;
            edge=true;
            bool left=StickArea.xMin>=50 && crest.center.x<stickCentre.x;
            crest.center=new Vector2(left?29:StickArea.xMax+24,crest.center.y);
            return crest;
        }

        void DrawStick()
        {
            if(Event.current.type!=EventType.Repaint || StickVisibility<=0)return;
            var centre=stickCentre;
            bool down=stickDragging;
            var ink=GUI.color;
            GUI.color=Opacity(ink,ink.a*StickVisibility);
            Fill(Square(centre.x,centre.y,StickRadius*2),Opacity(Carbon,down?.57f:.41f),StickRadius);
            Mark(centre.x,centre.y,StickRadius*2.13f,Glyph.Ring,Opacity(White,down?.44f:.25f));
            var original=GUI.matrix;
            for(int i=0;i<4;i++)
            {
                GUI.matrix=original*Matrix4x4.TRS(centre,Quaternion.Euler(0,0,i*90),Vector3.one);
                Mark(0,-68,28,Glyph.Ready,Opacity(White,.92f));
            }
            GUI.matrix=original;
            var cap=centre+new Vector2(stickAxis.x,-stickAxis.y)*StickTravel;
            Fill(Square(cap.x,cap.y,65),Opacity(Carbon,.58f),33);
            Fill(Square(cap.x,cap.y,57),down?Gold:Opacity(White,.88f),29);
            GUI.color=ink;
        }

        void AskAbandonRun()
        {
            if(campaign==null || campaign.Over || introduction)return;
            CancelStoryInput();
            warnedSite=-1;
            abandonRun=true;
            Sound("tap");
        }

        void AnswerAbandonRun(bool confirm)
        {
            if(!abandonRun)return;
            abandonRun=false;
            CancelStoryInput();
            if(!confirm || campaign==null || campaign.Over || introduction)return;
            if(!preview)
            {
                PlayerPrefs.DeleteKey(IslandKey);
                PlayerPrefs.Save();
            }
            Home();
        }

        void AbandonPrompt()
        {
            // In a duel, put both choices above the original Abandon button.
            // A second tap on the menu row must never erase the run.
            var box=new Rect(w*.5f-265,h*.5f-(page==Page.Duel?163:132),530,264);
            Fill(new Rect(0,0,w,h),Shade);
            PanelBox(box,TideInk);
            Text(new Rect(box.x+26,box.y+14,478,57),"Abandon this run?",38,White,TextAnchor.MiddleLeft,caps,single:true);
            string progress="Day "+campaign.Day+"   /   "+Title(campaign.Player);
            Text(new Rect(box.x+26,box.y+73,478,31),progress,21,Gold,TextAnchor.MiddleLeft,single:true);
            Text(new Rect(box.x+26,box.y+105,478,47),"This deletes your island save.\nYour decks and quick duel stay saved.",21,Mist,TextAnchor.MiddleLeft,normal,fit:true);
            if(CancelKey(new Rect(box.x+24,box.y+164,229,76),"Keep run",Glyph.Back) || OutsidePopup(box))
            {AnswerAbandonRun(false);return;}
            var erase=new Rect(box.x+269,box.y+164,237,76);
            Caption(ButtonFace(erase,Panel),"Abandon run",Glyph.Close,23,TideInk);
            var e=Event.current;
            if(e.type==EventType.MouseDown)pressedAbandon=e.button==0 && erase.Contains(e.mousePosition);
            if(e.type==EventType.Ignore || Input.touchCount>1 ||
               Input.touchCount==1 && Input.GetTouch(0).phase==TouchPhase.Canceled)pressedAbandon=false;
            if(Tap(erase) && pressedAbandon)AnswerAbandonRun(true);
        }
    }
}
