import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from autoupdate import AU_JS
import os;R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import re,json,html as H,sys,asyncio
sys.path.insert(0,R+'/tools')
import oznameni_video as O
h=open(R+'/obs.html',encoding='utf-8').read()
logo=re.search(r'<div id="lg">(.*?)</div><div id="card">',h,re.S).group(1)
prog=json.load(open(R+'/data/program.json'));akce=json.load(open(R+'/data/akce.json'))
pj=json.load(open(R+'/media/podcast.json'))
ICP=json.load(open(R+'/tools/icons.json'))
lg=lambda k,c,w=64:f'<svg viewBox="0 0 24 24" width="{w}" height="{w}" style="display:block;flex:none"><path fill="{c}" d="{ICP[k]}"/></svg>'
plats="".join(f'<span class="plat">{lg(k,c,56)}{t}</span>' for k,c,t in [("sp","#1ED760","Spotify"),("ap","#9933CC","Apple Podcasts"),("yt","#FF0000","YouTube")])
qa=O.qr_svg("https://play.google.com/store/apps/details?id=net.bjbol.hear","#111");qi=O.qr_svg("https://apps.apple.com/app/id6761297603","#111")
qe=O.qr_svg(O.EZPRAVODAJ,"#111")
pill=lambda t:f'<span class="pl">{H.escape(t)}</span>'
import re
ZR=' style="position:relative;display:inline-block;width:fit-content"'
ZL='<i style="position:absolute;left:-.04em;right:-.04em;top:calc(50% + .042em);height:.045em;border-radius:1em;background:#8F244B;box-shadow:0 0 0 .026em #ebebeb"></i>'  # zrušený program: přeškrtnutý název + „Není“
def nt(x): return (f'<span style="font-size:.95em;font-weight:500;letter-spacing:0;margin-left:.45em;white-space:nowrap">{H.escape(x["note"])}</span>' if x.get("note") else "")  # popis vedle názvu (Kotva)
def zr(x): return any(re.match(r"(není|nejsou|nekoná se)\b", l, re.I) for l in x.get("lines") or [])
def prow(x):
    sub=" · ".join(x["lines"]) if x.get("lines") else ""
    return f'<div class="rw">{pill(x["day"])}<div><b{ZR if zr(x) else ""}>{H.escape(x["title"])}{ZL if zr(x) else ""}</b>{nt(x)}'+(f'<div class="sub">{H.escape(sub)}</div>' if sub else '')+'</div></div>'

CSS='''@font-face{font-family:MONT;font-weight:700;src:url(fonts/montserrat_700.woff2)}
*{box-sizing:border-box;margin:0;padding:0}body{width:1920px;height:1080px;background:#fff;color:#111;font-family:DMS,sans-serif;position:relative;overflow:hidden;-webkit-font-smoothing:antialiased}
.a{position:absolute}.lg svg{width:100%;height:auto;display:block}
.clock{right:90px;top:62px;text-align:right}.clock .t{font-family:MONT;font-size:112px;line-height:1}.clock .d{font-size:34px;font-weight:600;opacity:.7;margin-top:6px}
.hd{left:0;right:0;text-align:center;font-weight:800;letter-spacing:-4px}
.pillbar{background:#96284B;color:#fff;border-radius:999px;display:flex;align-items:center;justify-content:space-between;padding:0 54px;height:104px;left:510px;width:900px;top:412px}.pillbar .l{font-size:40px}.pillbar .n{font-family:MONT;font-size:76px}
.card{left:90px;width:1740px;background:#ebebe8;border-radius:56px;display:flex;align-items:center;justify-content:center;padding:40px 70px;gap:60px}
.pl{background:#8F244B;color:#fff;border-radius:999px;font-weight:800;padding:2px 28px 6px;font-size:40px;white-space:nowrap}
.rw{display:flex;align-items:center;gap:30px;font-size:60px}.rw b{font-weight:800}
.rows{display:flex;flex-direction:column;gap:38px;align-items:flex-start}
.plat{display:inline-flex;align-items:center;gap:14px;font-weight:700;font-size:40px}
.pcv{width:380px;height:380px;border-radius:34px}.pcr h2{font-size:72px;letter-spacing:-2px;line-height:1.05}.et{font-size:52px;font-weight:800;margin-top:14px;letter-spacing:-1px}.ew{font-size:34px;opacity:.75;margin-top:4px}
.ctl{display:flex;align-items:center;gap:24px;margin:26px 0 22px}.pl2{width:84px;height:84px;border-radius:50%;background:#111;display:flex;align-items:center;justify-content:center}.trk{flex:1;height:9px;background:#d9d9d5;border-radius:5px;position:relative}.trk i{position:absolute;left:0;top:0;height:100%;width:30%;background:#111;border-radius:5px}
.pls{display:flex;gap:40px}
.ic{width:92px;height:92px;border-radius:50%;background:#111;display:flex;align-items:center;justify-content:center;flex:none}
.il{display:flex;align-items:center;gap:26px;font-size:52px;font-weight:500}
.fl{display:flex;gap:24px;height:100%}.fl img{height:100%;border-radius:22px}
.qb{display:flex;flex-direction:column;align-items:center;gap:10px;font-size:34px;font-weight:700}.qq{width:230px;height:230px;border-radius:24px;overflow:hidden;background:#fff}.qq svg{width:100%;height:100%;display:block}
'''

CSS+='''
.clock{right:90px;top:66px;text-align:right}.clock .t{font-family:MONT;font-size:104px;line-height:1}.clock .d{font-size:34px;font-weight:600;opacity:.6;margin-top:8px}
.cdb{left:1262px;top:60px;width:340px;height:150px;background:#111;color:#fff;border-radius:40px;padding:0 40px;display:flex;flex-direction:column;justify-content:center}.cdb .l{font-size:30px;font-weight:500;opacity:.9}.cdb .n{font-family:MONT;font-size:84px;line-height:1.05}
.rb{left:90px;top:240px;width:1740px;height:112px;background:#96284B;color:#fff;border-radius:44px;display:flex;align-items:center;justify-content:center;font-size:54px;font-weight:700;letter-spacing:-1px;gap:22px}.rb .en{font-weight:500;opacity:.85;font-size:44px;letter-spacing:-.5px}
.g16{left:90px;top:382px;width:1120px;height:630px;background:#ebebeb;border-radius:44px;overflow:hidden}
.side{left:1240px;top:382px;width:590px;height:630px;background:#ebebeb;border-radius:44px;padding:44px 48px;display:flex;flex-direction:column;justify-content:space-between}
.side .t{font-size:40px;font-weight:800;letter-spacing:-1.5px;line-height:1.08}
.side .il{font-size:29px;gap:16px;white-space:nowrap}.side .ic{width:54px;height:54px}.side .ic svg{width:30px;height:30px}
.qrs{display:flex;gap:28px;justify-content:center}.qrs .qb{font-size:28px}.qrs .qq{width:200px;height:200px}
.gt{font-size:46px;font-weight:800;letter-spacing:-1.5px;line-height:1.06;margin-bottom:34px}
.gc{position:absolute;left:64px;right:64px;top:0;bottom:52px;display:flex;align-items:center;gap:48px}
.gc .pcv{width:310px;height:310px;border-radius:32px;flex:none}.gc .et{font-size:38px;margin:0;line-height:1.12;text-wrap:balance}.gc .ew{font-size:28px}.gc .pl2{width:68px;height:68px}.gc .plat{font-size:23px;white-space:nowrap;gap:10px}.gc .plat svg{width:36px;height:36px}.gc .pls{gap:18px}.gc .pcr{min-width:0}
.gc .sub{font-size:34px;font-weight:500;opacity:.7;margin-top:2px}.gc .rw{font-size:54px}.gc .rows{gap:36px}.gc .pl{font-size:36px;min-width:200px;text-align:center}
.dots{position:absolute;left:56px;bottom:30px;display:flex;gap:8px}.dots i{width:40px;height:5px;border-radius:3px;background:#d3d3d0}.dots i.on{background:#111}
.strm{background:#000;position:absolute;inset:0;display:flex;align-items:center;justify-content:center;flex-direction:column;gap:20px;color:#fff;font-size:34px;opacity:1}
'''
def ic(d): return f'<span class="ic"><svg viewBox="0 0 24 24" width="54" height="54" fill="none" stroke="#fff" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">{d}</svg></span>'
PH='<rect x="7" y="3" width="10" height="18" rx="2.5"/><path d="M11 18h2"/>';HEAD='<path d="M4 15v-3a8 8 0 0 1 16 0v3"/><rect x="3.5" y="14" width="4" height="6" rx="1.5"/><rect x="16.5" y="14" width="4" height="6" rx="1.5"/>'
MAIL='<rect x="3.5" y="5.5" width="17" height="13" rx="2.5"/><path d="M4 7.5l8 6 8-6"/>'
def dots(n,i): return ''

VAR='A'
LW={'A':(780,800),'B':(560,800)}
def cdhtml(cd):
    o=_cd(cd)
    L,W=LW[VAR]
    return o.replace('left:780px','left:%dpx'%L).replace('width:800px','width:%dpx'%W)
def _cd(cd):
    if not cd: return ''
    if VAR in 'AB':
        if cd=='START': return '<div class="a" style="left:780px;top:60px;width:800px;height:150px;background:#111;border-radius:44px;display:flex;align-items:center;justify-content:center;color:#fff;font-size:60px;font-weight:800;letter-spacing:-1.5px">Bohoslužba začíná</div>'
        return f'<div class="a" style="left:780px;top:60px;width:800px;height:150px;background:#111;border-radius:44px;display:flex;align-items:center;padding:0 60px;color:#fff"><span style="font-size:40px;font-weight:500;flex:1;white-space:nowrap">Začínáme v 9:30</span><span style="width:3px;height:76px;flex:none;background:#ffffff55;margin:0 40px"></span><span style="flex:none;font-family:MONT;font-size:98px;line-height:1;width:280px;text-align:right">{cd}</span></div>'
    if cd=='START': return '<div class="a" style="left:780px;top:60px;width:800px;height:150px;background:#111;border-radius:44px;display:flex;align-items:center;justify-content:center;color:#fff;font-size:60px;font-weight:800;letter-spacing:-1.5px">Bohoslužba začíná</div>'
    return f'<div class="a" style="left:780px;top:60px;width:800px;height:150px;background:#111;border-radius:44px;display:flex;align-items:center;color:#fff;padding:0 0 0 64px"><span style="font-size:36px;font-weight:500;line-height:1.15;flex:none;width:230px">Začínáme<br><b style="font-weight:800;font-size:46px">v 9:30</b></span><span style="width:2px;height:70px;background:#ffffff40;margin:0 54px 0 20px"></span><span style="font-family:MONT;font-size:98px;line-height:1">{cd}</span></div>'

def _unused(cd,clock,bar,left):
    c=cdhtml(cd)
    side=f'<div class="a side"><div class="t">Live English interpretation every Sunday</div><div style="display:flex;flex-direction:column;gap:14px"><div class="il">{ic(HEAD)}Borrow a headset at the venue</div><div class="il">{ic(PH)}<span>or use the <b style="font-weight:800">Tlumo</b> app</span></div></div><div class="qrs"><div class="qb"><div class="qq">{qa}</div>Android</div><div class="qb"><div class="qq">{qi}</div>iPhone</div></div></div>'
    return f'<!doctype html><meta charset=utf-8><link rel=stylesheet href=fonts/fonts.css><style>{CSS}</style><body><div class="a lg" style="left:90px;top:60px;width:410px">{logo}</div>{c}<div class="a clock"><div class="t">{clock}</div><div class="d">Neděle 6. 12.</div></div><div class="a rb">{bar}</div><div class="a g16">{left}</div>{side}'
VB='Vítejte na bohoslužbě<span class="en">·&nbsp; Welcome to the service</span>';PB='Přejeme vám požehnanou neděli<span class="en">·&nbsp; We wish you a blessed Sunday</span>'
PODC=f'<div class="gc"><img class="pcv" src="media/podcast_cover.jpg"><div class="pcr"><div class="gt" style="font-size:32px;font-weight:600;opacity:.6;margin-bottom:12px">Kázání najdete i jako podcast</div><div class="et">{H.escape(pj["title"])}</div><div class="ew">{H.escape(pj["who"])}</div><div class="ctl" style="margin:22px 0 20px"><div class="pl2"><svg viewBox="0 0 24 24" width="30" height="30"><path fill="#fff" d="M6.5 4.5h4v15h-4zM13.5 4.5h4v15h-4z"/></svg></div><div class="trk"><i></i></div></div><div class="pls">{plats}</div></div></div>{dots(7,0)}'
PROG=f'<div class="gc"><div class="grp"><div class="gt">Program na tento týden</div><div class="rows">'+"".join(prow(x) for x in prog[:3])+f'</div></div></div>{dots(7,4)}'
AKCE=f'<div class="gc"><div class="grp"><div class="gt">Co nás čeká</div><div class="rows">'+"".join(f'<div class="rw">{pill(d)}<b>{H.escape(n)}</b></div>' for d,n in akce)+f'</div></div></div>{dots(5,1)}'
EZP=f'<div class="gc" style="justify-content:space-between"><div class="grp"><div class="gt">eZpravodaj BJB</div><div style="display:flex;flex-direction:column;gap:22px"><div class="il" style="font-size:38px;white-space:nowrap">{ic(MAIL)}Zprávy z celé BJB e-mailem</div><div class="il" style="font-size:38px;white-space:nowrap">{ic(PH)}Naskenujte QR kód</div></div></div><div class="qb"><div class="qq" style="width:300px;height:300px">{qe}</div></div></div>{dots(5,4)}'
STR='<div class="strm"><svg viewBox="0 0 24 24" width="120" height="120"><circle cx="12" cy="12" r="10" fill="none" stroke="#fff" stroke-width="1.3"/><path d="M10 8l6 4-6 4z" fill="#fff"/></svg>Živé vysílání bohoslužby (YouTube)</div>'

CDB='<div class="a" id="cd" style="left:1030px;top:60px;width:800px;height:150px;background:#111;border-radius:44px;display:none;align-items:center;color:#fff"><div id="cdn" style="display:flex;align-items:center;padding:0 60px;width:100%"><span id="cdl" style="font-size:40px;font-weight:500;flex:1;white-space:nowrap;line-height:1.15">Začínáme v 9:30</span><span style="width:3px;height:76px;flex:none;background:#ffffff55;margin:0 36px"></span><span id="cdt" style="flex:none;font-family:MONT;font-size:98px;line-height:1;text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap">00:00</span></div><div id="cds" style="display:none;width:100%;text-align:center;font-size:60px;font-weight:800;letter-spacing:-1.5px">Bohoslužba začíná</div></div>'
CLK='<div class="a clock" id="clk"><div class="t" id="ct">9:00</div><div class="d" id="cdd"></div></div>'
poster=lambda f:f'<div style="position:absolute;inset:0;display:flex;align-items:center;justify-content:center;padding:32px"><img src="media/{f}" style="max-width:100%;max-height:100%;width:auto;height:auto;object-fit:contain;border-radius:24px;display:block"></div>'  # plakát vždy celý
SL=[(PODC,14),(PROG,12),
 ('<div class="gc"><div class="grp"><div class="gt">Program na tento týden</div><div class="rows">'+"".join(prow(x) for x in prog[3:6])+'</div></div></div>',12),
 (AKCE,12),*[(poster(p),8) for p in json.load(open(R+'/data/posters.json'))],(EZP,12)]
if len(prog)<=3: SL.pop(2)
SLH="".join(f'<div class="sl" data-d="{d}">{h_}</div>' for h_,d in SL)
CH='UCaViZXLY5VTA3xeay6YnPwA'
side=f'<div class="a side"><div class="t">Live English interpretation every Sunday</div><div style="display:flex;flex-direction:column;gap:14px"><div class="il">{ic(HEAD)}Borrow a headset at the venue</div><div class="il">{ic(PH)}<span>or use the <b style="font-weight:800">Tlumo</b> app</span></div></div><div class="qrs"><div class="qb"><div class="qq">{qa}</div>Android</div><div class="qb"><div class="qq">{qi}</div>iPhone</div></div></div>'
JS=r"""
const CH='%s',Q=new URLSearchParams(location.search);
const fmt=new Intl.DateTimeFormat('sv-SE',{timeZone:'Europe/Prague',year:'numeric',month:'2-digit',day:'2-digit',hour:'2-digit',minute:'2-digit',second:'2-digit',hour12:false});
const P=s=>Date.parse(s.replace(' ','T')+'Z');
const D=Q.get('demo');let off=Q.get('now')?Date.parse(Q.get('now')+'Z')-P(fmt.format(Date.now())):0;
if(D){off=Date.parse('2026-12-06T09:25:00Z')-P(fmt.format(Date.now()).slice(0,10)+' '+D+':00')}
const wall=()=>new Date(P(fmt.format(Date.now()))+off);
const DN=['Neděle','Pondělí','Úterý','Středa','Čtvrtek','Pátek','Sobota'];
const VB='Vítejte na bohoslužbě<span class="en">·&nbsp; Welcome to the service</span>',PB='Přejeme vám požehnanou neděli<span class="en">·&nbsp; We wish you a blessed Sunday</span>';
function fit(){const k=Math.min(innerWidth/1920,innerHeight/1080);const s=document.getElementById('st');s.style.transform=`translate(-50%%,-50%%) scale(${k})`}
addEventListener('resize',fit);fit();
const sl=[...document.querySelectorAll('.sl')],tot=sl.reduce((a,e)=>a+ +e.dataset.d,0);
const $=id=>document.getElementById(id);
let ytOn=false,cur=-1,barS='';
function tick(){
 const w=wall(),sun=w.getUTCDay()===0,sec=w.getUTCHours()*3600+w.getUTCMinutes()*60+w.getUTCSeconds(),m=sec/60;
 $('ct').textContent=w.getUTCHours()+':'+String(w.getUTCMinutes()).padStart(2,'0');
 $('cdd').textContent=DN[w.getUTCDay()]+' '+w.getUTCDate()+'. '+(w.getUTCMonth()+1)+'.';
 const cdTime=!(sun&&m>=570), cdStart=sun&&m>=570&&m<580, showCd=cdTime||cdStart;  // odpočet od pondělí do neděle 9:30
 $('cd').style.display=showCd?'flex':'none';$('clk').style.display=showCd?'none':'block';
 $('cdn').style.display=cdTime?'flex':'none';$('cds').style.display=cdStart?'block':'none';
 if(cdTime){const r=((7-w.getUTCDay())%%7)*86400+570*60-sec,dd=Math.floor(r/86400),hh=Math.floor(r%%86400/3600),mm=Math.floor(r%%3600/60),ss=r%%60,p=n=>String(n).padStart(2,'0');
  $('cdl').innerHTML=dd>0?'Začínáme<br>v neděli v 9:30':hh>0?'Začínáme<br>v 9:30':'Začínáme v 9:30';
  $('cdt').innerHTML=dd>0?`${dd}<span style="font-size:.6em;margin:0 .25em 0 .05em;opacity:.8">d</span>${p(hh)}:${p(mm)}`:hh>0?`${hh}:${p(mm)}:${p(ss)}`:`${p(mm)}:${p(ss)}`;
  $('cdt').style.fontSize=dd>0?'84px':hh>0?'80px':'98px'}
 const welcome=sun&&m>=540&&m<630,b=welcome?VB:PB;if(b!==barS){$('bar').innerHTML=b;barS=b}
 const mode=Q.get('mode'),live=mode?mode==='live':(sun&&m>=575&&m<630),want=mode?mode==='live':(sun&&m>=560&&m<630);
 if(want&&!ytOn){$('yt').src=`https://www.youtube.com/embed/live_stream?channel=${CH}&autoplay=1&mute=1&controls=0&rel=0&playsinline=1`;ytOn=true}
 if(!want&&ytOn){$('yt').src='about:blank';ytOn=false}
 $('sw').style.opacity=live?1:0;
 let i=0;if(Q.get('slide'))i=+Q.get('slide');else{let t=Math.floor(Date.now()/1000)%%tot;for(i=0;i<sl.length;i++){t-=+sl[i].dataset.d;if(t<0)break}}
 if(i!==cur){const o=sl[cur];if(o){o.classList.remove('on');o.classList.add('out');setTimeout(()=>o.classList.remove('out'),800)}sl[i].classList.remove('out');sl[i].classList.add('on');cur=i}
 if(!Q.get('freeze'))setTimeout(tick,500)}
tick();

"""%CH
out=f"""<!doctype html><html lang="cs"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>BJB – TV</title><link rel="stylesheet" href="fonts/fonts.css"><style>
html,body{{width:100%;height:100%;background:#fff;overflow:hidden}}
#st{{position:absolute;left:50%;top:50%;width:1920px;height:1080px;transform-origin:center;transform:translate(-50%,-50%)}}
{CSS.replace("body{width:1920px;height:1080px;background:#fff;","body{").replace("position:relative;overflow:hidden;-webkit-font-smoothing","-webkit-font-smoothing")}
#st{{font-family:DMS,sans-serif;color:#111}}
.gc .rw{{font-size:50px}}.gc .rows{{gap:26px}}.gc .sub{{font-size:30px;line-height:1.2}}.gc .gt{{margin-bottom:26px}}
.sl{{position:absolute;inset:0;opacity:0;transform:translateY(100%)}}.sl.on{{opacity:1;transform:none;transition:transform .6s cubic-bezier(.16,1,.3,1),opacity .6s}}.sl.out{{opacity:0;transform:translateY(-100%);transition:transform .6s cubic-bezier(.16,1,.3,1),opacity .6s}}
#sw{{position:absolute;inset:0;background:#000;opacity:0;transition:opacity .9s ease;pointer-events:none}}#yt{{width:100%;height:100%;border:0}}
</style></head><body><div id="st"><div class="a lg" style="left:90px;top:60px;width:410px">{logo}</div>{CDB}{CLK}<div class="a rb" id="bar"></div><div class="a g16">{SLH}<div id="sw"><iframe id="yt" allow="autoplay; encrypted-media"></iframe></div></div>{side}</div><script>{JS}</script>{AU_JS}</body></html>"""
open(R+'/index.html','w',encoding='utf-8').write(out)
print(len(out))
