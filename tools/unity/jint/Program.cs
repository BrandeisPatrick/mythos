// Runs game/rules.js, unchanged, in Jint: a JavaScript engine written in plain C#, as Unity would.
//   dotnet run -c Release -- tests <repository>                 every rule test that needs no browser and no Node
//   dotnet run -c Release -- duels <folder> <out.txt> [n]        the seeded duels of tools/unity/duels.mjs, one line each. <folder>: the repository, or <export>/rules as Unity gets it
using System.Diagnostics; using System.Security.Cryptography; using System.Text; using System.Text.RegularExpressions;
using Jint; using Jint.Native; using Jint.Runtime; using Jint.Runtime.Modules;

var code = 0; var t = new Thread(() => { code = Main_(args); }, 512 << 20); t.Start(); t.Join(); return code; // a deep stack: the rules call themselves

static Engine Make(string root) {
  var e = new Engine(o => { o.EnableModules(new Loader(root)); o.Constraints.PromiseTimeout = TimeSpan.FromMinutes(5); });
  var clock = Stopwatch.StartNew();
  e.SetValue("__read", new Func<string, string>(f => File.ReadAllText(f, Encoding.UTF8)));
  e.SetValue("__has", new Func<string, bool>(f => File.Exists(f) || Directory.Exists(f)));
  e.SetValue("__list", new Func<string, string>(f => string.Join("\n", Directory.GetFileSystemEntries(f).Select(Path.GetFileName).OrderBy(x => x, StringComparer.Ordinal))));
  e.SetValue("__hash", new Func<string, string, string>((kind, s) => Convert.ToHexString(kind == "sha1" ? SHA1.HashData(Encoding.UTF8.GetBytes(s)) : SHA256.HashData(Encoding.UTF8.GetBytes(s))).ToLowerInvariant()));
  e.SetValue("__now", new Func<double>(() => clock.Elapsed.TotalMilliseconds));
  e.SetValue("__say", new Action<string>(Console.WriteLine));
  e.Execute(File.ReadAllText(Path.Combine(AppContext.BaseDirectory, "shim.js")));
  return e;
}

static int Main_(string[] a) {
  var root = Path.GetFullPath(a[1]).TrimEnd('/', '\\');
  if (a[0] == "duels") {
    var cards = Path.Combine(root, "cards.json"); if (!File.Exists(cards)) cards = Path.Combine(root, "assets/monsters/index.json"); var e = Make(root); var load = Stopwatch.StartNew(); var m = e.Modules.Import("./tools/unity/duels.mjs"); Console.WriteLine($"loaded in {load.ElapsedMilliseconds} ms");
    using var w = new StreamWriter(a[2]) { NewLine = "\n" }; var sw = Stopwatch.StartNew();
    var said = e.Invoke(m.Get("play"), File.ReadAllText(cards), a.Length > 3 ? int.Parse(a[3]) : 1, new Action<string>(w.WriteLine), new Func<double>(() => sw.Elapsed.TotalMilliseconds)); Console.WriteLine($"{said} in {sw.ElapsedMilliseconds} ms"); return 0;
  }
  // every file on its own engine, several at a time
  var files = a.Length > 2 ? a[2].Split(',') : Directory.GetFiles(Path.Combine(root, "game"), "*.test.js").Select(Path.GetFileName).OrderBy(x => x).ToArray();
  int ok = 0, bad = 0, not = 0; var gate = new object();
  void One(string f) {
    var say = new StringBuilder(); int o = 0, b = 0; var sw = Stopwatch.StartNew();
    try {
      var e = Make(root); e.SetValue("__done", new Action<string, string>((name, wrong) => { if (wrong == null) o++; else { b++; say.AppendLine($"   not ok {name}\n      {wrong.Replace("\n", "\n      ")}"); } }));
      e.Modules.Import("./game/" + f); e.Evaluate("__run()").UnwrapIfPromise();
      lock (gate) { ok += o; bad += b; Console.Write($"{f,-20} {o} ok, {b} not ok, {sw.ElapsedMilliseconds} ms\n{say}"); }
    } catch (Exception x) { lock (gate) { ok += o; bad += b; not++; Console.WriteLine($"{f,-20} CANNOT RUN HERE: {x.GetType().Name} {x.Message.Split('\n')[0]}"); } }
  }
  var todo = new Queue<string>(files); var l = Enumerable.Range(0, Math.Min(3, Environment.ProcessorCount)).Select(_ => { var th = new Thread(() => { while (true) { string f; lock (gate) { if (todo.Count == 0) return; f = todo.Dequeue(); } One(f); } }, 512 << 20); th.Start(); return th; }).ToList(); l.ForEach(x => x.Join());
  Console.WriteLine($"{ok} ok, {bad} not ok, {not} files that cannot run here"); return bad + not > 0 ? 1 : 0;
}

// Files of the repository as modules. Only the few words of Node that the tests use are given a stand-in; the rules use none.
class Loader : ModuleLoader {
  readonly string root; public Loader(string r) => root = r;
  public override ResolvedSpecifier Resolve(string from, ModuleRequest q) {
    var s = q.Specifier;
    if (s == "three") return new ResolvedSpecifier(q, Path.Combine(root, "node_modules/three/build/three.module.js"), new Uri(Path.Combine(root, "node_modules/three/build/three.module.js")), SpecifierType.RelativeOrAbsolute); // game/tokens.js wants its vectors
    if (!s.StartsWith(".")) return new ResolvedSpecifier(q, s, null, SpecifierType.Bare);
    var dir = from == null || !from.StartsWith("/") && !from.Contains(':') ? root : Path.GetDirectoryName(from); var f = Path.GetFullPath(Path.Combine(dir, s));
    return new ResolvedSpecifier(q, f, new Uri(f), SpecifierType.RelativeOrAbsolute);
  }
  protected override string LoadModuleContents(Engine e, ResolvedSpecifier r) {
    if (r.Type == SpecifierType.Bare) { var f = Path.Combine(AppContext.BaseDirectory, "node", r.Key.Replace("node:", "").Replace("/", "_") + ".js"); return File.Exists(f) ? File.ReadAllText(f) : throw new Exception("no stand-in for " + r.Key); }
    return File.ReadAllText(File.Exists(r.Key) ? r.Key : r.Key + ".txt").Replace("import.meta.url", $"'file://{r.Key}'").Replace("import.meta.dirname", $"'{Path.GetDirectoryName(r.Key)}'");
  }
}
