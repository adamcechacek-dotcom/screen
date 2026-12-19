"""Bílé snímky oznámení pro ProPresenter jako webové stránky (program po 3 řádcích, akce).

Stránky si data čtou až v prohlížeči z data/program.json a data/akce.json a každých 30 s je načtou znovu,
takže rychlá oprava oznámení = upravit JSON v repozitáři (i přes web GitHubu) a pushnout; nic se negeneruje.
Generátor stačí spustit jednou (nebo když se mění vzhled):  python3 tools/gen_oznameni.py
Výstup: oznameni_program_1.html … oznameni_program_3.html, oznameni_akce.html (1920×1080, přizpůsobí se oknu).
Test: ?data=JSON-URL není potřeba; prázdná stránka programu (méně řádků) = jen bílá plocha.
"""
import os
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INK = "#1d1d1b"
SYMBOL = ("M203.8,389.2c23.5-25.8,36.5-59.3,36.5-94.2c0-37.7-15-72-39.3-97.1c24.3-25.2,39.3-59.4,39.3-97.1 c0-34.9-13-68.4-36.5-94.2"
          "L197.8,0L34.8,163.1L6.1,191.8L0,197.8l6.1,6.1l27.3,27.3l164.5,164.5L203.8,389.2z M197.1,24.5 c17.1,21.7,26.4,48.4,26.4,76.2"
          "c0,33.3-13.3,63.6-34.9,85.8c-24.1-19.6-54.7-31.3-88.1-31.3c-13.6,0-27,2-39.7,5.7L197.1,24.5z M24.9,197.8c21.5-16.8,48-25.9,75.5-25.9"
          "c28.4,0,54.6,9.7,75.4,25.9c-20.8,16.2-47,25.9-75.4,25.9 C72.9,223.7,46.4,214.6,24.9,197.8z M60.7,234.8c12.8,3.8,26.1,5.7,39.7,5.7"
          "c33.4,0,64.1-11.8,88.1-31.3 c21.6,22.2,34.9,52.5,34.9,85.8c0,27.8-9.3,54.5-26.4,76.2L60.7,234.8z")

TPL = """<!doctype html><html lang="cs"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>BJB – oznámení</title><link rel="stylesheet" href="fonts/fonts.css"><style>
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:100%;height:100%;overflow:hidden;background:#fff}
#st{position:absolute;left:0;top:0;width:1920px;height:1080px;background:#fff;color:INK;font-family:DMS,sans-serif;-webkit-font-smoothing:antialiased;transform-origin:0 0}
.card{position:absolute;left:122.22px;top:122.22px;width:1675.56px;height:835.56px;border-radius:44px;background:#dcdcdc}
.sym{position:absolute;right:80px;top:70px;width:96px;height:158.1px}
.box{position:absolute;left:122.22px;top:122.22px;width:1675.56px;height:835.56px;display:flex;flex-direction:column;justify-content:center;align-items:flex-start;padding:0 0 0 80px} #in{width:max-content}
.hd{font-size:52px;font-weight:700;margin-bottom:50px}
.g{display:grid;grid-template-columns:auto auto;column-gap:40px;row-gap:42px;align-items:start;justify-content:start}
.pill{justify-self:stretch;text-align:center;background:INK;color:#fff;border-radius:999px;font-size:44px;font-weight:700;padding:6px 30px 10px;white-space:nowrap}
.g.pr .pill{margin-top:14px}
.tt{font-size:84px;font-weight:800;letter-spacing:-1.5px;line-height:1;white-space:nowrap}
.ln{font-size:48px;line-height:1.25;margin-top:12px;white-space:nowrap}
.g.ak{align-items:center;row-gap:36px} .g.ak .tt{font-size:72px}
</style></head><body><div id="st"><div class="card"><svg class="sym" viewBox="0 0 240.3 395.7"><path fill="INK" fill-rule="evenodd" d="SYMBOL"/></svg></div><div class="box" id="box"></div></div>
<script>
const KIND='%KIND%', PAGE=%PAGE%;
const st=document.getElementById('st'), box=document.getElementById('box');
function fit(){const s=Math.min(innerWidth/1920,innerHeight/1080);st.style.transform=`translate(${(innerWidth-1920*s)/2}px,${(innerHeight-1080*s)/2}px) scale(${s})`}
addEventListener('resize',fit);fit();
const esc=t=>String(t).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
function paginate(rows,per=3){const k=Math.max(1,Math.ceil(rows.length/per)),base=Math.floor(rows.length/k),extra=rows.length%k,out=[];let i=0;for(let p=0;p<k;p++){const n=base+(p<extra?1:0);out.push(rows.slice(i,i+n));i+=n}return out}
function skupinky(r){if((r.lines||[]).some(x=>/skupink/i.test(x)))return {...r,day:'Individuálně',lines:r.lines.map(x=>/skupink/i.test(x)?'Biblické skupinky':x)};return r}
let last='';
async function load(){
  try{
    const data=await (await fetch(`data/${KIND}.json?`+Date.now(),{cache:'no-store'})).json();
    let html='';
    if(KIND==='program'){
      const pg=paginate(data.map(skupinky))[PAGE-1]||[];
      if(pg.length) html='<div class="hd">Program na tento týden</div><div class="g pr">'+pg.map(r=>`<div class="pill">${esc(r.day)}</div><div><div class="tt">${esc(r.title)}</div>`+((r.lines||[]).length?`<div class="ln">${r.lines.flatMap(x=>x.split(' · ')).map(esc).join('<br>')}</div>`:'')+'</div>').join('')+'</div>';
    } else {
      html='<div class="hd">Co nás čeká</div><div class="g ak">'+data.slice(0,4).map(([d,n])=>`<div class="pill">${esc(d)}</div><div class="tt">${esc(n)}</div>`).join('')+'</div>';
    }
    if(html!==last){box.innerHTML=html?'<div id="in">'+html+'</div>':'';last=html;await document.fonts.ready;const n=document.getElementById('in');if(n){n.style.zoom=1;const k=st.getBoundingClientRect().width/1920,r=n.getBoundingClientRect(),w=r.width/k,h=r.height/k,z=Math.min(1,(1675.56-160)/w,(835.56-140)/h);n.style.zoom=z.toFixed(4)}}
    document.querySelector('.card').style.visibility=html?'visible':'hidden';
  }catch(e){}
}
load();setInterval(load,30000);
</script></body></html>"""

pages = [("program", p) for p in (1, 2, 3)] + [("akce", 1)]
for kind, p in pages:
    html = TPL.replace("INK", INK).replace("SYMBOL", SYMBOL).replace("%KIND%", kind).replace("%PAGE%", str(p))
    name = f"oznameni_program_{p}.html" if kind == "program" else "oznameni_akce.html"
    open(os.path.join(R, name), "w", encoding="utf-8").write(html)
    print(name)
