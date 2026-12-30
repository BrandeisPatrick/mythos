// Run node blender/duel_inlay.mjs to rebuild the two wings of the wind rose.
// Draw from the compass towards the field socket. The brass rails occupy y=54..74.
import sharp from 'sharp';

const fill=(ink,d)=>`<path fill="${ink}" d="${d}"/>`;
const cut=(ink,width,d)=>`<path stroke="${ink}" stroke-width="${width}" fill="none" d="${d}"/>`;
const repeat=(count,draw)=>Array.from({length:count},(_,i)=>draw(i)).join('');
const move=(x,y,d)=>`<g transform="translate(${x} ${y})">${d}</g>`;
// Each channel is the amount of one finish. The shader supplies the local colours.
const recess='#e00', alloy='#0e0', fleck='#0f0', enamel='#00d', wash='#007';

// Ember Peak and Cinder Steps. Flames sweep over a broken row of basalt.
const ember=
  fill(recess,'M9 50Q51 45 73 14Q78 31 66 39Q106 31 110 10Q123 22 113 37Q156 36 173 15Q170 33 149 42L231 49Z')+
  fill(enamel,'M12 48Q36 47 53 33Q53 42 44 45Q88 45 100 28Q97 41 82 46Q110 47 140 34L127 45L198 48Z')+
  fill(alloy,'M71 36Q94 32 105 15Q102 34 71 36M135 33L155 22Q152 31 135 33M177 40Q188 21 208 22L194 30L244 46L200 38L210 43Z')+
  fill(fleck,'M40 32L55 18L52 27ZM125 25L135 10L134 20ZM217 25L227 32L217 31Z')+
  fill(wash,'M22 80H238L208 99L186 93L146 113L115 98L72 115L41 92Z')+
  fill(recess,'M30 80H228L205 88L174 84L158 99L139 90L115 96L87 87L61 99Z')+
  cut(enamel,4,'M30 82L64 86L75 98L103 91L115 103L155 83L185 92L230 80')+
  cut(alloy,3,'M92 82L76 97L81 111M156 84L151 104L138 114M180 91L198 103');

// Wild Grove and Lantern Shrine. Split the leaves along the midrib.
const leaf=fill(enamel,'M0 0C13 -2 20 -29 51 -30C35 -22 39 6 0 0Z')+
  fill(alloy,'M2 -1Q23 -2 38 -20Q27 -1 2 -1Z');
const grove=
  cut(alloy,4,'M8 51Q63 27 124 43T243 31M16 82Q79 103 152 85T239 93')+
  [[33,40],[86,40],[144,46],[185,38],[51,89],[110,94],[164,81]].map(([x,y])=>
    move(x,y,y<64?leaf:`<g transform="scale(1,-1)">${leaf}</g>`)).join('')+
  fill(wash,'M17 37Q13 19 42 12Q34 37 17 37M122 37Q124 20 160 16Q143 36 122 37M12 86Q40 90 62 116Q25 114 12 86M202 94Q224 93 245 115Q215 112 202 94')+
  fill(fleck,'M71 33Q72 14 90 10Q85 26 71 33M98 98Q112 101 116 116Q101 112 98 98');

// Sun Ruins and Amber Gorge. Turquoise mosaic under a course of voussoirs.
const gorge=
  fill(recess,'M12 51L41 26H61L73 16H187L204 34L244 51Z')+
  repeat(5,i=>move(32+40*i,51,
    cut(alloy,7,'M0 0V-8A20 20 0 0 1 40 -8V0')+
    fill(fleck,'M14 -34H26L24 -22H16Z')+
    cut(enamel,4,'M7 -2V-7A13 13 0 0 1 33 -7V-2')))+
  cut(alloy,3,'M62 12H194M14 43L40 21M218 23L244 45')+
  fill(wash,'M14 79H241L218 91L176 96L133 117L69 94Z')+
  repeat(5,i=>move(47+35*i,79,
    fill(enamel,'M0 0L12 14L23 0Z')+fill(alloy,'M0 0L12 14L12 5Z')))+
  cut(alloy,3,'M35 96L89 103L128 117L174 101L220 98M109 99H151');

// Night Hollow and Frostwatch. Lit facets of the north ridge above lake ice.
const frost=
  fill(wash,'M10 51L59 19L72 32L96 10L127 36L169 12L182 32L199 22L243 51Z')+
  fill(recess,'M15 51L56 31L67 44L115 19L133 43L149 35L159 42L190 27L235 51Z')+
  fill(enamel,'M14 50L59 19L37 45L54 39L49 49ZM56 48L115 19L97 43L106 39L101 49ZM145 49L190 27L175 44L189 40L178 49Z')+
  fill(fleck,'M79 27L96 10L116 24L95 19ZM134 48L169 12L161 29L148 35ZM196 31L221 45L202 40Z')+
  fill(recess,'M8 78H245L210 92L176 88L161 102L118 91L101 114L63 94L35 95Z')+
  fill(wash,'M49 83L97 92L102 106ZM116 83L147 96L137 118ZM166 80L219 80L166 103Z')+
  cut(alloy,3,'M26 84L71 90L98 112M112 104L120 83L156 98L202 86M202 98L228 90');

// Fairground and Mill Vale. A striped canopy, pennants and ears of wheat.
const fair=
  fill(wash,'M10 49Q74 52 122 9Q154 45 246 49Z')+
  fill(alloy,'M32 49Q87 39 122 9Q89 44 76 49ZM103 49L122 9L131 49ZM157 49L122 9Q146 29 196 49Z')+
  cut(enamel,4,'M10 24Q74 54 122 9Q159 54 246 23')+
  fill(enamel,'M19 30L34 33L22 47ZM48 35H64L55 47ZM197 34H212L204 47ZM223 31L239 27L238 44Z')+
  cut(alloy,3,'M11 83Q122 112 244 82')+
  repeat(9,i=>move(35+i*21.5,88+10*Math.sin(i*Math.PI/8),
    fill(i%3===0?enamel:alloy,'M0 0Q15 0 18 17Q7 15 0 0')+
    fill(wash,'M0 -3Q4 -15 18 -14Q15 -5 0 -3')));

// Neon City and Signal Bluffs. The harbour, with its lights in the water.
const city=
  fill(recess,'M9 51H244L223 34H204V18H186V43H174V27H159V16H140V42H124V29H110V10H89V37H73V19H58V44H27Z')+
  fill(wash,'M36 50V28H53V48H68V37H99V21H115V50H133V33H148V42H163V22H181V50H212V37H225V51Z')+
  cut(enamel,4,'M13 48H34V28H48M62 44V23H69M80 49V36H93V12H106M117 48V28H125M132 47V34H145V19H158M166 48V26H178M192 44V20H201M212 49V37H225L239 48')+
  cut(fleck,4,'M45 38H53M45 46H53M101 20V39M153 26V40M172 34H182M172 43H182M199 30V40')+
  fill(recess,'M12 78H244L213 88H186L177 106H144L133 87H114L99 116L81 91H43Z')+
  repeat(10,i=>move(36+19*i,81,cut(i%3?enamel:alloy,4,
    `M0 0h10 M-6 8h12 M2 16h${i===3||i===7?13:4}`)))+
  cut(wash,4,'M72 104H117M123 91H153M155 105H194M90 114H103');

// Galehorn and Standing Stones. Wind fills a sail between two curling swells.
const sea=
  fill(wash,'M8 49C44 45 32 7 73 18Q47 20 59 41Q76 56 103 37Q161 52 190 36Q223 25 240 47Z')+
  fill(enamel,'M10 49Q31 44 48 24Q29 54 95 41Q68 54 47 47Q29 53 10 49M138 49C166 42 185 5 213 26Q191 23 183 42Q214 37 227 49Q202 40 175 51Q179 30 188 27Z')+
  fill(alloy,'M59 32C53 18 72 14 84 26Q71 24 59 32M100 42Q117 30 115 8Q135 19 132 42ZM139 42L124 13Q143 22 155 36ZM181 24Q212 7 222 29Q208 18 181 24')+
  fill(recess,'M14 80H237Q212 115 185 103Q207 103 211 89Q177 108 149 95Q91 80 79 103Q50 119 29 108Q54 108 61 88Z')+
  fill(enamel,'M14 80Q62 113 105 81Q67 126 14 80M106 91Q127 81 161 98Q207 117 237 81Q222 125 167 111Q126 91 106 91')+
  cut(alloy,3,'M86 109Q102 94 133 104M142 83Q163 98 193 90M53 82Q61 87 73 84');

const plates=[ember,grove,gorge,frost,fair,city,sea];
const svg=`<svg xmlns="http://www.w3.org/2000/svg" width="512" height="2048" viewBox="0 0 256 1024">
  <rect width="256" height="1024"/>
  ${plates.map((plate,i)=>move(0,i*128,plate)).join('')}
</svg>`;
const raw={width:256,height:1024,channels:3};
const flat=await sharp(Buffer.from(svg)).resize(raw.width,raw.height).removeAlpha().raw().toBuffer();
// Cut a shallow lip around the inlays. The island sun catches the near edge.
const relief=Buffer.from(flat);
const stride=raw.width*3;
for(let i=stride*2;i<flat.length-stride*2;i+=3){
  const metal=flat[i+1]+flat[i+2];
  const shadow=flat[i+stride*2+1]+flat[i+stride*2+2]-metal;
  const edge=metal-flat[i+stride+1]-flat[i+stride+2];
  relief[i]=Math.min(255,flat[i]+Math.max(0,Math.round(shadow*.78)));
  relief[i+1]=Math.min(255,flat[i+1]+Math.max(0,Math.round(edge*.45)));
}
await sharp(relief,{raw}).png({compressionLevel:9}).toFile('unity/Mythos/Assets/Mythos/Resources/DuelInlay.png');
