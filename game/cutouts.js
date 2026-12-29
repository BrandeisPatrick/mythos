// Additional frame openings. Coordinates refer to the whole painting on a 146 × 216 grid.
// Keep the approved picture intact and use the same UV rectangle and outline in both players.
const shapes={
  kickstar:[-2,-10,104,'90,35 94,27 94,17 96,11 100,7 110,5 116,7 120,12 121,21 118,27 115,31 133,39 122,59 86,59'],
  skyhook:[-1,-5,102,'78,4 84,1 89,0 94,0 100,2 106,7 108,14 105,24 100,29 88,33 78,30 73,23 72,12'],
  gelbit:[-9,-6,108,'32,112 33,124 12,129 11,142 5,145 5,154 0,157 0,173 20,178 50,149 51,115'],
  endurion:[-3,-9,104,'44,44 72,34 77,28 83,28 134,4 111,65 106,71 91,85 72,70'],
  arcwright:[-4,-14,107,'24,30 28,24 36,18 47,13 59,10 73,10 83,11 94,15 100,19 104,25 105,33 102,40 95,44 95,58 38,59 37,46 30,43 26,38'],
  verdorm:[-2,-6,104,'65,45 77,32 90,24 99,13 100,5 104,0 114,0 117,8 113,20 107,27 114,27 111,35 95,50 79,58'],
  akenelle:[-2,-8,103,'41,16 48,5 53,2 63,5 78,20 83,25 87,19 93,20 100,26 110,24 119,28 127,36 131,52 120,39 105,34 91,35 88,53 77,57 81,28 67,16 52,11'],

  pit:[-5,-12,106,'19,15 42,5 57,4 71,10 83,5 105,7 127,16 120,38 104,33 85,28 76,25 48,28 26,42'],
  sign_sports:[-8,-30,118,'33,36 38,38 42,29 44,37 52,36 47,42 50,47 45,44 45,56 42,62 36,54 40,45 33,47 37,42'],
  sign_trooper:[-8,-5,106,'5,150 0,145 0,109 2,93 5,71 8,62 12,54 15,48 23,61 31,92 35,144 29,158 13,164'],
  sign_racer:[-8,-5,106,'0,118 21,118 36,115 53,116 62,110 61,126 43,126 26,123 0,121'],
  sign_garden:[-4,-12,106,'32,62 53,55 58,50 57,36 58,19 64,36 68,49 79,40 79,25 82,6 83,36 106,24 111,22 97,34 81,42 65,57 77,83'],
  sign_fish:[-5,-10,105,'40,64 45,45 43,33 40,16 54,39 58,51 62,32 71,5 77,40 84,31 104,5 98,30 84,60 72,82 52,83'],
  sign_norse:[-3,-14,107,'0,12 20,14 25,17 32,22 44,33 51,45 54,64 29,74 0,58'],
  field_norse:[-3,-8,104,'19,41 65,2 72,0 78,2 126,46 104,50 77,24 51,47'],
  sign_starship:[-3,-7,108,'69,51 78,33 88,35 86,29 95,30 103,16 107,18 117,3 114,17 132,0 126,21 146,1 142,22 146,18 141,39 146,37 140,55 144,51 131,77 110,76 89,65'],
  field_starship:[-6,-20,111,'44,20 65,27 76,32 84,13 87,29 96,8 93,30 121,18 102,33 131,36 102,42 112,70 86,63 72,57 50,39 70,36'],
  sign_tech:[-3,-10,104,'39,58 46,36 50,21 53,13 59,5 58,19 72,15 86,19 93,22 95,6 100,14 103,23 105,32 103,46 98,56 92,66'],
  sign_shadow:[-4,-9,104,'7,1 30,10 41,16 51,44 65,54 89,53 97,16 102,11 128,0 137,0 128,12 102,22 90,76 54,75 37,22 11,15'],
  sign_magician:[-4,-8,104,'0,43 7,10 10,6 14,23 22,1 28,1 27,23 34,1 40,1 37,28 47,10 50,14 48,32 60,22 68,19 62,34 75,21 71,43 44,60 28,59'],
  way_topology:[-4,-17,109,'44,54 49,44 46,35 46,27 51,17 52,29 59,24 61,28 68,22 72,16 68,30 69,38 65,51 53,63'],
  sign_candy:[-9,-7,107,'0,87 12,89 21,72 37,73 40,104 55,136 36,147 19,134 7,143 8,124 0,121'],
  sign_puppet:[-7,-5,105,'0,111 9,127 23,139 41,132 62,148 47,168 26,163 12,150 0,149']
};

export const cutouts=Object.fromEntries(Object.entries(shapes).map(([id,[x,y,w,outline]])=>{
  const points=outline.split(' ').map(pair=>pair.split(',').map(Number));
  const xs=points.map(p=>p[0]),ys=points.map(p=>p[1]);
  const left=Math.min(...xs),top=Math.min(...ys),width=Math.max(...xs)-left,height=Math.max(...ys)-top;
  const unit=w/146;
  return [id,{points,outline,box:[left,top,width,height],art:[x,y,w,216*unit],
    overlay:[x+left*unit,y+top*unit,width*unit,height*unit]}];
}));

// Some existing layers have less than one visible unit beyond the edge. Keep painting
// and layer registered by applying the same zoom about the centre of the card.
export const closer=new Set(['krullor','tesserax','voxalier','cupalier','behemotor','khepsol',
  'campanorex','origamune','benbenor','kartouche','rimbolo']);
export function zoomWindow([x,y,w,h]) {
  const factor=1.088;
  return [50+(x-50)*factor,72.88+(y-72.88)*factor,w*factor,h*factor];
}
export const innerWindow=zoomWindow([2.7,2.7,94.6,140.36]);
