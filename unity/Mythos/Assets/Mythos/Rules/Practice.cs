using System.Linq;

namespace Mythos.Rules
{
    // Each lesson starts from a real draw. Replay legal moves, including the rival's turn.
    public static class Practice
    {
        public static readonly string[] Examples = { "Dragon", "Racer", "Fish", "Norse" };
        /// <summary>Who sits across in a lesson. The lesson itself does not change with it: your cards come from the same seed.</summary>
        public static System.Func<string,string> Partner = _ => "Kitchen";
        static Move Summon(int id, bool hidden=false) => new Move { A="summon", Id=id, Hidden=hidden };
        static Move Wind(int id) => new Move { A="wind", Id=id };
        static Move Play(int id) => new Move { A="play", Id=id };
        static Move Dock(int id, int zone) => new Move { A="dock", Id=id, Z=zone };
        static Move End => new Move { A="finish" };

        public static Session Open(string deck)
        {
            Session Replay(int seed, params Move[] moves)
            {
                var s = new Session(deck,Partner(deck),seed);
                void WaitForPlayer()
                {
                    for (int i=0; i<60 && (!s.Human || s.Game.Ask!=null); i++)
                        s.Step(s.Human ? s.Answers().Last().Move : null);
                }
                WaitForPlayer();
                foreach (var move in moves)
                {
                    s.Step(move);
                    WaitForPlayer();
                }
                return s;
            }

            return deck switch {
                "Dragon" => Replay(2,End),
                "Kitchen" => Replay(8,Summon(9),End),
                "Clockwork" => Replay(25,Wind(15),End,Wind(2),End),
                "Dino" => Replay(5,Summon(13),End),
                "Sports" or "Myth" or "Racer" or "Candy"
                    => Replay(4,Summon(9),End,Summon(1)),
                // Leave face-up targets for the ace's power, including two rivals for Maestrigon.
                "Trooper" => Replay(80,Summon(9),End,Summon(15)),
                "Undead" => Replay(16,End,Summon(14),Play(16)),
                "Starship" => Replay(2,Summon(4),Play(17),End),
                "Puppet" => Replay(28,End,Summon(9,hidden:true),End,Summon(11)),
                // Let the first attack resolve so Draxelor can strike twice and Khepharon can seal a zone.
                "Pixel" => Replay(18,Summon(1),End,Summon(8)),
                "Egypt" => Replay(191,End,Summon(8),End),
                "Garden" => Replay(4,Summon(9),End),
                "Fish" => Replay(18,Summon(14),End,Summon(10)),
                "Bird" => Replay(6,Summon(4),End,Summon(10)),
                "Norse" => Replay(17,Summon(11),End,Summon(2)),
                "Tech" => Replay(60,Summon(12),Dock(1,2),End),
                "Shadow" => Replay(73,Summon(14),Play(18),End,Summon(9)),
                "Magician" => Replay(71,Summon(3),Play(18),End),
                "Topology" => Replay(2,Summon(8),End),
                "Hero" => Replay(4,Summon(1),End),
                _ => throw new Refused("Choose a practice deck.")
            };
        }

        public static Card Starter(Session duel) => duel.Game.Me.Hand.Concat(duel.Game.Me.Extra)
            .First(c=>duel.Options(c).Any(o=>o.Move.As.HasValue));
    }
}
