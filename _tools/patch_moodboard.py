"""Re-apply GitHub-only extras to the moodboard index.html pulled from the Claude artifact:
noindex, site nav (Inspiration / Designs), and faves with a shareable faves link.
Usage: python3 -I _tools/patch_moodboard.py index.html"""
import sys
p=sys.argv[1]; s=open(p).read()
if 'id="sitebar"' in s: sys.exit('already patched')
def rep(a,b):
    global s
    assert a in s, a[:60]; s=s.replace(a,b,1)
rep('<meta charset="utf-8">','<meta charset="utf-8">\n<meta name="robots" content="noindex,nofollow,noimageindex">')
s=s.replace('<meta name="claude:search"','<meta name="description"',1)
rep('</style>','''#sitebar{display:flex;gap:6px;align-items:center;padding:10px max(4vw,16px);background:#141210;font:600 14px Archivo,sans-serif}
#sitebar a{color:#efe9df;text-decoration:none;padding:8px 14px;border-radius:999px;min-height:40px;display:inline-flex;align-items:center}
#sitebar a[aria-current]{background:#d8231f;color:#fff}#sitebar b{color:#d8231f;font-weight:900;font-stretch:70%;font-size:18px;margin-right:auto;letter-spacing:.02em}
.pw{position:relative;break-inside:avoid;margin:0 0 16px}.pw .pin{margin:0}
.hf{position:absolute;top:8px;right:8px;width:40px;height:40px;border-radius:50%;border:0;background:rgba(0,0,0,.6);color:#fff;cursor:pointer;display:grid;place-items:center;font-size:18px;line-height:1;z-index:2}
.hf[aria-pressed=true]{background:#fff;color:var(--red)}.pw.faved .pin{box-shadow:0 0 0 3px var(--red)}
.favbar{column-span:all;display:flex;gap:10px;flex-wrap:wrap;align-items:center;margin:0 0 16px}
.favbar button{min-height:44px;padding:0 16px;border-radius:999px;border:1.5px solid var(--ink);background:var(--ink);color:var(--bg);font:600 15px Archivo,sans-serif;cursor:pointer}
.favbar p{margin:0;color:var(--mute);font-size:14px}
@media(max-width:700px){.pw{margin-bottom:10px}}
</style>''')
rep('<header class="band">','<div id="sitebar"><b>NITE THEORY</b><a href="./" aria-current="page">Inspiration</a><a href="designs/">Designs</a></div>\n<header class="band">')
# pin wrapper with heart
rep('function pinHTML(p,i){return `<button class="pin','function pinHTML(p,i){const on=!!FAV[p.f];return `<div class="pw${on?\' faved\':\'\'}"><button class="hf" type="button" data-h="${esc(p.f)}" aria-pressed="${on}" aria-label="${on?\'Unfave\':\'Fave\'} ${esc(p.t)}" title="Fave">${on?\'♥\':\'♡\'}</button>`+`<button class="pin')
# close wrapper: pinHTML ends with </button>`}
i=s.index('function pinHTML'); j=s.index('</button>`}',i)
s=s[:j]+'</button></div>`}'+s[j+len('</button>`}'):]
# nav: add faves chip
rep("const all=[{id:'all',name:'All pins',c:pins.length},","const all=[{id:'all',name:'All pins',c:pins.length},{id:'faves',name:'♥ Faves',c:pins.filter(p=>FAV[p.f]).length},")
rep("const list=cur==='all'?boards:boards.filter(b=>b.id===cur);\n shown=[];let h='';","const list=cur==='all'?boards:boards.filter(b=>b.id===cur);\n shown=[];let h='';\n if(cur==='faves'){const fl=pins.filter(p=>FAV[p.f]);h+=`<div class=\"board-h\"><h2>Faves</h2><p>${fl.length?'Your hearted pins, in board order.':'No faves yet. Tap the heart on any pin.'}</p></div><div class=\"favbar\"><button type=\"button\" id=\"copyLink\">Copy faves link</button><p>Faves save in this browser. Open the copied link on another device, or send it to someone, to share them.</p></div>`;for(const p of fl){h+=pinHTML(p,shown.length);shown.push(p)}}")
rep("const fromHash=()=>{const h=location.hash.slice(1);if(boards.some(b=>b.id===h))return h;","const fromHash=()=>{const h=location.hash.slice(1);if(h==='faves'||boards.some(b=>b.id===h))return h;")
rep("if(s&&boards.some(b=>b.id===s))return s","if(s&&(s==='faves'||boards.some(b=>b.id===s)))return s")
# faves state + handlers, before the wall click handler
rep("$('#wall').addEventListener('click',e=>{","""$('#wall').addEventListener('click',async e=>{const hb=e.target.closest('.hf');if(hb){e.stopPropagation();const id=hb.dataset.h;if(FAV[id])delete FAV[id];else FAV[id]=Date.now();saveFav();const y=scrollY;render();scrollTo(0,y);return}
 const cl=e.target.closest('#copyLink');if(cl){const url=location.origin+location.pathname+'?f='+Object.keys(FAV).map(encodeURIComponent).join(',')+'#faves';try{await navigator.clipboard.writeText(url);cl.textContent='Link copied'}catch(err){prompt('Copy this link',url)}setTimeout(()=>cl.textContent='Copy faves link',1800);return}});
$('#wall').addEventListener('click',e=>{if(e.target.closest('.hf,#copyLink'))return;""")
rep("let cur='all',shown=[],idx=0;","""let cur='all',shown=[],idx=0;
const LFV='nt-mood-faves-v1';let FAV={};try{FAV=JSON.parse(localStorage.getItem(LFV)||'{}')}catch(e){}
function saveFav(){try{localStorage.setItem(LFV,JSON.stringify(FAV))}catch(e){}}
try{const q=new URLSearchParams(location.search);if(q.has('f')){for(const id of q.get('f').split(',').filter(Boolean))if(pins.some(p=>p.f===id))FAV[id]=FAV[id]||Date.now();saveFav();history.replaceState(null,'',location.pathname+location.hash)}}catch(e){}""")
open(p,'w').write(s); print('patched')
