"""Bílé snímky oznámení pro ProPresenter jako webové stránky (program po 3 řádcích, akce) – vzhled jako původní JPG ze slidy.py.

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
.t{position:absolute;white-space:pre-wrap}
</style></head><body><div id="st"></div>
<script>
// stejný vzhled jako původní bílé JPG ze slidy.py (program / akce), jen data se čtou živě z JSONu
const KIND='%KIND%', PAGE=%PAGE%, COLR='INK', SYM='SYMBOL';
const st=document.getElementById('st');
function fit(){const s=Math.min(innerWidth/1920,innerHeight/1080);st.style.transform=`translate(${(innerWidth-1920*s)/2}px,${(innerHeight-1080*s)/2}px) scale(${s})`}
addEventListener('resize',fit);fit();
const esc=t=>String(t).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
function T(text,left,top,width,fs,lh,weight=400,align='left',extra=''){const off=(fs*lh-fs*1.19)/2;
  return `<div class="t" style="left:${left}px;top:${(top-off).toFixed(2)}px;width:${width}px;font-size:${fs}px;line-height:${(fs*lh).toFixed(3)}px;font-weight:${weight};text-align:${align};${extra}">${esc(text)}</div>`}
const FOOT=()=>T('Oznámení',1169.9,991.6,627.9,29.3333,1.05,400,'right');
const SYMB=`<svg style="position:absolute;left:1691.23px;top:122.22px;width:120.77px;height:${(120.77*395.7/240.3).toFixed(2)}px" viewBox="0 0 240.3 395.7"><path fill="${COLR}" fill-rule="evenodd" d="${SYM}"/></svg>`;
function paginate(rows,per=3){const k=Math.max(1,Math.ceil(rows.length/per)),base=Math.floor(rows.length/k),extra=rows.length%k,out=[];let i=0;for(let p=0;p<k;p++){const n=base+(p<extra?1:0);out.push(rows.slice(i,i+n));i+=n}return out}
function skupinky(r){if((r.lines||[]).some(x=>/skupink/i.test(x)))return {...r,day:'Individuálně',lines:r.lines.map(x=>/skupink/i.test(x)?'Biblické skupinky':x)};return r}
function program(rows){let b=SYMB+FOOT(),T0=122.2;
  for(const r0 of rows){const r={...r0,lines:(r0.lines||[]).flatMap(x=>x.split(' · '))};
    const fs=Math.min(96,Math.floor(1120/(r.title.length*0.58))), tl=T0+114.4*fs/96;
    b+=T(r.day,122.22,T0,478.4,96,1.05);
    b+=T(r.title,638.63,T0+(96-fs)*0.5,1159.2,fs,1.05,700,'left','white-space:nowrap');
    if(r.lines.length) b+=T(r.lines.join(String.fromCharCode(10)),638.63,tl,1159.2,42.6667,1.3);
    T0+=114.4*fs/96+r.lines.length*55.5+70}
  return b}
function akce(list){let b=FOOT();const tops=[145.707,330.847,519.987,709.127];
  list.slice(0,4).forEach(([d,n],i)=>{const t=tops[i]+(105.14-70*1.19)/2;b+=T(d,123.94,t,470,70,1.2,400,'left','white-space:nowrap');
    const fs=n.length<=30?70:Math.floor(70*30/n.length);b+=T(n,616.8,t+(70-fs)/2,1258,fs,1.2,700,'left','white-space:nowrap')});
  return b}
let last='';
async function load(){
  try{
    const data=await (await fetch(`data/${KIND}.json?`+Date.now(),{cache:'no-store'})).json();
    let html='';
    if(KIND==='program'){const pg=paginate(data.map(skupinky))[PAGE-1]||[];if(pg.length)html=program(pg)}
    else html=akce(data);
    if(html!==last){st.innerHTML=html;last=html}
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
