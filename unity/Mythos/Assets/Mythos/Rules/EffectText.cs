namespace Mythos.Rules
{
    // In a duel "you" always means the person looking at the screen. The
    // inspector keeps the printed rules, which address the owner of the card.
    public static class EffectText
    {
        public static string ShieldedTrap(string kind,bool choosing=true) => kind switch {
            "mirror" when choosing=>"The attacker is shielded. The attack continues even if you spend Mirror.",
            "mirror"=>"The attacker is shielded. The attack continues.",
            "pit"=>"The summoned monster is shielded. It stays in play.",
            _=>null
        };

        public static string Spell(Session source,Ev e,Card[] visible,string actor)
        {
            if(e.E is not ("spell" or "snare") || e.P is not int p || e.Kind==null)return null;
            string style=source.Game.Side[p].Style;
            var spell=Book.SpellOf(e.Kind,style);
            if(spell==null)return null;
            bool own=p==0,reply=e.E=="snare";
            string side=own?"Your":actor;
            string foe=own?"Rival":"Your";
            string attacks=own?"Your rival cannot attack":"You cannot attack";
            string Target()
            {
                // A second monster can occupy the defender's slot by the end of combat.
                if(reply && e.Kind=="equip" && e.Foe!=null)
                    return source.Game.Facts(e.Foe).Name.Split(',')[0];
                // On a response, Z is the rear slot of the opened card.
                if((reply?e.Target:e.Z) is int z && z>=0 && visible!=null && z<visible.Length &&
                    visible[z] is Card c && !c.Hidden && c.Slug!=null)
                    return source.Name(c,p).Split(',')[0];
                return own?"Your monster":"A rival monster";
            }

            int n=spell.N;
            bool shield=source.Game.Side[1-p].Shield;
            switch(e.Kind)
            {
                case "field": return side+" field bonus   ·   +"+n+" ATK and DEF.";
                case "equip": return Target()+" gains "+n+" ATK.";
                case "smite": return (own?"You pay ":"Your rival pays ")+n+" LP. "+
                    (shield?"Shields block destruction.":foe+" monster falls.");
                case "mend":
                    // The response prompt precedes resolution. The log has the draw count.
                    bool draws=e.N.HasValue?e.N>0:source.Game.Side[p].Deck.Count>1;
                    return (own?"You recover ":"Your rival recovers ")+n+" LP"+
                        (!draws?". No card drawn.":own?" and draw a card.":" and draws a card.");
                case "burn": return (own?"Your rival loses ":"You lose ")+n+" LP.";
                case "draw": return (own?"You draw ":"Your rival draws ")+"up to "+n+" cards.";
                case "revive": return side+" strongest fallen monster returns in defense.";
                case "hush": return attacks+(reply?" again this turn.":" next turn.");
                case "gale": return foe+" back row and field spell are cleared.";
                case "mirror": case "pit":
                    if(shield)return ShieldedTrap(e.Kind,choosing:false);
                    return foe+(e.Kind=="mirror"?" attacker falls.":" summoned monster falls.");
                case "deny": return "The preceding play is cancelled.";
                case "dusk":
                    if(reply && e.When=="attack")return foe+" attacker turns face down. The attack stops.";
                    if(reply && e.When=="summon")return foe+" monster turns face down. Its summon effect won't trigger.";
                    return "One face-up monster turns face down in defense.";
                case "bolt": return reply?"The new set card or lasting spell is stopped.":
                    (own?"Your rival loses":"You lose")+" a back-row card or field spell.";
                case "make": return side+" materials combine for a summon.";
                case "way": return style switch {
                    "Topology"=>side+" tied dragon can split once per turn with an open zone.",
                    "Kitchen"=>side+" dish can split once per turn. Extra ingredients return to "+(own?"your hand.":"the rival hand."),
                    "Dragon"=>own
                        ?"With its rider face up, your dragon needs no tribute. It still uses your normal summon."
                        :"With its rider face up, a rival dragon needs no tribute. It still uses their normal summon.",
                    "Hero"=>(own?"You draw":"Your rival draws")+" Quick Change while the hero stands, unless one is in hand.",
                    _=>null
                };
                case "sign": break;
                default: return null;
            }

            return style switch
            {
                "Dragon"=>side+" rider calls a dragon. Its summon effect does not trigger.",
                "Magician"=>side+" field gains up to two ink creatures.",
                "Fish"=>foe+" monster with "+n+" ATK or less leaves the field.",
                "Tech"=>side+" machine gains a part from the graveyard or deck.",
                "Sports"=>side+" substitute enters in attack position, even during battle.",
                "Myth"=>side+" fallen statues return in defense, up to two.",
                "Undead"=>side+" pupils rise in defense, up to two.",
                "Garden"=>side+" strongest fallen plant returns in defense, in bloom.",
                "Dino"=>Target()+" can attack twice this turn.",
                "Shadow"=>side+" new face-down monster can flip this turn.",
                "Candy"=>foe+" monsters lose "+n+" ATK and DEF.",
                "Clockwork"=>(own?"Your rival":"You")+" can only set monsters next turn.",
                "Arcade" or "Pixel"=>side+" new monster enters in attack position, even during battle.",
                "Racer"=>Target()+" can attack past defenders this turn.",
                "Topology"=>side+" field gains up to two one-loop dragons. No summon effects.",
                "Trooper"=>shield?"One monster is offered. Shields block destruction.":
                    "One monster is offered to destroy up to two "+(own?"rival monsters.":"of your monsters."),
                "Bird"=>foe+" face-up monsters turn to defense. "+attacks+" next turn.",
                "Starship"=>side+" monsters cannot be destroyed until "+(own?"your next turn.":"the next rival turn."),
                "Egypt"=>"Each side risks its strongest face-up monster or loses "+n+" LP without one.",
                "Norse"=>"All monsters without protection fall on both sides.",
                "Puppet"=>foe+" monster attacks its strongest ally or its own side directly.",
                "Hero"=>side+" hero returns with +"+n+" ATK per fallen form.",
                "Kitchen"=>(own?"You find ":"Your rival finds ")+"up to "+n+" missing cards.",
                _=>null
            };
        }

        // Both participants in a forced attack are face up. A lone monster
        // attacks its own controller, even though the rival played the spell.
        public static string ForcedAttack(Session source,Ev fight,bool past=false)
        {
            if(fight.E!="feud" || fight.Slug==null || fight.P==null)return null;
            string name=source.Game.Facts(fight.Slug).Name.Split(',')[0];
            string target=fight.Foe!=null?source.Game.Facts(fight.Foe).Name.Split(',')[0]:
                fight.P==0?"you":"your rival";
            return name+(past?" was":" is")+" forced to attack "+target+".";
        }

        public static string Triggered(Session source,Ev effect,Ev result=null)
        {
            if(effect.E!="effect" || effect.P is not int p)return null;
            var power=source.Game.EffectOf(effect.Slug);
            if(power?.Deed=="row")
            {
                // A replay reads the effect alone. Count the cards actually lost,
                // including the field spell only if it was among the targets.
                var loss=result?.E=="gale" && result.P==1-p?result:effect;
                string skill=power.Skill==null?"":power.Skill+"   ·   ";
                if(loss.N is not int count || count<1)
                    return skill+"Targets "+(p==1?"your":"your rival’s")+" back row or field spell.";
                string who=p==1?"You lose ":"Your rival loses ";
                int rear=count-(loss.Ground?1:0);
                string cards=rear==0?"":rear==1?"a back-row card":rear+" back-row cards";
                if(loss.Ground)cards+=(rear>0?" and ":"")+(p==1?"your":"their")+" field spell";
                return skill+who+cards+".";
            }
            var change=result is { E:"boost", Z:null } && result.P==1-p?result.By:effect.By;
            if(change is int delta && delta<0 && power?.Deed=="weaken")
                return (p==1?"Your":"Your rival’s")+" face-up monsters lose "+(-delta)+" ATK.";
            if(result?.P is not int seat)return null;
            if(result.E=="feud")return ForcedAttack(source,result);
            if(result.E=="summon" && seat==p && result.Slug!=null && !result.Hidden)
                return "Called "+source.Game.Facts(result.Slug).Name.Split(',')[0]+(result.Token?" (token)":"")+
                    (result.Pos=="def" || result.Token && result.Pos==null?" in defense.":".");
            if(result.E=="destroy" && result.Why=="return" && result.Token)
                return "The token leaves play instead of returning to hand.";
            if(result.E=="life" && seat!=p && !result.Blow && result.By is int by && by<0 &&
                result.Src?.P==p && result.Src.Slug==effect.Slug)
                return (seat==0?"You lose ":"Your rival loses ")+(-by)+" LP.";
            if(result.E=="tire" && result.Z is int z)
                return (seat==0?"Your monster in zone "+(z+1):"The rival monster in zone "+(Rule.Zones-z))+" cannot attack.";
            if(result.E=="drop" && !result.Own)
                return seat==0?"You lose a card from hand.":"Your rival loses a card from hand.";
            return null;
        }
    }
}
