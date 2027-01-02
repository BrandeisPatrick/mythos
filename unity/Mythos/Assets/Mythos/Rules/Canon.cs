// Events and the state of a duel as one text that both versions of the game write in the same way, and the short sum of it.
// unity/notes/PORTING.md has the exact rules, unity/tools/golden.mjs is the same in the browser game. All names of an object stand in the order of the alphabet.
using System;
using System.Collections.Generic;
using System.Globalization;
using System.Text;

namespace Mythos.Rules
{
    public static class Canon
    {
        /// The sum over what happened and what is now: the one that the recorded duels hold.
        public static string Sum(List<Ev> events, Duel d) => Fnv(Events(events) + "|" + State(d));

        /// The sum over the state alone, and over what waits for an answer: two devices compare it after each move.
        public static string Sum(Duel d)
        {
            var text = new StringBuilder(State(d)).Append('|');
            if (d.Chain != null) Write(text, d.Chain);
            return Fnv(text.ToString());
        }

        /// The same sum as the one who began sees the table: two devices that seat the duel the other way round write the same one.
        public static string Shared(Duel d) => Sum(d.First == 0 ? d : d.Mirror());

        /// The events as text. Absent, null and false are left out, numbers stay, also 0.
        public static string Events(List<Ev> events)
        {
            var text = new StringBuilder();
            List(text, events, Write);
            return text.ToString();
        }

        /// The state as text: turn, player, phase, winner, who is asked, and both sides. Everything empty is left out, but the five zones are always written.
        public static string State(Duel d)
        {
            var text = new StringBuilder();
            var o = new Fields(text, false);
            if (d.Ask != null)
            {
                o.Name("ask");
                Write(text, d.Ask);
            }
            o.Put("ids", d.Ids);
            o.Put("phase", d.Phase);
            o.Name("player").Append(Number(d.Player));
            o.Put("rolls", d.Rolls);
            o.Name("side");
            List(text, d.Side, Write);
            o.Put("studied", d.Studied);
            o.Put("turn", d.Turn);
            if (d.Winner != null) o.Name("winner").Append(Number(d.Winner.Value));
            o.End();
            return text.ToString();
        }

        /// FNV-1a over the characters: eight digits.
        public static string Fnv(string text)
        {
            uint h = 0x811c9dc5;
            foreach (char c in text) h = unchecked((h ^ c) * 0x01000193);
            return h.ToString("x8", CultureInfo.InvariantCulture);
        }

        static string Number(int n) => n.ToString(CultureInfo.InvariantCulture);

        /// Writes one object, name by name. zeros: is a 0, and an empty list, written too?
        sealed class Fields
        {
            readonly StringBuilder text;
            readonly bool zeros;
            bool any;

            public Fields(StringBuilder text, bool zeros)
            {
                this.text = text;
                this.zeros = zeros;
                text.Append('{');
            }

            /// The name; the caller writes the value.
            public StringBuilder Name(string name)
            {
                if (any) text.Append(',');
                any = true;
                return text.Append('"').Append(name).Append("\":");
            }

            public void Put(string name, string value)
            {
                if (value == null || (!zeros && value.Length == 0)) return;
                Name(name);
                Json.Quote(text, value);
            }

            public void Put(string name, int? value)
            {
                if (value == null || (!zeros && value == 0)) return;
                Name(name).Append(Number(value.Value));
            }

            public void Put(string name, bool value)
            {
                if (value) Name(name).Append("true");
            }

            public void Put(string name, List<int> value) => Put(name, value, (t, n) => t.Append(Number(n)));

            public void Put<T>(string name, List<T> value, Action<StringBuilder, T> write)
            {
                if (value == null || (!zeros && value.Count == 0)) return;
                Name(name);
                List(text, value, write);
            }

            public void End() => text.Append('}');
        }

        static void List<T>(StringBuilder text, IEnumerable<T> list, Action<StringBuilder, T> write)
        {
            bool any = false;
            text.Append('[');
            foreach (var x in list)
            {
                if (any) text.Append(',');
                any = true;
                write(text, x);
            }
            text.Append(']');
        }

        static void Word(StringBuilder text, string word)
        {
            if (word == null) text.Append("null");
            else Json.Quote(text, word);
        }

        static void Entry(StringBuilder text, int? n) => text.Append(n == null ? "null" : Number(n.Value));

        static void Write(StringBuilder text, Ev e)
        {
            var o = new Fields(text, true);
            o.Put("against", e.Against);
            o.Put("air", e.Air);
            if (e.AtList != null) o.Put("at", e.AtList);
            else o.Put("at", e.At);
            o.Put("atk", e.Atk);
            if (e.Attacker != null)
            {
                o.Name("attacker");
                Write(text, e.Attacker);
            }
            o.Put("blow", e.Blow);
            o.Put("by", e.By);
            if (e.Card != null)
            {
                o.Name("card");
                Face(text, e.Card);
            }
            else
            {
                o.Put("card", e.CardStopped);
            }
            o.Put("direct", e.Direct);
            o.Put("draft", e.Draft);
            o.Put("e", e.E);
            o.Put("flipped", e.Flipped);
            o.Put("foe", e.Foe);
            o.Put("forced", e.Forced);
            o.Put("form", e.Form);
            if (e.From != null) o.Put("from", e.From);
            else o.Put("from", e.FromZone);
            o.Put("fuse", e.Fuse);
            o.Put("ground", e.Ground);
            o.Put("heads", e.Heads);
            o.Put("help", e.Help);
            o.Put("hidden", e.Hidden);
            o.Put("id", e.Id);
            o.Put("ids", e.Ids);
            o.Put("kept", e.Kept);
            o.Put("kind", e.Kind);
            o.Put("loss", e.Loss);
            o.Put("main", e.Main);
            o.Put("make", e.Make);
            o.Put("may", e.May);
            o.Put("n", e.N);
            o.Put("now", e.Now);
            o.Put("out", e.Out);
            o.Put("own", e.Own);
            o.Put("p", e.P);
            o.Put("part", e.Part);
            o.Put("parts", e.Parts);
            o.Put("pos", e.Pos);
            o.Put("result", e.Result);
            o.Put("slug", e.Slug);
            if (e.Src != null)
            {
                o.Name("src");
                Write(text, e.Src);
            }
            o.Put("stay", e.Stay);
            o.Put("t", e.T);
            o.Put("target", e.Target);
            o.Put("token", e.Token);
            o.Put("under", e.Under);
            o.Put("when", e.When);
            o.Put("why", e.Why);
            o.Put("wind", e.Wind);
            o.Put("yard", e.Yard);
            o.Put("z", e.Z);
            o.End();
        }

        /// A card in an event: only what can be read on it.
        static void Face(StringBuilder text, Card c)
        {
            var o = new Fields(text, true);
            o.Put("extra", c.Extra);
            o.Put("id", c.Id);
            o.Put("kind", c.Kind);
            o.Put("slug", c.Slug);
            o.Put("up", c.Up);
            o.End();
        }

        static void Write(StringBuilder text, Attacker x)
        {
            var o = new Fields(text, true);
            o.Put("p", x.P);
            o.Put("slug", x.Slug);
            o.Put("z", x.Z);
            o.End();
        }

        static void Write(StringBuilder text, Source x)
        {
            var o = new Fields(text, true);
            o.Put("kind", x.Kind);
            o.Put("p", x.P);
            o.Put("slug", x.Slug);
            o.End();
        }

        static void Write(StringBuilder text, Ask q)
        {
            var o = new Fields(text, true);
            o.Put("ids", q.Ids);
            o.Put("kind", q.Kind);
            o.Put("may", q.May);
            o.Put("p", q.P);
            o.Put("t", q.T);
            o.Put("when", q.When);
            o.Put("z", q.Z);
            o.End();
        }

        static void Write(StringBuilder text, Chain c)
        {
            var o = new Fields(text, true);
            o.Put("as", c.As);
            o.Put("at", c.At);
            if (c.Card != null)
            {
                o.Name("card");
                Face(text, c.Card);
            }
            o.Put("given", c.Given, Write);
            o.Put("links", c.Links, Write);
            o.Put("p", c.P);
            o.Put("t", c.T);
            o.Put("when", c.When);
            o.Put("z", c.Z);
            o.End();
        }

        static void Write(StringBuilder text, Payer x)
        {
            var o = new Fields(text, true);
            o.Put("id", x.Id);
            o.Put("z", x.Z);
            o.End();
        }

        static void Write(StringBuilder text, Link x)
        {
            var o = new Fields(text, true);
            o.Put("kind", x.Kind);
            o.Put("p", x.P);
            o.End();
        }

        static void Write(StringBuilder text, Side s)
        {
            var o = new Fields(text, false);
            o.Put("aims", s.Aims, Write);
            o.Name("back");
            List(text, s.Back, Write);
            o.Put("barred", s.Barred);
            o.Put("called", s.Called);
            o.Put("count", s.Count);
            o.Put("deck", s.Deck, Write);
            o.Put("due", s.Due, Write);
            o.Put("extra", s.Extra, Write);
            o.Name("field");
            List(text, s.Field, Write);
            o.Put("grave", s.Grave, Write);
            if (s.Ground != null)
            {
                o.Name("ground");
                Write(text, s.Ground);
            }
            o.Put("hand", s.Hand, Write);
            o.Put("hushed", s.Hushed);
            o.Put("life", s.Life);
            o.Put("lost", s.Lost);
            o.Put("mark", s.Mark);
            o.Put("pulled", s.Pulled);
            o.Put("shield", s.Shield);
            o.Put("sky", s.Sky, Write);
            o.Put("style", s.Style);
            o.Put("summoned", s.Summoned);
            o.Put("thrown", s.Thrown, Write);
            o.Name("tomb");
            List(text, s.Tomb, Word);
            o.End();
        }

        static void Write(StringBuilder text, Card c)
        {
            if (c == null)
            {
                text.Append("null");
                return;
            }
            var o = new Fields(text, false);
            o.Put("again", c.Again);
            o.Put("attacked", c.Attacked);
            o.Put("calm", c.Calm);
            o.Put("column", c.Column);
            o.Put("dash", c.Dash);
            o.Put("extra", c.Extra);
            o.Put("fought", c.Fought);
            o.Put("guard", c.Guard);
            o.Put("held", c.Held);
            o.Put("hidden", c.Hidden);
            o.Put("id", c.Id);
            o.Put("kind", c.Kind);
            o.Put("known", c.Known);
            o.Put("late", c.Late);
            o.Put("leaf", c.Leaf);
            o.Put("of", c.Of, Write);
            o.Put("parts", c.Parts, Write);
            o.Put("past", c.Past);
            o.Put("plus", c.Plus);
            o.Put("pos", c.Pos);
            o.Put("slug", c.Slug);
            o.Put("stuck", c.Stuck);
            o.Put("token", c.Token);
            o.Put("turned", c.Turned);
            o.Put("twice", c.Twice);
            if (c.Under != null)
            {
                o.Name("under");
                Write(text, c.Under);
            }
            o.Put("up", c.Up);
            o.Put("used", c.Used);
            o.End();
        }

        static void Write(StringBuilder text, Aim x)
        {
            var o = new Fields(text, false);
            o.Put("by", x.By);
            o.Put("id", x.Id);
            o.End();
        }

        static void Write(StringBuilder text, Flight x)
        {
            var o = new Fields(text, false);
            o.Put("from", x.From);
            o.Name("m");
            Write(text, x.M);
            o.Put("z", x.Z);
            o.End();
        }

        static void Write(StringBuilder text, Thrown x)
        {
            var o = new Fields(text, false);
            if (x.C != null)
            {
                o.Name("c");
                Write(text, x.C);
            }
            o.Put("slug", x.Slug);
            o.Put("z", x.Z);
            o.End();
        }

        /// A plain list in the browser game: from, n, not.
        static void Write(StringBuilder text, Due x)
        {
            text.Append('[');
            Word(text, x.From);
            text.Append(',');
            Entry(text, x.N);
            text.Append(',');
            Entry(text, x.Not);
            text.Append(']');
        }
    }
}
