// Compare the editor's alternate lists to the starter lists on the same opening seeds.
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { all } from '../game/cast.js';
import { Duel, buildDeck, knit, RULES, SPELLS, reply, think } from '../game/rules.js';
import { WALK } from '../game/decks.js';
import { loadouts } from '../game/loadouts.js';

const full=process.argv.includes('--matches');
const args=process.argv.slice(2).filter(x=>x!=='--matches');
const n=Number(args[0]||(full?16:4000)),start=Number(args[1]||1000000),cards=all.map(knit);
assert.ok(Number.isSafeInteger(start));
assert.ok(Number.isSafeInteger(n)&&n>0);
const code=c=>c.extra?'x.'+c.slug:c.slug?'m.'+c.slug:'s.'+c.kind;
const stock=WALK.map(d=>buildDeck(cards.filter(m=>m.deck===d),d));
const alternatives=stock.map((set,i)=>{
  const {out,add}=loadouts[WALK[i]];
  assert.equal(add.length,out.length);
  const counts=new Map();
  for(const item of set)counts.set(code(item),(counts.get(code(item))||0)+1);
  const options=new Map(set.map(c=>[code(c),c]));
  for(const kind of Object.keys(SPELLS).sort()){
    if(['way','make','sign'].includes(kind))continue;
    const key='s.'+kind;
    if(!options.has(key))options.set(key,{type:'spell',kind});
  }
  const left=new Map(counts);
  for(const k of out) {
    assert.ok(left.get(k)>0,WALK[i]+' removes '+k);
    left.set(k,left.get(k)-1);
  }
  for(const k of add){
    assert.ok(options.has(k),WALK[i]+' adds '+k);
    left.set(k,(left.get(k)||0)+1);
    assert.ok(left.get(k)<=Math.max(RULES.copies,counts.get(k)||0),WALK[i]+' limit '+k);
  }
  const result=[];
  for(const card of set){
    const id=code(card);
    if(left.get(id)>0){result.push(card);left.set(id,left.get(id)-1);}
  }
  for(const [id,c] of options)for(let j=0;j<left.get(id);j++)result.push(c);
  assert.equal(result.length,set.length);
  return result;
});
const can=(d,c)=>d.canSummon(c)||d.canSet(c)||d.canPlay(c)||d.canDock(c)||(c.slug&&d.winds({id:c.id})!==null);
const available=d=>d.me.hand.some(c=>can(d,c))||d.me.back.some(c=>c&&!c.up&&d.canPlay(c))||
  d.me.field.some((m,z)=>m&&(d.canStart(z)||d.canTurn(z)||d.canSplit(z)||d.canAttack(z)||d.winds({z})!==null))||d.hails().length>0;
function test(i,set){
  let stuck=0,forced=0,draw=0,solo=0;
  for(let j=0;j<n;j++){
    if(j%1000===0 && process.env.MYTHOS_GATE)execFileSync(process.env.MYTHOS_GATE);
    const k=(i+1+j%22)%23,seed=start+7919*j+131*i+17*k;
    const d=new Duel(cards,set,stock[k],seed,[WALK[i],WALK[k]]);
    d.choice=true;d.minds=['ask','ask'];d.begin();
    function answer(){
      while(d.ask){
        assert(['draft','pick'].includes(d.ask.when));
        d.do({a:'answer',id:d.ask.ids[0]});
      }
    }
    answer();
    const hand=d.me.hand;
    assert.equal(hand.length,6);
    const first=hand.filter(c=>d.canSummon(c)&&d.openly(c));
    assert(first.length>0,WALK[i]+' cannot summon');
    solo+=+(first.length===1);
    forced+=+(hand.filter(c=>can(d,c)).length===1);
    draw+=+hand.some(c=>['draw','mend'].includes(c.kind)&&d.canPlay(c));
    d.do({a:'summon',id:first[0].id,hidden:false});
    answer();
    if(!available(d))stuck++;
  }
  return [stuck,forced,solo,draw];
}
// Play the two lists against all 22 starter rivals, in each seat with identical seeds.
function matches(i){
  const counts=[0,0,0,0,0,0,0,0,0];
  for(let opponent=0;opponent<WALK.length;opponent++){
    if(opponent===i)continue;
    if(opponent%6===0 && process.env.MYTHOS_GATE)execFileSync(process.env.MYTHOS_GATE);
    for(let game=0;game<n;game++)for(let seat=0;seat<2;seat++){
      const seed=start+game*7919+i*131+opponent*17+seat*541;
      counts[0]++;
      for(const [kind,list] of [stock[i],alternatives[i]].entries()){
        const me=WALK[i],other=WALK[opponent],rival=stock[opponent];
        const d=seat===0 ? new Duel(cards,list,rival,seed,[me,other]) : new Duel(cards,rival,list,seed,[other,me]);
        d.minds=[reply,reply];
        d.begin();
        let last=0,steps=0;
        while(d.winner===null){
          if(d.turn!==last && d.player===seat){
            last=d.turn;
            counts[3+kind]++;
            counts[5+kind]+=+(!available(d));
          }
          const move=think(d);
          if(move)move();else d.finish();
          if(++steps>3000)throw Error('Unfinished match '+me+' / '+other+' '+seed);
        }
        counts[1+kind]+=+(d.winner===seat);
        counts[7+kind]+=d.turn;
      }
    }
  }
  return counts;
}
const total=Array(full?9:8).fill(0);
if(full)console.log('Deck\tMatches per list\tStarter wins\tBuild wins\tStarter turns\tBuild turns\tStarter turns without action\tBuild turns without action\tStarter match length sum\tBuild match length sum');
else console.log(['Deck','N per list','No move after summon','Alternative','One playable card','Alternative','One summon','Alternative','Draw in hand','Alternative'].join('\t'));
for(const [i,deck] of WALK.entries()){
  const heldout=full?null:test(i,alternatives[i]);
  const results=full?matches(i):test(i,stock[i]).flatMap((v,j)=>[v,heldout[j]]);
  results.forEach((v,j)=>total[j]+=v);
  console.log([deck,...(full?[]:[n]),...results].join('\t'));
}
console.log(['All',...(full?[]:[WALK.length*n]),...total].join('\t'));
