// The small repeatable generator of the browser game (random in game/rules.js), bit for bit, so that a duel can be played again from its seed.
namespace Mythos.Rules
{
    public sealed class Chance
    {
        uint state;

        /// Only the last 32 bits of the seed count; 0 is taken as 1.
        public Chance(long seed)
        {
            state = unchecked((uint)seed);
            if (state == 0) state = 1;
        }

        /// The next number, from 0 up to but not including 1.
        public double Next()
        {
            unchecked
            {
                state += 0x6d2b79f5u;
                uint t = (state ^ (state >> 15)) * (1u | state);
                t = (t + (t ^ (t >> 7)) * (61u | t)) ^ t;
                return (t ^ (t >> 14)) / 4294967296.0;
            }
        }
    }
}
