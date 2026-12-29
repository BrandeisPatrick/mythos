// Small helpers that do what the browser game's lists do, where C# would do something else.
using System;
using System.Collections.Generic;

namespace Mythos.Rules
{
    static class Lists
    {
        /// The five zones of a side, from its owner's left.
        public static readonly int[] Zones = { 0, 1, 2, 3, 4 };

        /// Takes one entry out and returns it, as splice(i, 1) does: -1 means the last one, and past the end there is nothing (null).
        public static T Cut<T>(List<T> list, int i) where T : class
        {
            if (i < 0) i = Math.Max(0, list.Count + i);
            if (i >= list.Count) return null;
            var x = list[i];
            list.RemoveAt(i);
            return x;
        }

        /// Takes so many entries out from this place on, fewer if there are not so many, and returns them.
        public static List<T> Cut<T>(List<T> list, int from, int count)
        {
            int n = Math.Max(0, Math.Min(count, list.Count - from));
            if (n == 0) return new List<T>();
            var cut = list.GetRange(from, n);
            list.RemoveRange(from, n);
            return cut;
        }

        /// A sorted copy in which equal entries keep their order. List.Sort does not promise that.
        public static List<T> Sorted<T>(IEnumerable<T> list, Func<T, T, double> compare)
        {
            var sorted = new List<T>();
            foreach (var x in list)
            {
                int i = sorted.Count;
                while (i > 0 && compare(sorted[i - 1], x) > 0) i--;
                sorted.Insert(i, x);
            }
            return sorted;
        }

        /// The entry with the greatest worth, the first of equals; null if there is none.
        public static T Top<T>(IEnumerable<T> list, Func<T, double> worth) where T : class
        {
            T best = null;
            double most = 0;
            foreach (var x in list)
            {
                double w = worth(x);
                if (best != null && !(w > most)) continue;
                best = x;
                most = w;
            }
            return best;
        }

        /// The zone with the greatest worth, the first of equals; null if there is none.
        public static int? TopZone(IEnumerable<int> zones, Func<int, double> worth)
        {
            int? best = null;
            double most = 0;
            foreach (int z in zones)
            {
                double w = worth(z);
                if (best.HasValue && !(w > most)) continue;
                best = z;
                most = w;
            }
            return best;
        }

        /// The greatest of these numbers, but never less than 0.
        public static double Most(IEnumerable<double> numbers)
        {
            double most = 0;
            foreach (double n in numbers) most = Math.Max(most, n);
            return most;
        }

        /// The same for whole numbers.
        public static int Most(IEnumerable<int> numbers)
        {
            int most = 0;
            foreach (int n in numbers) most = Math.Max(most, n);
            return most;
        }

        /// The first zone for which this holds, or null.
        public static int? First(IEnumerable<int> zones, Func<int, bool> fits)
        {
            foreach (int z in zones)
            {
                if (fits(z)) return z;
            }
            return null;
        }

        /// What stands under this name, or null. The name itself may be null.
        public static T Get<T>(Dictionary<string, T> map, string name) where T : class
        {
            if (name == null) return null;
            return map.TryGetValue(name, out var value) ? value : null;
        }

        /// Math.round of the browser: halves go up, also below zero.
        public static int Round(double x) => (int)Math.Floor(x + 0.5);
    }
}
