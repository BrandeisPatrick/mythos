// Only prepare the selected lobby art. Working scene files stay under build/Lobby.
import fs from 'node:fs';
import sharp from 'sharp';
sharp.concurrency(1);
const base='assets/lobby/';
fs.mkdirSync(base,{recursive:true});
const options=process.argv.slice(2);
if(options.includes('--stage') || options.includes('--icons')){
  for(const id of options.includes('--stage')?['Pearl','Insignia','Horizon']:['Insignia']){
    await sharp('build/Lobby/'+id+'.png').webp({quality:id==='Insignia'?98:95,effort:5,alphaQuality:100})
      .toFile(base+id+'.webp');
  }
}
if(options.includes('--covers')){
  const {walk,decks}=JSON.parse(fs.readFileSync('unity/Mythos/Assets/Mythos/Resources/mythos-data.json'));
  for(const key of walk){
    const id=decks[key].ace;
    if(id==='ashkarion')continue; // The selected Dragon illustration is already prepared.
    const final='build/approved/covers/'+id+'.png';
    const source=fs.existsSync(final)?final:'build/Lobby/aces/'+id+'.png';
    const master=sharp(source);
    if(!(await master.metadata()).hasAlpha)throw Error('Missing transparency for '+id);
    await master.trim({background:'#00000000',threshold:6}).resize(1250,1250,{fit:'inside',withoutEnlargement:true})
      .webp({quality:94,alphaQuality:98,effort:4}).toFile(base+id+'.webp');
  }
}
if(options.includes('--dragon')){
  await sharp('build/Lobby/Ashkarion.png').resize(1250,1563,{fit:'inside',withoutEnlargement:true})
    .webp({quality:94,alphaQuality:98,effort:4}).toFile(base+'ashkarion.webp');
  await sharp(base+'ashkarion.webp').resize(170,170,{fit:'contain',background:'#00000000'})
    .webp({quality:92}).toFile(base+'small_dragon.webp');
}
