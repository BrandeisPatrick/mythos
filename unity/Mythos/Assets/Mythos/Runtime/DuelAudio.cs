using Mythos.Rules;

namespace Mythos
{
    internal static class DuelAudio
    {
        static string Surface(Monster actor) => actor?.Data.Map("surface")?.Text("substance");

        // The long takes are aligned with the breach, keel landing and weight
        // transfer of their own rigs. Small units use a shorter material sound.
        internal static string Arrival(Monster actor)
        {
            if(actor.Slug=="drakhavn")return "keel";
            if(actor.Slug=="regnath")return "tread";
            bool large=actor.Extra || actor.Level>=7;
            if(actor.Deck=="Starship")return large?"engine":"latch";
            return Surface(actor) switch {
                "water"=>large?"breach":"wake",
                "spark" or "bolt" or "powder"=>large?"engine":"latch",
                "fire" when large=>"kindle",
                "frost" when large=>"wing",
                "wind"=>large?"wing":"wind",
                "dust" or "marble" or "wood" when actor.Level>=4=>"unfold",
                _ when large=>"emerge",
                _ when actor.Level<=4=>"summon_small",
                _=>actor.Data.Text("range")=="ranged"?"summon_medium":"unfold"
            };
        }

        // The weapon determines the sound on contact. The same defender can
        // receive a fire strike or a bite without producing the same shatter.
        internal static (string windup,string launch,string impact,bool fire) Strike(Monster actor,bool stopped)
        {
            bool ranged=actor.Data.Text("range")=="ranged";
            string surface=Surface(actor);
            bool beam=ranged && (surface is "bolt" or "glow" or "pixel");
            // A short weight shift or mechanism, leaving room for the release.
            string windup=actor.Slug=="drakhavn"?"latch":surface switch {
                "water"=>"wake",
                "bolt" or "spark" or "powder"=>"latch",
                "dust" or "marble" or "wood" when actor.Level>=7=>"unfold",
                _ when actor.Deck=="Starship"=>"latch",
                _=>"wind"
            };
            string launch=beam?"beam":ranged?"loose":"swing";
            if(stopped)return (windup,launch,"ricochet",false);
            string impact=beam?"arc_hit":surface switch {
                "frost"=>ranged?"ice_shot":"break_ice",
                "water" when !ranged=>"bite",
                _=>"collision"
            };
            return (windup,launch,impact,surface=="fire");
        }
    }
}
