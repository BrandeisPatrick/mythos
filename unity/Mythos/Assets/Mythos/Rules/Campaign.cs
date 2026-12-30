using System;
using System.Linq;
using System.Collections.Generic;

namespace Mythos.Rules
{
    [Serializable]
    public sealed class Campaign
    {
        public string Player, PlayerList, Encounter, DuelSave;
        public int Seed, Wins, Day = 1, MapVersion;
        public List<string> Rivals = new();
        public float X, Z = -9, TimeLeft = 75, Grace = 12, Radius = 43;
        public bool Lost;
        // The map still needs last night's results after a save and reload.
        [Serializable]
        public struct NightDuel
        {
            public string Winner, Loser;
        }
        public List<NightDuel> NightDuels;
        public bool Over => Lost || Rivals.Count == 0;
        public float Safe => Limit(Day);
        public float Tomorrow => Limit(Day + 1);
        static float Limit(int day) => Math.Max(5,43-(day-1)*9.5f);
        static readonly float[] Camps={11.5f,30,31,16,33,13.5f,29};

        public float CampDistance(int region) => Math.Min(Camps[region],Safe*.77f);

        public void UpgradeMap()
        {
            // Unity may write null strings as empty ones. An absent list means the starter.
            if(string.IsNullOrEmpty(PlayerList))PlayerList=null;
            if(string.IsNullOrEmpty(Encounter) || string.IsNullOrEmpty(DuelSave) ||
                Rivals==null || !Rivals.Contains(Encounter))Encounter=DuelSave=null;
            if(MapVersion>=2) return;
            // Old saves keep their route, duel and the fraction of the night's tide already reached.
            Radius=Math.Clamp(5+(Radius-4)*9.5f/4.5f,Safe,43);
            MapVersion=2;
        }

        public bool Matches(Session duel) => duel.Decks[0]==Player && duel.Decks[1]==Encounter &&
            duel.PlayerList==PlayerList;

        public static Campaign New(string deck, int seed)
        {
            var rng = new Chance(seed);
            var other = Book.Data.Texts("walk").Where(k => k != deck).OrderBy(_ => rng.Next()).Take(7);
            return new Campaign { Player = deck, Seed = seed, MapVersion=2, Rivals = other.ToList(), X=3.75f, Z=-7.25f };
        }

        public void Advance(float dt)
        {
            if (Encounter != null || Over) return;
            Radius = Math.Max(Safe, Radius-dt*2.25f);
            TimeLeft = Math.Max(0, TimeLeft-dt);
            if (X*X+Z*Z > Radius*Radius) Grace = Math.Max(0,Grace-dt);
            else Grace = Math.Min(12,Grace+dt*2);
            if (Grace == 0) Lost = true;
            else if (TimeLeft == 0 && Day < 5) Night();
        }

        public void Challenge(string deck)
        {
            if (Encounter != null || Over || !Rivals.Contains(deck)) throw new Refused("Rival unavailable.");
            Encounter = deck;
        }

        public void Settle(bool won)
        {
            if (Over || Encounter == null) throw new Refused("No duel in progress.");
            if (!won) Lost = true;
            else { Rivals.Remove(Encounter); Wins++; }
            Encounter = DuelSave = null;
            if (!Over) Night();
        }

        // The other survivors pair off each night. An odd duelist gets a bye.
        void Night()
        {
            var rng = new Chance(Seed + Day * 101 + Wins);
            var pairs = Rivals.OrderBy(_ => rng.Next()).ToList();
            var results = new List<NightDuel>(pairs.Count/2);
            for (int i=1; i<pairs.Count; i+=2)
            {
                var (winner, loser) = rng.Next() < .5 ? (pairs[i-1], pairs[i]) : (pairs[i], pairs[i-1]);
                Rivals.Remove(loser);
                results.Add(new NightDuel { Winner=winner, Loser=loser });
            }
            NightDuels = results;
            Day = Math.Min(5, Day+1);
            TimeLeft = 75;
            Grace = 12;
        }
    }
}
