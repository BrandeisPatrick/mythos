using System;
using System.Collections.Generic;
using System.Linq;
using Mythos.Rules;
using UnityEngine;

namespace Mythos
{
    /// <summary>
    /// The game's own pages as guests in another program: it opens the decks, the lessons or the cards, and takes the screen back when the game is done.
    /// Without MYTHOS_LANDS nothing here changes the game.
    /// </summary>
    public sealed partial class MythosGame
    {
        Session given;
        Session Given()
        {
            var session=given;
            given=null;
            return session;
        }
        partial void Offer(List<string> all);

#if !MYTHOS_LANDS
        const bool Returned=false;
        static string PracticeLine(string deck) => null;
        static bool Papered(bool ring,string stand=null) => false;
        static Color? Hue(string deck,bool letters) => null;
#else
        public enum Room { Decks, Lessons, Cards }
        /// <summary>The decks that can be chosen, in their order. Set before the game wakes. Null: all.</summary>
        public static string[] Offered;
        /// <summary>White backdrops for the pages, one with a ring in the middle and one plain. Null: the game's own.</summary>
        public static Texture Ringed, Plain_;
        /// <summary>The colour of a deck on the white pages, and the letters on it. Null: the game's own.</summary>
        public static Func<string,bool,Color?> Colours;
        static Color? Hue(string deck,bool letters) => pale && Colours!=null?Colours(deck,letters):null;
        bool Papered(bool ring,string stand=null)
        {
            var picture=ring?Ringed:Plain_;
            if(!pale || !picture)return false;
            var screen=new Rect(-area.x/unit,(area.yMax-Screen.height)/unit,Screen.width/unit,Screen.height/unit);
            GUI.DrawTexture(screen,picture,ScaleMode.ScaleAndCrop);
            if(stand!=null)
            {
                float tall=h*.66f-62;
                GUI.DrawTexture(new Rect(w*.5f-tall*.6f,72,tall*1.2f,tall),art.Large("lobby/"+stand.ToLowerInvariant(),this),ScaleMode.ScaleToFit);
            }
            return true;
        }
        bool Returned => page==Page.Home;
        /// <summary>The player has left the page that was opened, or nothing was opened.</summary>
        public bool Done => page==Page.Home || page==Page.Away;
        public bool Dueling => page==Page.Duel || page==Page.Result;
        public bool Quiet
        {
            get => muted;
            set
            {
                muted=value;
                PlayerPrefs.SetInt("quiet",muted?1:0);
                PlayerPrefs.Save();
                if(muted)Hush();
            }
        }
        public void Cue(string name) => Sound(name);

        public void Visit(Room room,string deck)
        {
            Venue.Now=null;
            campaign=null;
            match=null;
            enabled=true;
            LoadLobbyDecks();
            if(decks.Contains(deck))mine=deck;
            board.Eye.clearFlags=CameraClearFlags.SolidColor;
            board.Eye.depth=0;
            board.Eye.cullingMask=~(1<<5);
            board.Eye.enabled=true;
            if(room==Room.Decks)OpenDecks(Page.Player);
            else if(room==Room.Cards)OpenAlbum(mine);
            else PracticeHub();
        }

        /// <summary>Starts a duel that somebody else has dealt, with a friend for instance.</summary>
        public void Play(Session ready,Venue place)
        {
            given=ready;
            Play(ready.Decks[0],ready.Decks[1],place);
        }

        partial void Offer(List<string> all)
        {
            if(Offered==null)return;
            all.RemoveAll(deck=>!Offered.Contains(deck));
            all.Sort((a,b)=>Array.IndexOf(Offered,a)-Array.IndexOf(Offered,b));
        }
        /// <summary>The plates over the table in white too. The start parameter -dark brings the dark ones back.</summary>
        public static bool LightTable = Array.IndexOf(Environment.GetCommandLineArgs(),"-dark")<0;
        partial void Daylight(ref bool on) => on=page!=Page.Island && (page!=Page.Duel || LightTable || Time.unscaledTime<meetingUntil);
        static string PracticeLine(string deck) => deck switch {
            "Dragon"=>"Fuse a rider and a dragon.",
            "Racer"=>"Add levels to reach 7.",
            "Bird"=>"Stack two monsters.",
            "Garden"=>"Offer two to grow a giant.",
            _=>null
        };
#endif
    }
}
