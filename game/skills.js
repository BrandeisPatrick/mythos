// A skill uses a normal timing and deed, with an optional public condition.
// The same words generate the inspector, the replay event and the Unity rule.
export const skills = {
  // These companions never enter the deck or hand. They protect what summoned them.
  ovember: ['Shell Shock','fall weaken 400','another'],
  kindrake: ['Warm Embers','fall heal 500','behind'],
  blottle: ['Ink Salvage','fall heal 100','vacant'],
  // The first ingredient to reach the table determines what the kitchen can spare.
  bun: ['Proof and Rise','hold heal 300','alone'],
  cheddar: ['Melt Away','flip weaken 200','company'],
  patty: ['Searing Edge','win burn 300','another'],
  burger: ['Seconds','hurt heal 400','lowHand'],
  // Each gear rewards holding a different position until the next tick.
  pendulux: ['Return Swing','hold grow 300','behind'],
  tickit: ['Second Hand','turn draw 1','lowHand'],
  clepsamir: ['Borrowed Hour','main tire 0 rest'],
  cuculore: ['Cuckoo Call','flip burn 400','back'],
  tintamar: ['Bellows','win row 1','covered'],
  engrenix: ['Ratchet','come grow 500','wound'],
  // Small victories build momentum before the dinosaur king arrives.
  stegorin: ['Spine Wall','hold burn 200','alone'],
  ankylord: ['Club Tail','flip weaken 200','behind'],
  domelet: ['Headlong','win grow 200','behind'],
  pipraptor: ['Pack Hunt','hurt burn 300','another'],
  tricerion: ['Stand Firm','turn heal 200','covered'],
  // The starters reward a pass, a save, a rebound or a breakaway.
  holdfast: ['Safe Hands','flip heal 200','behind'],
  quickstep: ['Counter Run','hurt grow 200','alone'],
  hardknock: ['On the Ropes','win heal 300','critical'],
  kickstar: ['One Two','come grow 100','guard'],
  skyhook: ['Rebound','win burn 200','behind'],
  // A defender beside another statue makes a temple.
  amphorax: ['Libation','fall heal 300','another'],
  strixaspis: ['Owl at Dusk','flip draw 1','lowHand'],
  trochelios: ['Rolling Sun','hurt grow 200','company'],
  aurippos: ['Flanking Ride','come tire','another'],
  trileon: ['Third Roar','win burn 400','three'],
  stylodrax: ['Lintel','turn grow 300','guard'],
  // The garrison survives long enough to crew the tank.
  salvard: ['Cover Fire','hold weaken 100','another'],
  skirrow: ['Scout Report','flip heal 100','alone'],
  vexillor: ['Hold the Banner','turn grow 100','three'],
  arcwright: ['Smoke Screen','main tire 0 card'],
  meteorn: ['Aftershock','fall burn 100','behind'],
  // Race from behind, then exploit the second car.
  kartouche: ['Pit Stop','fall heal 100','back'],
  driftara: ['Late Apex','win grow 100','behind'],
  rimbolo: ['Cut In','hurt burn 200','company'],
  quartermane: ['Overtake','win heal 200','another'],
  endurion: ['Last Lap','come grow 100','critical'],
  behemotor: ['Redline','hurt grow 400','behind'],
  // Keeping plants alive gives them time to seed the next wave.
  girasolde: ['Daybreak','turn heal 400','another'],
  snaptrix: ['Closing Trap','hold tire','alone'],
  amanitor: ['Spore Cloud','fall weaken 100','company'],
  nepelikar: ['Tangled Roots','turn tire','grave'],
  verdantis: ['Old Growth','turn grow 200','grave'],
  akenelle: ['New Sprout','fall draw 1','vacant'],
  boutonelle: ['Bloom','flip grow 400','spell'],
  // The pupils leave a last note when their classroom empties.
  taperling: ['Last Candle','fall burn 200','vacant'],
  hushby: ['Recess','flip heal 300','company'],
  // Matching allies and finishing rows restores the arcade.
  gelbit: ['Gel Shield','flip heal 400','another'],
  cabochip: ['Continue','fall draw 1','lowHand'],
  tesserax: ['Solid State','turn grow 300','pair'],
  quadrixel: ['Line Clear','flip row 1','another'],
  rotorix: ['Spin Bonus','hurt burn 300','pair'],
  pinxel: ['Credit Return','win heal 400','behind'],
  voxalier: ['Last Credit','main grow 500 card'],
  // A pack sets up the big shark. The smaller ones exploit weak or isolated prey.
  gobrilith: ['Bait','flip tire','alone'],
  finnarel: ['Slipstream','come grow 400','another'],
  lamnette: ['Blood Trail','hurt grow 400','ahead'],
  malleor: ['Hammer Blow','win weaken 400'],
  serrath: ['Serrated Wake','hurt burn 400','company'],
  carcharion: ['Feeding Frenzy','win heal 500','behind'],
  rhincora: ['Deep Current','flip return 1600','behind'],
  // Birds take separate flight paths, leaving room for the condor.
  tytonelle: ['Night Watch','flip tire','company'],
  balaenor: ['Still Waters','hold heal 300','spell'],
  alcyrix: ['Diving Catch','hurt draw 1','lowHand'],
  rondivane: ['Tailwind','come grow 300','another'],
  pavorion: ['Fan Display','main weaken 200 rest'],
  // The weaker the warband, the more its survivors can reclaim.
  skaldvegg: ['Shield Song','flip heal 200','critical'],
  skvaldur: ['Breakwater','flip weaken 100','company'],
  ursvald: ['Winter Stores','fall heal 300','lowHand'],
  hrafnor: ['Scavenge','win draw 1','critical'],
  vargrim: ['Last Wolf','come grow 300','critical'],
  verdorm: ['Sea Coil','win burn 300','grave'],
  // The outer seal rewards patient defence before the pharaoh rises.
  khepsol: ['Sun Disc','hold heal 100','behind'],
  benbenor: ['Sacred Dust','fall heal 200','covered'],
  selkarth: ['Shedding','flip grow 100','grave'],
  akridos: ['Locust Bite','hurt burn 100','another'],
  mantepher: ['Dusk Prayer','win heal 200','spell'],
  papyrath: ['Inscription','turn grow 100','critical'],
  // Hidden scouts interfere with an opponent before the flagship moves in.
  vigilette: ['Quiet Orbit','flip heal 400','behind'],
  corvantis: ['Intercept','hold tire','covered'],
  sondelle: ['Deep Scan','flip draw 1','grave'],
  bombarque: ['Orbital Charge','win burn 400','back'],
  velocyne: ['Jump Wake','hurt grow 300','covered'],
  hangarde: ['Repair Bay','turn heal 100','another'],
  // Smaller machines pull weight as an assembly or pay for an emergency release.
  medusync: ['Feedback','flip weaken 300','another'],
  gaussel: ['Induction','hold grow 300','spell'],
  coilopter: ['Relay','win draw 1','another'],
  lodegar: ['Magnetic Lock','come tire','pair'],
  solenake: ['Short Circuit','hurt row 1','covered'],
  fluxara: ['Overload','main kill 1900 card'],
  // The parade starts face down.
  origamune: ['Paper Cut','flip kill 1500'],
  kurohane: ['Black Feather','flip weaken 200'],
  // These books read the spells already used.
  quartowl: ['Margin Notes','hold weaken 300','spell'],
  markadder: ['Venomous Ink','win weaken 200','spell'],
  snaptome: ['Hard Cover','flip tire','spell'],
  arcanthe: ['Second Edition','main grow 400 card'],
  // The small loops leave a trace. The large knots reward a completed link.
  torulon: ['Closed Curve','come heal 100','alone'],
  catenyx: ['Interlock','hurt grow 100','another'],
  tetranyx: ['Four Crossings','win burn 200','covered'],
  pentavyrn: ['Fivefold','win heal 300','behind'],
  // Spare portions go to the next course.
  macarella: ['Sweet Shell','flip heal 400','alone'],
  cupalier: ['Party Favour','win draw 1','lowHand'],
  crostaceus: ['Flaky Crust','turn grow 100','pair'],
  krullor: ['Sugar Rush','hurt burn 300','ahead'],
  slicerath: ['Last Slice','win row 1','lowHand'],
  masquerin: ['Understudy','come grow 300','behind'],
  // A puppet can move an opposing piece, hide or cut a string.
  matronyx: ['Curtain Call','hold draw 1','lowHand'],
  gantodile: ['Stage Fright','flip tire','back'],
  filandrel: ['Pull the Thread','main return 0 rest'],
  springald: ['Trap Door','flip return 1600','alone'],
  umbrelace: ['Under Cover','turn heal 400','covered'],
  kernelith: ['Marionette Step','main veil 0 card']
};

export const conditions = {
  alone:'you have no other face-up monster', another:'you have another face-up monster',
  vacant:'your monster row is empty', company:'your rival has at least two monsters',
  pair:'another face-up ally has the same Level', three:'you have at least three monsters',
  covered:'you have a set spell or trap', back:'your rival has a back-row card',
  behind:'you have less life', ahead:'you have more life', critical:'you have 4000 life or less',
  lowHand:'you have two or fewer cards in hand', spell:'a spell is in your graveyard',
  grave:'two or more monsters are in your graveyard', guard:'another ally is defending face up',
  wound:'your clock has reached six or more'
};

export function ready(d,p,m,condition) {
  if(!condition) return true;
  const own=d.side[p], foe=d.side[1-p];
  const ally=x=>x&&x!==m&&!x.hidden;
  switch(condition) {
    case 'wound': return own.count>=6;
    case 'alone': return !own.field.some(ally);
    case 'another': return own.field.some(ally);
    case 'vacant': return !own.field.some(Boolean);
    case 'company': return foe.field.filter(Boolean).length>=2;
    case 'pair': return own.field.some(x=>ally(x)&&d.info(x).level===d.info(m).level);
    case 'three': return own.field.filter(Boolean).length>=3;
    case 'covered': return own.back.some(x=>x&&!x.up);
    case 'back': return foe.back.some(Boolean);
    case 'behind': return own.life<foe.life;
    case 'ahead': return own.life>foe.life;
    case 'critical': return own.life<=4000;
    case 'lowHand': return own.hand.length<=2;
    case 'spell': return own.grave.some(x=>x.kind);
    case 'grave': return own.grave.filter(x=>x.slug).length>=2;
    case 'guard': return own.field.some(x=>ally(x)&&x.pos==='def');
    default: throw Error('Unknown skill condition '+condition);
  }
}
