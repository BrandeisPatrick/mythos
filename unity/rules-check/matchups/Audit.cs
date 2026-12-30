using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Globalization;
using System.IO;
using System.Linq;
using Mythos.Rules;

static class Audit
{
    static readonly (string A, string B)[] Pairs = {
        ("Sports", "Dragon"), ("Trooper", "Candy"), ("Hero", "Fish"), ("Dino", "Dragon")
    };
    const string Stock = "starter", Alt = "suggested";
    record Arm(string Policy, string ListA, string ListB);
    static readonly Arm[] Arms = {
        new("normal", Stock, Stock), new("normal", Stock, Alt),
        new("normal", Alt, Stock),   new("normal", Alt, Alt),
        new("early", Stock, Stock),  new("early", Stock, Alt),
        new("save", Stock, Stock),   new("save", Stock, Alt)
    };
    static List<Monster> roster;
    static readonly Dictionary<(string, string), List<Card>> packs = new();
    static string Row(params object[] fields) => string.Join("\t", fields);

    // Change only a legal response to a visible threat. Both players follow the same policy.
    static int? Reply(Duel d, Ask ask, string policy, int? normal)
    {
        if (ask.When is not ("summon" or "attack") || ask.Z is not int z ||
            d.Me.Field[z] is not Card threat || threat.Hidden || d.Me.Shield) return normal;
        var own = d.Side[ask.P];
        if (policy == "early" && normal == null)
        {
            string trap = ask.When == "summon" ? "pit" : "mirror";
            foreach (int slot in ask.May)
                if (own.Back[slot].Kind == trap) return slot;
        }
        if (policy == "save" && normal is int i && own.Back[i].Kind is ("pit" or "mirror")
            && own.Life > 3000 && d.Tier(threat) == 0 && d.Atk(d.Player, threat) < 2000)
            return null;
        return normal;
    }

    sealed class Game
    {
        public string Winner, End, Error;
        public int Turns, Steps;
        // A and B keep their identities when the starting seat changes.
        public int PitA, MirrorA, PitB, MirrorB;
        public int Changes => PitA + MirrorA + PitB + MirrorB;
        public bool Complete => Winner != null;
    }

    static Game Play(string a, string b, Arm arm, int first, int seed)
    {
        var result = new Game();
        Duel d = null;
        try
        {
            string[] decks = first == 0 ? new[] { a, b } : new[] { b, a };
            var left = packs[(a, arm.ListA)];
            var right = packs[(b, arm.ListB)];
            d = new Duel(roster, first == 0 ? left : right, first == 0 ? right : left, seed, decks);
            var mind = arm.Policy == "normal" ? Mindset.Computer : Mindset.Of((table, ask) => {
                var normal = Mind.Reply(table, ask);
                var chosen = Reply(table, ask, arm.Policy, normal);
                if (chosen != normal)
                {
                    int slot = (chosen ?? normal).Value;
                    if (!ask.May.Contains(slot)) throw new InvalidOperationException("Illegal override");
                    var trap = table.Side[ask.P].Back[slot].Kind;
                    switch (decks[ask.P] == a, trap)
                    {
                        case (true, "pit"): result.PitA++; break;
                        case (true, "mirror"): result.MirrorA++; break;
                        case (false, "pit"): result.PitB++; break;
                        case (false, "mirror"): result.MirrorB++; break;
                        default: throw new InvalidOperationException("Unexpected override " + trap);
                    }
                }
                return chosen;
            });
            d.Minds[0] = d.Minds[1] = mind;
            var events = d.Begin();
            while (!d.Winner.HasValue)
            {
                if (d.Ask != null) throw new InvalidOperationException("Unanswered " + d.Ask.When);
                if (result.Steps >= 3000) throw new InvalidOperationException("Step limit");
                result.Steps++;
                events = Mind.Think(d)?.Invoke() ?? d.Finish();
            }
            var win = events.LastOrDefault(e => e.E == "win");
            if (win?.P != d.Winner || win.Why is not ("life" or "deck"))
                throw new InvalidOperationException("Missing or conflicting result");
            result.End = win.Why;
            result.Winner = decks[d.Winner.Value];
        }
        catch (Exception ex)
        {
            result.Error = (ex.GetType().Name + " " + ex.Message).Replace('\t',' ').Replace('\n',' ').Replace('\r',' ');
        }
        result.Turns = d?.Turn ?? 0;
        return result;
    }

    static int Main(string[] args)
    {
        CultureInfo.CurrentCulture = CultureInfo.InvariantCulture;
        int n = args.Length >= 1 ? int.Parse(args[0]) : 40;
        int start = args.Length >= 2 ? int.Parse(args[1]) : 314159;
        if (args.Length > 2 || n <= 0 || start <= 0 ||
            (n - 1L) * 7919 + start + (Pairs.Length - 1L) * 131 > int.MaxValue)
            throw new ArgumentException("Use positive seeds per order and a positive base seed within range.");
        var time = Stopwatch.StartNew();
        Book.Load(File.ReadAllText("unity/Mythos/Assets/Mythos/Resources/mythos-data.json"));
        roster = Book.Monsters.FindAll(m => !m.Old);
        string path = $"build/matchups/{n}-{start}";
        Directory.CreateDirectory(path);
        using var lists = File.CreateText(path + "/lists.tsv");
        lists.WriteLine("deck\tlist\tname\tordered_cards");
        foreach (var name in Pairs.SelectMany(p => new[] { p.A, p.B }).Distinct())
        {
            var editor = new DeckList(name);
            var starter = Deck.Build(roster.FindAll(m => m.Deck == name), name);
            packs.Add((name, Stock), starter);
            lists.WriteLine(Row(name, Stock, "Starter", editor.Save()));
            editor.TryBuild();
            if (editor.Original || !editor.Suggested) throw new InvalidOperationException(name + " missing alternative");
            var data = editor.Save();
            packs.Add((name, Alt), DeckList.Deal(name, data));
            lists.WriteLine(Row(name, Alt, editor.BuildName, data));
        }

        using var log = File.CreateText(path + "/games.tsv");
        using var summary = File.CreateText(path + "/summary.tsv");
        const string replies = "\tA_pit_changes\tA_mirror_changes\tB_pit_changes\tB_mirror_changes";
        log.WriteLine("A\tB\tpolicy\tlist_A\tlist_B\tseed\tfirst\twinner\tending\tturns\tsteps\tchanged_replies" + replies + "\terror");
        void Report(string line) { summary.WriteLine(line); Console.WriteLine(line); }
        Report("A\tB\tpolicy\tlist_A\tlist_B\ttried\tfinished\tfailed\twins_A\twins_B\tpct_A\tA_first_A_wins\tA_first_B_wins\tB_first_A_wins\tB_first_B_wins\tmean_turns\tmedian_turns\tdeck_outs\tgames_with_changed_reply\tpaired\tB_gained\tB_lost" + replies);
        int total = 0, failures = 0;
        for (int pair = 0; pair < Pairs.Length; pair++)
        {
            var (a, b) = Pairs[pair];
            var controls = new Dictionary<(string, int, int), string>();
            foreach (var arm in Arms)
            {
                var lengths = new List<int>();
                var wins = new int[2, 2];
                int deckOuts = 0, changed = 0, paired = 0, gains = 0, losses = 0;
                int pitA = 0, mirrorA = 0, pitB = 0, mirrorB = 0;
                for (int k = 0; k < n; k++)
                for (int first = 0; first < 2; first++)
                {
                    int seed = start + k * 7919 + pair * 131;
                    var game = Play(a, b, arm, first, seed);
                    total++;
                    log.WriteLine(Row(a, b, arm.Policy, arm.ListA, arm.ListB, seed, first == 0 ? a : b,
                        game.Winner, game.End, game.Turns, game.Steps, game.Changes,
                        game.PitA, game.MirrorA, game.PitB, game.MirrorB, game.Error));
                    if (!game.Complete) { failures++; continue; }
                    lengths.Add(game.Turns);
                    wins[first, game.Winner == a ? 0 : 1]++;
                    if (game.End == "deck") deckOuts++;
                    if (game.Changes > 0) changed++;
                    pitA += game.PitA;
                    mirrorA += game.MirrorA;
                    pitB += game.PitB;
                    mirrorB += game.MirrorB;
                    var key = (arm.Policy, seed, first);
                    if (arm.ListA == Stock && arm.ListB == Stock) controls.Add(key, game.Winner);
                    else if (controls.TryGetValue(key, out var baseline))
                    {
                        paired++;
                        if (baseline != game.Winner)
                        {
                            if (game.Winner == b) gains++; else losses++;
                        }
                    }
                }
                lengths.Sort();
                int count = lengths.Count, aw = wins[0, 0] + wins[1, 0];
                Report(Row(a, b, arm.Policy, arm.ListA, arm.ListB, n * 2, count, 2 * n - count, aw, count - aw,
                    count == 0 ? "" : (100.0 * aw / count).ToString("F1"),
                    wins[0, 0], wins[0, 1], wins[1, 0], wins[1, 1],
                    count == 0 ? "" : lengths.Average().ToString("F2"),
                    count == 0 ? "" : ((lengths[(count - 1) / 2] + lengths[count / 2]) / 2.0).ToString("F1"),
                    deckOuts, changed, paired, gains, losses, pitA, mirrorA, pitB, mirrorB));
                log.Flush();
                summary.Flush();
            }
        }
        Console.Error.WriteLine($"{total} games, {failures} failures, {time.Elapsed.TotalSeconds:F1}s. See {path}/");
        return failures == 0 ? 0 : 1;
    }
}
