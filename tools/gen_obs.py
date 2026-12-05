import html as H, json, sys
sys.path.insert(0,'/home/claude/gen')
import oznameni_video as O
_,logo=O.site_assets()
INK='#111'; BG='#96284B'
def pl(t): return f'<span class="pl">{H.escape(t)}</span>'
def row(l,t): return f'<div class="r">{pl(l)}<span class="rt">{t}</span></div>'
plats="".join(f'<span class="plat">{O.picon(n,INK,46,i)}{t}</span>' for i,(n,t) in enumerate([("spotify","Spotify"),("apple","Apple Podcasts"),("youtube","YouTube")]))
prog=json.load(open('/home/claude/white/program.json')); akce=json.load(open('/home/claude/white/akce.json'))
def progrows(rs): return "".join(f'<div class="pr"><div class="r">{pl(x["day"])}<span class="rt b">{H.escape(x["title"])}</span></div>'+(f'<div class="ps">{H.escape(" · ".join(x["lines"]))}</div>' if x["lines"] else '')+'</div>' for x in rs)
S=[ # (html, seconds)
 ('<div class="k">Baptisté Olomouc · církev pro všechny generace</div><div class="h1">Vítejte<br>na bohoslužbě</div>',9),
 ('<div class="h2">Sledujte nás<br>každou neděli</div><div class="p">Bohoslužbu vysíláme živě od 9:30 na&nbsp;YouTube a&nbsp;Facebooku.</div><div class="p">Záznamy najdete na kanálu <b>@BaptisteOlomoucCZ</b>.</div>',9),
 (f'<div class="pc"><img id="pcov" src="media/podcast_cover.jpg"><div><div class="h2">Poslouchejte<br>i&nbsp;cestou</div><div class="p">Kázání si můžete kdykoli pustit jako podcast:</div><div class="plats">{plats}</div><div class="p"><b>baptisteolomouc.cz/kazani</b></div></div></div>',10),
 ('<div class="h2">Rádi vás uvidíme<br>i&nbsp;naživo</div>'+row('Kdy','Každou neděli v&nbsp;9:30')+row('Kde','Lípa, tř. Svornosti 111/2a, Olomouc')+row('Doprava','Tram 2 a 7 – Nádraží město · bus 16 – Svornosti'),10),
 ('<div class="h2">Live English interpretation<br>every Sunday</div><div class="p">Borrow a headset at the venue, or listen on your phone in the Hear app or at&nbsp;<b>hear.bjbol.net</b>.</div><div class="p cz">Bohoslužbu tlumočíme do angličtiny. Na místě si půjčte sluchátka, nebo poslouchejte v&nbsp;aplikaci Hear či na&nbsp;hear.bjbol.net.</div>',10),
 ('<div class="h2">Místo pro všechny<br>generace</div><div class="p">Během kázání máme program pro mladší i&nbsp;starší děti.</div><div class="p">Po bohoslužbě vás zveme na drobné občerstvení.</div>',9),
]
for pg in O.paginate(prog): S.append((progrows(pg),10))
S.append(("".join(f'<div class="r">{pl(d)}<span class="rt b">{H.escape(n)}</span></div>' for d,n in akce),9))
S.append(('<div class="fl"><img src="media/echo_0.jpg"><img src="media/kontakt_0.jpg"><img src="media/bjbcup_0.jpg"></div>',10))
slides="".join(f'<div class="sl" data-d="{d}">{h}</div>' for h,d in S)
page=f'''<!doctype html><html lang="cs"><head><meta charset="utf-8"><title>BJB – stream</title><link rel="stylesheet" href="fonts/fonts.css"><style>
@font-face{{font-family:MONT;font-weight:700;src:url(fonts/montserrat_700.woff2) format("woff2")}}
*{{box-sizing:border-box;margin:0;padding:0}}html,body{{background:#fff;overflow:hidden}}
#st{{position:absolute;width:1920px;height:1080px;background:#fff;color:{INK};font-family:DMS,sans-serif;transform-origin:0 0;-webkit-font-smoothing:antialiased}}
#lg{{position:absolute;left:700px;top:50px;width:520px;height:192px}}#lg svg{{width:100%;height:100%;display:block}}
#card{{position:absolute;left:160px;top:270px;width:1600px;height:600px;border-radius:44px;background:#f5f5f3;overflow:hidden}}
.sl{{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:0 60px;opacity:0;visibility:hidden}}
.sl.on{{visibility:visible;opacity:1}} .sl.on>*,.sl.on .r,.sl.on .pr{{animation:rise .9s cubic-bezier(.16,1,.3,1) both}}
.sl.on>*:nth-child(2){{animation-delay:.12s}}.sl.on>*:nth-child(3){{animation-delay:.24s}}.sl.on>*:nth-child(4){{animation-delay:.36s}}
.sl.out{{visibility:visible;animation:fade .6s ease both}}
@keyframes rise{{from{{opacity:0;transform:translateY(46px)}}to{{opacity:1;transform:none}}}}@keyframes fade{{to{{opacity:0;transform:translateY(-22px)}}}}
.k{{font-size:40px;font-weight:600;margin-bottom:26px}}.h1{{font-size:128px;font-weight:800;letter-spacing:-3px;line-height:1.04}}
.h2{{font-size:78px;font-weight:800;letter-spacing:-2px;line-height:1.06;margin-bottom:26px}}.p{{font-size:44px;font-weight:500;line-height:1.25;margin-top:14px;max-width:1300px}}.p b{{font-weight:800}}.p.cz{{font-size:34px;margin-top:30px;opacity:.6;max-width:1200px}}
.r{{display:flex;align-items:center;gap:26px;margin:14px 0;justify-content:center}}.pl{{background:{INK};color:#fff;border-radius:999px;font-size:36px;font-weight:800;padding:6px 26px 8px;white-space:nowrap}}
.rt{{font-size:48px;font-weight:600}}.rt.b{{font-size:68px;font-weight:800;letter-spacing:-1.5px}}.pr{{margin:10px 0}}.ps{{font-size:38px;font-weight:500;margin-top:2px}}
.pc{{display:flex;align-items:center;gap:56px;text-align:left}}.pc img{{width:300px;height:300px;border-radius:30px}}.pc .h2{{font-size:70px}}
.plats{{display:flex;gap:36px;margin:20px 0 8px;font-size:40px;font-weight:700}}.plat{{display:flex;align-items:center;gap:12px}}
.fl{{display:flex;gap:28px;align-items:center;justify-content:center;height:100%}}.fl img{{height:520px;width:auto;border-radius:20px;display:block}}
#dots{{display:none!important;position:absolute;left:160px;top:892px;width:1600px;display:flex;justify-content:center;gap:12px}}#dots i{{width:12px;height:12px;border-radius:50%;background:{INK};opacity:.18;transition:opacity .4s}}#dots i.on{{opacity:.9}}
#bar{{position:absolute;left:160px;top:930px;width:1600px;height:112px;border-radius:44px;background:{BG};color:#fff;display:flex;align-items:center;justify-content:space-between;padding:0 70px}}
#bl{{font-size:50px;font-weight:500;opacity:.88}}#bn{{display:flex;align-items:center;height:112px}}
.t{{position:relative;display:inline-block;width:54px;height:112px;overflow:hidden;font-family:MONT,DMS,sans-serif;font-size:84px;font-weight:700;line-height:112px;text-align:center}}.t span{{position:absolute;left:0;right:0;top:0;line-height:112px}}
.c{{font-family:MONT,DMS,sans-serif;font-size:76px;font-weight:700;line-height:100px;margin:0 2px;padding-bottom:6px}}
.dt{{display:flex;gap:16px}}.dt i{{width:18px;height:18px;border-radius:50%;background:#fff;animation:pu 1.2s infinite}}.dt i:nth-child(2){{animation-delay:.2s}}.dt i:nth-child(3){{animation-delay:.4s}}@keyframes pu{{0%,100%{{opacity:.25}}50%{{opacity:1}}}}
</style></head><body><div id="st"><div id="lg">{logo}</div><div id="card">{slides}</div><div id="dots"></div>
<div id="bar"><div id="bl"></div><div id="bn"></div></div></div>
<script>
const Q=new URLSearchParams(location.search), st=document.getElementById('st');
function fit(){{const s=Math.min(innerWidth/1920,innerHeight/1080);st.style.transform=`translate(${{(innerWidth-1920*s)/2}}px,${{(innerHeight-1080*s)/2}}px) scale(${{s}})`}}addEventListener('resize',fit);fit();
const fmt=new Intl.DateTimeFormat('sv-SE',{{timeZone:'Europe/Prague',year:'numeric',month:'2-digit',day:'2-digit',hour:'2-digit',minute:'2-digit',second:'2-digit',hour12:false}});
const TARGET=Date.parse('2026-12-06T09:30:00Z');
const off=Q.get('now')?Date.parse(Q.get('now')+'Z')-(Date.parse(fmt.format(Date.now()).replace(' ','T')+'Z')):0;
const wall=()=>Date.parse(fmt.format(Date.now()).replace(' ','T')+'Z')+off;
// slides
const SL=[...document.querySelectorAll('.sl')], D=SL.map(s=>+s.dataset.d), LOOP=D.reduce((a,b)=>a+b,0);
const dots=document.getElementById('dots'); SL.forEach(()=>dots.appendChild(document.createElement('i')));
let cur=-1;
function which(t){{let a=((t%LOOP)+LOOP)%LOOP;for(let i=0;i<D.length;i++){{if(a<D[i])return i;a-=D[i]}}return 0}}
function show(i){{ if(i===cur)return; SL.forEach((s,k)=>{{ if(k===cur){{s.classList.remove('on');s.classList.add('out');setTimeout(()=>s.classList.remove('out'),650)}} else if(k!==i) s.classList.remove('on'); }});
 const s=SL[i]; s.classList.remove('out'); void s.offsetWidth; s.classList.add('on'); cur=i; [...dots.children].forEach((d,k)=>d.classList.toggle('on',k===i));}}
// countdown
const bl=document.getElementById('bl'), bn=document.getElementById('bn'); let built='', tiles=[], prev='';
const p2=n=>String(n).padStart(2,'0'), f=S=>{{const h=Math.floor(S/3600),m=Math.floor(S%3600/60),s=S%60;return h>0?`${{h}}:${{p2(m)}}:${{p2(s)}}`:`${{m}}:${{p2(s)}}`}};
function setNum(txt){{ if(txt.length!==built.length){{bn.innerHTML='';tiles=[];[...txt].forEach(ch=>{{if(ch===':'){{const c=document.createElement('span');c.className='c';c.textContent=':';bn.appendChild(c);tiles.push(null)}}else{{const t=document.createElement('span');t.className='t';t.innerHTML='<span></span>';t.firstChild.textContent=ch;bn.appendChild(t);tiles.push(t)}}}});built=txt;return}}
 [...txt].forEach((ch,i)=>{{const t=tiles[i]; if(!t)return; const old=t.lastChild; if(old.textContent===ch)return; const n=document.createElement('span'); n.textContent=ch; t.appendChild(n);
  n.animate([{{transform:'translateY(100%)',opacity:0}},{{transform:'none',opacity:1}}],{{duration:450,easing:'cubic-bezier(.16,1,.3,1)'}}); old.animate([{{transform:'none',opacity:1}},{{transform:'translateY(-100%)',opacity:0}}],{{duration:450,easing:'cubic-bezier(.16,1,.3,1)'}}).onfinish=()=>old.remove();}});built=txt;}}
let soon=false;
function tick(){{ const w=wall(), rem=Math.ceil((TARGET-w)/1000);
 if(Q.get('slide'))show(+Q.get('slide')); else show(which(Math.floor(w/1000)));
 if(rem<=0){{ if(!soon){{soon=true;bl.textContent='Brzy začínáme';bn.innerHTML='<div class="dt"><i></i><i></i><i></i></div>';built='';tiles=[]}} }}
 else {{ soon=false; if(bl.textContent!=='Začínáme v 9:30')bl.textContent='Začínáme v 9:30'; setNum(f(rem)); }}
 if(!Q.get('freeze'))setTimeout(tick,200); }}
document.fonts.ready.then(tick);
</script></body></html>'''
open('/home/claude/screen/obs.html','w',encoding='utf-8').write(page); print(len(page),len(S))
