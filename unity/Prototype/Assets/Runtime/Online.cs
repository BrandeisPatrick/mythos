using System;
using Mythos.Rules;
using UnityEngine;

namespace Mythos.Prototype
{
    /// <summary>
    /// A duel against a friend by room code: Host or Join, show <see cref="Code"/> and <see cref="Why"/>, and when <see cref="Ready"/> comes put the duel on the table with
    /// game.Play(duel, place, Online.Line). A rematch comes through Ready as well. The rest (broken lines, leaving, giving up) happens in here, see Room.cs and Talk.cs.
    /// </summary>
    public static class Online
    {
        /// <summary>Where the relay stands, for example "wss://mythos-room.NAME.workers.dev/room". Empty: playing with a friend is not switched on. See server/room/README.md.</summary>
        const string Address = "";

        /// <summary>Off: no room. Calling: the room is being opened or entered. Waiting: the code can be given to the friend. Joined: both are there. Lost: it is over or did not work, Why says why.</summary>
        public enum State { Off, Calling, Waiting, Joined, Lost }
        /// <summary>Only for pictures of the Friend page: shows a room without a line.</summary>
        public static bool Pretend;
        public static State Now { get; private set; }
        /// <summary>The five letters of the room, or null.</summary>
        public static string Code { get; private set; }
        /// <summary>One plain sentence for the player, or null.</summary>
        public static string Why { get; private set; }
        /// <summary>A duel begins, the first one or a rematch. The local player is always side 0.</summary>
        public static event Action<Session> Ready;

        /// <summary>Is there a relay to call?</summary>
        public static bool On => Url != null;
        /// <summary>What the duel has to know of the line. Give it to MythosGame.Play.</summary>
        public static IFriendLine Line { get; } = new Ends();

        static Room room;
        static Wire wire;
        static Session fresh;
        static string url;
        static string Url
        {
            get
            {
                if (url != null) return url == "" ? null : url;
                url = Address;
                var a = Environment.GetCommandLineArgs(); // for tests: -relay ws://127.0.0.1:8787/room
                int i = Array.IndexOf(a, "-relay");
                if (i >= 0 && i + 1 < a.Length) url = a[i + 1];
                return url == "" ? null : url;
            }
        }

        /// <summary>Opens a room. Its code is there as soon as Now is Waiting.</summary>
        public static void Host(string deck) => Call(null, deck);

        /// <summary>Enters a friend's room. Small letters, spaces and dashes in the code do not matter.</summary>
        public static void Join(string code, string deck)
        { if (Pretend) { Code = code; Now = State.Joined; return; }
            var (clean, why) = Room.Clean(code);
            if (On && why != null) { Leave(); Fail(why); } else Call(clean, deck); // without a relay no code helps: say that first
        }

        /// <summary>Leaves the room. In the middle of a duel that is giving up.</summary>
        public static void Leave()
        {
            room?.Leave();
            room = null;
            fresh = null;
            Now = State.Off;
            Code = Why = null;
        }

        static void Call(string code, string deck)
        {
            Leave();
            if (!On) { Fail("Playing with a friend is not switched on yet."); return; }
            if (Book.Data == null) Book.Load(Resources.Load<TextAsset>("mythos-data").text); // the game has not woken yet
            Pump.Wake();
            string to = Url;
            room = new Room(() => wire = new Wire(to), code, deck, Pump.Time);
            room.Talk.Ready += duel => fresh = duel; // told outside of the conversation: a fault in a screen is not the friend's
            Code = code;
            Now = State.Calling;
        }

        static void Fail(string why) { Now = State.Lost; Why = why; }

        static void Tick(double time)
        {
            if (room == null) return;
            if (room.Why == null) room.Tick(time);
            if (fresh is Session duel)
            {
                fresh = null;
                Now = State.Joined;
                Why = null;
                Ready?.Invoke(duel);
                if (room == null) return; // the screen has left at once
            }
            Code = room.Code;
            if (room.Why != null) { if (Now != State.Lost) Fail(room.Why); }
            else if (!room.Talk.Begun)
            {
                Now = !room.Seated ? State.Calling : room.Host && room.Talk.Theirs == null ? State.Waiting : State.Joined;
                Why = room.Broken ? "The connection is broken. Trying again…" : !room.Host && room.Seated && !room.Here ? "Your friend has left the game for a moment. It begins when they are back." : null;
            }
        }

        sealed class Ends : IFriendLine
        {
            public float? Left => room?.Why == null && room?.Talk.Left is double s ? (float)s : (float?)null;
            public bool Broken => room != null && room.Broken;
            public bool Open => room != null && room.Why == null;
            public string Why => room?.Why ?? "Your friend has left.";
            public bool Asked => room != null && room.Talk.Asked;
            public bool Asking => room != null && room.Talk.Asking;
            public void GiveUp() => room?.Talk.GiveUp();
            public void Again() => room?.Talk.Again();
            public void Leave() => Online.Leave();
        }

        /// <summary>Looks at the line in every frame, also while the duel stands still behind its menu.</summary>
        sealed class Pump : MonoBehaviour
        {
            static Pump me;
            static double last;
            /// <summary>Seconds that also go by while the device sleeps, and never go back.</summary>
            public static double Time => last = Math.Max(last, (DateTime.UtcNow - DateTime.UnixEpoch).TotalSeconds);
            public static void Wake()
            {
                if (me) return;
                me = new GameObject("Line to a friend").AddComponent<Pump>();
                DontDestroyOnLoad(me.gameObject);
            }
            void Update() => Tick(Time);
            void OnApplicationQuit()
            {
                Online.Leave();
#if !UNITY_WEBGL || UNITY_EDITOR
                wire?.Ended.Wait(400); // so that the friend hears it at once instead of waiting a minute
#endif
            }
        }
    }
}
