// Size tells the truth: inside a deck the monsters keep the order of size that people expect. Measured by how much of the picture each of them fills.
import test from 'node:test';
import assert from 'node:assert/strict';
import { all } from './cast.js';
import { factor, scaleOf, STATURE, SPINE } from './sizes.js';
import { STYLES } from './rules.js';

const C = Object.fromEntries(all.map((c) => [c.slug, c])), area = (slug) => C[slug].look.area * scaleOf(C[slug]) ** 2, tall = (slug) => C[slug].look.tall * scaleOf(C[slug]);
const ORDER = [ // from small to great
  'ovember kindrake rimelda frostvane ashkarion', 'dravenna cindermaw ashkarion', 'glacendra ashkarion', 'finnarel malleor carcharion rhincora megalorn', 'lamnette serrath rhincora', 'medusync solenake polarion',
  'amphorax strixaspis trileon heliantheon', 'taperling hushby catafalco obsequia', 'snaptrix sylvagrand', 'verdantis sylvagrand', 'pipraptor domelet ankylord stegorin tricerion regnath', 'chochinra sarakappa shizuren kurohane kohakura',
  'krullor crostaceus cupalier torteron', 'tickit cuculore clepsamir pendulux tintamar campanorex', 'torulon catenyx trefyrn tetranyx pentavyrn nodurath', 'meteorn salvard bastigon', 'vigilette velocyne bombarque hangarde dawnkeel', 'cabochip quadrixel tesserax draxelor',
  'alcyrix rondivane tytonelle balaenor kondorath', 'tytonelle pavorion', 'skvaldur hrafnor vargrim skaldvegg drakhavn', 'patty bun burger cheeseburger clubossus', 'dravenna cindermaw', 'lodegar polarion',
  'aurippos heliantheon', 'bombarque dawnkeel', 'rimbolo driftara torquebull', 'kartouche endurion', 'benbenor mantepher selkarth', 'pavorion kondorath', 'gelbit draxelor', 'voxalier draxelor', 'rimelda frostvane ashkarion',
  'malleor carcharion rhincora megalorn', 'crostaceus torteron', 'alcyrix tytonelle pavorion kondorath', 'alcyrix rondivane kondorath', 'balaenor kondorath', 'khepsol selkarth khepharon',
  'medusync polarion', 'skaldvegg drakhavn',
];
test('inside a deck everybody is as big, beside the others, as people expect', () => {
  for (const l of ORDER) l.split(' ').forEach((x, i, o) => { assert.ok(C[x], x); if (i) assert.ok(area(o[i - 1]) < area(x), `${o[i - 1]} is smaller than ${x}`); });
});
test('outside human teams an ace stands out by size', () => {
  for (const c of all.filter((x) => STYLES[x.deck]?.ace === x.slug && !['Hero','Sports'].includes(x.deck))) for (const x of all.filter((y) => y.deck === c.deck && y !== c)) assert.ok(area(c.slug) > area(x.slug) || tall(c.slug) > tall(x.slug) * 1.5, `${c.slug} over ${x.slug}`);
});
for (const deck of ['Hero','Sports']) test(deck+' keeps a human scale through every form, including its ace',()=>{
  const team=all.filter(c=>c.deck===deck);
  assert.equal(team.length,6);
  for(const c of team){
    const h=STATURE[c.slug]*scaleOf(c);
    assert.ok(Math.abs(h-2.35)<=(deck==='Hero'?.001:.13),c.slug+' '+h);
    assert.equal(scaleOf({...c,level:1,extra:false}),scaleOf(c));
  }
});
test('Magician keeps the bindings the same size and the ink small',()=>{
  for(const [slug,spine] of Object.entries(SPINE))
    assert.ok(Math.abs(spine*scaleOf(C[slug])-1.32)<.001,slug);
  assert.ok(tall('blottle')<1.2);
});
test('Kitchen ingredients fit the same bun and the tower builds in layers',()=>{
  const widths=['bun','cheddar','patty'].map(k=>C[k].look.wide*scaleOf(C[k]));
  assert.ok(Math.max(...widths)-Math.min(...widths)<.04);
  assert.ok(tall('burger')<tall('cheeseburger')&&tall('cheeseburger')<tall('clubossus'));
});
test('Topology grows by loops and Dragon keeps two small companions and two aces',()=>{
  const loops=['torulon','catenyx','trefyrn','tetranyx','pentavyrn','nodurath'];
  for(let i=1;i<loops.length;i++)
    assert.ok(C[loops[i]].look.wide*scaleOf(C[loops[i]])>C[loops[i-1]].look.wide*scaleOf(C[loops[i-1]]));
  for(const k of ['ovember','kindrake']){
    assert.equal(C[k].role,'token');
    assert.ok(tall(k)<tall('dravenna'));
  }
  for(const k of ['ashkarion','glacendra'])assert.ok(C[k].extra && tall(k)>tall('cindermaw'));
});
test('nobody shrinks out of sight', () => {
  for (const c of all) { const k = factor(c.slug); assert.ok(k >= 0.5 && k <= 1.5, `${c.slug} ${k}`); assert.ok(area(c.slug) > 0.4, c.slug); }
});
