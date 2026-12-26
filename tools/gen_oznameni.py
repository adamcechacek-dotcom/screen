import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from autoupdate import AU_JS
"""Oznámení pro ProPresenter jako webové stránky (program po 3 řádcích, akce) – tmavý design ze začáteční smyčky, staticky.

Stránky si data čtou až v prohlížeči z data/program.json a data/akce.json a každých 30 s je načtou znovu,
takže rychlá oprava oznámení = upravit JSON v repozitáři (i přes web GitHubu) a pushnout; nic se negeneruje.
Generátor stačí spustit jen při změně vzhledu:  python3 tools/gen_oznameni.py
Výstup: oznameni_program_1.html … oznameni_program_3.html, oznameni_akce.html (1920×1080, přizpůsobí se oknu).
Strana programu, na kterou nic nezbyde, je jen černá.
"""
import os
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INFO = '<svg viewBox="0 0 24 24" width="40" height="40" fill="none" stroke="#fff" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><path d="M12 11v6"/><circle cx="12" cy="7.6" r="1.25" fill="#fff" stroke="none"/></svg>'

TPL = """<!doctype html><html lang="cs"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>BJB – oznámení</title><link rel="stylesheet" href="fonts/fonts.css"><style>
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:100%;height:100%;overflow:hidden;background:#000}
#st{position:absolute;left:0;top:0;width:1920px;height:1080px;color:#fff;font-family:DMS,sans-serif;-webkit-font-smoothing:antialiased;transform-origin:0 0;
 background:radial-gradient(1100px 760px at 960px 560px,rgba(255,255,255,.05),rgba(255,255,255,0) 70%),#000}
b{font-weight:800}
.scene{position:absolute;inset:0;padding:56px 70px;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center}
#in{display:flex;flex-direction:column;align-items:center;opacity:0}
#in.show{animation:zin .65s cubic-bezier(.16,1,.3,1) both}
@keyframes zin{from{opacity:0;transform:scale(.82)}to{opacity:1;transform:none}}
.pgrid{display:grid;grid-template-columns:auto auto;column-gap:44px;row-gap:46px;align-items:start;text-align:left}
.pdc{justify-self:stretch;margin-top:30px} .pday{display:block;text-align:center;font-size:58px;font-weight:800;color:#fff;background:#8F244B;border-radius:999px;padding:8px 36px 10px;white-space:nowrap} .pday.sm{font-size:38px;padding:17px 30px 19px}
.ptitle{font-size:138px;font-weight:800;letter-spacing:-3px;line-height:1;white-space:nowrap}
.ptr{display:flex;align-items:baseline;gap:34px}.pnote{font-size:62px;font-weight:500;white-space:nowrap}
.zr{position:relative;width:fit-content;text-decoration:none}.zr::after{content:"";position:absolute;left:-.04em;right:-.04em;top:calc(50% + .042em);height:.045em;border-radius:1em;background:#8F244B;box-shadow:0 0 0 .026em #000}
.plines{font-size:70px;font-weight:500;line-height:1.2;margin-top:10px;white-space:nowrap}
.agrid{display:grid;grid-template-columns:auto auto;column-gap:40px;row-gap:40px;align-items:center;text-align:left}
.ad{display:block;text-align:center;font-size:58px;font-weight:800;color:#fff;background:#8F244B;border-radius:999px;padding:7px 32px 10px;white-space:nowrap}
.an{font-size:92px;font-weight:800;letter-spacing:-2px;white-space:nowrap}
.pill{display:flex;align-items:center;justify-content:center;gap:22px;margin-top:56px;padding:14px 40px 14px 14px;border-radius:999px;background:rgba(255,255,255,.16);font-size:50px;font-weight:500;white-space:nowrap}
.ic{width:68px;height:68px;border-radius:50%;background:rgba(255,255,255,.18);display:flex;align-items:center;justify-content:center;flex:none} .ic svg{display:block}
</style></head><body><div id="st"><div class="scene"><div id="in"></div></div></div>
<script>
const KIND='%KIND%', PAGE=%PAGE%;
const st=document.getElementById('st'), box=document.getElementById('in');
function fit(){const s=Math.min(innerWidth/1920,innerHeight/1080);st.style.transform=`translate(${(innerWidth-1920*s)/2}px,${(innerHeight-1080*s)/2}px) scale(${s})`}
addEventListener('resize',fit);fit();
const esc=t=>String(t).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const NBSP=String.fromCharCode(160);
const nb=t=>esc(t).replace(/(\\s)([kvszouaiKVSZOUAI]) /g,(m,a,b)=>a+b+NBSP);   // jednopísmenné předložky nezůstanou na konci řádku
function paginate(rows,per=3){const k=Math.max(1,Math.ceil(rows.length/per)),base=Math.floor(rows.length/k),extra=rows.length%k,out=[];let i=0;for(let p=0;p<k;p++){const n=base+(p<extra?1:0);out.push(rows.slice(i,i+n));i+=n}return out}
// Biblické skupinky: nadpis „Biblické skupinky“, den „Individuálně“, bez data a času
function zr(r){return (r.lines||[]).some(l=>/^(není|nejsou|nekoná se)/i.test(l))}
function skupinky(r){const ls=r.lines||[];if(/skupink/i.test(r.title)||ls.some(x=>/skupink/i.test(x)))return {day:'Individuálně',title:'Biblické skupinky',lines:[]};return r}
let last='';
async function load(){
  try{
    const data=await (await fetch(`data/${KIND}.json?`+Date.now(),{cache:'no-store'})).json();
    let html='';
    if(KIND==='program'){
      const pg=paginate(data.map(skupinky))[PAGE-1]||[];
      if(pg.length) html='<div class="pgrid">'+pg.map(r=>`<div class="pdc"><span class="pday${r.day.length>8?' sm':''}">${esc(r.day)}</span></div><div>${r.note?'<div class="ptr">':''}<div class="ptitle${zr(r)?' zr':''}">${esc(r.title)}</div>${r.note?`<span class="pnote">${esc(r.note)}</span></div>`:''}`
        +((r.lines||[]).length?`<div class="plines">${r.lines.flatMap(x=>x.split(' · ')).map(nb).join('<br>')}</div>`:'')+'</div>').join('')+'</div>';
    } else if(data.length){
      html='<div class="agrid">'+data.slice(0,4).map(([d,n])=>`<div class="ad">${esc(d)}</div><div class="an">${nb(n)}</div>`).join('')+'</div>'
        +'<div class="pill"><span class="ic">INFO</span><span>Všechny plánované akce najdete na webu v&nbsp;sekci <b>Pro členy</b></span></div>';
    }
    if(html!==last){const first=!last; box.classList.remove('show'); box.innerHTML=html;last=html;await document.fonts.ready;
      box.style.zoom=1;const p=box.querySelector('.pill'),g=box.firstElementChild;
      if(p&&g){p.style.zoom=1;p.style.zoom=(g.getBoundingClientRect().width/p.getBoundingClientRect().width).toFixed(4)}   // poznámka v šířce bloku
      const k=st.getBoundingClientRect().width/1920,r=box.getBoundingClientRect(),z=Math.min(1,1780/(r.width/k),968/(r.height/k));box.style.zoom=z.toFixed(4);
      await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));   // až je vše spočítané a vykreslené
      void box.offsetWidth; box.classList.add('show')}
  }catch(e){}
}
load();setInterval(load,30000);
</script>"""+AU_JS+"""</body></html>"""

pages = [("program", p) for p in (1, 2, 3)] + [("akce", 1)]
for kind, p in pages:
    html = TPL.replace("INFO", INFO).replace("%KIND%", kind).replace("%PAGE%", str(p))
    name = f"oznameni_program_{p}.html" if kind == "program" else "oznameni_akce.html"
    open(os.path.join(R, name), "w", encoding="utf-8").write(html)
    print(name)
