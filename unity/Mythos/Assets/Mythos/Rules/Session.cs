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
        public readonly string PlayerList;
        readonly List<string> moves = new List<string>();
        public bool Human => (Game.Ask?.P ?? Game.Player) == 0;
        public int Steps => moves.Count;

        public Session(string player, string rival, int seed, bool legacy = false, string playerList = null)
        {
            Decks = new[] { player, rival };
            Seed = seed;
            if (legacy && playerList != null) throw new ArgumentException("Older duels use the original deck.");
            PlayerList = playerList;
            var all = Book.Monsters.Where(m => !m.Old).ToList();
            List<Card> Pack(string name)
            {
                var cards = all.FindAll(c => c.Deck == name);
                if (cards.Count == 0) throw new ArgumentException("Unknown deck");
                return Deck.Build(cards, name);
            }
            var own = playerList == null ? Pack(player) : DeckList.Deal(player,playerList);
            Game = new Duel(all, own, Pack(rival), seed, Decks) { Choice = true, LegacySkills = legacy };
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
            // Overflow materials go back to the hand. Annotate their origin
            // for both the live display and the replayed log.
            var split=events.Find(e=>e.E=="destroy" && e.Why=="split");
            if(split!=null)
                foreach(var item in events)
                    if(item.E=="draw" && item.P==split.P)item.FromZone=split.Z;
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
            // The public shield event is the same for all zones. Locate the body
            // for the replay and caption without changing a rule event or a save.
            Ev battle=null;
            foreach(var e in events)
            {
                if(e.E is "battle" or "feud")battle=e;
                if(e.E!="style" || e.Kind!="sign")continue;
                if(battle!=null)e.Z=e.P==battle.P?battle.Z:battle.Target;
                else if(move?.A is "power" or "play" && move.At is int target && target>=0 && target<Rule.Zones)
                    e.Z=target;
            }
            return events;
        }

        public string Save()
        {
            var head=new List<string> { PlayerList!=null?"3":Game.LegacySkills?"1":"2", Decks[0], Decks[1], Seed.ToString(), Game.Check() };
            if(PlayerList!=null)head.Add(PlayerList);
            return string.Join("\n",head.Concat(moves));
        }

        public static Session Load(string saved) => Load(saved,null);

        // A resume can collect the log during the ordinary replay. Read each
        // event immediately, before the next move changes the turn or the cards.
        public delegate void ReplayEvent(Session source,int before,Card[] back,Ev entry);

        public static Session Load(string saved,ReplayEvent record)
        {
            var lines = saved.Split('\n');
            bool edited=lines[0]=="3";
            int start=edited?6:5;
            if (lines.Length < start || lines.Length > 4096 || (!edited && lines[0] != "1" && lines[0] != "2")) throw new FormatException();
            var s = new Session(lines[1], lines[2], int.Parse(lines[3]), lines[0]=="1", edited?lines[5]:null);
            for (int i = start; i < lines.Length; i++)
            {
                var move=lines[i]==""?null:MoveText.ReadMove(lines[i]);
                if(record==null)s.Step(move);
                else s.ReplayStep(move,record);
            }
            if (s.Game.Check() != lines[4]) throw new FormatException("This duel used different rules.");
            return s;
        }

        void ReplayStep(Move move,ReplayEvent record)
        {
            int before=Game.Player;
            var own=Game.Side[0];
            var back=own.Back.Append(own.Ground).ToArray();
            var hidden=Game.Side[1].Field.Select(c=>c?.Hidden==true).ToArray();
            foreach(var entry in DisplayStep(move))
            {
                // A destroy event can follow a flip or an unseen payment in the
                // same move. The final field no longer tells us which happened.
                int seat=entry.P??before;
                if(seat==0 && entry.Flipped && entry.Target is int target)hidden[target]=false;
                if(seat==1 && entry.Z is int z && z>=0 && z<hidden.Length)
                {
                    if(entry.E=="destroy")entry.Hidden|=hidden[z];
                    if(entry.E is "position" or "summon" or "rise" or "alight")hidden[z]=entry.Hidden;
                    if(entry.Hidden)entry.Slug=null;
                }
                if(seat==1 && entry.E is "draw" or "drop")entry.Card=null;
                record(this,before,back,entry);
            }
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
            public readonly Recipe Payment;
            public Option(string title, Move move, string detail = "", Recipe payment=null)
            { Title=title; Move=move; Detail=detail; Payment=payment; }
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
                string title=(p==0?"You played ":"Rival played ")+(card?.Name??"a spell");
                var chain=Game.Chain;
                if(q.When=="open" && chain!=null)
                {
                    string initial=chain.When switch {
                        "spell"=>Book.SpellOf(chain.Card.Kind,Game.Me.Style)?.Name??"Spell",
                        "attack"=>"Attack","set"=>"Card set","summon"=>"Summon",_=>"Effect"
                    };
                    title=initial+"   /   "+title;
                }
                return (title,card?.Text??"Respond before the spell resolves.");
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

        // Compare the two outcomes of a public attack without spending a card or guessing a counter.
        public string ResponseDetail(Card response=null)
        {
            var q=Game.Ask;
            if(q==null || !Human || q.Ids!=null)return "";
            if(q.When=="attack" && q.Z is int z && (response==null || response.Kind=="equip"))
            {
                var copy=Game.Twin();
                if(response!=null)
                {
                    if(!(q.T is int t) || copy.Foe.Field[t]==null)return "";
                    copy.Foe.Field[t].Plus+=Book.Spells["equip"].N;
                }
                var hit=copy.Forecast(z,q.T,true);
                if(hit==null || hit.Unknown)return "Outcome unknown";
                string life=hit.Foe<0?"Lose "+(-hit.Foe)+" LP":hit.Me<0?"Deal "+(-hit.Me):"No LP lost";
                return hit.Theirs.Count>0?life+" · Unit falls":life;
            }
            if(response==null)return q.When=="open"?"Resolve chain":"Keep set card";
            return response.Kind switch {
                "deny"=>"Discard one card", "bolt"=>q.When=="set"?"Destroy set card":"Stop spell",
                "mirror"=>"Destroy attacker", "pit"=>"Destroy summon", "hush"=>"Stop battle",
                "dusk"=>"Turn face down", "sign" when q.When=="fall"=>"Revive hero",
                _=>"If unanswered"
            };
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
                else yield return new Option(Name(c), new Move { A = "answer", Z = z },ResponseDetail(c));
            }
            yield return new Option("Pass", new Move { A = "answer" },ResponseDetail());
        }

        string ShortName(Card c,int seat=0) => Name(c,seat).Split(',')[0];
        string Ally(int zone) => ShortName(Game.Me.Field[zone])+"   /   Zone "+(zone+1);
        string Equipment(int zone)
        {
            var m=Game.Me.Field[zone];
            return Game.Atk(Game.Player,m)+" to "+Game.WithEquipment(Game.Player,m)+" ATK";
        }
        Option WindOption(Card card, int hour, Move move)
        {
            string source = move.Z is int zone ? "zone " + (zone + 1) : "hand";
            return new Option("Wind to " + hour, move, "Spend " + ShortName(card) + " from " + source);
        }

        Option Attach(Card part,int zone,bool fromField)
        {
            bool cake=Game.Me.Style=="Candy";
            string label=cake?"Add a tier":"Dock machine";
            string detail=fromField?ShortName(part)+" from hand":Ally(zone);
            if(cake)detail+="   ·   +"+Game.Adds(Game.Player)+" ATK / DEF";
            return new Option(label,new Move{A="dock",Id=part.Id,Z=zone},detail);
        }
        // Monster targets follow Duel.Marks. Rival slots start at zero, allies at Rule.Zones.
        // A power's Z is its caster. Rear spells reuse At, including Rule.Zones for the ground.
        public int? TargetOf(Card source, Move move)
        {
            if (move == null) return null;
            if (move.A == "attack")
                return move.T is int t && t >= 0 && t < Rule.Zones ? t : (int?)null;
            if (source == null || move.A is not ("play" or "power") || move.As.HasValue || Game.Rear(source))
                return null;
            if (move.At is int at)
                return at >= 0 && at < 2 * Rule.Zones ? at : (int?)null;
            if (move.A == "play" && source.Kind is "equip" or "sign" &&
                move.Z is int ally && ally >= 0 && ally < Rule.Zones)
                return Rule.Zones + ally;
            return null;
        }

        public string SpellWarning(Card source) => source?.Kind=="smite" && Game.Foe.Shield
            ? "Shield blocks destruction · Pay "+Book.Spells["smite"].N+" LP" : null;

        string Target(Card card, int? at)
        {
            if(at==null)return "";
            int z=at.Value;
            if(Game.Rear(card))
            {
                if(z==5)return Game.Foe.Ground is Card ground?ShortName(ground,1)+" · Field":"Field spell";
                string place="Back row "+(5-z);
                return Game.Foe.Back[z] is Card back && back.Up ? ShortName(back,1)+" · "+place:place;
            }
            return z<5 ? ShortName(Game.Foe.Field[z],1)+"   /   Zone "+(5-z)
                       : ShortName(Game.Me.Field[z-5])+"   /   Your zone "+(z-4);
        }
        static string Join(string first,string next) =>
            first==""?next:next==""?first:first+"   ·   "+next;

        string Cost(Recipe r)
        {
            var cards=r.Of.Select(x=>x.Z.HasValue?Game.Me.Field[x.Z.Value]:
                Find(x.Id.Value)??Game.Foe.Grave.Find(c=>c.Id==x.Id)).ToList();
            string family=Game.Me.Style;
            string method=Book.StyleOf(family).Call;
            var parts=cards.Select(c=>ShortName(c));
            string names=string.Join(" + ",parts.GroupBy(name=>name).Select(g=>g.Count()==1?g.Key:g.Count()+"× "+g.Key));
            if(method=="sum" && cards.All(c=>c?.Slug!=null))
            {
                if(family=="Clockwork")return "Strike twelve"+(names==""?"":" · "+names);
                var levels=cards.Select(c=>Game.Info(c).Level).ToList();
                return "Combine LV "+string.Join(" + ",levels)+" = "+levels.Sum();
            }
            if(method=="stack")return "Stack "+names;
            if(method!="ritual")return names;
            return family switch {
                "Egypt"=>"Return "+names+" to deck",
                "Myth"=>"Keep as pillars · "+names,
                "Dino"=>"Offer "+ShortName(cards[0])+" · Bury "+ShortName(cards[1]),
                _=>"Offer "+names
            };
        }

        public string ForecastText(int zone,int? target=null)
        {
            var v=Game.PreviewBlow(zone,target,false,out int finishingHit);
            if(v==null || v.Unknown)return "Outcome unknown";
            if(finishingHit!=0)return finishingHit>0?finishingHit+" damage · Lethal":"Lethal";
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
                    if (d.Direct(z)) yield return new Option("Direct attack", new Move { A = "attack", Z = z },ForecastText(z));
                    for (int t = Rule.Zones - 1; t >= 0; t--)
                    {
                        var foe = d.Foe.Field[t];
                        if (foe == null) continue;
                        yield return new Option(foe.Hidden?"Attack face-down monster":"Attack "+ShortName(foe,1),
                            new Move { A="attack", Z=z, T=t }, "Zone "+(5-t)+(foe.Hidden?"":foe.Pos=="def"?" · DEF":" · ATK")+"   ·   "+ForecastText(z,t));
                    }
                }
                if (d.CanStart(z))
                {
                    foreach (int? at in Targets(d.Marks(c)))
                    {
                        var fx=d.Fx(c);
                        string action=fx.Deed=="kill" && d.Foe.Shield ? "Shield blocks destruction" : SkillName(fx);
                        string target=Target(c,at);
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
                if (d.CanSplit(z)) yield return new Option(p.Style=="Topology"?"Untie":"Split", new Move { A = "split", Z = z });
                if (d.Winds(z) is int next) yield return WindOption(c,next,new Move { A = "wind", Z = z });
                yield break;
            }
            if (p.Extra.Contains(c))
            {
                foreach (var r in d.Hails().Where(x => x.Card == c))
                    yield return new Option("Call", new Move { A = "call", As = c.Id },Cost(r),r);
                yield break;
            }
            if (c.Up && c.Kind=="way" && p.Back.Contains(c) && p.Style is "Kitchen" or "Topology")
            {
                // The spell and the summoned monster offer the same legal move.
                foreach(int slot in Lists.Zones.Where(d.CanSplit))
                {
                    var unit=p.Field[slot];
                    string verb=p.Style=="Kitchen"?"Split ":"Untie ";
                    string cost="Zone "+(slot+1)+"   ·   "+unit.Of.Count+(p.Style=="Kitchen"?" ingredients":" dragons");
                    yield return new Option(verb+ShortName(unit),new Move{ A="split", Z=slot },cost);
                }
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
            if (d.Winds(id: c.Id) is int hour) yield return WindOption(c,hour,new Move { A = "wind", Id = c.Id });
            if (d.CanDock(c)) foreach (int dock in d.Docks())yield return Attach(c,dock,false);
            if (d.CanPlay(c) && !Book.IsTrap(c.Kind))
            {
                if (d.Brings(c.Kind))
                {
                    foreach (var r in d.Calls().Where(x => x.Ok))
                        yield return new Option("Call "+ShortName(r.Card), new Move { A = "play", Id = c.Id, As = r.Card.Id },Cost(r),r);
                }
                else
                {
                    string action=SpellWarning(c)??(c.Kind=="equip"?"Equip":c.Kind=="field"?"Activate field":"Activate spell");
                    foreach (var aim in Targets(d.Aims(c)))
                        foreach (var at in Targets(d.Marks(c)))
                            yield return new Option(action,new Move { A="play",Z=aim,At=at,Id=c.Id },
                                Join(aim.HasValue ? Ally(aim.Value) : "",
                                    c.Kind=="equip" && aim.HasValue?Equipment(aim.Value):Target(c,at)));
                }
            }
            if (d.CanSet(c)) yield return new Option("Set face down", new Move { A = "set", Id = c.Id });
        }
    }
}
