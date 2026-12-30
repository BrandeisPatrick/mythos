using System;
using System.Collections.Generic;
using System.Linq;

namespace Mythos.Rules
{
    public static class MoveText
    {
        /// A move as the text that a page sends to a friend: only what is given, under the names of the browser game.
        public static string Write(Move m)
        {
            var to = new JsonMap();
            void Put(string name, object value) { if (value != null) to.Put(name, value); }
            object List_(List<int> l) => l == null || l.Count == 0 ? null : l.Cast<object>().ToList();
            Put("a", m.A); Put("p", m.P); Put("id", m.Id); Put("z", m.Z); Put("t", m.T); Put("at", m.At); Put("as", m.As); Put("to", m.To);
            Put("rear", m.Rear);
            if (m.Hidden) Put("hidden", true);
            Put("ids", List_(m.Ids)); Put("tributes", List_(m.Tributes));
            return Json.Write(to);
        }
        /// The move out of such a text.
        public static Move ReadMove(string text) => ReadMove((JsonMap)Json.Read(text));
        public static Move ReadMove(JsonMap from)
        {
            int? Number(string name) => from.Get(name) is double n ? (int)n : (int?)null;
            foreach (var name in from.Names) if (Array.IndexOf(moveNames, name) < 0) throw new FormatException($"Nobody knows what \"{name}\" means in a move.");
            return new Move { A = from.Text("a"), P = Number("p"), Id = Number("id"), Z = Number("z"), T = Number("t"), At = Number("at"), As = Number("as"), To = Number("to"), Rear = Number("rear"), Hidden = from.Yes("hidden"), Ids = from.Wholes("ids"), Tributes = from.Wholes("tributes") };
        }
        static readonly string[] moveNames = { "a", "p", "id", "z", "t", "at", "as", "to", "rear", "hidden", "ids", "tributes" };

    }
}
