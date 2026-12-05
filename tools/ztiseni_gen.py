import os;R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import re,sys,runpy,types
src=open(R+'/tools/prayer.py',encoding='utf-8').read()
src=src.split('async def main')[0]
ns={'__file__':R+'/tools/prayer.py'}
exec(src,ns)
css,extra,logo,C=ns['css'],ns['extra'],ns['logo'],ns['C']
cards=''.join(f'<div class="pc2 pk{" on" if i==0 else ""}">{c}</div>' for i,c in enumerate(C))
extra+='''.pc2.pk{opacity:0;visibility:hidden}.pc2.pk.on{opacity:1;visibility:visible}
.pc2.pk.on>*{animation:zrise 1s cubic-bezier(.16,1,.3,1) both}
.pc2.pk.on>*>*{animation:zrise 1s cubic-bezier(.16,1,.3,1) both}
.pc2.pk.on>*>*:nth-child(2){animation-delay:.15s}.pc2.pk.on>*>*:nth-child(3){animation-delay:.3s}.pc2.pk.on>*>*:nth-child(4){animation-delay:.45s}.pc2.pk.on>*>*:nth-child(5){animation-delay:.6s}
.pc2.pk.out{visibility:visible;animation:zout .6s ease both}
.hd .a,.hd .b{animation:zrise 1.1s cubic-bezier(.16,1,.3,1) both}.hd .b{animation-delay:.15s}
@keyframes zrise{from{opacity:0;transform:translateY(46px)}to{opacity:1;transform:none}}@keyframes zout{to{opacity:0;transform:translateY(-26px)}}'''
js='''<script>
const st=document.getElementById('st');
function fit(){const s=Math.min(innerWidth/1920,innerHeight/1080);st.style.transform=`translate(${(innerWidth-1920*s)/2}px,${(innerHeight-1080*s)/2}px) scale(${s})`}
fit();addEventListener('resize',fit);
const K=[...document.querySelectorAll('.pk')];const D=12;
const q=new URLSearchParams(location.search);
function pragueSec(){const p=new Intl.DateTimeFormat('sv-SE',{timeZone:'Europe/Prague',hour:'2-digit',minute:'2-digit',second:'2-digit',hour12:false}).format(new Date()).split(':').map(Number);return p[0]*3600+p[1]*60+p[2]}
let cur=-1;
function tick(){let i=q.has('slide')?(+q.get('slide')-1):Math.floor(pragueSec()/D)%K.length;if(i!==cur){const o=K[cur];K.forEach(k=>k.classList.remove('on'));if(o){o.classList.add('out');setTimeout(()=>o.classList.remove('out'),700)}K[i].classList.remove('out');K[i].classList.add('on');cur=i}}
tick();if(!q.has('freeze'))setInterval(tick,500);
let ver=null;async function chk(){try{const t=(await (await fetch('version.txt?'+Date.now())).text()).trim();if(ver&&t!==ver)location.reload();ver=t}catch(e){}}
chk();setInterval(chk,300000);
</script>'''
html=f'<!doctype html><html lang="cs"><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>Ztišení</title><link rel=stylesheet href=fonts/fonts.css><style>{css}{extra}</style><body><div id="st"><div id="lg">{logo}</div><div class="pw"><div class="hd"><div class="a">Prostor pro vaše ztišení</div><div class="b">Zanedlouho budeme pokračovat</div></div>{cards}</div></div>{js}</body></html>'
open(R+'/ztiseni.html','w',encoding='utf-8').write(html)
