using System.Collections.Generic;
using System.Linq;

namespace Mythos.Rules
{
    // Choose from the session's legal payments without changing a card until confirmation.
    public sealed class Tribute
    {
        readonly List<Move> offers;
        readonly List<int> chosen=new List<int>();
        public readonly bool Hidden;
        public readonly int? To;
        public readonly int Cost;
        public IReadOnlyList<int> Chosen => chosen;

        public Tribute(Session session,Card card,Move intent)
        {
            var d=session.Game;
            if(intent?.A!="summon" || card?.Slug==null || intent.Id!=card.Id ||
                !d.Me.Hand.Contains(card) || intent.To is int zone && (zone<0 || zone>=Rule.Zones))
                throw new Refused("Choose a monster in your hand.");
            Hidden=intent.Hidden;
            To=intent.To;
            Cost=d.Cost(card);
            offers=session.Options(card).Select(o=>o.Move).Where(m=>
                m.A=="summon" && m.Hidden==Hidden && m.Tributes?.Count>0 &&
                (!To.HasValue || d.Vacant(d.Player,To.Value) || m.Tributes.Contains(To.Value))).ToList();
            if(offers.Count==0)throw new Refused("No tribute is available.");
        }

        public bool Offered(int z) => offers.Exists(m=>m.Tributes.Contains(z));
        bool ContainsAll(Move m) => chosen.TrueForAll(m.Tributes.Contains);
        public bool Fits(int z) => offers.Exists(m=>m.Tributes.Contains(z) && ContainsAll(m));

        public void Toggle(int z)
        {
            if(chosen.Remove(z) || !Offered(z))return;
            // A tap can replace a payment. A double tribute must never waste a second monster.
            while(!Fits(z))chosen.RemoveAt(0);
            chosen.Add(z);
        }

        Move Complete => offers.Find(m=>m.Tributes.Count==chosen.Count && ContainsAll(m));
        public bool Full => Complete!=null;
        public Move Confirm()
        {
            var payment=Complete??throw new Refused("Choose the tributes first.");
            return new Move { A="summon", Id=payment.Id, Hidden=Hidden, To=To,
                Tributes=new List<int>(payment.Tributes) };
        }
    }
}
