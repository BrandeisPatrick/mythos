// The conversation between the two devices of a duel against a friend. It knows nothing of sockets: it is given texts and gives texts back, and somebody tells it
// whether the other device can be reached. Everything that matters is numbered and kept until the other side has confirmed it, so a broken line loses and doubles nothing.
//   at   { v, who, n }   the first word on every new line: version, which conversation this is, and how many numbered words were heard
//   ok   { n }           heard up to this number
//   hi   { r, deck, seal }   numbered. I want duel number r with this deck; the seal hides my number for the seed
//   dice { d }           numbered. That number, shown only when the other side's seal is there: nobody can choose one that fits
//   do   { a, h }        numbered. A move and the sum of the table after it
//   quit { }             numbered. I give up
// The other side is a stranger: whatever does not fit ends the conversation, it is never guessed at.
using System;
using System.Collections.Generic;
using System.Linq;
using System.Security.Cryptography;
using System.Text;

namespace Mythos.Rules
{
    public sealed class Talk
    {
        /// Raise it whenever two versions of the game could no longer play one duel together. Cards, decks and effects count by themselves, see Version.
        public const int Protocol = 1;
        /// So long the friend may be away in the middle of a duel, in seconds.
        public const double Patience = 60;
        /// So long a word "I give up" waits to be confirmed.
        const double Farewell = 3;

        static string version;
        static object versionOf;
        /// The protocol and a sum over the game's data: two devices with other cards would soon see two different duels.
        public static string Version
        {
            get
            {
                if (version != null && versionOf == Book.Data) return version;
                var data = new JsonMap();
                foreach (var name in Book.Data.Names) if (name != "over") data.Put(name, Book.Data[name]); // how far a picture reaches over its frame changes no duel
                version = Protocol + "-" + Canon.Fnv(Json.Write(data));
                versionOf = Book.Data;
                return version;
            }
        }

        public readonly bool Host;
        public string Deck { get; private set; }
        /// The friend's deck, once they are there.
        public string Theirs { get; private set; }
        /// The duel that runs, or the last one.
        public Session Match { get; private set; }
        /// The number of the duel: 1, then one more for each rematch. Whoever opened the room begins the odd ones, the guest the even ones.
        public int Round { get; private set; }
        /// The friend would like another duel.
        public bool Asked { get; private set; }
        /// The local player would like another duel.
        public bool Asking => Match != null && mine != null && !mine.Begun;
        /// Why it is over: "left", "gone", "late", "cut", "version", "odd", "quiet" or null.
        public string Why { get; private set; }
        /// How many seconds the friend may still stay away, or null while they are there.
        public double? Left => away == null || Why != null ? (double?)null : Math.Max(0, Patience - (now - away.Value));
        public bool Begun => Match != null;

        /// A duel begins. The local player is side 0 in it.
        public event Action<Session> Ready;
        /// It is over, for this reason. Whoever owns the line says it to the relay and closes.
        public event Action<string> Ended;
        /// Whoever sits at the table is no player of this game. The room stays open, and the relay shows them out.
        public event Action Unfit;

        sealed class Deal { public int Round; public string Dice, Seal; public bool Begun; }
        sealed class Word { public int N; public string Text; }

        readonly Action<string> post;
        readonly Func<string> draw;
        readonly string who;
        string other;                 // which conversation the other side holds: the same one again after a break
        Deal mine, yours;
        int sent, heard;              // the last numbered word of this side, and the last one heard of the other
        readonly List<Word> open = new List<Word>();
        bool up;                      // the other side has said "at" on this line
        double now;
        double? away;
        int quit;                     // the number of the word "I give up" that is not confirmed yet
        double quitAt;

        /// post: takes a text to the other side, if there is a line. draw: gives 32 random hexadecimal digits.
        public Talk(bool host, string deck, Action<string> post, Func<string> draw = null)
        {
            if (!Known(deck)) throw new ArgumentException("Unknown deck");
            Host = host;
            Deck = deck;
            this.post = post;
            this.draw = draw ?? Dice;
            who = this.draw();
        }

        // ---- the line
        /// The relay says that the other device is there, on this line. Called again after every break, on either side.
        public void Meet()
        {
            if (Why != null) return;
            up = false;
            Say(new JsonMap { }, "at", ("v", Version), ("who", who), ("n", heard));
        }

        /// The other device cannot be reached just now.
        public void Part()
        {
            up = false;
            if (Begun && away == null) away = now;
        }

        /// The line of this device itself is broken: the friend is not to blame, so their time does not run.
        public void Alone()
        {
            up = false;
            away = null;
        }

        /// The other side has left the room for good. how: what they said, "gone" if they had waited long enough for this device.
        public void Leave(string how)
        {
            if (Why != null) return;
            if (!Begun) { if (Host) Forget(); else End("left"); return; } // the host goes on waiting for somebody else
            string why = how == "gone" ? "late" : how is "odd" or "quiet" ? how : "left";
            Match.Conclude(why == "odd" ? Session.Apart : why == "quiet" ? Quiet : why);
            End(why);
        }

        /// The line of this device did not come back in time.
        public void Lose()
        {
            if (Why != null) return;
            Match?.Conclude(Cut);
            End("cut");
        }

        public const string Cut = "Your connection did not come back within a minute. The duel ends here.";
        public const string Quiet = "Nothing was played for ten minutes, so the room was closed. Nobody wins.";

        /// The time in seconds, from any clock that only goes forward.
        public void Tick(double time)
        {
            now = time;
            if (Why != null) return;
            if (quit > 0 && now >= quitAt) Yield();
            if (Left <= 0)
            {
                Match.Conclude("gone");
                End("gone");
            }
        }

        // ---- what the local player wants
        /// The local player gives up. It counts once the other side has heard it, or after a moment.
        public void GiveUp()
        {
            if (!Begun || Match.Over || quit > 0) return;
            Match.Yielding = true;
            quit = Send("quit");
            quitAt = now + Farewell;
        }
        void Yield()
        {
            quit = 0;
            Match.Conclude("yield");
        }

        /// Another duel, perhaps with another deck. It begins when both want it.
        public void Again(string deck = null)
        {
            if (Why != null || !Begun || !Match.Over || Asking) return;
            if (deck != null && Known(deck)) Deck = deck;
            Offer(Round + 1);
        }

        void Offer(int round)
        {
            string dice = draw();
            mine = new Deal { Round = round, Dice = dice, Seal = Sealed(dice) };
            Send("hi", ("r", round), ("deck", Deck), ("seal", mine.Seal));
            Show();
        }

        /// Both seals are there: the own number may be seen now.
        void Show()
        {
            if (mine == null || yours == null || mine.Round != yours.Round) return;
            Send("dice", ("d", mine.Dice));
        }

        // ---- words
        int Send(string kind, params (string, object)[] with)
        {
            var text = Write(new JsonMap(), kind, with.Concat(new (string, object)[] { ("n", ++sent) }).ToArray());
            open.Add(new Word { N = sent, Text = text });
            if (up) post(text);
            return sent;
        }
        void Say(JsonMap map, string kind, params (string, object)[] with) => post(Write(map, kind, with));
        static string Write(JsonMap map, string kind, (string, object)[] with)
        {
            map.Put("k", kind);
            foreach (var (name, value) in with) map.Put(name, value);
            return Json.Write(map);
        }

        /// A text from the other side.
        public void Hear(string text)
        {
            if (Why != null) return;
            try
            {
                if (text == null || text.Length > 1500) throw new FormatException();
                var m = Json.Read(text) as JsonMap ?? throw new FormatException();
                Hear(m);
            }
            catch (Exception) { Odd(); }
        }

        void Hear(JsonMap m)
        {
            string kind = m.Text("k");
            int n = Number(m, "n");
            if (kind == "at") { At(m, n); return; }
            if (!up) return; // from a line that is not greeted yet: it will come again
            if (kind == "ok") { Confirm(n); return; }
            if (n != heard + 1) { if (n <= heard) Say(new JsonMap(), "ok", ("n", heard)); return; } // heard before, or one is missing and comes again
            heard = n;
            Say(new JsonMap(), "ok", ("n", heard)); // at once: the words "I give up" wait for it
            switch (kind)
            {
                case "hi": Hi(m); break;
                case "dice": Shown(m.Text("d")); break;
                case "do":
                    string move = m.Text("a"), sum = m.Text("h");
                    if (move == null || sum == null || !Begun) throw new FormatException();
                    if (mine.Begun) Match.Arrive(move, sum); // else it belongs to a duel that is over on this side: given up while the line was broken
                    break;
                case "quit":
                    if (!Begun) throw new FormatException();
                    if (quit > 0 && Host) Yield(); // both at the same moment: the word of whoever opened the room counts first, on both devices
                    else { quit = 0; Match.Conclude("resign"); }
                    break;
                default: throw new FormatException();
            }
        }

        static int Number(JsonMap m, string name) => m.Get(name) is double n && n >= 0 && n <= 1e6 && n == Math.Floor(n) ? (int)n : throw new FormatException();

        void At(JsonMap m, int n)
        {
            string they = m.Text("who");
            if (!Hex(they, 32)) throw new FormatException();
            if (m.Text("v") != Version)
            {
                if (Begun) return;
                if (!Host) End("version"); // the host keeps the room open for somebody with the same version
                return;
            }
            if (they != other)
            {
                if (Begun) return; // somebody else, in the middle of a duel
                Forget();
                other = they;
                if (n != 0) throw new FormatException();
            }
            if (n > sent) throw new FormatException();
            bool first = mine == null;
            up = true;
            away = null;
            Confirm(n);
            foreach (var word in open) post(word.Text);
            if (first) Offer(1);
        }

        void Confirm(int n)
        {
            if (n > sent) throw new FormatException();
            open.RemoveAll(w => w.N <= n);
            if (quit > 0 && n >= quit) Yield(); // all that the other side had played before is here now
        }

        void Hi(JsonMap m)
        {
            string deck = m.Text("deck"), seal = m.Text("seal");
            int round = Number(m, "r");
            if (!Known(deck) || !Hex(seal, 64) || round != Round + 1 || yours?.Round == round) throw new FormatException();
            if (Begun && !Match.Over && !Match.Due) throw new FormatException(); // the last duel still runs
            yours = new Deal { Round = round, Seal = seal };
            Theirs = deck;
            if (Begun) Asked = true;
            Show();
        }

        void Shown(string dice)
        {
            if (yours == null || mine == null || mine.Round != yours.Round || mine.Begun || !Hex(dice, 32) || Sealed(dice) != yours.Seal) throw new FormatException();
            yours.Dice = dice;
            Begin();
        }

        void Begin()
        {
            mine.Begun = true;
            Round = mine.Round;
            Asked = false;
            quit = 0;
            int seed = SeedOf(Host ? mine.Dice : yours.Dice, Host ? yours.Dice : mine.Dice);
            Match = Session.Friend(Deck, Theirs, seed, Host == (Round % 2 == 1));
            Match.Moved += (move, sum) => Send("do", ("a", move), ("h", sum));
            Ready?.Invoke(Match);
        }

        /// The friend who was here before anything began has gone: a new one starts from nothing.
        void Forget()
        {
            other = null;
            mine = yours = null;
            sent = heard = 0;
            open.Clear();
            up = false;
            Theirs = null;
        }

        void Odd()
        {
            if (Begun) Match.Conclude(Session.Apart);
            else if (Host) // a guest who talks nonsense is no guest
            {
                Forget();
                Unfit?.Invoke();
                return;
            }
            End("odd");
        }

        void End(string why)
        {
            if (Why != null) return;
            Why = why;
            up = false;
            Ended?.Invoke(why);
        }

        /// The duel itself found that the tables differ: the other side hears it.
        public void Check()
        {
            if (Why == null && Match?.Broken != null && Match.Broken == Session.Apart) End("odd");
        }

        // ---- the seed, from both sides
        /// The seed of a duel out of the host's and the guest's number.
        public static int SeedOf(string host, string guest) => (int)(Convert.ToUInt32(Sum(host + guest).Substring(0, 8), 16) >> 1);
        public static string Sealed(string dice) => Sum("mythos " + dice);
        static string Sum(string text)
        {
            using var sha = SHA256.Create();
            return Digits(sha.ComputeHash(Encoding.UTF8.GetBytes(text)));
        }
        /// 32 digits that nobody can foretell.
        public static string Dice()
        {
            var bytes = new byte[16];
            using (var random = RandomNumberGenerator.Create()) random.GetBytes(bytes);
            return Digits(bytes);
        }
        static string Digits(byte[] bytes)
        {
            var text = new StringBuilder();
            foreach (byte b in bytes) text.Append(b.ToString("x2"));
            return text.ToString();
        }
        static bool Hex(string text, int length) => text != null && text.Length == length && text.All(c => c >= '0' && c <= '9' || c >= 'a' && c <= 'f');
        static bool Known(string deck) => deck != null && Book.Data.Texts("walk").Contains(deck);
    }
}
