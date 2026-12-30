import assert from 'node:assert/strict';
import test from 'node:test';
import { all } from './cast.js';
import { EFFECTS, effectText } from './effects.js';
import { conditions, ready, skills } from './skills.js';
import { frameSVG, grade, grades, rails } from './frames.js';
import { STYLES, buildDeck } from './rules.js';
import { WALK } from './decks.js';
import { closer, cutouts, zoomWindow } from './cutouts.js';
import { artOf, drawn, overOf, paintingOf, spellPainting } from '../viewer/look.js';
import { folio } from './folio.js';
import { existsSync } from 'node:fs';
import { OVER } from '../viewer/over.js';

test('every playable face has art beyond its rim and fits within the hand clearance', () => {
  const faces=new Set();
  for(const deck of WALK){
    for(const c of buildDeck(all.filter(card=>card.deck===deck),deck)){
      if(!c.slug)assert.ok(drawn(c.kind,deck),deck+' '+c.kind);
      faces.add(c.slug||artOf(c.kind,deck).split('/').at(-1).split('.')[0]);
    }
  }
  assert.equal(faces.size,223);
  for(const id of faces){
    const cut=cutouts[id];
    assert.ok(!!cut!==!!OVER[id],id);
    if(cut){
      const [left,top,width,height]=cut.art;
      assert.ok(left<=2.7 && top<=2.7 && left+width>=97.3 && top+height>=143.06,id);
      assert.ok(cut.points.every(([x,y])=>x>=0&&x<=146&&y>=0&&y<=216),id);
    }
    const [x,y,w,h]=folio[id] ?? (cut?cut.overlay:closer.has(id)?zoomWindow(OVER[id]):OVER[id]);
    const beyond=Math.max(-x,-y,x+w-100,y+h-145.76);
    assert.ok(beyond>0 && beyond<=15.2,id+' '+beyond);
  }
});

test('the browser uses each new painting with its own aligned edge', () => {
  for(const [id,at] of Object.entries(folio)){
    const unit=all.find(c=>c.slug===id);
    const [kind,key]=id.split('_');
    const deck=WALK.find(d=>d.toLowerCase()===key)??'Dragon';
    const src=unit?paintingOf(unit):spellPainting(kind,deck);
    assert.equal(src,'assets/folio/'+id+'.webp');
    const edge=overOf(unit??{kind,deck});
    assert.deepEqual(edge,{src:'assets/folio/'+id+'-rim.webp',at});
    for(const file of [src,edge.src])assert.ok(existsSync(file),file);
    assert.equal(at.length,4);
    assert.ok(at.every(Number.isFinite) && at[2]>0 && at[3]>0,id);
  }
});

test('every playable monster has a readable effect and every new skill is distinct', () => {
  const live = new Set(all.map(c=>c.slug));
  for (const card of all) {
    assert.ok(EFFECTS[card.slug], card.slug);
    const text = effectText(card.slug, card.role);
    assert.ok(text.length>0 && text.length<=160, card.slug);
    assert.doesNotMatch(text,/undefined|null|NaN/);
  }
  const names=new Set(), rules=new Set();
  for (const [slug,[name,line,key]] of Object.entries(skills)) {
    assert.ok(live.has(slug),slug);
    assert.ok(!names.has(name),name);
    assert.ok(!rules.has(line+' '+key),slug);
    names.add(name);
    rules.add(line+' '+key);
    const f=EFFECTS[slug], text=effectText(slug);
    assert.ok(text.startsWith(name+' · '),slug);
    if(key) assert.ok(text.includes(conditions[key]),slug);
    if(f.when==='main') assert.ok(f.cost && !key,slug);
  }
});

test('conditions use the public table, own hand size and graveyard at the instant of the trigger', () => {
  const m={level:4}, hidden={level:4,pos:'def',hidden:true};
  const own={field:[m,hidden],hand:[{},{}],back:[{up:true}],grave:[],life:4000};
  const rival={field:[{}],back:[],life:4000};
  const d={side:[own,rival],info:c=>c};
  const check = (...keys) => assert.deepEqual(Object.keys(conditions).filter(k=>ready(d,0,m,k)).sort(),keys.sort());
  check('alone','lowHand','critical');
  own.field.push({level:4,pos:'def'});
  own.hand.push({});
  own.back.push({up:false});
  own.grave.push({kind:'field'},{slug:'a'},{slug:'b'});
  rival.life=4100;
  rival.field.push(hidden);
  rival.back.push({});
  check('another','pair','guard','three','covered','grave','spell','company','back','behind','critical');
  own.count=6;
  own.life=4200;
  own.field=[];
  check('wound','alone','vacant','covered','grave','spell','company','back','ahead');
  assert.throws(()=>ready(d,0,m,'unknown'));
});

test('two silhouettes share four quiet finishes, with no card text or animation on the frame', () => {
  assert.deepEqual(grades.map(g=>g.finish),['Matte','Brushed','Woven','Foil']);
  const frames=new Set();
  for (const kind of ['monster','spell']) for(const i of grades.keys()){
    const svg=frameSVG(kind,i);
    assert.doesNotMatch(svg,/<(?:text|animate|image|script)/);
    assert.equal(svg.includes('stroke="url(#grain)"'),i>0);
    assert.equal(svg.includes('Q98'),kind==='spell');
    assert.ok(svg.includes('stroke="'+rails[kind]+'"'));
    assert.equal(svg.includes('#fff1ae'),i===3);
    assert.notEqual(rails.monster,rails.spell);
    frames.add(svg);
  }
  assert.equal(frames.size,8);
  for(const deck of WALK){
    const members=all.filter(c=>c.deck===deck);
    const style=STYLES[deck];
    for(const c of members) {
      assert.equal(grade(c)===3,c.slug===style.ace || !!style.great?.includes(c.slug),c.slug);
      if(c.role==='token') assert.equal(grade(c),0);
    }
    for (const c of buildDeck(members,deck).filter(c=>c.kind))
      assert.ok(grades[grade(c)],deck+' '+c.kind);
  }
});

test('Dragon text names its own companions and the rider recovery',()=>{
  assert.match(effectText('dravenna'),/egg or hatchling/);
  for(const slug of ['glacendra','ashkarion'])assert.match(effectText(slug),/rider from your graveyard/);
  assert.match(effectText('rimelda'),/random card/);
  assert.match(effectText('drakhavn'),/1000 LP/);
});
