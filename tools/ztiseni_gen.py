import os;R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import re,sys,runpy,types
src=open(R+'/tools/prayer.py',encoding='utf-8').read()
src=src.split('async def main')[0]
ns={'__file__':R+'/tools/prayer.py'}
exec(src,ns)
css,extra,logo,C=ns['css'],ns['extra'],ns['logo'],ns['C']
cards=''.join(f'<div class="pc2 pk{" on" if i==0 else ""}">{c}</div>' for i,c in enumerate(C))
extra+='.pc2.pk{opacity:0;transition:opacity .9s ease;transform:translateY(14px);transition:opacity .9s ease,transform .9s ease}.pc2.pk.on{opacity:1;transform:none}'
js='''<script>
const st=document.getElementById('st');
function fit(){const s=Math.min(innerWidth/1920,innerHeight/1080);st.style.transform=`translate(${(innerWidth-1920*s)/2}px,${(innerHeight-1080*s)/2}px) scale(${s})`}
fit();addEventListener('resize',fit);
const K=[...document.querySelectorAll('.pk')];const D=12;
const q=new URLSearchParams(location.search);
function pragueSec(){const p=new Intl.DateTimeFormat('sv-SE',{timeZone:'Europe/Prague',hour:'2-digit',minute:'2-digit',second:'2-digit',hour12:false}).format(new Date()).split(':').map(Number);return p[0]*3600+p[1]*60+p[2]}
let cur=-1;
function tick(){let i=q.has('slide')?(+q.get('slide')-1):Math.floor(pragueSec()/D)%K.length;if(i!==cur){K.forEach((k,j)=>k.classList.toggle('on',j===i));cur=i}}
tick();if(!q.has('freeze'))setInterval(tick,500);
let ver=null;async function chk(){try{const t=(await (await fetch('version.txt?'+Date.now())).text()).trim();if(ver&&t!==ver)location.reload();ver=t}catch(e){}}
chk();setInterval(chk,300000);
</script>'''
html=f'<!doctype html><html lang="cs"><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>Ztišení</title><link rel=stylesheet href=fonts/fonts.css><style>{css}{extra}</style><body><div id="st"><div id="lg">{logo}</div><div class="pw"><div class="hd"><div class="a">Prostor pro vaše ztišení</div><div class="b">Zanedlouho budeme pokračovat</div></div>{cards}</div></div>{js}</body></html>'
open(R+'/ztiseni.html','w',encoding='utf-8').write(html)
