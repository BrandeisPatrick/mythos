// The plain data of a duel. The names are those of game/rules.js with a capital letter, so that both versions can be read side by side.
// What is absent in the browser game is null, false or 0 here. unity/notes/PORTING.md says how the two are compared.
using System.Collections.Generic;

namespace Mythos.Rules
{
    /// A card in a pile or a hand, and also a monster that stands on the table: the browser game uses one kind of object for both.
    public sealed class Card
    {
        public string Type;            // "monster" or "spell"; null for a monster on the table, as in the browser game
        public string Slug, Kind;      // a monster has a slug, a spell a kind
        public int Id;
        public bool Extra, Up;         // Extra: waits beside the deck. Up: a card behind the monsters that lies open

        // on the table only
        public string Pos;             // "atk" or "def"
        public bool Hidden, Attacked, Turned, Past, Twice, Token, Fought, Calm, Used, Again, Known, Column;
        public int Plus, Guard, Dash, Leaf, Stuck;
        public int? Late;              // the turn in which it came after the first attack
        public int? Held;              // the turn in which it last survived a lost battle (deed "hard")
        public List<Card> Parts;       // the fuel under an ace
        public List<Card> Of;          // what a dish or a knot is made of
        public Card Under;             // the plain hero under a mask

        public Card Clone() => (Card)MemberwiseClone(); // like { ...card }: the lists are shared, not copied
    }

    /// A monster that is up in the air. From: the zones it left, only when two birds flew up as one.
    public sealed class Flight { public Card M; public int Z; public List<int> From; }
    /// A shot that falls at the start of the next turn.
    public sealed class Aim { public int Id, By; }
    /// Somebody may come, and his owner still has to choose who.
    public sealed class Due { public string From; public int? N; public int? Not; }
    /// A rider or a shark on its way back to the table. C: the card itself, for a shark.
    public sealed class Thrown { public string Slug; public int Z; public Card C; }

    public sealed class Side
    {
        public string Style;
        public int Life, Home;
        public List<Card> Deck = new List<Card>(), Hand = new List<Card>(), Extra = new List<Card>(), Grave = new List<Card>();
        public Card[] Field = new Card[5], Back = new Card[5];
        public Card Ground;
        public string[] Tomb = new string[5];   // who lies wrapped in a zone and blocks it
        public bool Summoned, Hushed, Barred, Shield, Pulled, Lost, Called;
        public int Count;
        public int? Mark;
        public List<Due> Due = new List<Due>();
        public List<Flight> Sky;
        public List<Aim> Aims;
        public List<Thrown> Thrown;

        public Side Clone() => (Side)MemberwiseClone(); // like { ...side }: the lists are shared, not copied
    }

    /// Who pays: a zone of the table, a card by its id, or a card by its id out of a graveyard.
    public sealed class Payer { public int? Z; public int? Id; public Payer() { } public Payer(int? z, int? id) { Z = z; Id = id; } }

    /// What stopped the duel until somebody answers.
    public sealed class Ask
    {
        public int P;
        public string When, Kind;
        public int? Z, T;
        public List<int> May = new List<int>();
        public List<int> Ids;
    }

    // Recover a card's original slot from the moves, including across a
    // response prompt. These presentation fields never enter Canon.
    public sealed class Link { public int P; public string Kind; public int? FromZone; }

    /// What is going on while the other side may answer.
    public sealed class Chain
    {
        public string When;
        public int? Z, T, P, At, As, FromZone;
        public int? FromHandIndex, FromHandCount;
        public Card Card;
        public List<Payer> Given;
        public List<Link> Links = new List<Link>();
    }

    /// What an ace or a fused monster is made of just now.
    public sealed class Recipe
    {
        public Card Card;
        public List<Payer> Of = new List<Payer>();
        public List<string> Missing = new List<string>();
        public string Why;      // "turn", "one", "barred", "room" or null
        public bool Ok, Stay;
    }

    public sealed class Source { public int P; public string Kind, Slug; }
    public sealed class Attacker { public int P; public int? Z; public string Slug; }

    /// One event for the screen. E says what happened; the other fields are filled as in the browser game.
    /// Three names carry two kinds of value there and are split here: at (At, AtList), from (From, FromZone), card (Card, CardStopped).
    public sealed class Ev
    {
        public string E;
        public int? P, Z, T, Target, Id, By, Now, N, At, FromZone, Atk, Against, Loss, Under, Parts;
        public int? FromHandIndex, FromHandCount, FromHandId;
        public List<int> AtList, May, Ids;
        public string Slug, Kind, Why, From, Form, Foe, Pos, Result, When, Make;
        public bool Hidden, Token, Fuse, Air, Draft, Help, Own, Part, Kept, Wind, Out, Ground, Forced, Flipped, Direct, Blow, Main, Stay, Yard, CardStopped, Heads;
        public Card Card;
        public Source Src;
        public Attacker Attacker;

        public Ev() { }
        public Ev(string e, int? p = null, int? z = null) { E = e; P = p; Z = z; }
    }

    /// One move as plain data, as a page sends it to a friend: see Duel.Do. A = "summon", "play", "attack", "turn", "set", "power", "split", "call", "wind", "dock", "finish" or "answer".
    public sealed class Move
    {
        public string A;
        public int? P, Id, Z, T, At, As, To;
        public int? Rear; // Old set moves can carry an unrelated To.
        public bool Hidden;
        public List<int> Ids, Tributes;
    }

    /// A move that the rules refuse. It changes nothing.
    public sealed class Refused : System.Exception { public Refused(string why) : base(why) { } }
}
