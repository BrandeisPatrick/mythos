using System.Collections;
using UnityEngine;

namespace Mythos.Prototype
{
    /// <summary>The game's own pages, opened from our home: the decks, the lessons, the cards. When the game says it is done, our home comes back; after a practice duel the lessons do.</summary>
    public partial class Boot
    {
        public enum Guest { Decks, Lessons, Cards }
        Guest visiting; bool away, played;
        IEnumerator Visit(Guest r)
        {
            yield return Wake(); Rest(); yield return Files.Picture("ui/court.jpg", false, t => MythosGame.Ringed = t, true); yield return Files.Picture("ui/plain.jpg", false, t => MythosGame.Plain_ = t, true); visiting = r; played = false; away = true; Turn("game", () => { }); Eye.enabled = false; gameObject.AddComponent<Veil>(); game.Visit(r == Guest.Decks ? MythosGame.Room.Decks : r == Guest.Lessons ? MythosGame.Room.Lessons : MythosGame.Room.Cards, Mine);
        }
        void Visiting() // each picture: is the game still at it?
        {
            if (!away || Busy) return; if (game.Dueling) played = true; if (!game.Done) return; var r = visiting; bool again_ = played && r == Guest.Lessons; away = false; game.Wait(); if (again_) { played = false; Go(() => Visit(Guest.Lessons), null); } else Go(HomePage, null);
        }
        /// <summary>The game draws over everything of ours; this brings its page out of the white.</summary>
        sealed class Veil : MonoBehaviour
        {
            float a = 1.15f; void Update() { a -= Mathf.Min(Time.unscaledDeltaTime, .034f) / .28f; if (a <= 0) Destroy(this); }
            void OnGUI() { if (Event.current.type != EventType.Repaint) return; GUI.depth = -100; GUI.color = new Color(Ui.Paper.r, Ui.Paper.g, Ui.Paper.b, Mathf.Clamp01(a)); GUI.DrawTexture(new Rect(0, 0, Screen.width, Screen.height), Texture2D.whiteTexture); }
        }
        void Return() { away = false; if (Eye) Eye.enabled = true; if (game && game.Loaded && station == null) game.Wait(); } // whoever opens another page takes the glass back
    }
}
