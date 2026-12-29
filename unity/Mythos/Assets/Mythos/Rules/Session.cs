using System;
using System.Collections.Generic;
using System.Linq;

namespace Mythos.Rules
{
    // Keep a seed and a log of choices. Reloading never needs to serialize a live rules object.
    public sealed class Session
    {
        public readonly Duel Game;
        public readonly string[] Decks;
        public readonly int Seed;
        readonly List<string> moves = new List<string>();
        public bool Human => (Game.Ask?.P ?? Game.Player) == 0;
        public int Steps => moves.Count;

        public Session(string player, string rival, int seed, bool legacy = false)
        {
            Decks = new[] { player, rival };
            Seed = seed;
            var all = Book.Monsters.Where(m => !m.Old).ToList();
            List<Card> Pack(string name)
            {
                var cards = all.FindAll(c => c.Deck == name);
                if (cards.Count == 0) throw new ArgumentException("Unknown deck");
                return Deck.Build(cards, name);
            }
            Game = new Duel(all, Pack(player), Pack(rival), seed, Decks) { Choice = true, LegacySkills = legacy };
            Game.Minds[0] = Mindset.Ask;
            Game.Minds[1] = Mindset.Computer;
            Game.Begin();
        }

        public List<Ev> Step(Move move = null)
        {
            if (Game.Winner.HasValue || Human != (move != null)) throw new Refused("Wait for your turn.");
            var events = Human ? Game.Do(move) : Mind.Think(Game)?.Invoke() ?? Game.Finish();
            moves.Add(move == null ? "" : MoveText.Write(move));
            return events;
        }

        // Announce pending cards in the response prompt. Only play their effects once they resolve.
        // Rebuild the public chain from the rules so a save during a response behaves the same.
        public List<Ev> DisplayStep(Move move)
        {
            var events=new List<Ev>();
            var chain=Game.Chain;
            if(chain?.When=="spell")events.Add(new Ev("spell",Game.Player,chain.Z){Kind=chain.Card.Kind,At=chain.At});
            if(chain!=null)foreach(var link in chain.Links)events.Add(new Ev("snare",link.P){Kind=link.Kind});
            events.AddRange(Step(move));
            int held=Game.Chain?.Links.Count??0;
            if(Game.Chain?.When=="spell")held++;
            for(int i=events.Count-1;i>=0 && held>0;i--)
                if(events[i].E=="spell" || events[i].E=="snare")
                {
                    events.RemoveAt(i);
                    held--;
                }
            foreach(var stop in events.Where(e=>e.E=="stopped").ToArray())
            {
                int index=events.FindLastIndex(e=>e.P==stop.P && e.Kind==stop.Kind && e.E==(stop.CardStopped?"spell":"snare"));
                if(index>=0)events.RemoveAt(index);
            }
            return events;
        }

        public string Save() => string.Join("\n", new[] { Game.LegacySkills?"1":"2", Decks[0], Decks[1], Seed.ToString(), Game.Check() }.Concat(moves));

        public static Session Load(string saved)
        {
            var lines = saved.Split('\n');
            if (lines.Length < 5 || lines.Length > 4096 || (lines[0] != "1" && lines[0] != "2")) throw new FormatException();
            var s = new Session(lines[1], lines[2], int.Parse(lines[3]), lines[0]=="1");
            for (int i = 5; i < lines.Length; i++)
                s.Step(lines[i] == "" ? null : MoveText.ReadMove(lines[i]));
            if (s.Game.Check() != lines[4]) throw new FormatException("This duel used different rules.");
            return s;
        }

        public string Name(Card c, int seat = 0)
        {
            if (c == null) return "Empty";
            if (c.Hidden && seat != 0) return "Hidden monster";
            if (c.Slug != null) return Game.Info(c).Name;
            return Book.SpellOf(c.Kind, Game.Side[seat].Style)?.Name ?? c.Kind;
        }

        public Card Find(int id)
        {
            var p = Game.Side[0];
            return p.Hand.Concat(p.Back).Concat(p.Field).Concat(p.Extra).Concat(p.Grave).Concat(p.Deck)
                .FirstOrDefault(c => c != null && c.Id == id);
        }

        public sealed class Option
        {
            public readonly string Title, Detail;
            public readonly Move Move;
            public Option(string title, Move move, string detail = "") { Title=title; Move=move; Detail=detail; }
        }

        // Show only a move the opponent has revealed. A set card stays anonymous.
        public (string title,string detail) Incoming()
        {
            var q=Game.Ask;
            if(!Human || q==null || q.Ids!=null) return (null,null);
            if(q.When=="set")return ("Card set","Your rival set a card in the back row.");
            if(q.When=="fall")return ("Hero defeated","Use Last Stand now to bring your hero back.");
            if(q.When=="open" || q.When=="spell")
            {
                int p=Game.Chain?.Links.LastOrDefault()?.P ?? Game.Player;
                var card=Book.SpellOf(q.Kind,Game.Side[p].Style);
                return ((p==0?"You played ":"Rival played ")+(card?.Name??"a spell"),card?.Text??"Respond before the spell resolves.");
            }
            if(q.Z is int z && Game.Me.Field[z] is Card c && !c.Hidden)
            {
                string name=ShortName(c,Game.Player);
                if(q.When=="summon")
                    return (name+" summoned","ATK "+Game.Atk(Game.Player,c)+"   /   DEF "+Game.Def(Game.Player,c));
                if(q.When=="attack")
                {
                    var f=Game.Forecast(z,q.T,true);
                    string target=q.T is int t?ShortName(Game.Side[0].Field[t]):"you directly";
                    string effect=f==null || f.Unknown?"Result uncertain":
                        f.Foe<0?"You could lose "+(-f.Foe)+" LP":
                        f.Theirs.Count>0?"Your defender would fall":"No damage to you";
                    return (name+" attacks "+target,effect+" if you pass.");
                }
            }
            return ("Response window","Choose a set card or pass.");
        }

        public IEnumerable<Option> Answers()
        {
            var q = Game.Ask;
            if (!Human || q == null) yield break;
            if (q.Ids != null)
            {
                foreach (var id in q.Ids) yield return new Option(Name(Find(id)), new Move { A = "answer", Id = id });
                yield break;
            }
            foreach (int z in q.May)
            {
                var c = Game.Side[0].Back[z];
                if (c.Kind == "deny")
                {
                    foreach (var cost in Game.Side[0].Hand)
                        yield return new Option(Name(c) + " · discard " + Name(cost), new Move { A = "answer", Z = z, Id = cost.Id });
                }
                else yield return new Option(Name(c), new Move { A = "answer", Z = z });
            }
            yield return new Option("Pass", new Move { A = "answer" });
        }

        string ShortName(Card c,int seat=0) => Name(c,seat).Split(',')[0];
        string Ally(int zone) => ShortName(Game.Me.Field[zone])+"   /   Zone "+(zone+1);
        Option Attach(Card part,int zone,bool fromField)
        {
            bool cake=Game.Me.Style=="Candy";
            string label=cake?"Add a tier":"Dock machine";
            string detail=fromField?ShortName(part)+" from hand":Ally(zone);
            if(cake)detail+="   ·   +"+Game.Adds(Game.Player)+" ATK / DEF";
            return new Option(label,new Move{A="dock",Id=part.Id,Z=zone},detail);
        }
        string Target(Card card, int? at)
        {
            if(at==null)return "";
            int z=at.Value;
            if(Game.Rear(card))return z==5?"Field spell":"Back row "+(5-z);
            return z<5 ? ShortName(Game.Foe.Field[z],1)+"   /   Zone "+(5-z)
                       : ShortName(Game.Me.Field[z-5])+"   /   Your zone "+(z-4);
        }
        static string Join(string first,string next) =>
            first==""?next:next==""?first:first+"   ·   "+next;

        string Cost(Recipe r)
        {
            var parts=r.Of.Select(x=>ShortName(x.Z.HasValue?Game.Me.Field[x.Z.Value]:
                Find(x.Id.Value)??Game.Foe.Grave.Find(c=>c.Id==x.Id)));
            return string.Join(" + ",parts.GroupBy(name=>name).Select(g=>g.Count()==1?g.Key:g.Count()+"× "+g.Key));
        }

        static string ForecastText(Forecast v)
        {
            if(v==null || v.Unknown)return "Outcome unknown";
            if(v.Me<0)return "You lose "+(-v.Me)+" LP";
            if(v.Foe<0)return "Deal "+(-v.Foe)+" damage";
            if(v.Theirs.Count>0 && v.Mine.Count>0)return "Both fall";
            if(v.Theirs.Count>0)return "Defeat target";
            return v.Mine.Count>0?"Your monster falls":"No damage";
        }

        static string SkillName(Effect fx) => fx.Skill ?? (fx.Deed switch {
            "kill"=>"Destroy a monster", "return"=>"Return to hand", "mark"=>"Mark a target",
            "tire"=>"Prevent an attack", "twice"=>"Attack twice", "grow"=>"Gain "+fx.N+" ATK",
            "feud"=>"Force a battle", "draw"=>"Draw a card", "spit"=>"Release a shark",
            "lift"=>"Take flight", "hide"=>"Turn face down", "row"=>"Clear the back row",
            "veil"=>"Set a monster", _=>"Activate effect"
        });

        // Offer the closest legal recipe instead of a generic blocked message.
        public string MissingMaterials(Card spell)
        {
            if(spell?.Kind!="make" || Book.StyleOf(Game.Me.Style).Call!="fusion")return null;
            var best=Game.Calls().OrderBy(o=>o.Missing.Count).FirstOrDefault();
            if(best==null || best.Ok || best.Why!=null || best.Missing.Count==0)return null;
            if(Game.Me.Style=="Hero")return "Summon Masquerin before changing forms.";
            if(Game.Me.Style=="Topology")return "Combine smaller knots to match the target loop count.";
            string need=string.Join(" + ",best.Missing.Select(k=>Game.Facts(k).Name.Split(',')[0]));
            return "For "+ShortName(best.Card)+", you need "+need+" in hand or on the field.";
        }

        static IEnumerable<int?> Targets(List<int> l) => l == null ? new int?[] { null } : l.Select(n => (int?)n);

        IEnumerable<List<int>> Payments(Card c)
        {
            int[] row = Enumerable.Range(0, Rule.Zones).Where(z => Game.Me.Field[z] != null).ToArray();
            for (int mask = 0; mask < (1 << row.Length); mask++)
            {
                var zones = row.Where((z, i) => (mask & (1 << i)) != 0).ToList();
                if (Game.Pays(c, zones)) yield return zones;
            }
        }

        public IEnumerable<Option> Options(Card c)
        {
            var d = Game;
            if (!Human || d.Ask != null || d.Winner != null || c == null) yield break;
            var p = d.Me;
            int z = Array.IndexOf(p.Field, c);
            if (z >= 0)
            {
                if (d.CanAttack(z))
                {
                    if (d.Direct(z)) yield return new Option("Direct attack", new Move { A = "attack", Z = z },ForecastText(d.Forecast(z)));
                    for (int t = Rule.Zones - 1; t >= 0; t--)
                    {
                        var foe = d.Foe.Field[t];
                        if (foe == null) continue;
                        var forecast = d.Forecast(z, t);
                        yield return new Option(foe.Hidden?"Attack face-down monster":"Attack "+ShortName(foe,1),
                            new Move { A="attack", Z=z, T=t }, "Zone "+(5-t)+"   ·   "+ForecastText(forecast));
                    }
                }
                if (d.CanStart(z))
                {
                    foreach (int? at in Targets(d.Marks(c)))
                    {
                        var fx=d.Fx(c);
                        string action=SkillName(fx), target=Target(c,at);
                        if(fx.Cost=="give")
                            foreach(int give in d.Gives(z))
                                yield return new Option(action,new Move{A="power",Z=z,At=at,Tributes=new List<int>{give}},
                                    Join(target,"Tribute "+Ally(give)));
                        else if(fx.Cost=="card")
                            foreach(var discard in p.Hand)
                                yield return new Option(action,new Move{A="power",Z=z,At=at,Id=discard.Id},
                                    Join(target,"Discard "+ShortName(discard)));
                        else
                        {
                            string pay=fx.Cost switch {
                                "life"=>"Pay "+fx.Pay+" LP", "rest"=>"Skip attack",
                                "part"=>"Use "+fx.Pay+" part", _=>""
                            };
                            yield return new Option(action,new Move{A="power",Z=z,At=at},Join(target,pay));
                        }
                    }
                }
                if ((p.Style=="Tech" || p.Style=="Candy") && d.Docks().Contains(z))
                    foreach(var part in p.Hand.Where(d.CanDock).GroupBy(card=>card.Slug).Select(group=>group.First()))
                        yield return Attach(part,z,true);
                if (d.CanTurn(z)) yield return new Option(c.Pos == "atk" ? "Defend" : "Turn to attack", new Move { A = "turn", Z = z });
                if (d.CanSplit(z)) yield return new Option("Split", new Move { A = "split", Z = z });
                if (d.Winds(z) is int next) yield return new Option("Wind to " + next, new Move { A = "wind", Z = z });
                yield break;
            }
            if (p.Extra.Contains(c))
            {
                foreach (var r in d.Hails().Where(x => x.Card == c))
                    yield return new Option("Call", new Move { A = "call", As = c.Id },Cost(r));
                yield break;
            }
            if (!p.Hand.Contains(c) && (!p.Back.Contains(c) || c.Up)) yield break;
            if (d.CanSummon(c))
            {
                foreach (var pay in Payments(c))
                {
                    string cost=pay.Count==0?"":"Tribute "+string.Join(" + ",pay.Select(i=>{
                        var card=p.Field[i];
                        bool duplicate=p.Field.Count(x=>x!=null && x.Slug==card.Slug)>1;
                        return ShortName(card)+(duplicate?" ("+(i+1)+")":"");
                    }));
                    if (d.Openly(c)) yield return new Option("Summon", new Move { A = "summon", Id = c.Id, Tributes = pay },cost);
                    yield return new Option("Set in defense", new Move { A = "summon", Id = c.Id, Tributes = pay, Hidden = true },cost);
                }
            }
            if (d.Winds(id: c.Id) is int hour) yield return new Option("Wind to " + hour, new Move { A = "wind", Id = c.Id });
            if (d.CanDock(c)) foreach (int dock in d.Docks())yield return Attach(c,dock,false);
            if (d.CanPlay(c) && !Book.IsTrap(c.Kind))
            {
                if (d.Brings(c.Kind))
                {
                    foreach (var r in d.Calls().Where(x => x.Ok))
                        yield return new Option("Call "+ShortName(r.Card), new Move { A = "play", Id = c.Id, As = r.Card.Id },Cost(r));
                }
                else foreach (var aim in Targets(d.Aims(c)))
                    foreach (var at in Targets(d.Marks(c)))
                        yield return new Option(c.Kind=="equip"?"Equip":c.Kind=="field"?"Activate field":"Activate spell",
                            new Move { A="play",Z=aim,At=at,Id=c.Id },
                            Join(aim.HasValue ? Ally(aim.Value) : "",Target(c,at)));
            }
            if (d.CanSet(c)) yield return new Option("Set face down", new Move { A = "set", Id = c.Id });
        }
    }
}
