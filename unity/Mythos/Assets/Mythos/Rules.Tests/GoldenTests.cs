// The recorded duels of the browser game, played again: Golden/ai.json (the computer against itself) and Golden/moves.json (the moves of two players, some of them refused).
// Both files are made by unity/tools/golden.mjs. After every step the same short sum has to stand there. How the sums are made: unity/notes/PORTING.md.
using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using NUnit.Framework;

namespace Mythos.Rules.Tests
{
    using static Mythos.Rules.Tests.Bench;

    public sealed class GoldenTests
    {
        static List<JsonMap> Read(string file) => ((List<object>)Json.Read(File.ReadAllText(Find($"Rules.Tests/Golden/{file}.json")))).Cast<JsonMap>().ToList();

        /// The duel at its very beginning: the live monsters, each deck out of its own ones, under the names that stand in the file.
        static Table Fresh(JsonMap x, Mindset both)
        {
            string a = x.Text("a"), b = x.Text("b"); var d = Open(All, Deck.Build(Of(a), a), Deck.Build(Of(b), b), x.Whole("seed"), a, b);
            Minds(d, both, both); d.Choice = x.Yes("choice"); return d;
        }

        /// What one step has brought: the events and a sum, or the words of the refusal.
        sealed class Step_
        {
            public List<Ev> Events; public string Words; public string Broken;
            public static Step_ Of(Func<List<Ev>> run)
            {
                try { return new Step_ { Events = run() }; }
                catch (Mythos.Rules.Refused e) { return new Step_ { Words = e.Message }; }
                catch (Exception e) { return new Step_ { Broken = e.ToString() }; } // not refused in words: the rules stumbled over it
            }
            public string Text(Duel d) => Broken != null ? $"stumbled: {Broken}" : Words != null ? $"refused: {Words}" : Canon.Sum(Events, d);
        }
        static string Kept(object step) => step is JsonMap no ? $"refused: {no.Text("x")}" : (string)step;

        /// Plays one recorded duel. Returns null, or what is different at the first step that differs.
        static string Replay(JsonMap x, string file, int index)
        {
            var steps = x.List("steps"); var moves = x.List("moves"); var d = Fresh(x, moves == null ? Mindset.Computer : Mindset.Ask); string who = $"{x.Text("a")} against {x.Text("b")}";
            string show(int i) => $"node unity/tools/golden.mjs show {file} {(moves == null ? $"{x.Text("a")} {x.Text("b")}" : index.ToString())} {i}";
            for (int i = 0; i < steps.Count; i++)
            {
                Move m = i > 0 && moves != null ? ReadMove((JsonMap)moves[i - 1]) : null; string before = m == null ? null : Canon.State(d);
                if (i > 0 && moves == null && d.Winner != null) return $"{file}.json, duel {index} ({who}): it is over after step {i - 1}, but {steps.Count - 1} steps are recorded.";
                var got = Step_.Of(() => i == 0 ? d.Begin() : m != null ? d.Do(m) : Step(d)); string want = Kept(steps[i]), is_ = got.Text(d);
                if (want == is_)
                {
                    if (got.Words == null || Canon.State(d) == before) continue;
                    is_ += ", but it has changed the duel";
                }
                return $"{file}.json, duel {index} ({who}, seed {x.Whole("seed")}), step {i}{(m == null ? "" : $", move {Write(m)}")}\n  expected {want}\n  actual   {is_}\n  the same step in the browser game: {show(i)}\n"
                    + $"  events: {(got.Events == null ? "none" : Canon.Events(got.Events))}\n  state:  {Canon.State(d)}{(m == null ? "" : $"\n  before: {before}")}";
            }
            int? won = x.Get("winner") is double w ? (int)w : (int?)null;
            if (d.Winner != won || d.Turn != x.Whole("turns") || d.Rolls != x.Whole("rolls")) return $"{file}.json, duel {index} ({who}), at the end: expected winner {won}, turns {x.Whole("turns")}, rolls {x.Whole("rolls")}; actual {d.Winner}, {d.Turn}, {d.Rolls}";
            return null;
        }

        static void All_(string file, int least)
        {
            var duels = Read(file); Assert.That(duels.Count, Is.GreaterThanOrEqualTo(least), "the file is whole"); string first = null; int apart = 0, steps = 0;
            for (int i = 0; i < duels.Count; i++)
            {
                var say = Replay(duels[i], file, i); steps += duels[i].List("steps").Count;
                if (say == null) continue;
                apart++; if (first == null) first = say;
            }
            Assert.That(first, Is.Null, $"{apart} of {duels.Count} duels differ. The first one:\n{first}\n");
            TestContext.WriteLine($"{file}.json: {duels.Count} duels, {steps} steps, all the same");
        }

        [Test(Description = "the computer plays every recorded duel as in the browser game, step by step")]
        public void The_computers_duels() => All_("ai", 506);

        [Test(Description = "every recorded move, allowed or refused, does the same as in the browser game")]
        public void The_players_duels() => All_("moves", 460);
    }
}
