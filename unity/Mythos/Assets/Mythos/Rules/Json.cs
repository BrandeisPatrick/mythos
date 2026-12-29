// A small reader and writer for JSON. The rules use no package, and nothing here looks into classes while running: the phone and browser builds cannot do that.
using System;
using System.Collections.Generic;
using System.Globalization;
using System.Text;

namespace Mythos.Rules
{
    /// An object of a JSON text. It also remembers the order in which its names were written: the rules walk some lists in that order.
    public sealed class JsonMap : Dictionary<string, object>
    {
        public readonly List<string> Names = new List<string>();

        /// Adds a value, or replaces it at its old place.
        public void Put(string name, object value)
        {
            if (!ContainsKey(name)) Names.Add(name);
            this[name] = value;
        }

        /// The value with this name, or null.
        public object Get(string name) => ContainsKey(name) ? this[name] : null;
        /// A text, or null.
        public string Text(string name) => Get(name) as string;
        /// A number, or 0.
        public double Number(string name) => Get(name) is double n ? n : 0;
        /// A whole number, or 0.
        public int Whole(string name) => (int)Number(name);
        /// true only if it is written as true.
        public bool Yes(string name) => Get(name) is bool yes && yes;
        /// An object, or null.
        public JsonMap Map(string name) => Get(name) as JsonMap;
        /// A list, or null.
        public List<object> List(string name) => Get(name) as List<object>;

        /// A list of texts, or null.
        public List<string> Texts(string name)
        {
            var l = List(name);
            if (l == null) return null;
            var texts = new List<string>();
            foreach (var x in l) texts.Add(x as string);
            return texts;
        }

        /// A list of whole numbers, or null.
        public List<int> Wholes(string name)
        {
            var l = List(name);
            if (l == null) return null;
            var numbers = new List<int>();
            foreach (var x in l) numbers.Add((int)(double)x);
            return numbers;
        }
    }

    public static class Json
    {
        /// Reads a whole text: a JsonMap, a List of object, a string, a double, a bool or null.
        public static object Read(string text) => new JsonReader(text).Whole();

        /// Writes the same kinds of values, without spaces.
        public static string Write(object value)
        {
            var text = new StringBuilder();
            Write(text, value);
            return text.ToString();
        }

        static void Write(StringBuilder text, object value)
        {
            switch (value)
            {
                case null: text.Append("null"); break;
                case string s: Quote(text, s); break;
                case bool yes: text.Append(yes ? "true" : "false"); break;
                case int i: text.Append(i.ToString(CultureInfo.InvariantCulture)); break;
                case double n: text.Append(Number(n)); break;
                case JsonMap map:
                    text.Append('{');
                    for (int i = 0; i < map.Names.Count; i++)
                    {
                        if (i > 0) text.Append(',');
                        Quote(text, map.Names[i]);
                        text.Append(':');
                        Write(text, map[map.Names[i]]);
                    }
                    text.Append('}');
                    break;
                case List<object> list:
                    text.Append('[');
                    for (int i = 0; i < list.Count; i++)
                    {
                        if (i > 0) text.Append(',');
                        Write(text, list[i]);
                    }
                    text.Append(']');
                    break;
                default: throw new ArgumentException("Json cannot write this kind of value.");
            }
        }

        /// A whole number is written without a point, also minus zero.
        static string Number(double value)
        {
            if (value == Math.Floor(value) && Math.Abs(value) < 1e15) return ((long)value).ToString(CultureInfo.InvariantCulture);
            return value.ToString("R", CultureInfo.InvariantCulture);
        }

        /// A text in quotation marks, as JSON.stringify writes it.
        public static void Quote(StringBuilder text, string value)
        {
            text.Append('"');
            foreach (char c in value)
            {
                switch (c)
                {
                    case '"': text.Append("\\\""); break;
                    case '\\': text.Append("\\\\"); break;
                    case '\b': text.Append("\\b"); break;
                    case '\f': text.Append("\\f"); break;
                    case '\n': text.Append("\\n"); break;
                    case '\r': text.Append("\\r"); break;
                    case '\t': text.Append("\\t"); break;
                    default:
                        if (c < ' ') text.Append("\\u").Append(((int)c).ToString("x4", CultureInfo.InvariantCulture));
                        else text.Append(c);
                        break;
                }
            }
            text.Append('"');
        }
    }

    /// Walks once through a JSON text.
    sealed class JsonReader
    {
        readonly string text;
        int at;

        public JsonReader(string text)
        {
            this.text = text;
        }

        /// The one value of the text; nothing may follow it.
        public object Whole()
        {
            var value = Value();
            Space();
            if (at < text.Length) throw Wrong("the end");
            return value;
        }

        object Value()
        {
            Space();
            if (at >= text.Length) throw Wrong("a value");
            switch (text[at])
            {
                case '{': return Map();
                case '[': return List();
                case '"': return Text();
                case 't': Word("true"); return true;
                case 'f': Word("false"); return false;
                case 'n': Word("null"); return null;
                default: return Number();
            }
        }

        JsonMap Map()
        {
            var map = new JsonMap();
            at++;
            Space();
            if (Next('}')) return map;
            while (true)
            {
                Space();
                if (at >= text.Length || text[at] != '"') throw Wrong("a name");
                string name = Text();
                Space();
                if (!Next(':')) throw Wrong("a colon");
                map.Put(name, Value());
                Space();
                if (Next(',')) continue;
                if (Next('}')) return map;
                throw Wrong("a comma or the end of an object");
            }
        }

        List<object> List()
        {
            var list = new List<object>();
            at++;
            Space();
            if (Next(']')) return list;
            while (true)
            {
                list.Add(Value());
                Space();
                if (Next(',')) continue;
                if (Next(']')) return list;
                throw Wrong("a comma or the end of a list");
            }
        }

        string Text()
        {
            var value = new StringBuilder();
            at++;
            while (at < text.Length)
            {
                char c = text[at++];
                if (c == '"') return value.ToString();
                if (c != '\\')
                {
                    value.Append(c);
                    continue;
                }
                if (at >= text.Length) break;
                char sign = text[at++];
                switch (sign)
                {
                    case 'b': value.Append('\b'); break;
                    case 'f': value.Append('\f'); break;
                    case 'n': value.Append('\n'); break;
                    case 'r': value.Append('\r'); break;
                    case 't': value.Append('\t'); break;
                    case 'u':
                        if (at + 4 > text.Length) throw Wrong("four digits");
                        value.Append((char)int.Parse(text.Substring(at, 4), NumberStyles.HexNumber, CultureInfo.InvariantCulture));
                        at += 4;
                        break;
                    default: value.Append(sign); break;
                }
            }
            throw Wrong("the end of a text");
        }

        object Number()
        {
            int start = at;
            while (at < text.Length && "+-.0123456789eE".IndexOf(text[at]) >= 0) at++;
            if (at == start) throw Wrong("a value");
            return double.Parse(text.Substring(start, at - start), NumberStyles.Float, CultureInfo.InvariantCulture);
        }

        void Word(string word)
        {
            if (string.CompareOrdinal(text, at, word, 0, word.Length) != 0) throw Wrong(word);
            at += word.Length;
        }

        bool Next(char c)
        {
            if (at >= text.Length || text[at] != c) return false;
            at++;
            return true;
        }

        void Space()
        {
            while (at < text.Length && (text[at] == ' ' || text[at] == '\n' || text[at] == '\r' || text[at] == '\t')) at++;
        }

        FormatException Wrong(string wanted) => new FormatException("JSON: " + wanted + " was expected at place " + at.ToString(CultureInfo.InvariantCulture) + ".");
    }
}
