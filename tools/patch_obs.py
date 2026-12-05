#!/usr/bin/env python3
"""Upraví index.html obrazovky BJB Olomouc (OBS = vlastní vycentrovaný vzhled, hezký odpočet MM:SS, Brzy začínáme,
podcast s aktuálním dílem + přehrávačem, letáčky; TV: stream od 9:35, předběžné načtení od 9:20).
Použití: python3 tools/podcast_update.py && python3 tools/patch_obs.py   (z kořene repozitáře, na čerstvém index.html)."""
import glob, json, math, os, pathlib, re, sys, time

ROOT = pathlib.Path(__file__).resolve().parent.parent
MARK = "/*obs-v2*/"
s = (ROOT / "index.html").read_text(encoding="utf-8")
if MARK in s:
    sys.exit("index.html už je upravený (obs-v2). Nejdřív obnov původní verzi.")
pc = json.loads((ROOT / "media/podcast.json").read_text(encoding="utf-8"))

# ---------- prvky převzaté z původní stránky ----------
i_obs = s.index('<div class="mode" data-screen="obs"')
i_scr = s.index("<script")
old_obs = s[i_obs:i_scr]
LOGO = re.search(r'<div class="lg">(<svg.*?</svg>)</div>', s, re.S).group(1)
HP = re.search(r'<div class="hp">(<svg.*?</svg>)</div>', s, re.S).group(1)
QRT = re.findall(r'<div class="qrt">.*?<div class="qrs">[^<]*</div></div>', s, re.S)
ICS = re.findall(r'<div class="ic">(<svg.*?</svg>)</div>', old_obs, re.S)
PILLS = re.findall(r'<span class="pl" style="font-size:42px">.*?</span>', old_obs, re.S)
LIVEIC = re.search(r'<div class="lc">(<svg.*?</svg>)</div>', old_obs, re.S).group(1)
assert len(QRT) == 2 and len(ICS) == 5 and len(PILLS) == 3, (len(QRT), len(ICS), len(PILLS))

# letáčky = obrázky v media/ kromě obalu podcastu
ALLM = ["media/" + os.path.basename(p) for p in sorted(glob.glob(str(ROOT / "media/*"))) if p.lower().endswith((".jpg", ".jpeg", ".png")) and "podcast" not in os.path.basename(p)]
TVREF = [m for m in re.findall(r'src="(media/[^"]+_0\.jpg)"', s) if m in ALLM]   # letáčky už v TV smyčce (v pořadí)
EXTRA = [m for m in ALLM if m not in TVREF]                                   # nové letáčky (např. z e-mailu)
FLY = TVREF + EXTRA


def mmss(n):
    return f"{n // 60}:{n % 60:02d}"


# ---------- stavební kameny ----------
def ring_svg():
    c, R = 380, 330
    ticks = ""
    for i in range(60):
        a = math.radians(i * 6)
        r1, r2 = 352, (374 if i % 5 == 0 else 365)
        ticks += (f'<line class="tk" x1="{c + r1 * math.sin(a):.1f}" y1="{c - r1 * math.cos(a):.1f}" x2="{c + r2 * math.sin(a):.1f}" '
                  f'y2="{c - r2 * math.cos(a):.1f}" stroke="#d9d9d5" stroke-width="{3 if i % 5 == 0 else 2}" stroke-linecap="round"/>')
    C = 2 * math.pi * R
    return (f'<svg viewBox="0 0 760 760" style="position:absolute;inset:0;width:700px;height:700px;overflow:visible">'
            f'<circle class="ob-halo" cx="{c}" cy="{c}" r="{R + 22}" fill="none" stroke="#111" stroke-opacity=".07" stroke-width="2"/>{ticks}'
            f'<circle cx="{c}" cy="{c}" r="{R}" fill="none" stroke="#ebebe8" stroke-width="12"/>'
            f'<circle class="ob-ring" cx="{c}" cy="{c}" r="{R}" fill="none" stroke="#111" stroke-width="12" stroke-linecap="round" '
            f'stroke-dasharray="{C:.2f} {C:.2f}" stroke-dashoffset="{C:.2f}" transform="rotate(-90 {c} {c})"/>'
            f'<circle class="ob-dot" cx="{c}" cy="{c - R}" r="15" fill="#fff" stroke="#111" stroke-width="6"/></svg>')


BG = ('<div class="ob-bg"><div class="blob" data-p="0" style="width:900px;height:900px;left:-220px;top:-260px;background:#ecece7"></div>'
      '<div class="blob" data-p="1" style="width:1000px;height:1000px;right:-320px;bottom:-420px;background:#e6e6e0"></div>'
      '<div class="blob" data-p="2" style="width:720px;height:720px;left:880px;top:-320px;background:#f3efe8"></div></div>')
LOGOB = f'<div class="ob-logo">{LOGO}</div>'
CHIP = ('<div class="ob-chipw e" data-o="9" data-d="0" data-a="up"><span class="ob-chip"><i class="dot"></i>'
        '<span class="ob-chip-t">Začínáme za 18:42</span></span></div>')


def scene(dur, inner, chip=True):
    return f'<div class="scene" data-dur="{dur}"><div class="ob-c">{inner}</div>{CHIP if chip else ""}</div>'


def kick(txt, o=0):
    return f'<div class="e kick" data-o="{o}" data-d="0" data-a="up">{txt}</div>'


def rise(txt, o, fs, mute=False, mt=0):
    return (f'<div class="m h1{" mute" if mute else ""}" data-o="{o}" data-d="0" data-a="rise" style="font-size:{fs}px;margin-top:{mt}px">'
            f'<span class="mi" style="white-space:nowrap">{txt}</span></div>')


def body(txt, o, fs=44, mt=20, mute=True):
    return f'<div class="e body{" mute" if mute else ""}" data-o="{o}" data-d="0" data-a="up" style="font-size:{fs}px;margin-top:{mt}px">{txt}</div>'


def card(icon, txt, o, w):
    return (f'<div class="e" data-o="{o}" data-d="0" data-a="up"><div class="ob-card" style="width:{w}px;height:300px">'
            f'<div class="ic">{icon}</div><div style="font-size:38px;font-weight:600;line-height:1.25">{txt}</div></div></div>')


HERO = scene(16, f'''
  <div class="e kick ob-kick" data-o="0" data-d="0" data-a="up">Bohoslužba začíná za</div>
  <div class="e" data-o="1" data-d="0" data-a="pop" style="position:relative;width:700px;height:700px;margin-top:22px">{ring_svg()}
    <div class="ob-dg"><div class="ob-digits">18:42</div><div class="ob-sub">Service starts in</div></div></div>
  {body("Živě na YouTube a Facebooku · baptisteolomouc.cz", 3, 34, 18)}''', chip=False)

PLAYER = ('<div class="row" style="gap:26px;width:100%"><div class="pbtn"><svg viewBox="0 0 24 24" width="28" height="28" fill="#fff">'
          '<path d="M6.5 4.5h4v15h-4zM13.5 4.5h4v15h-4z"/></svg></div><div class="pbar"><div class="pbf pc-bar"></div></div>'
          f'<div class="ptime"><span class="pc-el">0:00</span> / <span class="pc-dur">{mmss(pc["dur"])}</span></div></div>')

PODCAST = scene(13, f'''
  {kick("Poslední kázání · podcast")}
  <div class="e" data-o="1" data-d="0" data-a="pop" style="margin-top:26px"><img class="pc-cover" src="{pc["cover"]}" style="width:280px;height:280px;border-radius:30px;box-shadow:0 26px 70px rgba(0,0,0,.14);display:block"></div>
  <div class="m h2" data-o="2" data-d="0" data-a="rise" style="margin-top:34px;font-size:80px"><span class="mi pc-title fit" data-max="1560" style="white-space:nowrap">{pc["title"]}</span></div>
  <div class="e body mute pc-who" data-o="3" data-d="0" data-a="up" style="font-size:40px;margin-top:14px">{pc["who"]}</div>
  <div class="e" data-o="4" data-d="0" data-a="up" style="margin-top:30px;width:960px">{PLAYER}</div>
  <div class="e" data-o="5" data-d="0" data-a="up" style="margin-top:28px"><div class="row" style="gap:46px">{"".join(PILLS)}</div></div>''')

WELCOME = scene(11, f'''{kick("Církev pro všechny generace")}{rise("Vítejte", 1, 230, mt=14)}{rise("Welcome", 2, 230, True)}''')

LIVE = scene(10, f'''
  <div class="e" data-o="0" data-d="0" data-a="pop"><div class="live"><div class="ring"></div><div class="ring"></div><div class="ring"></div><div class="lc">{LIVEIC}</div></div></div>
  {kick("Živé vysílání", 1)}
  <div class="m h2" data-o="2" data-d="0" data-a="rise" style="margin-top:14px"><span class="mi" style="white-space:nowrap">Sledujte nás každou neděli</span></div>
  {body("Živě od 9:30 na YouTube a Facebooku.<br>Záznamy na kanálu @BaptisteOlomoucCZ.", 3, 42, 30)}''')

ENGLISH = scene(12, f'''
  {kick("English translation · Tlumočení")}
  <div class="m h2" data-o="1" data-d="0" data-a="rise" style="margin-top:14px"><span class="mi" style="white-space:nowrap">Follow the service in English</span></div>
  {body("Free app <b style='color:#111'>Hear BJB</b> + your headphones · or <b style='color:#111'>hear.bjbol.net</b>", 2, 40, 16)}
  <div class="row" style="gap:44px;margin-top:34px;align-items:center">
    <div class="e" data-o="3" data-d="0" data-a="pop" style="zoom:1.25">{QRT[0]}</div>
    <div class="e" data-o="4" data-d="0" data-a="pop" style="zoom:1.25">{QRT[1]}</div>
    </div>
  <div class="e" data-o="6" data-d="0" data-a="up" style="margin-top:44px"><span class="pill" style="font-size:36px;padding:12px 32px 14px">Or borrow a headset upstairs on the balcony</span></div>''', chip=False)

INPERSON = scene(10, f'''
  {kick("Přijďte osobně")}
  <div class="m h2" data-o="1" data-d="0" data-a="rise" style="margin-top:14px"><span class="mi" style="white-space:nowrap">Rádi vás uvidíme i naživo</span></div>
  <div class="row" style="gap:36px;margin-top:56px;align-items:stretch">
    {card(ICS[0], "Každou neděli<br>v 9:30", 3, 560)}{card(ICS[1], "Lípa, tř. Svornosti 111/2a<br>Olomouc", 4, 560)}{card(ICS[2], "Tram 2, 7 – Nádraží město<br>bus 16 – Svornosti", 5, 560)}</div>''')

FAMILY = scene(9, f'''
  {kick("Pro celou rodinu")}
  <div class="m h2" data-o="1" data-d="0" data-a="rise" style="margin-top:14px"><span class="mi" style="white-space:nowrap">Místo pro všechny generace</span></div>
  <div class="row" style="gap:40px;margin-top:56px;align-items:stretch">
    {card(ICS[3], "Během kázání program<br>pro mladší i starší děti", 3, 700)}{card(ICS[4], "Po bohoslužbě<br>drobné občerstvení", 4, 700)}</div>''')

FLYERS = []
for k in range(0, len(FLY), 2):
    ch = FLY[k:k + 2]
    imgs = "".join(f'<div class="e" data-o="{i + 1}" data-d="0" data-a="pop"><img class="poster" src="{p}" style="max-height:680px;max-width:{1500 if len(ch) == 1 else 880}px"></div>'
                   for i, p in enumerate(ch))
    FLYERS.append(scene(10, f'{kick("Pozvánky · Co nás čeká")}<div class="row" style="gap:56px;margin-top:26px;align-items:center">{imgs}</div>'))

SOON = scene(14, f'''
  <div style="position:absolute;left:610px;top:190px;width:700px;height:700px" class="soonrings"><div class="ring"></div><div class="ring"></div><div class="ring"></div></div>
  {kick("Dobré ráno · Good morning")}{rise("Brzy začínáme", 1, 210, mt=16)}{rise("Starting soon", 2, 96, True)}
  <div class="e" data-o="4" data-d="0" data-a="up" style="margin-top:64px"><div class="dots"><i></i><i></i><i></i></div></div>''', chip=False)


def mode(name, scenes):
    return f'<div class="mode" data-screen="obs" data-mode="{name}">{BG}{LOGOB}{"".join(scenes)}</div>'


new_obs = (mode("pred", [HERO, WELCOME, PODCAST] + FLYERS + [LIVE, ENGLISH, INPERSON, FAMILY])
           + mode("final", [HERO]) + mode("soon", [SOON]))
s = s[:i_obs] + new_obs + s[i_scr:]
# kontejner pro předběžně načtený livestream (TV)
s = s.replace('<div id="stage">', '<div id="stage"><div id="ytw" style="position:absolute;inset:0;opacity:0;pointer-events:none;z-index:50;transition:opacity .8s"></div>', 1)

# ---------- TV podcast: třídy pro aktuální díl + přehrávač ----------
i_k = s.index("Kázání z minulé neděle · podcast")
i_pc = s.rindex('<div class="scene"', 0, i_k)
j_pc = s.index('<div class="scene"', i_k)
reg = s[i_pc:j_pc]
reg0 = reg
reg = reg.replace('<span class="mi">', '<span class="mi pc-title">', 1)
reg = reg.replace('<div class="e body mute" data-o="3"', '<div class="e body mute pc-who" data-o="3"', 1)
reg = reg.replace('<img src="media/podcast_cover.jpg"', '<img class="pc-cover" src="media/podcast_cover.jpg"', 1)
tvplayer = f'<div class="e" data-o="4" data-d="0" data-a="up" style="margin-top:40px;width:100%">{PLAYER}</div>'
marker = '<div class="e " data-o="4" data-d="0" data-a="up" style="margin-top:56px">'
assert marker in reg and "pc-title" in reg and "pc-who" in reg and "pc-cover" in reg, "TV podcast scéna má jinou strukturu"
reg = reg.replace(marker, tvplayer + '<div class="e " data-o="5" data-d="0" data-a="up" style="margin-top:44px">', 1)
s = s[:i_pc] + reg + s[j_pc:]

# ---------- TV: scény pro nové letáčky ----------
if EXTRA and TVREF:
    i_last = s.index(TVREF[-1]); j_last = s.index('<div class="scene"', i_last)
    clone = "".join('<div class="scene" data-dur="9"><div class="e " data-o="0" data-d="0" data-a="pop" style="position:absolute;inset:0;padding-top:40px"><div class="row" style="gap:40px;justify-content:center;align-items:center;height:1080px">'
                    f'<img src="{m}" class="poster" style="max-width:1500px;max-height:880px"></div></div></div>' for m in EXTRA)
    s = s[:j_last] + clone + s[j_last:]

# ---------- CSS ----------
CSS = f'''{MARK}
.ob-bg{{position:absolute;inset:0;overflow:hidden}} .blob{{position:absolute;border-radius:50%;filter:blur(80px);will-change:transform}}
.ob-logo{{position:absolute;left:0;right:0;top:52px;display:flex;justify-content:center}} .ob-logo svg{{height:72px;width:auto;display:block}}
.ob-c{{position:absolute;inset:0;padding-top:110px;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center}}
.ob-chipw{{position:absolute;left:0;right:0;top:984px;display:flex;justify-content:center}}
.ob-chip{{display:inline-flex;align-items:center;gap:16px;font-size:34px;font-weight:600;background:#111;color:#fff;border-radius:999px;padding:12px 34px 14px;font-variant-numeric:tabular-nums}}
.ob-chip .dot{{width:14px;height:14px;border-radius:50%;background:#fff;animation:pu 1.6s infinite ease-in-out}}
@keyframes pu{{0%,100%{{opacity:1}}50%{{opacity:.25}}}}
.ob-dg{{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center}}
.ob-digits{{font-size:190px;font-weight:700;letter-spacing:-.03em;line-height:1;font-variant-numeric:tabular-nums;will-change:transform}}
.ob-sub{{font-size:36px;color:#8c8c88;margin-top:18px}}
.ob-card{{background:#f3f3f1;border-radius:36px;padding:34px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:22px;text-align:center}}
.ob-card .ic{{background:#fff}}
.soonrings .ring{{border-color:#8c8c88;border-width:1.5px}} .ob-c .qrt{{box-shadow:0 14px 44px rgba(0,0,0,.10)}}
.dots{{display:flex;gap:18px}} .dots i{{width:18px;height:18px;border-radius:50%;background:#111;animation:dt 1.2s infinite ease-in-out}}
.dots i:nth-child(2){{animation-delay:.18s}} .dots i:nth-child(3){{animation-delay:.36s}}
@keyframes dt{{0%,80%,100%{{transform:scale(.5);opacity:.3}}40%{{transform:scale(1);opacity:1}}}}
.pbtn{{width:64px;height:64px;border-radius:50%;background:#111;display:flex;align-items:center;justify-content:center;flex:none}}
.pbar{{flex:1;height:8px;border-radius:4px;background:#e4e4e1;overflow:hidden}} .pbf{{height:100%;width:0;background:#111;border-radius:4px}}
.ptime{{font-size:30px;color:#8c8c88;font-variant-numeric:tabular-nums;white-space:nowrap}} .ptime .pc-el{{color:#111;font-weight:600}}
'''
s = s.replace("</style>", CSS + "</style>", 1)

# ---------- JS ----------
js_head = f"{MARK}\nconst PC={{dur:{pc['dur']}}};\n"
s = s.replace("<script>\n", "<script>\n" + js_head, 1)
s = re.sub(r'"version": "\d+"', f'"version": "{time.strftime("%Y%m%d%H%M%S")}"', s, 1)
(ROOT / "version.txt").write_text(re.search(r'"version": "(\d+)"', s).group(1), encoding="utf-8")

NEW_MODEFOR = '''function modeFor(w){
  if(P.get('mode'))return P.get('mode');
  const on=w.date===CFG.date;
  if(SCREEN==='obs'){ if(!on||w.sec<START-60||w.sec>=END)return 'pred'; return w.sec<START?'final':'soon'; }
  if(on&&w.sec<LIVE_AT)return 'pred';
  if(on&&w.sec<END)return 'live';
  return 'po';
}'''
s, n = re.subn(r"function modeFor\(w\)\{.*?\n\}", lambda m: NEW_MODEFOR, s, 1, re.S)
assert n == 1
s, n = re.subn(r"  if\(yt\)\{.*?: ''; \}\n", "  if(yt){ yt.innerHTML = key.endsWith(':live') ? `<div class=\"fb\"><div class=\"kick\">Živé vysílání</div><div class=\"h2\" style=\"margin-top:20px\">Bohoslužba právě probíhá</div><div class=\"body mute\" style=\"margin-top:20px\">youtube.com/@BaptisteOlomoucCZ</div></div>` : ''; }\n", s, 1, re.S)
assert n == 1
OLDF = "  if(cur)animate(cur, t-modeT0); ambient(t,w);"
assert OLDF in s
s = s.replace(OLDF, "  if(cur)animate(cur, t-modeT0); ambient(t,w); obsAmbient(t,w); ytSync(w);")

EXTRA = r'''
const LIVE_AT=hm('09:35'), PRE_AT=hm('09:20');
function setT(e,txt){ if(e.textContent!==txt) e.textContent=txt; }
function ytSync(w){
  if(SCREEN!=='tv')return; const box=document.getElementById('ytw'); if(!box)return;
  const on=w.date===CFG.date, want=P.get('mode')==='live'||(on&&w.sec>=PRE_AT&&w.sec<END);
  if(want&&!box.firstChild) box.innerHTML=`<iframe src="https://www.youtube.com/embed/live_stream?channel=${CFG.yt}&autoplay=1&mute=1&controls=0&rel=0&playsinline=1" allow="autoplay; encrypted-media" allowfullscreen style="position:absolute;inset:0;width:100%;height:100%;border:0"></iframe>`;
  if(!want&&box.firstChild) box.innerHTML='';
  box.style.opacity=(curKey&&curKey.endsWith(':live'))?1:0;
}
const RING_C=2*Math.PI*330, mm=n=>`${Math.floor(n/60)}:${pad(Math.floor(n%60))}`;
function obsAmbient(t,w){
  document.querySelectorAll('.blob').forEach(b=>{const p=+b.dataset.p; b.style.transform=`translate(${(Math.sin(t*.13+p*2.1)*130).toFixed(1)}px,${(Math.cos(t*.1+p*1.7)*90).toFixed(1)}px) scale(${(1+.08*Math.sin(t*.2+p)).toFixed(3)})`;});
  document.querySelectorAll('.pc-bar').forEach(b=>{const el=(PC.dur*0.3+t)%PC.dur; b.style.width=(el/PC.dur*100).toFixed(2)+'%'; const x=b.closest('.row'); if(x){const e=x.querySelector('.pc-el'); if(e)setT(e,mm(el));}});
  if(SCREEN!=='obs')return;
  const on=w.date===CFG.date, L=on?START-w.sec:-1; let dg,kick,sub,frac=0;
  if(on&&L>0){ const S=Math.ceil(L), h=Math.floor(S/3600), m=Math.floor(S%3600/60), sc=S%60; dg=h>0?`${h}:${pad(m)}:${pad(sc)}`:`${pad(m)}:${pad(sc)}`; kick='Bohoslužba začíná za'; sub='Service starts in'; frac=clamp(1-L/1800); }
  else if(on){ dg='00:00'; kick='Bohoslužba začíná'; sub='Starting now'; frac=1; }
  else { dg=CFG.start.replace(/^0/,''); kick='Každou neděli v'; sub='Every Sunday at'; frac=0; }
  const pop=(on&&L>0)?Math.exp(-(1-(L%1))*9)*(L<=10?0.07:0.03):0;
  document.querySelectorAll('.ob-digits').forEach(e=>{setT(e,dg); e.style.fontSize=(dg.length>5?130:190)+'px'; e.style.transform=`scale(${(1+pop).toFixed(4)})`;});
  document.querySelectorAll('.ob-kick').forEach(e=>setT(e,kick)); document.querySelectorAll('.ob-sub').forEach(e=>setT(e,sub));
  const chip=(on&&L>0)?`Začínáme za ${dg}`:on?'Brzy začínáme':'Každou neděli v 9:30'; document.querySelectorAll('.ob-chip-t').forEach(e=>setT(e,chip));
  const ang=frac*2*Math.PI, lit=Math.floor(frac*60);
  document.querySelectorAll('.ob-ring').forEach(r=>{r.style.strokeDashoffset=(RING_C*(1-frac)).toFixed(2); r.style.strokeOpacity=frac<0.002?0:1;});
  document.querySelectorAll('.ob-dot').forEach(d=>{d.setAttribute('cx',(380+330*Math.sin(ang)).toFixed(1)); d.setAttribute('cy',(380-330*Math.cos(ang)).toFixed(1));});
  document.querySelectorAll('.ob-halo').forEach(h=>{h.style.transformOrigin='380px 380px'; h.style.transform=`scale(${(1+.02*Math.sin(t*2)).toFixed(4)})`; h.style.strokeOpacity=(.06+.05*(1+Math.sin(t*2))/2).toFixed(3);});
  document.querySelectorAll('.mode.on .tk').forEach((k,i)=>{const on_=i%60<lit; if(k.__l!==on_){k.__l=on_; k.setAttribute('stroke',on_?'#111':'#d9d9d5');}});
}
function loadPC(){ fetch('media/podcast.json?'+Date.now()).then(r=>r.ok?r.json():null).then(d=>{ if(!d)return;
  document.querySelectorAll('.pc-title').forEach(e=>{if(e.textContent!==d.title)e.textContent=d.title}); document.querySelectorAll('.pc-who').forEach(e=>{if(e.textContent!==d.who)e.textContent=d.who});
  if(d.cover)document.querySelectorAll('.pc-cover').forEach(e=>{if(!e.src.endsWith(d.cover))e.src=d.cover}); if(d.dur)PC.dur=d.dur;
  document.querySelectorAll('.pc-dur').forEach(e=>setT(e,mm(PC.dur))); if(cur)fit(cur.el); }).catch(()=>{}); }
loadPC(); if(!FREEZE)setInterval(loadPC,30*60*1000);
'''
assert "function frame(){" in s
s = s.replace("function frame(){", EXTRA + "function frame(){", 1)
(ROOT / "index.html").write_text(s, encoding="utf-8")
print("OK; letáčky:", FLY, "| verze", (ROOT / "version.txt").read_text())
