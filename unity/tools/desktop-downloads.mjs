// The canvas owns page changes. Native links keep keyboard focus and browser downloads reliable.
const releases='https://github.com/BrandeisPatrick/mythos/releases/latest';
const arrow='<svg aria-hidden="true" viewBox="0 0 24 24"><path d="M12 2v13M6 10l6 6 6-6M4 16v5h16v-5" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linejoin="round"/></svg>';
function archive(file,label,device,icon){
  return `<a class="archive" href="${releases}/download/Mythos-${file}.zip" rel="noopener" target="_blank">
  <svg class="device" aria-hidden="true" viewBox="0 0 64 64">${icon}</svg>
  <span><b>${label}</b><em>${device} · ZIP</em></span>${arrow}</a>`;
}
const laptop='<path fill="#203854" d="M9 12h46v34H9z"/><path fill="#547da7" d="M12 15h40v27H12z"/><path fill="#f9f4e8" d="M12 15h30L12 40z"/><path fill="#233b58" d="M8 45h48l7 6-3 3H4l-3-3z"/><path fill="#efb64d" d="M22 46h20l-4 4H26zM32 17l3 9 9 3-9 3-3 9-3-9-9-3 9-3z"/>';
const tower='<path fill="#233b58" d="M5 15h43v32H5zm12 32h13v6h7v3H10v-3h7zm27-39h16v48H44z"/><path fill="#547da7" d="M8 18h33v25H8zm39-7h10v42H47z"/><path fill="#fff8e8" d="M8 18h30L8 40zm41-3h6v2h-6zm0 5h6v2h-6z"/><path fill="#efb64d" d="M24 20l3 8 8 3-8 3-3 8-3-8-8-3 8-3z"/><circle cx="52" cy="43" r="3.5" fill="#efb64d"/>';
export const downloadCSS=`
#desktop-button,#desktop-dialog{font-family:Asap,system-ui,sans-serif;color:#1e2f4a}
#desktop-button{--u:min(100vw / 1170,100vh / 680);position:absolute;z-index:1;right:calc(env(safe-area-inset-right,0px) + 321 * var(--u));top:calc(env(safe-area-inset-top,0px) + 6 * var(--u));width:max(63px,124 * var(--u));height:max(43px,78 * var(--u));border:0;padding:0;border-radius:calc(11 * var(--u));background:transparent;cursor:pointer;display:flex;align-items:center;flex-direction:column;justify-content:center;font-size:max(10px,18 * var(--u));font-weight:700;line-height:1.4}
#desktop-button svg{width:max(24px,46 * var(--u));height:max(24px,46 * var(--u))}
#desktop-button[hidden]{display:none}
#desktop-button:hover,#desktop-button:focus-visible{background:#ffffffbc}
#desktop-button:active{transform:translateY(1px)}
#desktop-dialog{padding:0;border:none;width:min(84vw,660px,125vh);max-height:94vh;background:none;overflow:visible}
#desktop-dialog::backdrop{background:rgba(10,19,36,.62)}
.dl-inner{position:relative;background:linear-gradient(126deg,#fdfbf2 14%,#f5f1e7 79%,#ebeae4 79.2%,#fdfbf3 83%);padding:clamp(20px,4vh,36px) clamp(19px,3.2vw,42px);clip-path:polygon(18px 0,100% 0,100% calc(100% - 18px),calc(100% - 18px) 100%,0 100%,0 18px);max-height:94vh;overflow:auto}
.dl-inner h2{margin:0 40px 0 0;font-size:clamp(21px,5.4vh,33px);line-height:1.2;letter-spacing:-.025em}
.dl-inner p{font-size:clamp(13px,2.8vh,16px);line-height:1.3;text-align:left;margin:.45em 0 0}
.dl-options{display:grid;grid-template-columns:1fr 1fr;gap:clamp(10px,1.6vw,20px);margin:clamp(14px,3.5vh,25px) 0}
#desktop-dialog .archive{position:static;display:flex;gap:4%;align-items:center;justify-content:start;min-height:clamp(68px,15vh,97px);padding:5%;text-decoration:none;color:#fdfbf2;background:#223854;clip-path:polygon(8px 0,100% 0,100% calc(100% - 12px),calc(100% - 12px) 100%,0 100%,0 8px)}
#desktop-dialog .archive:hover,#desktop-dialog .archive:focus-visible{background:#365a80;box-shadow:inset 0 0 0 3px #dfb35a}
.archive span{flex:1}
.archive b,.archive em{display:block}
.archive b{font-size:clamp(17px,4.3vh,25px)}
.archive em{font-weight:500;font-size:clamp(11px,2.75vh,15px);font-style:normal;margin-top:.25em;color:#e7edf4}
.archive svg{width:10%;height:auto;color:#f3c171}
.archive .device{width:23%;background:#fffaf1;padding:1.3%;border-radius:5px}
#desktop-close{position:absolute;right:9px;top:8px;display:grid;place-items:center;border:0;border-radius:5px;cursor:pointer;color:#254161;width:44px;height:44px;background:transparent}
#desktop-close svg{width:20px;height:20px}
#desktop-close:hover,#desktop-close:focus-visible{background:#e6ebed}
#desktop-button:focus-visible,#desktop-close:focus-visible,#desktop-notes:focus-visible{outline:2px solid #365a80;outline-offset:1px}
#desktop-notes{position:static;padding:0;min-height:35px;font-size:clamp(13px,2.7vh,16px);text-decoration:underline;text-underline-offset:3px}
@media(orientation:portrait){#desktop-button{display:none}}
@media(max-height:400px){#desktop-dialog{width:min(89vw,585px)}.dl-inner{padding-block:16px}.dl-options{margin:12px 0}.archive .device{width:19%}}
`;
export const downloadHTML=`
<button id="desktop-button" aria-haspopup="dialog" aria-controls="desktop-dialog" aria-label="Download Mythos for Mac or Windows">
<svg aria-hidden="true" viewBox="0 0 52 52"><path fill="#233750" d="M6 7h40v29H6zm17 29h6v5h9v4H14v-4h9z"/><path fill="#4e7097" d="M9 10h34v23H9z"/><path fill="#fff9ed" d="M9 10h22L9 29z"/><path fill="#e8aa3f" stroke="#fff9ed" stroke-width="1.2" d="M22 5h8v13h7L26 30 15 18h7z"/></svg>Download</button>
<dialog id="desktop-dialog" aria-labelledby="desktop-title">
<div class="dl-inner">
<button id="desktop-close" aria-label="Close downloads" autofocus><svg aria-hidden="true" viewBox="0 0 24 24"><path d="M3 3l18 18M3 21L21 3" stroke="currentColor" stroke-width="3"/></svg></button>
<h2 id="desktop-title">Download Mythos</h2>
<p>Choose a desktop version to play offline.</p>
<div class="dl-options">
${archive('Mac','Mac','Apple silicon',laptop)}
${archive('Windows','Windows','64-bit',tower)}
</div>
<p>Extract the ZIP before playing. Your browser saves stay in this browser.</p>
<a id="desktop-notes" href="${releases}" target="_blank" rel="noopener">Release notes and checksums</a>
</div></dialog>
<script>
{
 const button=document.querySelector('#desktop-button'),box=document.querySelector('#desktop-dialog');
 globalThis.mythosShowDownloads=visible=>{
   button.hidden=!visible;
   if(!visible&&box.open)box.close();
 };
 button.onclick=()=>box.showModal();
 box.onclick=e=>{if(e.target===box)box.close()};
 document.querySelector('#desktop-close').onclick=()=>box.close();
 // The game captures document keys. Keep the dialog's native focus order and controls.
 const here=e=>box.open||e.target===button;
 window.addEventListener('keydown',e=>{
   if(!here(e)){
     if(e.key==='Tab'&&!button.hidden&&e.target===document.querySelector('#player')){
       e.preventDefault();e.stopImmediatePropagation();button.focus();
     }
     return;
   }
   e.stopImmediatePropagation();
   if(box.open&&e.key==='Escape'){e.preventDefault();box.close();return}
   if(e.key==='Enter'||(e.key===' '&&e.target.tagName==='BUTTON')){
     e.preventDefault();
     if(!e.repeat)e.target.click();
   }
 },true);
 window.addEventListener('keyup',e=>{if(here(e))e.stopImmediatePropagation()},true);
}
</script>`;
