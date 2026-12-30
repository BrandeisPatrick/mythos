using System.Collections.Generic;
using System.Linq;

namespace Mythos.Rules
{
    // Store only what the player may read. A log line never keeps a card or event.
    public sealed class LogLine
    {
        public readonly int Turn, Player;
        public string Text { get; private set; }
        public bool Payment => materials != null;
        readonly int step, seat;
        readonly bool turnStart;
        readonly List<string> materials;
        int rivalDraws;
        bool battle;
        string removalSource;

        LogLine(int turn,int player,int move,int actor,string text,bool start,bool payment)
        {
            Turn=turn;
            Player=player;
            step=move;
            seat=actor;
            Text=text;
            turnStart=start;
            if(payment)materials=new List<string>();
        }

        public static string Arrival(Duel game,Ev e)
        {
            if(e.E!="rise" || e.Hidden || e.Slug==null)return null;
            string origin=e.From switch
            {
                "deck"=>"From deck", "grave"=>"From graveyard", "hand"=>"From hand",
                "split"=>"Split", _=>null
            };
            if(game.EffectOf(e.Slug)?.When!="come")return origin;
            return (origin==null?"":origin+"  ·  ")+"No summon effect";
        }

        public static string Flight(Session source,Ev e,bool covered)
        {
            if(e.P==1 && (covered || e.Hidden || e.Slug==null))
                return "A face-down rival bird took flight.";
            return source.Game.Facts(e.Slug).Name.Split(',')[0]+" took flight.";
        }

        // The result screen should agree with the attack preview when a
        // monster's own skill finishes what the contact damage started.
        public static string FinishingSkill(IReadOnlyList<Ev> events,int index)
        {
            var end=events[index];
            if(end.E!="life" || end.Now!=0 || end.Blow || end.By is not int bonus || bonus>=0 ||
                end.Src?.Slug==null || end.P==end.Src.P)return null;
            int hit=0;
            for(int i=index-1;i>=0;i--)
            {
                var item=events[i];
                if(item.E is "turn" or "feud" or "spell")break;
                if(item.E=="battle")
                {
                    if(hit<=0 || item.P!=end.Src.P || item.Slug!=end.Src.Slug)break;
                    string skill=Book.EffectOf(item.Slug)?.Skill??"skill";
                    return (hit-bonus)+" damage\n"+hit+" battle + "+(-bonus)+" from "+skill;
                }
                if(item.E!="life" || item.P!=end.P)continue;
                if(!item.Blow || hit>0)return null;
                hit=-(item.By??0);
            }
            return null;
        }

        // Several abilities can pay out in one frame at the start of a turn.
        // Combine only adjacent recoveries from the same side. Keep each log row.
        public static (int count,int amount,string text) Recovery(IReadOnlyList<Ev> events,int first,string actor)
        {
            var source=events[first];
            if(source.E!="effect" || source.P is not int p)return default;
            int count=0,amount=0;
            for(int j=first;j+1<events.Count;j+=2)
            {
                var effect=events[j];
                var gain=events[j+1];
                if(effect.E!="effect" || effect.Slug==null || effect.P!=p || gain.E!="life" ||
                    gain.By is not int n || n<=0 || gain.Blow || gain.P!=p ||
                    gain.Src?.Slug!=effect.Slug || gain.Src.P!=p)break;
                count++;
                amount+=n;
            }
            if(count==0)return default;
            string skill=count==1?Book.EffectOf(source.Slug)?.Skill:count+" effects";
            string line=(string.IsNullOrEmpty(skill)?"":skill+"   ·   ")+
                (p==0?"You recover ":actor+" recovers ")+amount+" LP.";
            return (count,amount,line);
        }

        public static string Material(Session source,int seat,Ev e,bool covered=false)
        {
            if(e.Wind)return null;
            if(e.E=="drop" && e.Part)
                return seat==0 && e.Card!=null?source.Name(e.Card).Split(',')[0]+" (hand)":"Hand card";
            if(e.E!="destroy" || e.Why!="fuse")return null;
            if(seat==1 && (covered || e.Hidden))return "Face-down monster";
            return e.Slug==null?"Monster":source.Game.Facts(e.Slug)?.Name?.Split(',')[0]??"Monster";
        }

        // Live play prepends each event. A restored duel appends and reverses once.
        public static void Add(List<LogLine> lines,bool live,Session source,int before,Ev e,
            string actor,string text,string material=null)
        {
            int last=live?0:lines.Count-1;
            var previous=lines.Count==0?null:lines[last];
            var game=source.Game;
            bool start=e.E=="turn";
            // Finish advances the game before its discards are shown.
            bool ending=before!=game.Player && !start && previous?.Turn!=game.Turn;
            int turn=game.Turn-(ending?1:0), seat=e.P??before;
            bool sameMove=previous!=null && previous.step==source.Steps && previous.Turn==turn;
            bool draw=seat==1 && e.E=="draw" && !e.Help && !e.Draft && !e.FromZone.HasValue;
            if(sameMove)
            {
                // The rival's hand is private. Count only ordinary draws from the deck.
                if(draw && previous.rivalDraws>0)
                {
                    previous.Text=actor+" drew "+(++previous.rivalDraws)+" cards";
                    return;
                }
                if(previous.battle && e.E=="life" && e.Blow)
                {
                    previous.Text+="   ·   "+text;
                    previous.battle=false;
                    return;
                }
                // Name the source alongside our own losses. Leave long lists their own row.
                if(e.E=="gale" && seat==0 && previous.removalSource!=null)
                {
                    string loss=previous.removalSource+"   /   "+text;
                    if(loss.Length<=100)
                    {
                        previous.Text=loss;
                        previous.removalSource=null;
                        return;
                    }
                }
            }
            bool join=material!=null && sameMove && previous.Payment && previous.seat==seat;
            var row=previous;
            if(!join)
            {
                row=new LogLine(turn,ending?before:game.Player,source.Steps,seat,text,start,material!=null);
                if(draw)row.rivalDraws=1;
                row.battle=e.E=="battle" || e.E=="destroy" && e.Why=="battle";
                if(e.E=="effect" && seat==1 && !e.Hidden && e.Slug!=null && e.N>0 &&
                    game.EffectOf(e.Slug) is {Deed:"row"} power)
                    row.removalSource=actor+"   /   "+game.Facts(e.Slug).Name.Split(',')[0]+
                        (power.Skill==null?"":"   ·   "+power.Skill);
                // Keep a turn announcement until it has a play of its own.
                if(previous!=null && previous.turnStart && previous.Turn==turn)lines[last]=row;
                else if(live)lines.Insert(0,row);
                else lines.Add(row);
            }
            if(material==null)return;
            row.materials.Add(material);
            var costs=row.materials.GroupBy(name=>name).Select(g=>g.Count()==1?g.Key:g.Count()+"× "+g.Key);
            row.Text=text+"   /   "+string.Join(" + ",costs);
        }
    }
}
