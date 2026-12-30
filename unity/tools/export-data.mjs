// Writes everything the C# rules and the Unity screens need as data into one file, read from the browser game's own modules. Nothing is copied by hand.
//   node unity/tools/export-data.mjs            writes unity/Mythos/Assets/Mythos/Resources/mythos-data.json
//   node unity/tools/export-data.mjs --check    writes nothing; exit code 1 if that file is out of step with the browser game
import fs from 'node:fs'; import { fileURLToPath } from 'node:url';
import { timedClips } from './clip-times.mjs';
import { RULES, SPELLS, STYLES, LIKE, NEEDS, LOOPS, ANSWERS, TRICKS } from '../../game/rules.js';
import { story, identity } from '../../game/identity.js';
import { LANDS } from '../../game/royale.js';
import { ace } from '../../game/decks.js';
import { folio } from '../../game/folio.js';
import { loadouts } from '../../game/loadouts.js';
import { OVER } from '../../viewer/over.js';
import { cutouts, closer, zoomWindow } from '../../game/cutouts.js';
import { scaleOf, tableTurn } from "../../game/sizes.js";
import { grade, grades } from '../../game/frames.js';
import { element, tint } from '../../game/vfx.js';
import { Color } from 'three';
import { tableGains } from '../../game/sound.js';
import { shot, slim, into, stoop, grabs } from '../../game/acts.js';
import { EFFECTS, effectText } from '../../game/effects.js';
import { all, old, soon } from '../../game/cast.js';
import { SAY, WALK, ROAD } from '../../game/decks.js';
import { DECK, ELEMENT, FACE, HEAD, GROUNDS, titleOf, fileOf, artOf, emblemOf } from '../../viewer/look.js';
import { BADGE, CALLING, RIM } from '../../viewer/print.js';

const ROOT = fileURLToPath(new URL('../../', import.meta.url)), FILE = 'unity/Mythos/Assets/Mythos/Resources/mythos-data.json';

// RULES.tributes is a function of the level; written down are the levels at which its answer changes: [from this level on, so many].
const steps = (f) => Array.from({ length: 12 }, (_, i) => i + 1).filter((l) => f(l) !== f(l - 1)).map((l) => [l, f(l)]);
const rules = Object.fromEntries(Object.entries(RULES).map(([k, v]) => [k, typeof v === 'function' ? steps(v) : v]));

const FIELDS = ['slug', 'name', 'deck', 'role', 'attribute', 'type', 'level', 'atk', 'defense', 'extra', 'needs', 'text', 'accent', 'range', 'reach', 'lore', 'clips', 'size', 'min', 'max', 'look', 'scale', 'card', 'pic', 'web'];
const monster = (c, more) => { const x = { ...c, scale: c.size ? scaleOf(c) : 1, text: effectText(c.slug, c.role), ...more }; return Object.fromEntries([...FIELDS, ...Object.keys(more ?? {})].filter((k) => x[k] !== undefined && x[k] !== false && x[k] !== '').map((k) => [k, x[k]])); };
const once = (l) => { const had = new Set(); return l.filter((c) => !had.has(c.slug) && had.add(c.slug)); }; // cast.js names some of the retired ones twice

const live = new Set(all.map((c) => c.deck));
const deck = (k) => {
  const [color, ink, place] = DECK[k], art = Object.fromEntries(['field', 'sign', 'make', 'way'].filter((x) => x === 'field' || x === 'sign' || (x === 'make' ? STYLES[k].make : !STYLES[k].ace)).map((x) => [x, artOf(x, k)]));
  return { title: titleOf(k), live: live.has(k), color, ink, place, ground: GROUNDS.includes(fileOf(k)) ? fileOf(k) : 'arena', file: fileOf(k), emblem: emblemOf(k), ...(SAY[k] ? { say: SAY[k] } : {}), ...(live.has(k) ? { art, story: story[k], ace: ace(k, all).slug, summon: identity(k).summon, shape: identity(k).shape, contrast: identity(k).ink } : {}) }; // the retired ones have no pictures
};
const each = (l, f) => Object.fromEntries(l.map((k) => [k, f(k)]));
const values = soon.filter((c, i) => ['level', 'atk', 'defense'].some((k) => c[k] !== all[i][k])); // numbers of tools/values.txt that are not packed yet

// Painted moving parts in the Blender attack tracks. Only these joints fly
// with a shot. The same rigs also use fx_ for eyes, body lights and guards.
const missiles = {
  polarion:['k'], obsequia:['great'], girasolde:['gold','spit'],
  snaptrix:['a','b','drop','pet'], nepelikar:['a','b','drop'],
  verdantis:['big','pet'], sylvagrand:['big','orb','pet','run'],
  kohakura:['fire'], salvard:['box'], hangarde:['fa','fb'],
  skvaldur:['cone','ice'], verdorm:['ice'],
};
// These hinges and roots sprout at the opponent's feet. Use the HITP
// distances of the source rigs in place of the standard ray length.
const planted = {snaptrix:5.9,nepelikar:5.9,verdantis:6,sylvagrand:6};

const data = {
  tableGains,
  lands: LANDS, rules, answers: ANSWERS, tricks: TRICKS, like: LIKE, loops: LOOPS, needs: NEEDS,
  spells: each(Object.keys(SPELLS), (k) => ({ ...SPELLS[k], ...(['field', 'sign', 'way', 'make'].includes(k) ? {} : { art: artOf(k, '') }) })), // those four have a picture for each deck, see decks
  styles: STYLES, effects: EFFECTS, loadouts,
  decks: each(Object.keys(STYLES), deck), walk: WALK, road: ROAD, grounds: GROUNDS,
  over: { ...Object.fromEntries(Object.entries(cutouts).map(([key,cut])=>[key,cut.overlay])),
    ...each(Object.keys(OVER),key=>closer.has(key)?zoomWindow(OVER[key]):OVER[key]), ...folio },
  print: { rim: RIM, badge: BADGE, calling: CALLING, element: ELEMENT, face: FACE, head: HEAD,
    grades:grades.map(g=>g.name), monsterGrade:Object.fromEntries(all.map(c=>[c.slug,grade(c)])),
    spellGrade:each(Object.keys(SPELLS),kind=>grade({kind})) },
  ...(values.length ? { values: Object.fromEntries(values.map((c) => [c.slug, [c.level, c.atk, c.defense]])) } : {}),
  monsters: all.map(c=>{
    const bytes=fs.readFileSync(ROOT+'assets/monsters/'+c.slug+'/'+c.slug+'_web.glb');
    c={...c,clips:timedClips(bytes,c)};
    const pose={turn:tableTurn(c),defend:tableTurn(c,true)};
    const substance=element(c);
    const surface={substance,hue:'#'+tint(substance,new Color(c.accent)).getHexString()};
    if(!/^#[0-9a-f]{6}$/.test(surface.hue))throw Error('Missing effect colour for '+c.slug);
    if(c.range!=='ranged'){
      // Bring the measured lateral contact, dive and wrap distances into the Unity rig.
      const [close,side]=slim(c,1);
      const strike={close,side,depth:into(c),dip:stoop(c,scaleOf(c),0),wrap:grabs(c)};
      return monster(c,{pose,surface,...(Object.values(strike).some(Boolean)?{strike}:{})});
    }
    const path=shot(c.slug);
    const ground=planted[c.slug];
    return monster(c,{pose,surface,shot:{from:path.from,end:ground??path.end,high:path.high('fx_b'),
      planted:ground?true:undefined,solid:missiles[c.slug]?.map(name=>'fx_'+name)}});
  }),
  old: once(old).map((c) => monster(c, { old: true })),
};

// One line for each monster, deck, spell and effect, so that a change can be read in the history.
const LINES = ['needs', 'spells', 'styles', 'effects', 'decks', 'print', 'monsters', 'old', 'over'];
const lines = (v) => (Array.isArray(v) ? `[\n${v.map((x) => JSON.stringify(x)).join(',\n')}\n]` : `{\n${Object.entries(v).map(([k, x]) => `${JSON.stringify(k)}: ${JSON.stringify(x)}`).join(',\n')}\n}`);
const text = `{\n${Object.entries(data).map(([k, v]) => `${JSON.stringify(k)}: ${LINES.includes(k) ? lines(v) : JSON.stringify(v)}`).join(',\n')}\n}\n`;

if (process.argv.includes('--check')) {
  const had = fs.existsSync(ROOT + FILE) ? fs.readFileSync(ROOT + FILE, 'utf8') : '', a = had.split('\n'), b = text.split('\n'), i = b.findIndex((l, k) => l !== a[k]);
  if (had !== text) { console.error(`${FILE} is out of step with the browser game${had ? `, first in line ${(i < 0 ? b.length : i) + 1}: ${(b[i] ?? '').slice(0, 60)}` : ': it is missing'}. Run: node unity/tools/export-data.mjs`); process.exit(1); }
  console.log(`${FILE} is in step with the browser game.`);
} else {
  fs.mkdirSync(new URL('.', new URL(`../../${FILE}`, import.meta.url)), { recursive: true }); fs.writeFileSync(ROOT + FILE, text);
  console.log(`${FILE}: ${data.monsters.length} monsters, ${data.old.length} retired ones, ${Object.keys(data.styles).length} styles, ${Object.keys(data.effects).length} effects, ${(text.length / 1024).toFixed(0)} KB`);
}
