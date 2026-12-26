import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from autoupdate import AU_JS
import os;R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import html as H, json, sys
sys.path.insert(0,R+'/tools')
import oznameni_video as O
_,logo=O.site_assets()
INK='#111'; BG='#96284B'
def pl(t): return f'<span class="pl">{H.escape(t)}</span>'
def row(l,t): return f'<div class="r">{pl(l)}<span class="rt">{t}</span></div>'
plats="".join(f'<span class="plat">{O.picon(n,c,50,i)}{t}</span>' for i,(n,c,t) in enumerate([("spotify","#1DB954","Spotify"),("apple","#B06AF0","Apple Podcasts"),("youtube","#FF3344","YouTube")]))
qa=O.qr_svg("https://play.google.com/store/apps/details?id=net.bjbol.hear","#111"); qi=O.qr_svg("https://apps.apple.com/app/id6761297603","#111")
pj=json.load(open(R+'/media/podcast.json'))
prog=json.load(open(R+'/data/program.json')); akce=json.load(open(R+'/data/akce.json'))
import re
ZR=' style="position:relative;display:inline-block;width:fit-content"'
ZL='<i style="position:absolute;left:-.04em;right:-.04em;top:calc(50% + .042em);height:.045em;border-radius:1em;background:#8F244B;box-shadow:0 0 0 .026em #ebebe8"></i>'  # zrušený program: přeškrtnutý název + „Není“
def nt(x): return (f'<span style="font-size:60px;font-weight:500;letter-spacing:-.5px;margin-left:0;white-space:nowrap">{H.escape(x["note"])}</span>' if x.get("note") else "")  # popis vedle názvu (Kotva)
def zr(x): return any(re.match(r"(není|nejsou|nekoná se)\b", l, re.I) for l in x.get("lines") or [])
def progrows(rs): return "".join(f'<div class="pr"><div class="r">{pl(x["day"])}<span class="rt b"{ZR if zr(x) else ""}>{H.escape(x["title"])}{ZL if zr(x) else ""}</span>{nt(x)}</div>'+(f'<div class="ps">{H.escape(" · ".join(x["lines"]))}</div>' if x["lines"] else '')+'</div>' for x in rs)
def ic(d,sz=92): return f'<span class="ic"><svg viewBox="0 0 24 24" width="{sz*0.58:.0f}" height="{sz*0.58:.0f}" fill="none" stroke="#fff" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">{d}</svg></span>'
I=dict(
 live='<circle cx="12" cy="12" r="2.4" fill="#fff" stroke="none"/><path d="M8.2 8.2a5.4 5.4 0 0 0 0 7.6M15.8 8.2a5.4 5.4 0 0 1 0 7.6M5.4 5.4a9.3 9.3 0 0 0 0 13.2M18.6 5.4a9.3 9.3 0 0 1 0 13.2"/>',
 play='<circle cx="12" cy="12" r="8.5"/><path d="M10.2 8.8v6.4l5-3.2z" fill="#fff"/>',
 cal='<rect x="3.5" y="5" width="17" height="15.5" rx="3"/><path d="M3.5 10h17M8 3v4M16 3v4"/>',
 pin='<path d="M12 21s-6-5.6-6-10.2a6 6 0 0 1 12 0C18 15.4 12 21 12 21z"/><circle cx="12" cy="10.8" r="2.2"/>',
 bus='<rect x="4" y="3.5" width="16" height="13" rx="3"/><path d="M4 11h16M8 20v-3.5M16 20v-3.5"/>',
 head='<path d="M4 15v-3a8 8 0 0 1 16 0v3"/><rect x="3.5" y="14" width="4" height="6" rx="1.5"/><rect x="16.5" y="14" width="4" height="6" rx="1.5"/>',
 phone='<rect x="7" y="3" width="10" height="18" rx="2.5"/><path d="M11 18h2"/>',
 kids='<circle cx="9" cy="8" r="3.2"/><path d="M3 20c0-3.5 2.7-6 6-6s6 2.5 6 6"/><circle cx="17" cy="9" r="2.5"/><path d="M17 14c2.6.2 4.5 2.2 4.5 5"/>',
 cup='<path d="M5 9h11v5a5 5 0 0 1-5 5H10a5 5 0 0 1-5-5z"/><path d="M16 10h2a2.5 2.5 0 0 1 0 5h-2M8 3v3M12 3v3"/>')
def il(k,t): return f'<div class="il">{ic(I[k])}<span>{t}</span></div>'
S=[
 ('<div class="h1">Vítejte<br>na bohoslužbě</div><div class="k">Baptisté Olomouc · církev pro všechny generace</div>',9),
 ('<div class="h2">Sledujte nás každou neděli</div><div class="ils">'+il('live','Bohoslužbu vysíláme živě od 9:30 na&nbsp;YouTube a&nbsp;Facebooku.')+il('play','Záznamy najdete na kanálu <b>@BaptisteOlomoucCZ</b>.')+'</div>',9),
 (f'<div class="pc"><img id="pcov" src="media/podcast_cover.jpg"><div class="pcr"><div class="h2 pt">Kázání najdete i jako podcast</div><div class="et">{H.escape(pj["title"])}</div><div class="ew">{H.escape(pj["who"])}</div><div class="pctrl"><div class="play"><svg viewBox="0 0 24 24" width="40" height="40"><path fill="#fff" d="M6.5 4.5h4v15h-4zM13.5 4.5h4v15h-4z"/></svg></div><div class="tw"><div class="track"><div class="fill" id="pfill"></div><div class="knob" id="pknob"></div></div><div class="tl"><span id="pel">0:00</span><span>{pj["dur"]//60}:{pj["dur"]%60:02d}</span></div></div></div><div class="plats">{plats}</div></div></div>',16),
 ('<div class="h2">Rádi vás uvidíme i&nbsp;naživo</div><div class="ils">'+il('cal','Každou neděli v&nbsp;<b>9:30</b>')+il('pin','Lípa, tř. Svornosti 111/2a, Olomouc')+il('bus','Tramvaj 2 a 7 – Nádraží město · bus 16 – Svornosti')+'</div>',10),
 ('<div class="tr"><div class="trl"><div class="h2 sm">Live English interpretation<br>every Sunday</div><div class="ils">'+il('head','Borrow a headset at the venue')+il('phone','or use the <b>Tlumo</b> app on your phone')+'</div><div class="p cz">Bohoslužbu tlumočíme do angličtiny. Na místě si půjčte sluchátka, nebo poslouchejte v&nbsp;aplikaci Tlumo.</div></div><div class="qrs"><div class="qb"><div class="qq">'+qa+'</div><span>Android</span></div><div class="qb"><div class="qq">'+qi+'</div><span>iPhone</span></div></div></div>',16),
 ('<div class="h2">Místo pro všechny generace</div><div class="ils">'+il('kids','Během kázání máme program pro mladší i&nbsp;starší děti.')+il('cup','Po bohoslužbě vás zveme na drobné občerstvení.')+'</div>',9),
]
for pg in O.paginate(prog): S.append((progrows(pg),10))
S.append(("".join(f'<div class="r">{pl(d)}<span class="rt b">{H.escape(n)}</span></div>' for d,n in akce),9))
for p in json.load(open(R+'/data/posters.json')): S.append((f'<div class="po"><img src="media/{p}"></div>',8))  # plakáty vždy po jednom, celé
slides="".join(f'<div class="sl" data-d="{round(d*1.6)}">{h}</div>' for h,d in S)
page=f'''<!doctype html><html lang="cs"><head><meta charset="utf-8"><title>BJB – stream</title><link rel="stylesheet" href="fonts/fonts.css"><style>
@font-face{{font-family:MONT;font-weight:700;src:url(fonts/montserrat_700.woff2) format("woff2")}}
*{{box-sizing:border-box;margin:0;padding:0}}html,body{{background:#fff;overflow:hidden}}
#st{{position:absolute;width:1920px;height:1080px;background:#fff;color:{INK};font-family:DMS,sans-serif;transform-origin:0 0;-webkit-font-smoothing:antialiased}}
#lg{{position:absolute;left:740px;top:48px;width:440px;height:163px}}#lg svg{{width:100%;height:100%;display:block}}
#card{{position:absolute;left:160px;top:394px;width:1600px;height:636px;border-radius:44px;background:#ebebe8;overflow:hidden}}
.sl{{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:0 60px;opacity:0;visibility:hidden}}
.sl.on{{visibility:visible;opacity:1}} .sl.on>*,.sl.on .r,.sl.on .pr{{animation:rise .9s cubic-bezier(.16,1,.3,1) both}}
.sl.on>*:nth-child(2){{animation-delay:.12s}}.sl.on>*:nth-child(3){{animation-delay:.24s}}.sl.on>*:nth-child(4){{animation-delay:.36s}}
.sl.out{{visibility:visible;animation:fade .6s ease both}}
@keyframes rise{{from{{opacity:0;transform:translateY(46px)}}to{{opacity:1;transform:none}}}}@keyframes fade{{to{{opacity:0;transform:translateY(-22px)}}}}
.k{{font-size:46px;margin-bottom:34px;font-weight:600}}.k0{{;font-weight:600;margin-bottom:26px}}.h1{{font-size:156px;font-weight:800;letter-spacing:-3px;line-height:1.04}}
.h2{{font-size:104px;font-weight:800;letter-spacing:-2px;line-height:1.08;margin-bottom:40px}}.ils{{display:flex;flex-direction:column;gap:26px;align-items:flex-start;text-align:left}}.il{{display:flex;align-items:center;gap:30px;font-size:51px;font-weight:500;line-height:1.2}}.il b{{font-weight:800}}.ic{{width:92px;height:92px;border-radius:50%;background:{INK};display:flex;align-items:center;justify-content:center;flex:none}}.p{{font-size:50px;font-weight:500;line-height:1.25;margin-top:14px;max-width:1300px}}.p b{{font-weight:800}}.h2.sm{{font-size:76px;margin-bottom:26px}}.p.cz{{font-size:34px;margin-top:26px;opacity:.6;max-width:1200px}}
.r{{display:flex;align-items:center;gap:26px;margin:14px 0;justify-content:center}}.pl{{background:#8F244B;color:#fff;border-radius:999px;font-size:42px;font-weight:800;padding:6px 26px 8px;white-space:nowrap}}
.rt{{font-size:52px;font-weight:600}}.rt.b{{font-size:80px;font-weight:800;letter-spacing:-1.5px}}.pr{{margin:14px 0}}.ps{{font-size:44px;font-weight:500;margin-top:2px}}
.pc{{display:flex;align-items:center;gap:56px;text-align:left}}.pc img{{width:360px;height:360px;border-radius:30px}}.pc .h2{{font-size:88px}}.pc .p{{font-size:44px;max-width:1100px}}
.plats{{display:flex;gap:40px;margin:24px 0 10px;font-size:46px;font-weight:700}}.plat{{display:flex;align-items:center;gap:12px}}
.po{{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;padding:28px}}.po img{{max-width:100%;max-height:100%;width:auto;height:auto;object-fit:contain;border-radius:20px;display:block}}
#dots{{display:none!important;position:absolute;left:160px;top:892px;width:1600px;display:flex;justify-content:center;gap:12px}}#dots i{{width:12px;height:12px;border-radius:50%;background:{INK};opacity:.18;transition:opacity .4s}}#dots i.on{{opacity:.9}}
#bar{{position:absolute;left:160px;top:244px;width:1600px;height:112px;border-radius:44px;background:{BG};color:#fff;display:flex;align-items:center;justify-content:center;padding:0 70px}}#bl{{margin-right:44px}}#bn::before{{content:'';width:3px;height:68px;background:#ffffff55;margin-right:44px;flex:none}}
#bl{{font-size:50px;font-weight:500;opacity:.88}}#bn{{display:flex;align-items:center;height:112px}}
.t{{position:relative;display:inline-block;width:54px;height:112px;overflow:hidden;font-family:MONT,DMS,sans-serif;font-size:84px;font-weight:700;line-height:112px;text-align:center}}.t span{{position:absolute;left:0;right:0;top:0;line-height:112px}}
.c{{font-family:MONT,DMS,sans-serif;font-size:76px;font-weight:700;line-height:100px;margin:0 2px;padding-bottom:6px}}.c.dd{{font-size:56px;margin:0 22px 0 4px;opacity:.8}}
.dt{{display:flex;gap:16px}}.dt i{{width:18px;height:18px;border-radius:50%;background:#fff;animation:pu 1.2s infinite}}.dt i:nth-child(2){{animation-delay:.2s}}.dt i:nth-child(3){{animation-delay:.4s}}@keyframes pu{{0%,100%{{opacity:.25}}50%{{opacity:1}}}}
.h1+.k{{margin:34px 0 0}}.pc{{gap:60px}}.pcr{{text-align:left;max-width:1000px}}.pcr .pt{{font-size:34px;font-weight:600;letter-spacing:0;opacity:.6;margin-bottom:16px}}.et{{font-size:64px;font-weight:800;letter-spacing:-1.5px;line-height:1.08}}.ew{{font-size:34px;font-weight:500;margin-top:6px;opacity:.75}}
.pctrl{{display:flex;align-items:center;gap:26px;margin-top:26px}}.play{{width:84px;height:84px;border-radius:50%;background:{INK};display:flex;align-items:center;justify-content:center;flex:none}}.tw{{flex:1;padding-top:26px}}.track{{position:relative;height:9px;border-radius:5px;background:#d9d9d5}}.fill{{position:absolute;left:0;top:0;height:100%;background:{INK};border-radius:5px;width:30%}}.knob{{position:absolute;top:50%;left:30%;width:26px;height:26px;margin:-13px 0 0 -13px;border-radius:50%;background:{INK}}}.tl{{display:flex;justify-content:space-between;margin-top:10px;font-size:32px;font-weight:600;font-variant-numeric:tabular-nums}}
.pcr .plats{{margin:26px 0 0;font-size:40px;gap:34px}}
.tr{{display:flex;align-items:center;gap:60px;text-align:left}}.trl{{flex:none}}.trl .h2{{white-space:nowrap}}.trl .il{{font-size:46px}}.trl .p.cz{{max-width:960px}}.trl .h2{{margin-bottom:26px}}.trl .ils{{align-items:flex-start}}.qrs{{display:flex;gap:34px}}.qb{{display:flex;flex-direction:column;align-items:center;gap:12px;font-size:34px;font-weight:700}}.qq{{width:200px;height:200px;border-radius:22px;overflow:hidden;background:#fff;padding:0}}.qq svg{{width:100%;height:100%;display:block}}
body.tv .trl .il{{font-size:38px}}body.tv .trl .p.cz{{font-size:28px;max-width:860px}}body.tv .trl .h2{{font-size:62px}}body.tv .qrs{{gap:26px}}body.tv .qq{{width:180px;height:180px}}</style></head><body><div id="st"><div id="lg">{logo}</div><div id="card">{slides}</div><div id="dots"></div>
<div id="bar"><div id="bl"></div><div id="bn"></div></div></div>
<script>
const Q=new URLSearchParams(location.search), st=document.getElementById('st');
function fit(){{const s=Math.min(innerWidth/1920,innerHeight/1080);st.style.transform=`translate(${{(innerWidth-1920*s)/2}}px,${{(innerHeight-1080*s)/2}}px) scale(${{s}})`}}addEventListener('resize',fit);fit();
const fmt=new Intl.DateTimeFormat('sv-SE',{{timeZone:'Europe/Prague',year:'numeric',month:'2-digit',day:'2-digit',hour:'2-digit',minute:'2-digit',second:'2-digit',hour12:false}});
// cíl = nejbližší neděle 9:30 (v neděli dnešní; po 9:30 do půlnoci „Brzy začínáme“, od pondělí odpočet do další neděle)
function target(w){{const d=new Date(w);return Date.UTC(d.getUTCFullYear(),d.getUTCMonth(),d.getUTCDate()+(7-d.getUTCDay())%7,9,30)}}
const off=Q.get('now')?Date.parse(Q.get('now')+'Z')-(Date.parse(fmt.format(Date.now()).replace(' ','T')+'Z')):0;
const wall=()=>Date.parse(fmt.format(Date.now()).replace(' ','T')+'Z')+off;
// slides
const SL=[...document.querySelectorAll('.sl')], D=SL.map(s=>+s.dataset.d), LOOP=D.reduce((a,b)=>a+b,0);
const dots=document.getElementById('dots'); SL.forEach(()=>dots.appendChild(document.createElement('i')));

function fitAll(){{SL.forEach(s=>{{s.style.transform='none';if(s.querySelector('.po'))return;const r=[...s.children].map(e=>e.getBoundingClientRect()).filter(b=>b.height>0);if(!r.length)return;const hh=Math.max(...r.map(b=>b.bottom))-Math.min(...r.map(b=>b.top));const k=st.getBoundingClientRect().width/1920;const av=636-2*56;const h0=hh/k;if(h0>av){{s.style.transformOrigin='50% 50%';s.style.transform='scale('+(av/h0).toFixed(4)+')'}}}})}}
const EPS={pj["dur"]};let shown=Date.now();const pfill=document.getElementById('pfill'),pknob=document.getElementById('pknob'),pel=document.getElementById('pel');
function pl(){{const el=EPS*0.3+(Date.now()-shown)/1000, f=Math.min(1,el/EPS);if(pfill){{pfill.style.width=(f*100)+'%';pknob.style.left=(f*100)+'%';const z=Math.floor(el);pel.textContent=Math.floor(z/60)+':'+String(z%60).padStart(2,'0')}}requestAnimationFrame(pl)}}
let cur=-1;
function which(t){{let a=((t%LOOP)+LOOP)%LOOP;for(let i=0;i<D.length;i++){{if(a<D[i])return i;a-=D[i]}}return 0}}
function show(i){{ if(i===cur)return; SL.forEach((s,k)=>{{ if(k===cur){{s.classList.remove('on');s.classList.add('out');setTimeout(()=>s.classList.remove('out'),650)}} else if(k!==i) s.classList.remove('on'); }});
 const s=SL[i]; s.classList.remove('out'); void s.offsetWidth; s.classList.add('on'); cur=i; if(i===2)shown=Date.now(); [...dots.children].forEach((d,k)=>d.classList.toggle('on',k===i));}}
// countdown
const bl=document.getElementById('bl'), bn=document.getElementById('bn'); let built='', tiles=[], prev='';
const p2=n=>String(n).padStart(2,'0'), f=S=>{{const dd=Math.floor(S/86400),h=Math.floor(S%86400/3600),m=Math.floor(S%3600/60),s=S%60;return dd>0?`${{dd}}d${{p2(h)}}:${{p2(m)}}:${{p2(s)}}`:h>0?`${{h}}:${{p2(m)}}:${{p2(s)}}`:`${{m}}:${{p2(s)}}`}};
function setNum(txt){{ if(txt.length!==built.length){{bn.innerHTML='';tiles=[];[...txt].forEach(ch=>{{if(ch===':'||ch==='d'){{const c=document.createElement('span');c.className=ch==='d'?'c dd':'c';c.textContent=ch;bn.appendChild(c);tiles.push(null)}}else{{const t=document.createElement('span');t.className='t';t.innerHTML='<span></span>';t.firstChild.textContent=ch;bn.appendChild(t);tiles.push(t)}}}});built=txt;return}}
 [...txt].forEach((ch,i)=>{{const t=tiles[i]; if(!t)return; const old=t.lastChild; if(old.textContent===ch)return; const n=document.createElement('span'); n.textContent=ch; t.appendChild(n);
  n.animate([{{transform:'translateY(100%)',opacity:0}},{{transform:'none',opacity:1}}],{{duration:450,easing:'cubic-bezier(.16,1,.3,1)'}}); old.animate([{{transform:'none',opacity:1}},{{transform:'translateY(-100%)',opacity:0}}],{{duration:450,easing:'cubic-bezier(.16,1,.3,1)'}}).onfinish=()=>old.remove();}});built=txt;}}
let soon=false;
function tick(){{ const w=wall(), rem=Math.ceil((target(w)-w)/1000);
 if(Q.get('slide'))show(+Q.get('slide')); else show(which(Math.floor(w/1000)));
 if(rem<=0){{ if(!soon){{soon=true;bl.textContent='Brzy začínáme';bn.innerHTML='<div class="dt"><i></i><i></i><i></i></div>';built='';tiles=[]}} }}
 else {{ soon=false; const lb=rem>=86400?'Začínáme v neděli v 9:30':'Začínáme v 9:30'; if(bl.textContent!==lb)bl.textContent=lb; setNum(f(rem)); }}
 if(!Q.get('freeze'))setTimeout(tick,200); }}
document.fonts.ready.then(()=>{{if(Q.get('tv')){{document.body.classList.add('tv');}}setTimeout(fitAll,100);pl();tick()}});
</script>'''+AU_JS+'''</body></html>'''
open(R+'/obs.html','w',encoding='utf-8').write(page); print(len(page),len(S))
