using UnityEngine;

namespace Mythos
{
    /// <summary>
    /// A place outside the game's own arenas that lends its ground to a duel. The rules, the board, the cards and the
    /// movements stay the game's; the venue brings the floor, the two duelists and the way back.
    /// </summary>
    public abstract class Venue
    {
        /// <summary>Where the next duel stands. Null: the game's own arenas and its island.</summary>
        public static Venue Now;
        public abstract string Title { get; }
        /// <summary>The words on the button that leads back.</summary>
        public abstract string Back { get; }
        /// <summary>The feet and height of a rival who stands at the board, in table units, as a target for direct attacks. Null: the life badge alone is the target.</summary>
        public abstract Transform Rival { get; }
        public abstract float RivalHeight { get; }
        /// <summary>Called once per duel, with the empty board. Ground goes under the mount.</summary>
        internal abstract void Stand(Board board, Transform mount);
        /// <summary>0 to 1 while the two walk to their places.</summary>
        internal abstract void Unfold(float t);
        /// <summary>The words on the key beside the menu, for a venue whose board can be folded away. Null: no such key.</summary>
        public virtual string Fold => null;
        public virtual void Folded() { }
        /// <summary>A second way out on the page after a duel, and what it prepares before the venue is left. Null: no such way.</summary>
        public virtual string Other => null;
        public virtual void Others() { }
        public abstract void Ended(int? winner);
        public abstract void Leave();
    }

    public sealed partial class MythosGame
    {
        /// <summary>Starts a duel between two decks on the ground of a venue.</summary>
        public void Play(string deck, string rival, Venue place)
        {
            Venue.Now=place;
            enabled=true;
            campaign=null;
            mine=deck;
            theirs=rival;
            StartGame();
        }

        /// <summary>Loaded and out of sight: the venue owns the screen.</summary>
        public void Wait()
        {
            page=Page.Away;
            Time.timeScale=1;
            AudioListener.pause=false;
            board.Eye.enabled=false;
            enabled=false;
        }
        public bool Loaded => board && decks!=null;
        public Board Board => board;
        Transform RivalSeat => Venue.Now!=null?Venue.Now.Rival:island?island.Rival:null;
        float RivalSize => Venue.Now!=null?Venue.Now.RivalHeight:IslandView.WalkerHeight*RivalSeat.lossyScale.y/IslandView.WalkerScale;
        bool FoldKey()
        {
            if(Venue.Now?.Fold is not string caption || !TableKey(new Rect(248,5,132,76),caption,Glyph.Eye))return false;
            Venue.Now.Folded();
            return true;
        }
        void Unfold(float t)
        {
            if(Venue.Now!=null)Venue.Now.Unfold(t);
            else island.Unfold(t);
        }
    }
}
