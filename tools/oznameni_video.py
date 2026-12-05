#!/usr/bin/env python3
"""Oznámení BJB Olomouc – tmavá smyčka pro projektor, JPG slidy a plán programu pro Canvu.

Program na týden po oznamované neděli se bere z webu (baptisteolomouc.cz/program + /program.ics),
navíc Kotva (každý druhý týden) a nedělní Modlitby. Jednorázové akce se připíší ke skupině, kam patří.

  python3 oznameni_video.py --sunday 2026-10-25 --akce akce.json --out out --plan       # program + canva_plan.json
  python3 oznameni_video.py --sunday 2026-10-25 --akce akce.json --webshot web.png --out out --preview
  python3 oznameni_video.py ... --slides [--ending]      # JPG slidy
  python3 oznameni_video.py ... [--ending]               # MP4 smyčka (50 fps)
"""
import datetime as dt, html as H, json, re, urllib.request
from dateutil.rrule import rrulestr

UA = {"User-Agent": "Mozilla/5.0 (BJB oznameni)"}
SITE = "https://baptisteolomouc.cz"
DNY = ["Pondělí", "Úterý", "Středa", "Čtvrtek", "Pátek", "Sobota", "Neděle"]
KOTVA_REF = dt.date(2026, 10, 11)

def _get(u):
    return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30).read().decode()

def _ics_events(txt):
    txt = re.sub(r"\r?\n[ \t]", "", txt)  # unfold
    evs = []
    for blk in re.findall(r"BEGIN:VEVENT(.*?)END:VEVENT", txt, re.S):
        e = {"exdate": []}
        for line in blk.strip().splitlines():
            k, _, v = line.partition(":")
            key = k.split(";")[0]
            v = v.replace("\\,", ",").replace("\\;", ";").replace("\\n", " ")
            if key == "EXDATE": e["exdate"] += [x for x in v.split(",")]
            elif key in ("SUMMARY", "RRULE", "DTSTART", "DTEND", "LOCATION"): e[key.lower()] = v
        evs.append(e)
    return evs

def _parse_dt(v):
    if "T" in v: return dt.datetime.strptime(v[:15], "%Y%m%dT%H%M%S"), True
    return dt.datetime.strptime(v[:8], "%Y%m%d"), False

def _html_info():
    """data-ev z /program: důvody zrušení a rozsahy vícedenních akcí (jen to, co stránka zobrazuje)."""
    out = {}
    try:
        s = _get(SITE + "/program")
    except Exception:
        return out
    for m in re.findall(r'data-ev="([^"]+)"', s):
        try: d = json.loads(H.unescape(m))
        except Exception: continue
        w = d.get("when", "")
        mm = re.search(r"(\d{1,2})\.\s*(\d{1,2})\.\s*(?:(\d{4})\s*)?(?:–\s*(\d{1,2})\.\s*(\d{1,2})\.\s*(\d{4}))?", w)
        if not mm: continue
        y = int(mm.group(3) or mm.group(6) or dt.date.today().year)
        start = dt.date(y, int(mm.group(2)), int(mm.group(1)))
        end = dt.date(int(mm.group(6)), int(mm.group(5)), int(mm.group(4))) if mm.group(4) else start
        out[(d["title"], start)] = {"end": end, "cancelled": d.get("cancelled")}
    return out

GROUPS = [  # (klíčová slova v názvu jednorázové akce, skupina)
    (("mládež", "kontakt", "mladej"), "Mládež Kontakt"),
    (("fusion",), "Fusion"),
    (("skaut", "světlušk", "vlčat"), "Skauti"),
    (("biblick",), "Biblická hodina"),
    (("modlit",), "Modlitby"),
]
REGULAR = {  # název na webu -> (skupina/řádek, pořadí na řádku, text řádku bez zrušení)
    "Biblická hodina": ("Biblická hodina", 0, None),
    "Fusion – zkouška": ("Fusion", 0, None),
    "Mládež Kontakt": ("Mládež Kontakt", 0, None),
    "Světlušky a Vlčata": ("Skauti", 0, "Světlušky a vlčata od {t}"),
    "Skauti": ("Skauti", 1, "Skauti od {t}"),
}
SKIP = {"Nedělní bohoslužba", "English & Bible studies"}  # do oznámení nepatří
SUB = {"Fusion": ["Pop-rockový pěvecký sbor"]}
MODLITBY = ["Od 9:00 v alfa-beta", "Od 19:00 online (Whatsapp)"]

def fmt_d(a, b=None):
    s = f"{a.day}.{a.month}."
    return s if not b or b == a else f"{s}–{b.day}.{b.month}."

def hm(d): return f"{d.hour}:{d.minute:02d}"

def is_kotva(sunday):
    return ((sunday - KOTVA_REF).days // 7) % 2 == 0

def week_program(sunday, kotva=None):
    """Řádky programu na týden po oznamované neděli (po–ne). Vrací list dictů {day, title, lines}."""
    mon, sun = sunday + dt.timedelta(days=1), sunday + dt.timedelta(days=7)
    lo, hi = dt.datetime.combine(mon, dt.time.min), dt.datetime.combine(sun, dt.time.max)
    evs = _ics_events(_get(SITE + "/program.ics")); info = _html_info()
    occ = []  # (title, datetime, timed, cancelled_reason or None, end_date)
    for e in evs:
        if "summary" not in e or "dtstart" not in e: continue
        st, timed = _parse_dt(e["dtstart"])
        if e.get("rrule"):
            ex = {_parse_dt(x)[0] for x in e["exdate"]}
            rule = rrulestr(e["rrule"], dtstart=st)
            for o in rule.between(lo, hi, inc=True):
                r = None
                if o in ex or (not timed and o.date() in {x.date() for x in ex}):
                    r = (info.get((e["summary"], o.date())) or {}).get("cancelled") or "Nekoná se"
                occ.append((e["summary"], o, timed, r, o.date()))
        else:
            end = (info.get((e["summary"], st.date())) or {}).get("end")
            if not end and e.get("dtend"):
                en, _ = _parse_dt(e["dtend"]); end = (en - dt.timedelta(seconds=1)).date() if not timed else en.date()
            end = end or st.date()
            if st.date() <= sun and end >= mon:
                occ.append((e["summary"], st, timed, None, end))
    rows = {}
    def row(key, day_idx, title, order):
        if key not in rows: rows[key] = {"day": DNY[day_idx], "title": title, "lines": [], "_k": (day_idx, order), "_parts": []}
        return rows[key]
    oneoffs = []
    for title, o, timed, canc, end in occ:
        if title in SKIP: continue
        if title in REGULAR:
            g, pos, tpl = REGULAR[title]
            r = row(g, o.weekday(), g, o.hour * 60 + o.minute)
            r["_parts"].append((pos, tpl.format(t=hm(o)) if tpl else (f"Od {hm(o)}" if timed else ""), canc, o))
        else:
            oneoffs.append((title, o, timed, end))
    # Kotva a Modlitby (na webu nejsou)
    if kotva if kotva is not None else is_kotva(sunday):
        r = row("Kotva", 1, "Kotva", -1); r["_parts"].append((0, "Od 17:30", None, None))
    r = row("Modlitby", 6, "Modlitby", 9 * 60); r["_parts"].append((0, "\n".join(MODLITBY), None, None))
    # složení řádků
    for r in rows.values():
        parts = sorted(r["_parts"], key=lambda p: p[0])
        canc = [p for p in parts if p[2]]
        if canc and len(canc) == len(parts):
            reasons = {p[2] for p in parts}
            rs = reasons.pop() if len(reasons) == 1 else "Nekoná se"
            r["lines"] = ["Nekoná se" if rs.lower() == "nekoná se" else f"Nekoná se – {rs[0].lower() + rs[1:]}"]
            r["_cancelled"] = rs
        else:
            r["lines"] = SUB.get(r["title"], []) + [l for p in parts for l in ([p[1] + " – nekoná se"] if p[2] else p[1].split("\n")) if l]
    # jednorázové akce: ke skupině, kam patří, jinak samostatný řádek
    for title, o, timed, end in oneoffs:
        g = next((grp for kws, grp in GROUPS if any(k in title.lower() for k in kws)), None)
        when = fmt_d(o.date(), end) + (f" od {hm(o)}" if timed and end == o.date() else "")
        if g:
            r = rows.get(g) or row(g, o.weekday(), g, o.hour * 60 + o.minute)
            if r.get("_cancelled", "").lower() == "nekoná se" or not r["lines"]:
                r["lines"] = []
            r["lines"].append(f"{title} {when}")
        else:
            r = row(title, max(0, (o.date() - mon).days) if o.date() >= mon else 0, title, o.hour * 60 + o.minute)
            r["lines"] = [when if not timed or end != o.date() else f"{fmt_d(o.date())} od {hm(o)}"]
    out = sorted(rows.values(), key=lambda r: r["_k"])
    return [{"day": r["day"], "title": r["title"], "lines": r["lines"]} for r in out]

def paginate(rows, per=3):
    import math
    k = max(1, math.ceil(len(rows) / per)); base, extra = divmod(len(rows), k)
    pages, i = [], 0
    for p in range(k):
        n = base + (1 if p < extra else 0); pages.append(rows[i:i + n]); i += n
    return pages


# ================= podklady z webu =================
import argparse, asyncio, base64, io, pathlib, subprocess, math

EZPRAVODAJ = "https://bjb.ecomailapp.cz/public/form/3-b6fcc542fb021c84fdaff536dd0a74a1"
FPS = 50

def _bytes(u):
    return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30).read()

def b64(data, mime):
    return f"data:{mime};base64," + base64.b64encode(data).decode()

def site_assets():
    idx = _get(SITE + "/")
    css = _get(SITE + re.search(r'href="(/_astro/[^"]+\.css)"', idx).group(1))
    faces = []
    for m in re.finditer(r"@font-face\{font-family:DM Sans Variable;[^}]*\}", css):
        f = m.group(0)
        faces.append((b64(_bytes(SITE + re.search(r"url\(([^)]+)\)", f).group(1)), "font/woff2"),
                      re.search(r"unicode-range:([^;}]+)", f).group(1)))
    logo = re.search(r'<svg class="logo" viewBox.*?</svg>', idx, re.S).group(0)
    logo = re.sub(r'<svg class="logo"[^>]*>', '<svg viewBox="0 0 1072.3 395.7" fill="currentColor">', logo)
    return faces, logo

def latest_episode():
    xml = _get(SITE + "/feed/kazani-podcast/")
    it = xml.split("<item>")[1].split("</item>")[0]
    g = lambda tag: H.unescape(re.search(rf"<{tag}>(.*?)</{tag}>", it, re.S).group(1).strip())
    full = g("itunes:title")
    m = re.search(r"\((\d{1,2})\.(\d{1,2})\.(\d{4})\)", full)
    date = f"{m.group(1)}. {m.group(2)}. {m.group(3)}" if m else ""
    img = re.search(r'<itunes:image href="([^"]+)"', it).group(1)
    from PIL import Image
    try: raw = _bytes(img.replace(".png", "-480.webp"))
    except Exception: raw = _bytes(img)
    im = Image.open(io.BytesIO(raw)).convert("RGB"); im.thumbnail((480, 480))
    buf = io.BytesIO(); im.save(buf, "JPEG", quality=92)
    dur = g("itunes:duration")
    secs = sum(int(x) * 60 ** i for i, x in enumerate(reversed(dur.split(":"))))
    return dict(date=date, author=g("itunes:author"), dur=dur, secs=secs, cover=b64(buf.getvalue(), "image/jpeg"))

def load_webshot(path):
    """Celostránkový screenshot webu: ořízne prázdné boky, zmenší na 2400 px, JPEG."""
    from PIL import Image, ImageOps
    import numpy as np
    Image.MAX_IMAGE_PIXELS = None
    im = Image.open(path).convert("RGB"); w, h = im.size
    g = np.asarray(ImageOps.grayscale(im.crop((0, 0, w, min(h, 4000)))))
    cols = [x for x in range(w) if (g[:, x] < 235).mean() > 0.02]
    pad = int(w * 0.03)
    l, r = (max(0, cols[0] - pad), min(w, cols[-1] + pad)) if cols else (0, w)
    im = im.crop((l, 0, r, h)); im = im.resize((2400, int(im.size[1] * 2400 / im.size[0])), Image.LANCZOS)
    buf = io.BytesIO(); im.save(buf, "JPEG", quality=88, optimize=True)
    return b64(buf.getvalue(), "image/jpeg")

def qr_svg(data, color="#1e1e1e"):
    import segno
    q = segno.make(data, error="m", micro=False)
    m = [list(r) for r in q.matrix]; n = len(m); Q = 2; N = n + 2 * Q; out = []
    finders = [(0, 0), (0, n - 7), (n - 7, 0)]
    in_f = lambda r, c: any(fr <= r < fr + 7 and fc <= c < fc + 7 for fr, fc in finders)
    for r in range(n):
        for c in range(n):
            if m[r][c] and not in_f(r, c):
                out.append(f'<rect x="{c+Q+0.06:.2f}" y="{r+Q+0.06:.2f}" width="0.88" height="0.88" rx="0.34"/>')
    for fr, fc in finders:
        x, y = fc + Q, fr + Q
        out.append(f'<rect x="{x+0.5}" y="{y+0.5}" width="6" height="6" rx="1.7" fill="none" stroke="{color}" stroke-width="1"/><rect x="{x+2}" y="{y+2}" width="3" height="3" rx="0.8"/>')
    return f'<svg viewBox="0 0 {N} {N}" fill="{color}"><rect width="{N}" height="{N}" fill="#fff"/>{"".join(out)}</svg>'

PLAT = {
 "spotify": lambda u, c: f'<mask id="{u}"><circle cx="12" cy="12" r="10" fill="#fff"/><path fill="none" stroke="#000" stroke-width="1.8" stroke-linecap="round" d="M6.6 9.3c3.6-1.1 7.6-.8 10.9 1M7.2 12.6c3-.8 6-.5 8.6.9M7.8 15.7c2.3-.6 4.6-.4 6.6.7"/></mask><circle cx="12" cy="12" r="10" fill="{c}" mask="url(#{u})"/>',
 "apple": lambda u, c: f'<g fill="none" stroke="{c}" stroke-width="1.8" stroke-linecap="round"><path d="M8.3 15.6a5.2 5.2 0 1 1 7.4 0"/><path d="M5.9 18.6a9 9 0 1 1 12.2 0"/></g><circle cx="12" cy="10.4" r="2.1" fill="{c}"/><path fill="{c}" d="M10.5 14.2h3l-.6 6.8h-1.8z"/>',
 "youtube": lambda u, c: f'<mask id="{u}"><rect x="1.5" y="5" width="21" height="14" rx="4.5" fill="#fff"/><path d="M10 9v6l5.2-3z" fill="#000"/></mask><rect x="1.5" y="5" width="21" height="14" rx="4.5" fill="{c}" mask="url(#{u})"/>',
}
def picon(name, color, size, uid):
    return f'<svg viewBox="0 0 24 24" width="{size}" height="{size}" style="display:block;flex:none">{PLAT[name]("ic"+str(uid), color)}</svg>'

ICO = {
 "cal": '<rect x="3.5" y="5" width="17" height="15.5" rx="3"/><path d="M3.5 10h17M8 3v4M16 3v4"/>',
 "live": '<circle cx="12" cy="12" r="2.4" fill="#fff" stroke="none"/><path d="M8.2 8.2a5.4 5.4 0 0 0 0 7.6M15.8 8.2a5.4 5.4 0 0 1 0 7.6M5.4 5.4a9.3 9.3 0 0 0 0 13.2M18.6 5.4a9.3 9.3 0 0 1 0 13.2"/>',
 "lock": '<rect x="5" y="10.5" width="14" height="10" rx="2.5"/><path d="M8 10.5V8a4 4 0 0 1 8 0v2.5"/>',
 "globe": '<circle cx="12" cy="12" r="8.5"/><path d="M3.5 12h17M12 3.5c2.5 2.6 3.6 5.5 3.6 8.5s-1.1 5.9-3.6 8.5c-2.5-2.6-3.6-5.5-3.6-8.5s1.1-5.9 3.6-8.5z"/>',
 "play": '<circle cx="12" cy="12" r="8.5"/><path d="M10.2 8.8v6.4l5-3.2z" fill="#fff"/>',
 "info": '<circle cx="12" cy="12" r="9"/><path d="M12 11v6"/><circle cx="12" cy="7.6" r="1.25" fill="#fff" stroke="none"/>',
}
def ico(n, sz):
    return f'<svg viewBox="0 0 24 24" width="{sz}" height="{sz}" fill="none" stroke="#fff" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">{ICO[n]}</svg>'

def nb(t):
    """Česká typografie: jednopísmenné předložky/spojky nezůstanou na konci řádku."""
    return re.sub(r"(?<=\s)([kvszouaiKVSZOUAI])\s", "\\1\u00a0", H.escape(t))

# ================= tmavý design (projektor) =================
def E(h, o, a="up", cls="", d=0):
    """Animovaný prvek. a: rise (maska zespodu) | up | left | right | pop | track; o = pořadí, d = zpoždění v s."""
    if a == "rise":
        return f'<div class="m {cls}" data-o="{o}" data-d="{d}" data-a="rise"><span class="mi">{h}</span></div>'
    return f'<div class="e {cls}" data-o="{o}" data-d="{d}" data-a="{a}">{h}</div>'

def words(t, o0, cls):
    return " ".join(E(w, o0 + i, "rise", cls) for i, w in enumerate(t.split()))

def build(sunday, rows, akce, ending, webshot):
    faces, logo = site_assets(); ep = latest_episode()
    fontcss = "".join(f'@font-face{{font-family:DMS;font-weight:100 1000;src:url({d}) format("woff2-variations");unicode-range:{r}}}' for d, r in faces)
    scenes = []  # (kind, slug, html, dur)
    l1, l2, en = (("Přejeme vám", "požehnanou neděli", "We wish you a blessed Sunday") if ending else ("Vítejte", "na bohoslužbě", "Welcome to the worship service"))
    scenes.append(("welcome", "pozehnanou_nedeli" if ending else "vitejte",
        f'<div class="wlogo">{E(logo, 0, "up")}</div><div class="line">{words(l1, 1, "wt")}</div><div class="line">{words(l2, 3, "wt")}</div>{E(en, 6, "track", "we")}', 7))
    for pi, page in enumerate(paginate(rows)):
        items = "".join(
            f'<div class="prow">{E(f"<span class=pday>{H.escape(r["day"])}</span><span class=ptitle>{H.escape(r["title"])}</span>", i * 2, "left" if i % 2 == 0 else "right", "phead fit")}'
            + (E(" · ".join(nb(x) for x in r["lines"]), i * 2 + 1, "up", "plines fit") if r["lines"] else "") + "</div>"
            for i, r in enumerate(page))
        scenes.append(("prog", f"program_{pi+1}", items, 9 if len(page) < 3 else 10))
    if akce:
        arows = "".join(E(f'<span class="ad">{H.escape(d)}</span><span class="an">{nb(n)}</span>', i, "left" if i % 2 == 0 else "right", "arow fit") for i, (d, n) in enumerate(akce[:4]))
        note = E(f'<span class="ic">{ico("info", 40)}</span><span>Všechny plánované akce najdete na webu v&nbsp;sekci <b>Pro členy</b></span>', 6, "up", "pill fit")
        scenes.append(("akce", "akce", arows + note, 10))
    plats = [("spotify", "#1DB954", "Spotify"), ("apple", "#B06AF0", "Apple Podcasts"), ("youtube", "#FF3344", "YouTube")]
    plat = "".join(f'<span class="plat">{picon(n, c, 60, 300+i)}{t}</span>' for i, (n, c, t) in enumerate(plats))
    scenes.append(("podcast", "podcast", f'''
      <div class="line ph">{words("Poslechněte si minulá kázání", 0, "phw")}</div><div class="line ph">{words("i&nbsp;jako podcast", 4, "phw")}</div>
      <div class="pcrow">{E(f'<img class="cover" src="{ep["cover"]}">', 3, "pop")}<div class="pinfo">{E("Kázání z&nbsp;minulého týdne", 4, "left", "ptl")}{E(f'{H.escape(ep["author"])} · {H.escape(ep["date"])}', 5, "left", "pwho")}</div></div>
      {E(f'<div class="pctrl"><div class="play"><svg viewBox="0 0 24 24" width="40" height="40"><path id="ppath" fill="#000" d="M8 5v14l11-7z"/></svg></div><div class="tw"><div class="track"><div class="fill" id="pfill"></div><div class="knob" id="pknob"></div></div><div class="tl"><span id="pel">0:00</span><span>{ep["dur"]}</span></div></div></div>', 6, "up")}
      {E(plat, 7, "up", "plats")}''', 9))
    if webshot:
        WD = 8.7
        feats = [("play", "Kázání a&nbsp;podcast"), ("live", "Živé vysílání"), ("cal", "Program a&nbsp;kalendář"), ("globe", "Also in English")]
        grid = "".join(E(f'<span class="ic big">{ico(n, 64)}</span><span>{t}</span>', i, "up", "feat", d=WD) for i, (n, t) in enumerate(feats))
        mem = E(f'<span class="ic big">{ico("lock", 64)}</span><span><b>Nově i&nbsp;sekce pro členy</b><br>přihlášení e-mailem, na který vám chodí sborové e-maily</span>', 5, "up", "mem", d=WD)
        scenes.append(("web", "web", f'''
          {E("Máme nový web", 0, "track", "kick")}
          {E("baptisteolomouc.cz", 1, "rise", "wurl")}
          <div class="wbox">{E(f'<div class="wwin"><img id="wshot" src="{webshot}"></div>', 2, "up")}<div class="wover"><div class="fgrid">{grid}</div>{mem}</div></div>''', 17))
    scenes.append(("ezp", "ezpravodaj", f'''
      {E(f'<div class="qtile">{qr_svg(EZPRAVODAJ)}</div>', 0, "pop")}
      {E("eZpravodaj BJB", 1, "rise", "ezh")}
      {E("Naskenujte a&nbsp;přihlaste se k&nbsp;odběru zpravodaje", 2, "up", "lead")}''', 8))
    durs = [s[3] for s in scenes]
    css = f'''{fontcss}
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:1920px;height:1080px;overflow:hidden;background:#000;color:#fff;font-family:DMS,sans-serif;-webkit-font-smoothing:antialiased}}
b{{font-weight:800}}
#glow{{position:absolute;inset:0}}
.scene{{position:absolute;inset:0;padding:56px 70px;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center}}
.e{{opacity:0}} .m{{display:inline-block;overflow:hidden;padding-bottom:.16em;margin-bottom:-.16em;vertical-align:top}} .mi{{display:inline-block;transform:translateY(140%)}}
.line{{white-space:nowrap;line-height:1.04}}
.wlogo{{width:560px;height:207px;margin-bottom:64px;color:#fff}} .wlogo svg{{width:100%;height:100%;display:block}} .wlogo .e{{width:100%;height:100%}}
.line .wt,.line{{font-size:180px}} .wt{{font-weight:800;letter-spacing:-4px}}
.we{{font-size:76px;margin-top:44px;font-weight:500;color:#fff}}
.prow{{margin:34px 0;display:flex;flex-direction:column;align-items:center;max-width:1780px}}
.phead{{display:flex;align-items:center;gap:36px;white-space:nowrap}}
.pday{{font-size:58px;font-weight:800;color:#000;background:#fff;border-radius:999px;padding:8px 36px 10px}}
.ptitle{{font-size:138px;font-weight:800;letter-spacing:-3px;line-height:1.08}}
.plines{{font-size:70px;font-weight:500;line-height:1.2;margin-top:6px;white-space:nowrap}}
.arow{{display:flex;align-items:center;gap:36px;margin:24px 0;white-space:nowrap}}
.ad{{font-size:64px;font-weight:800;color:#000;background:#fff;border-radius:999px;padding:8px 32px 10px}}
.an{{font-size:110px;font-weight:800;letter-spacing:-2px}}
.pill{{display:flex;align-items:center;gap:22px;margin-top:56px;padding:14px 40px 14px 14px;border-radius:999px;background:rgba(255,255,255,.16);font-size:50px;font-weight:500;white-space:nowrap}}
.ic{{width:68px;height:68px;border-radius:50%;background:rgba(255,255,255,.18);display:flex;align-items:center;justify-content:center;flex:none}} .ic svg{{display:block}}
.ic.big{{width:116px;height:116px}}
.ph,.phw{{font-size:116px}} .phw{{font-weight:800;letter-spacing:-3px}}
.pcrow{{display:flex;align-items:center;gap:50px;margin-top:54px}} .pinfo{{text-align:left}}
.cover{{width:300px;height:300px;border-radius:30px;display:block}}
.ptl{{font-size:84px;font-weight:800;letter-spacing:-2px;white-space:nowrap}}
.pwho{{font-size:58px;font-weight:500;margin-top:12px;white-space:nowrap}}
.pctrl{{display:flex;align-items:center;gap:34px;width:1360px;margin-top:50px;text-align:left}}
.play{{width:104px;height:104px;border-radius:50%;background:#fff;display:flex;align-items:center;justify-content:center;flex:none}}
.tw{{flex:1;padding-top:34px}} .track{{position:relative;height:10px;border-radius:5px;background:#555}}
.fill{{position:absolute;left:0;top:0;height:100%;background:#fff;border-radius:5px;width:0}}
.knob{{position:absolute;top:50%;width:28px;height:28px;margin:-14px 0 0 -14px;border-radius:50%;background:#fff}}
.tl{{display:flex;justify-content:space-between;margin-top:12px;font-size:44px;font-weight:600;font-variant-numeric:tabular-nums}}
.plats{{display:flex;gap:60px;margin-top:44px;font-size:60px;font-weight:700}} .plat{{display:flex;align-items:center;gap:18px}}
.kick{{font-size:66px;font-weight:700}}
.wurl{{font-size:170px;font-weight:800;letter-spacing:-5px;line-height:1.05}}
.wbox{{position:relative;width:1152px;height:648px;margin-top:34px}}
.wwin{{width:1152px;height:648px;border-radius:32px;overflow:hidden}} #wshot{{display:block;width:1152px;height:auto}}
.wover{{position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);width:1780px;display:flex;flex-direction:column;align-items:center}}
.fgrid{{display:grid;grid-template-columns:auto auto;justify-content:center;column-gap:130px;row-gap:44px}}
.feat{{display:flex;align-items:center;gap:30px;font-size:68px;font-weight:800;letter-spacing:-1px;text-align:left;white-space:nowrap}}
.mem{{display:flex;align-items:center;gap:30px;margin-top:56px;padding:22px 50px 22px 22px;border-radius:80px;background:rgba(255,255,255,.14);text-align:left;font-size:52px;font-weight:500;line-height:1.25}}
.mem b{{font-size:64px}}
.qtile{{background:#fff;border-radius:36px;padding:18px;width:600px;height:600px}} .qtile svg{{width:100%;height:100%;display:block}}
.ezh{{font-size:130px;font-weight:800;letter-spacing:-3px;margin-top:40px}}
.lead{{font-size:62px;font-weight:500;margin-top:16px}}
'''
    js = f'''
const DUR={json.dumps(durs)}, KIND={json.dumps([s[0] for s in scenes])}, LOOP=DUR.reduce((a,b)=>a+b,0), START=DUR.map((_,i)=>DUR.slice(0,i).reduce((a,b)=>a+b,0));
const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)), expo=x=>x>=1?1:1-Math.pow(2,-10*x), oq=x=>1-Math.pow(1-clamp(x),4), icub=x=>x*x*x, io=x=>x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2;
const back=x=>{{const c1=1.4,c3=c1+1;return 1+c3*Math.pow(x-1,3)+c1*Math.pow(x-1,2)}};
let fitted=false;
function fit(){{ document.querySelectorAll('.fit').forEach(e=>{{ const max=1780; const w=e.scrollWidth; if(w>max){{ e.style.zoom=(max/w).toFixed(4); }} }}); fitted=true; }}
const SC=[...document.querySelectorAll('.scene')].map(s=>[...s.querySelectorAll('[data-a]')].map(e=>({{e:e.dataset.a==='rise'?e.firstElementChild:e,a:e.dataset.a,o:+e.dataset.o,dd:+(e.dataset.d||0)}})));
const glow=document.getElementById('glow'), wshot=document.getElementById('wshot');
const pfill=document.getElementById('pfill'),pknob=document.getElementById('pknob'),pel=document.getElementById('pel'),ppath=document.getElementById('ppath'); const EPS={ep['secs']};
function render(t){{
  if(!fitted) fit();
  t=((t%LOOP)+LOOP)%LOOP; let k=0; while(k<DUR.length-1&&t>=START[k+1])k++;
  const lt=t-START[k], d=DUR[k];
  SC.forEach((els,i)=>els.forEach(({{e,a,o,dd}})=>{{
    const on=i===k;
    if(a==='rise'){{ if(!on){{e.style.transform='translateY(140%)';return}}
      const p=oq((lt-dd-0.3-o*0.09)/1.0), x=io(clamp((lt-(d-0.8)-o*0.03)/0.55));
      e.style.transform=`translateY(${{((1-p)*140-x*140).toFixed(2)}}%)`; return; }}
    if(!on){{e.style.opacity=0;return}}
    const st=0.3+o*0.14+dd; let p, x=io(clamp((lt-(d-0.8)-o*0.02)/0.6)); let tr='';
    if(a==='pop'){{ const q=clamp((lt-st)/0.9); p=io(clamp(q*1.6)); const s=0.7+0.3*back(q); tr=`scale(${{(s*(1-0.04*x)).toFixed(4)}})`; }}
    else if(a==='track'){{ p=oq((lt-st)/1.2); e.style.letterSpacing=`${{(0.25*(1-p)).toFixed(4)}}em`; tr=`translateY(${{(-x*16).toFixed(2)}}px)`; }}
    else if(a==='left'||a==='right'){{ p=oq((lt-st)/1.05); const sg=a==='left'?-1:1; tr=`translateX(${{(sg*(1-p)*110).toFixed(2)}}px) translateY(${{(-x*18).toFixed(2)}}px)`; }}
    else {{ p=oq((lt-st)/1.05); tr=`translateY(${{((1-p)*44-x*20).toFixed(2)}}px)`; }}
    e.style.opacity=(io(clamp(p*1.15))*(1-x)).toFixed(4); e.style.transform=tr;
  }}));
  const w=2*Math.PI*t/LOOP, gx=960+260*Math.sin(w), gy=560+90*Math.sin(2*w);
  glow.style.background=`radial-gradient(1100px 760px at ${{gx.toFixed(1)}}px ${{gy.toFixed(1)}}px, rgba(255,255,255,.05), rgba(255,255,255,0) 70%)`;
  if(KIND[k]==='podcast'){{ ppath.setAttribute('d', lt>2.2?'M6.5 4.5h4v15h-4zM13.5 4.5h4v15h-4z':'M8 5v14l11-7z');
    const el=EPS*0.3*expo(clamp((lt-2.2)/1.8))+Math.max(0,lt-4.0), f=el/EPS; pfill.style.width=(f*100).toFixed(3)+'%'; pknob.style.left=(f*100).toFixed(3)+'%';
    const z=Math.floor(el); pel.textContent=Math.floor(z/60)+':'+String(z%60).padStart(2,'0'); }}
  if(KIND[k]==='web'){{ const Hh=wshot.offsetHeight-648, q=clamp((lt-2.3)/5.4); wshot.style.transform=`translate3d(0,${{(-Hh*io(q)).toFixed(2)}}px,0)`;
    wshot.style.opacity=(1-io(clamp((lt-7.8)/1.0))).toFixed(4); }}
}}
window.LOOP=LOOP; window.render=render;'''
    body = "".join(f'<div class="scene" data-kind="{k}">{h}</div>' for k, _, h, _ in scenes)
    html = f'''<!doctype html><html lang="cs"><head><meta charset="utf-8"><style>{css}</style></head><body><div id="glow"></div>{body}<script>{js}</script></body></html>'''
    holds, t = [], 0
    for i, (k, slug, _, d) in enumerate(scenes):
        holds.append((f"{i+1:02d}_{slug}", t + d - 1.2)); t += d
    return html, sum(durs), holds

# ================= Canva: rozložení programových stran =================
def canva_plan(rows):
    """Které strany vzoru použít a kam dát řádky (top title, top lines). Vzorové programové strany: 4 (3 řádky), 5 (3), 6 (2)."""
    pages = paginate(rows)
    tpl = {1: [5], 2: [4, 5], 3: [4, 5, 6]}.get(len(pages))
    if not tpl or (len(pages) == 3 and len(pages[2]) > 2):
        raise SystemExit("Program má víc řádků, než se vejde na strany 4–6 vzoru. Zeptej se uživatele, co vynechat.")
    plan = []
    for tp, page in zip(tpl, pages):
        T, out = 122.2, []
        for r in page:
            n = len(r["lines"])
            fs = min(96, int(1120 / (len(r["title"]) * 0.58)))  # odhad šířky DM Sans Bold; box titulku je 1159 px
            out.append({"day": r["day"], "title": r["title"], "title_font": fs, "lines": "\n".join(r["lines"]), "top_title": round(T, 1), "top_lines": round(T + 114.4 * fs / 96, 1)})
            T += 114.4 * fs / 96 + n * 55.5 + 70
        plan.append({"template_page": tp, "rows": out})
    return plan

# ================= render =================
async def _frames(html_path, out_dir, loop, times=None, workers=3):
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        b = await p.chromium.launch()
        async def work(items):
            pg = await b.new_page(viewport={"width": 1920, "height": 1080})
            await pg.goto(html_path.as_uri()); await pg.evaluate("document.fonts.ready")
            for name, t in items:
                await pg.evaluate(f"render({t})")
                jpg = name.endswith(".jpg")
                await pg.screenshot(path=str(out_dir / name), type="jpeg" if jpg else "png", **({"quality": 95} if jpg else {}))
        items = times if times is not None else [(f"f{i:05d}.jpg", i / FPS) for i in range(int(loop * FPS))]
        await asyncio.gather(*[work(items[i::workers]) for i in range(workers)])
        await b.close()

def main():
    ap = argparse.ArgumentParser(description="Tmavá smyčka oznámení BJB Olomouc pro projektor (+ JPG slidy, + plán pro Canvu)")
    ap.add_argument("--sunday", required=True, help="oznamovaná neděle YYYY-MM-DD")
    ap.add_argument("--akce", required=True, help='akce.json: [["30.10.–1.11.", "Konference mládeže BRNO"], ...] (max 4)')
    ap.add_argument("--webshot", help="celostránkový screenshot webu; bez něj se scéna s webem vynechá")
    ap.add_argument("--out", required=True)
    ap.add_argument("--program", help="program.json (seznam řádků {day,title,lines}) místo načtení z webu")
    ap.add_argument("--kotva", choices=["auto", "ano", "ne"], default="auto")
    ap.add_argument("--ending", action="store_true", help="verze na konec bohoslužby")
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--plan", action="store_true", help="jen vypsat program a plán pro Canvu (program.json, canva_plan.json)")
    mode.add_argument("--preview", action="store_true", help="PNG náhledy scén")
    mode.add_argument("--slides", action="store_true", help="JPG slidy (jeden na scénu)")
    a = ap.parse_args()
    out = pathlib.Path(a.out).resolve(); out.mkdir(parents=True, exist_ok=True)
    sunday = dt.date.fromisoformat(a.sunday)
    if a.program:
        rows = json.load(open(a.program))
    else:
        rows = week_program(sunday, None if a.kotva == "auto" else a.kotva == "ano")
        (out / "program.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1))
    if a.plan:
        plan = canva_plan(rows); (out / "canva_plan.json").write_text(json.dumps(plan, ensure_ascii=False, indent=1))
        print(json.dumps({"kotva": is_kotva(sunday), "program": rows, "canva": plan}, ensure_ascii=False, indent=1)); return
    akce = json.load(open(a.akce)); ws = load_webshot(a.webshot) if a.webshot else None
    html, loop, holds = build(sunday, rows, akce, a.ending, ws)
    pre = "konec" if a.ending else "zacatek"
    hp = out / f"oznameni_{pre}.html"; hp.write_text(html)
    tag = f"{sunday.day}.{sunday.month}.{str(sunday.year)[2:]}"
    if a.preview:
        asyncio.run(_frames(hp, out, loop, [(f"nahled_{pre}_{n}.png", t) for n, t in holds])); print("NAHLEDY", out); return
    if a.slides:
        sd = out / f"Oznameni_{tag}_slidy" / pre; sd.mkdir(parents=True, exist_ok=True)
        for f in sd.glob("*.jpg"): f.unlink()
        asyncio.run(_frames(hp, sd, loop, [(f"{n}.jpg", t) for n, t in holds])); print("SLIDY", sd); return
    fr = out / f"frames_{pre}"; fr.mkdir(exist_ok=True)
    for f in fr.glob("*.jpg"): f.unlink()
    asyncio.run(_frames(hp, fr, loop))
    name = out / f"Oznameni_{tag}_{pre}.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", str(fr / "f%05d.jpg"), "-c:v", "libx264", "-preset", "slow",
                    "-crf", "16", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(name)], check=True)
    for f in fr.glob("*.jpg"): f.unlink()
    print("VIDEO", name, f"{loop}s")

if __name__ == "__main__":
    main()