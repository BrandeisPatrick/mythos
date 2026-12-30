import assert from 'node:assert/strict';

// Use the same landscape units as the visible table. Hand slots count from
// left to right starting at one, matching the labels in the material preview.
export function duelControls(width,height){
  const unit=Math.min(width/1170,height/680),w=width/unit,h=height/unit;
  const d=Math.min(74,Math.max(48,65*unit))/unit;
  const depth=Math.min(h,w*7.28/12.28),step=depth*.225;
  const drawer=Math.min(468,Math.max(396,w*.328));
  function slot(index,count=8){
    assert.ok(index>=1&&index<=count,'Hand slot out of range');
    const span=w-543,size=Math.min(115,Math.max(89,span/(count*.875+.46)));
    const pitch=Math.min(size*.875,(span-size*1.23)/Math.max(1,count-1));
    const end=(count-1)/2,offset=index-1-end,cardHeight=size*1.458;
    const angle=Math.max(-6,Math.min(6,2*offset))*Math.PI/180;
    const visible=Math.max(68,cardHeight*.56)+Math.min(7,end*end*.65)-Math.min(7,offset*offset*.65);
    const x=w/2+offset*pitch,raise=cardHeight-visible+12;
    // The resting fan rotates about the lower edge. The paid cards stand upright.
    const mid=x+Math.sin(angle)*(cardHeight-visible/2);
    return {size,pitch,top:h-visible,point:[mid,h-visible/2],material:[x,h-67],
      raisedX:x+Math.sin(angle)*(cardHeight/2+raise),row:h-cardHeight-12-.655*d};
  }
  // Each real Practice.Open deal uses the first available Extra Deck result.
  // Dragon uses two hand cards. The other decks pay with a standing monster.
  const starters={
    Dragon:{count:8,spell:4,results:2,materials:[3,8]},
    Kitchen:{count:6,spell:2,results:3,materials:['field',6]},
    Topology:{count:6,spell:1,results:4,materials:['field',6]},
    Hero:{count:6,spell:4,results:5,materials:['field']},
  };
  function fusion(deck='Dragon'){
    const {count,spell,results,materials}=starters[deck];
    const source=slot(spell,count),perPage=Math.min(3,results);
    const pitch=Math.min(432,(w-40)/perPage);
    return {
      activate:[source.raisedX-.62*d,source.row],
      cancel:[source.raisedX+1.225*d,source.row],
      target:[w/2-(perPage-1)*pitch/2,h-149],more:results>3?[w/2,h-376]:null,
      materials:materials.map(n=>n==='field'?[w/2,h*.555]:slot(n,count).material),
      back:[w-140,h-147],confirm:[w-142,h-58],
    };
  }
  const rimelda=slot(3);
  // Glacendra is in the middle. Drakhavn stands one zone to the left.
  const fieldX=kind=>w/2-(kind==='R'?step:0);
  return {
    slot,fusion,
    rimelda:rimelda.point,
    wyrmblood:slot(1).point,
    cindermaw:slot(2).point,
    field:[80,h*.622+108],
    rear:[w/2-depth*.498,h/2+depth*.30],
    deck:[w/2+depth*.746,h/2+depth*.29],
    summon:[rimelda.raisedX-.825*d,rimelda.row],
    set:[rimelda.raisedX+1.21*d,rimelda.row],
    details:[70,12+d/2],
    close:[drawer-26,49],
    primary:[14+drawer/2,312],
    empty:[w*.5,h*.438],
    figure:kind=>[fieldX(kind),h*.548],
    attack:kind=>[fieldX(kind)+.56*step+d,h*.50],
  };
}

// Compare the text and icon in Menu at the same viewport. A translucent key
// can show a different board through the gaps in the lettering.
export function menuVisible(reference,current){
  assert.equal(reference.length,current.length);
  let hits=0,change=0,dark=0;
  for(let i=0;i<reference.length;i++){
    if(reference[i]>150){
      change+=Math.abs(current[i]-reference[i]);
      hits++;
    }else dark+=current[i];
  }
  assert.ok(hits>reference.length*.01 && hits<reference.length*.4,'No reference Menu lettering');
  return change/hits<25 && dark/(current.length-hits)<126;
}

// Norse practice has one hidden Aged Cheddar. A slow response must not hide an
// early request. The local browser and runner share a wall clock.
export async function watchDefender(page){
  const starts=[];
  page.on('request',request=>{
    if(new URL(request.url()).pathname.endsWith('/monsters/cheddar.bytes'))starts.push(Date.now());
  });
  await page.addInitScript(()=>{
    addEventListener('pointerup',e=>{
      if(e.target.id!=='player')return;
      // Audio sources and requestAnimationFrame share the browser's monotonic clock.
      window.lastDuelRelease=performance.now();
      window.lastDuelReleaseWall=Date.now();
    },true);
  });
  return {
    get count(){return starts.length},
    concealed(before){
      assert.equal(starts.length,before,'Requested a face-down defender before attack input');
    },
    async revealed(before){
      const input=await page.evaluate(()=>window.lastDuelReleaseWall);
      assert.ok(Number.isFinite(input),'No attack release on the game canvas');
      assert.equal(starts.length,before+1,'Expected one defender request during the flip');
      const ms=starts[before]-input;
      // The 890 ms turn crosses its midpoint near 445 ms. Allow for input
      // sampling and defer to a pending response choice if it delays the turn.
      assert.ok(ms>=280,'Requested the defender too early, '+ms+' ms after attack input');
      return ms;
    },
  };
}

// A moving camera changes the board behind the translucent life plate.
// Count changes in the pale digit strokes, as a percentage of the score box.
export function digitChange(a,b){
  let changed=0;
  for(let i=0;i<a.length;i+=3){
    const was=Math.min(a[i],a[i+1],a[i+2])>175;
    const now=Math.min(b[i],b[i+1],b[i+2])>175;
    if(was!==now)changed++;
  }
  return Math.round(30000*changed/a.length)/100;
}
