#!/usr/bin/env python3
"""Oznámení BJB Olomouc – tmavá MP4 smyčka pro projektor (začátek / konec) a program týdne.

Program na týden po oznamované neděli se bere z webu (baptisteolomouc.cz/program + /program.ics),
navíc Kotva (každý druhý týden) a nedělní Modlitby. Jednorázové akce se připíší ke skupině, kam patří.

  python3 oznameni_video.py --sunday 2026-12-06 --akce akce.json --out out --plan          # program + kotva
  python3 oznameni_video.py --sunday 2026-12-06 --akce akce.json --program program_video.json \
      --img echo=plakat.png [--img kontakt=a.jpg,b.jpg] --out out --preview                # PNG náhledy scén
  python3 oznameni_video.py ... [--ending]          # MP4 smyčka 50 fps (začátek, s --ending konec)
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
    (("mládež", "kontakt", "mladej", "funtakt"), "Mládež Kontakt"),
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
NOTE = {"Kotva": "setkání pro mladé lidi 20+"}  # menší netučný text vedle názvu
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
            oneoffs.append((title, o, timed, end, canc))
    # Kotva a Modlitby (na webu nejsou)
    if kotva if kotva is not None else is_kotva(sunday):
        r = row("Kotva", 1, "Kotva", -1); r["_parts"].append((0, "Od 17:30", None, None))
    r = row("Modlitby", 6, "Modlitby", 9 * 60); r["_parts"].append((0, "\n".join(MODLITBY), None, None))
    # složení řádků
    for r in rows.values():
        parts = sorted(r["_parts"], key=lambda p: p[0])
        canc = [p for p in parts if p[2]]
        if canc and len(canc) == len(parts):
            r["lines"] = [neni(r["title"])]; r["_cancelled"] = "nekoná se"
        else:
            r["lines"] = SUB.get(r["title"], []) + [l for p in parts for l in ([p[1] + " – " + neni(r["title"]).lower()] if p[2] else p[1].split("\n")) if l]
    # jednorázové akce: ke skupině, kam patří, jinak samostatný řádek
    for title, o, timed, end, canc in oneoffs:
        if title.startswith("Kotva"):  # jeden řádek: tučně jen „Kotva“, popis (note) menším netučným písmem vedle
            row("Kotva", o.weekday(), "Kotva", -1)["lines"] = [neni("Kotva") if canc else f"Od {hm(o)}"]; continue
        if canc:
            row(title, o.weekday(), title, o.hour * 60 + o.minute)["lines"] = [neni(title)]; continue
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
    return skupinky([{"day": r["day"], "title": r["title"], **({"note": NOTE[r["title"]]} if r["title"] in NOTE else {}), "lines": r["lines"]} for r in out])

def skupinky(rows):
    """Biblické skupinky: nadpis „Biblické skupinky“, den „Individuálně“, bez data a času
    (jinak řádek Biblická hodina se svým dnem a časem)."""
    for r in rows:
        if "skupink" in r["title"].lower() or any("skupink" in x.lower() for x in r["lines"]):
            r["day"], r["title"], r["lines"] = "Individuálně", "Biblické skupinky", []
    return rows

def neni(title):
    """Text zrušeného programu ve správném čísle: Kotva „Není“, Skauti „Nejsou“."""
    return "Nejsou" if re.search(r"skaut|světlušk|vlčat|modlitby|skupinky", title, re.I) else "Není"

def zruseno(r):
    """Zrušený program: název se přeškrtne a pod ním je „Není“."""
    return any(re.match(r"(není|nejsou|nekoná se)\b", l, re.I) for l in r.get("lines") or [])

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
    title = re.sub(r"\s*\(\d{1,2}\.\d{1,2}\.\d{4}\)\s*$", "", full).strip()
    MES = ["ledna", "února", "března", "dubna", "května", "června", "července", "srpna", "září", "října", "listopadu", "prosince"]
    nice = f"{int(m.group(1))}. {MES[int(m.group(2)) - 1]} {m.group(3)}" if m else ""
    return dict(date=date, nice=nice, title=title, author=g("itunes:author"), dur=dur, secs=secs, cover=b64(buf.getvalue(), "image/jpeg"))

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
    if ANIM: return E(t, o0, "rise", cls)
    return " ".join(E(w, o0 + i, "rise", cls) for i, w in enumerate(t.split()))

ANIM = "zoom"  # celá scéna najednou: přiletí z dálky, na konci se rozletí ke kameře (None = staré animace po prvcích)
def build(sunday, rows, akce, ending, imgs=None):
    rows = skupinky([dict(r) for r in rows])
    faces, logo = site_assets(); ep = latest_episode()
    fontcss = "".join(f'@font-face{{font-family:DMS;font-weight:100 1000;src:url({d}) format("woff2-variations");unicode-range:{r}}}' for d, r in faces)
    scenes = []  # (kind, slug, html, dur)
    l1, l2, en = (("Přejeme vám", "požehnanou neděli", "We wish you a blessed Sunday") if ending else ("Vítejte", "na bohoslužbě", "Welcome to the worship service"))
    scenes.append(("welcome", "pozehnanou_nedeli" if ending else "vitejte",
        f'<div class="eqw"><div class="wlogo">{E(logo, 0, "up")}</div><div class="line">{words(l1, 1, "wt")}</div><div class="line eqh">{words(l2, 3, "wt")}</div>{E(en, 6, "track", "we eq")}{'' if ending else '<div class="cdw cdpill">Začínáme za <b class="cdt">0:00</b></div>'}</div>', 7))
    if not ending:
        TLUMO_WEB = "https://tlumo.app/"
        GPLAY = "https://play.google.com/store/apps/details?id=net.bjbol.hear"
        APPST = "https://apps.apple.com/us/app/hear-bjb/id6761297603"
        tiles = "".join(f'<div class="trc"><div class="trt">{qr_svg(u)}</div><div class="trl">{l}</div></div>' for u, l in ((GPLAY, "Android"), (APPST, "iPhone / iPad"), (TLUMO_WEB, "Web")))
        scenes.append(("preklad", "english_translation", f'''
          <div class="trw">
          {E("English translation", 0, "up", "trh eqh")}
          {E("App <b>Tlumo</b> or <b>olomouc.tlumo.app</b> + your headphones", 1, "up", "trs eq")}
          <div class="trq">{E(tiles, 2, "pop", "trqi")}</div>
          {E('<span class="ic">' + ico("info", 40) + '</span><span>No phone? Borrow a headset upstairs on the balcony</span>', 3, "up", "pill eq")}
          </div>''', 12))
    for pi, page in enumerate(paginate(rows)):
        items = '<div class="pgrid fit">' + "".join(
            E(f'<span class="pday{" sm" if len(r["day"]) > 8 else ""}">{H.escape(r["day"])}</span>', i * 2, "left", "pdc")
            + E(('<div class="ptr">' if r.get("note") else "") + f'<div class="ptitle{" zr" if zruseno(r) else ""}"{" style=font-size:112px;white-space:nowrap" if zruseno(r) and len(r["title"]) > 18 else ""}>{H.escape(r["title"])}</div>' + (f'<span class="pnote">{H.escape(r["note"])}</span></div>' if r.get("note") else "") + (f'<div class="plines">{"<br>".join(nb(y) for x in r["lines"] for y in x.split(" · "))}</div>' if r["lines"] else ""), i * 2 + 1, "up", "ptc")
            for i, r in enumerate(page)) + "</div>"
        scenes.append(("prog", f"program_{pi+1}", items, 9 if len(page) < 3 else 10))
    if akce:
        arows = '<div class="agrid eqh fit">' + "".join(E(f'<span class="ad">{H.escape(d)}</span>', i * 2, "left", "adc") + E(f'<span class="an">{nb(n)}</span>', i * 2 + 1, "up", "anc") for i, (d, n) in enumerate(akce[:4])) + "</div>"
        note = E(f'<span class="ic">{ico("info", 40)}</span><span>Všechny plánované akce najdete na webu v&nbsp;sekci <b>Pro členy</b></span>', 8, "up", "pill eq")
        scenes.append(("akce", "akce", f'<div class="eqw">{arows}{note}</div>', 10))
    for kind, slug, srcs, dur in (imgs or []):
        if len(srcs) == 1:
            body = E(f'<img class="poster" src="{srcs[0]}">', 0, "pop")
        else:
            body = '<div class="pair">' + "".join(E(f'<img class="pairimg" src="{u}">', i, "pop") for i, u in enumerate(srcs)) + '</div>'
        scenes.append((kind, slug, body, dur))
    plats = [("spotify", "#1DB954", "Spotify"), ("apple", "#B06AF0", "Apple Podcasts"), ("youtube", "#FF3344", "YouTube")]
    plat = "".join(f'<span class="plat">{picon(n, c, 60, 300+i)}{t}</span>' for i, (n, c, t) in enumerate(plats))
    scenes.append(("podcast", "podcast", f'''
      <div class="eqw pcw">{E("Kázání i&nbsp;jako podcast", 0, "up", "phw eqh")}
      <div class="pcrow">{E(f'<img class="cover" src="{ep["cover"]}">', 3, "pop")}<div class="pinfo">{E(nb(ep["title"]), 4, "left", "ptl")}{E(f'{H.escape(ep["author"])} · neděle {H.escape(ep["nice"])}', 5, "left", "pwho")}</div></div>
      {E(f'<div class="pctrl"><div class="play"><svg viewBox="0 0 24 24" width="40" height="40"><path id="ppath" fill="#000" d="M8 5v14l11-7z"/></svg></div><div class="tw"><div class="track"><div class="fill" id="pfill"></div><div class="knob" id="pknob"></div></div><div class="tl"><span id="pel">0:00</span><span>{ep["dur"]}</span></div></div></div>', 6, "up", "pcp")}
      {E(plat, 7, "up", "plats")}</div>''', 9))
    scenes.append(("ezp", "ezpravodaj", f'''
      {E(f'<div class="qtile">{qr_svg(EZPRAVODAJ)}</div>', 0, "pop")}
      {E("eZpravodaj BJB", 1, "rise", "ezh")}
      {E("Naskenujte a&nbsp;přihlaste se k&nbsp;odběru zpravodaje", 2, "up", "lead")}''', 8))
    durs = [s[3] for s in scenes]
    css = f'''{fontcss}
*{{box-sizing:border-box;margin:0;padding:0}}
/* akcent BJB bordó #8F244B: pilulky dnů/dat, odpočet, přehrávač (informační pilulky zůstávají šedé) */
.pday,.ad{{background:#8F244B!important;color:#fff!important}} .cdpill{{background:rgba(143,36,75,.55)!important}} .play{{background:#8F244B!important}} .play path{{fill:#fff}} .fill,.knob{{background:#8F244B!important}}
html,body{{width:1920px;height:1080px;overflow:hidden;background:#000;color:#fff;font-family:DMS,sans-serif;-webkit-font-smoothing:antialiased}}
b{{font-weight:800}}
#glow{{position:absolute;left:-600px;top:-400px;width:3120px;height:1880px;background:radial-gradient(1100px 760px at 50% 50%, rgba(255,255,255,.05), rgba(255,255,255,0) 70%);will-change:transform}}
.scene{{visibility:hidden}} .scene.act{{will-change:transform,opacity}}
.scene{{position:absolute;inset:0;padding:56px 70px;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center}}
.e{{opacity:0}} .m{{display:inline-block;overflow:hidden;padding-bottom:.16em;margin-bottom:-.16em;vertical-align:top}} .mi{{display:inline-block;transform:translateY(140%)}}
.line{{white-space:nowrap;line-height:1.04}}
.wlogo{{width:560px;height:207px;margin-bottom:64px;color:#fff}} .wlogo svg{{width:100%;height:100%;display:block}} .wlogo .e{{width:100%;height:100%}}
.line .wt,.line{{font-size:180px}} .wt{{font-weight:800;letter-spacing:-4px}}
.we{{font-size:76px;margin-top:44px;font-weight:500;color:#fff}}
.si{{display:flex;flex-direction:column;align-items:center;justify-content:center;max-width:100%;max-height:100%}}
.cdpill{{display:none;align-items:center;gap:24px;font-size:50px;font-weight:500;padding:12px 40px 14px;border-radius:999px;background:rgba(255,255,255,.14);font-variant-numeric:tabular-nums;white-space:nowrap}}
.cdpill b{{font-size:64px;font-weight:800}}
body.cd .cdw{{display:flex;margin-top:44px}}
#cdp{{position:absolute;left:50%;bottom:50px;transform:translateX(-50%);z-index:9}}
body.cd.cdo #cdp{{display:flex}}
body.cd .scene:not([data-kind="welcome"]){{inset:0 0 170px 0;padding:44px 70px 0}}
body.cd .scene:not([data-kind="welcome"])>.si{{zoom:.78}}
body.cd .scene:not([data-kind="welcome"]) .poster{{max-height:1060px}}
.pgrid{{display:grid;grid-template-columns:auto auto;column-gap:44px;row-gap:46px;align-items:start;text-align:left}} .pdc{{justify-self:stretch;margin-top:30px}} .pdc .pday{{display:block;text-align:center}} .ptitle{{line-height:1}} .ptc .plines{{margin-top:10px;white-space:nowrap}}
.agrid{{display:grid;grid-template-columns:auto auto;column-gap:40px;row-gap:40px;align-items:center;text-align:left}} .adc{{justify-self:stretch}} .adc .ad{{display:block;text-align:center}} .anc{{white-space:nowrap}}
.eqw{{display:flex;flex-direction:column;align-items:center}} .eqw .pill{{justify-content:center}} .pcw .pcp{{align-self:stretch}} .pcw .pctrl{{width:100%}} .pcw .phw{{font-size:130px;white-space:nowrap}}
.prow{{margin:34px 0;display:flex;flex-direction:column;align-items:center;max-width:1780px}}
.phead{{display:flex;align-items:center;gap:36px;white-space:nowrap}}
.pday{{font-size:58px;font-weight:800;color:#000;background:#fff;border-radius:999px;padding:8px 36px 10px}} .pday.sm{{font-size:38px;padding:17px 30px 19px}}
.ptitle{{font-size:138px;font-weight:800;letter-spacing:-3px;line-height:1.08}}
.ptr{{display:flex;align-items:baseline;gap:34px}}.pnote{{font-size:62px;font-weight:500;white-space:nowrap}}
.zr{{position:relative;width:fit-content;text-decoration:none}}.zr::after{{content:"";position:absolute;left:-.04em;right:-.04em;top:calc(50% + .042em);height:.045em;border-radius:1em;background:#8F244B;box-shadow:0 0 0 .026em #000}}
.plines{{font-size:70px;font-weight:500;line-height:1.2;margin-top:6px;white-space:nowrap}}
.arow{{display:flex;align-items:center;gap:36px;margin:24px 0;white-space:nowrap}}
.ad{{font-size:58px;font-weight:800;color:#000;background:#fff;border-radius:999px;padding:7px 32px 10px}}
.an{{font-size:92px;font-weight:800;letter-spacing:-2px}}
.pill{{display:flex;align-items:center;gap:22px;margin-top:56px;padding:14px 40px 14px 14px;border-radius:999px;background:rgba(255,255,255,.16);font-size:50px;font-weight:500;white-space:nowrap}}
.ic{{width:68px;height:68px;border-radius:50%;background:rgba(255,255,255,.18);display:flex;align-items:center;justify-content:center;flex:none}} .ic svg{{display:block}}
.ic.big{{width:116px;height:116px}}
.ph,.phw{{font-size:116px}} .phw{{font-weight:800;letter-spacing:-3px}}
.pcrow{{display:flex;align-items:center;gap:50px;margin-top:54px}} .pinfo{{text-align:left}}
.cover{{width:300px;height:300px;border-radius:30px;display:block}}
.ptl{{font-size:70px;font-weight:800;letter-spacing:-1.5px;line-height:1.08;max-width:1050px}}
.pwho{{font-size:42px;font-weight:500;margin-top:18px;white-space:nowrap;opacity:.85}}
.pctrl{{display:flex;align-items:center;gap:34px;width:1360px;margin-top:50px;text-align:left}}
.play{{width:104px;height:104px;border-radius:50%;background:#fff;display:flex;align-items:center;justify-content:center;flex:none}}
.tw{{flex:1;padding-top:34px}} .track{{position:relative;height:10px;border-radius:5px;background:#555}}
.fill{{position:absolute;left:0;top:0;height:100%;background:#fff;border-radius:5px;width:0}}
.knob{{position:absolute;top:50%;width:28px;height:28px;margin:-14px 0 0 -14px;border-radius:50%;background:#fff}}
.tl{{display:flex;justify-content:space-between;margin-top:12px;font-size:44px;font-weight:600;font-variant-numeric:tabular-nums}}
.plats{{display:flex;gap:60px;margin-top:44px;font-size:60px;font-weight:700}} .plat{{display:flex;align-items:center;gap:18px}}
.kick{{font-size:66px;font-weight:700}}
.poster{{max-width:1880px;max-height:1044px;border-radius:16px;display:block}}
.pair{{display:flex;gap:24px;align-items:center;justify-content:center}} .pairimg{{max-width:924px;max-height:1044px;border-radius:16px;display:block}}
.trw{{display:flex;flex-direction:column;align-items:center}} .trh{{font-size:150px;font-weight:800;letter-spacing:-4px;line-height:1;white-space:nowrap}} .trs{{font-size:62px;font-weight:500;margin-top:26px;white-space:nowrap}} .trw .pill{{justify-content:center}} .trw .trq{{width:100%}} .trw .trqi{{justify-content:space-between}}
.trq{{margin-top:50px}} .trqi{{display:flex;gap:70px}} .trc{{display:flex;flex-direction:column;align-items:center}} .trt{{width:330px;height:330px;background:#fff;border-radius:30px;padding:12px}} .trt svg{{width:100%;height:100%;display:block}} .trl{{font-size:44px;font-weight:700;margin-top:16px}}
.qtile{{background:#fff;border-radius:36px;padding:18px;width:600px;height:600px}} .qtile svg{{width:100%;height:100%;display:block}}
.ezh{{font-size:130px;font-weight:800;letter-spacing:-3px;margin-top:40px}}
.lead{{font-size:62px;font-weight:500;margin-top:16px}}
'''
    js = f'''
const DUR={json.dumps(durs)}, KIND={json.dumps([s[0] for s in scenes])}, LOOP=DUR.reduce((a,b)=>a+b,0), START=DUR.map((_,i)=>DUR.slice(0,i).reduce((a,b)=>a+b,0));
const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)), expo=x=>x>=1?1:1-Math.pow(2,-10*x), oq=x=>1-Math.pow(1-clamp(x),4), icub=x=>x*x*x, io=x=>x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2;
const back=x=>{{const c1=1.4,c3=c1+1;return 1+c3*Math.pow(x-1,3)+c1*Math.pow(x-1,2)}};
let fitted=false;
function fit(){{ document.querySelectorAll('.fit').forEach(e=>{{ const max=1780; const w=e.scrollWidth; if(w>max){{ e.style.zoom=(max/w).toFixed(4); }} }});
  document.querySelectorAll('.trw,.eqw').forEach(c=>{{ const W=c.querySelector('.eqh').getBoundingClientRect().width; c.querySelectorAll('.eq').forEach(e=>{{ e.style.zoom=(W/e.getBoundingClientRect().width).toFixed(4); }}); }}); fitted=true; }}
const SC=[...document.querySelectorAll('.scene')].map(s=>[...s.querySelectorAll('[data-a]')].map(e=>({{e:e.dataset.a==='rise'?e.firstElementChild:e,a:e.dataset.a,o:+e.dataset.o,dd:+(e.dataset.d||0)}})));
const glow=document.getElementById('glow');
const pfill=document.getElementById('pfill'),pknob=document.getElementById('pknob'),pel=document.getElementById('pel'),ppath=document.getElementById('ppath'); const EPS={ep['secs']};
const ANIM=%ANIM%; const SCN=[...document.querySelectorAll('.scene')]; if(!ANIM) SCN.forEach(x=>x.style.visibility='visible');
const ei=x=>x<=0?0:Math.pow(2,10*x-10);
function sceneAnim(k,lt,d){{
  if(!window.__flat){{ document.querySelectorAll('[data-a]').forEach(e=>{{ if(e.dataset.a==='rise') e.firstElementChild.style.transform='none'; else {{e.style.opacity=1; e.style.transform='none';}} }}); window.__flat=1; }}
  const IN=0.6, OUT=0.4;
  SCN.forEach((s,i)=>{{ if(i!==k){{ if(s.style.visibility!=='hidden'){{ s.style.opacity=0; s.style.visibility='hidden'; s.classList.remove('act'); }} return; }}
    if(s.style.visibility!=='visible'){{ s.style.visibility='visible'; s.classList.add('act'); }}
    const a=expo(clamp(lt/IN)), b=ei(clamp((lt-(d-OUT))/OUT)); let o=1,tf='',cp='none',f='none';
    if(ANIM==='maska'){{ const op=a*(1-b); cp=`inset(${{(50*(1-op)).toFixed(2)}}% 0 ${{(50*(1-op)).toFixed(2)}}% 0)`; tf=`scale(${{(1.08-0.08*a+0.04*b).toFixed(4)}})`; }}
    else if(ANIM==='posun'){{ tf=`translateY(${{((1-a)*260-b*260).toFixed(1)}}px)`; o=clamp(a*1.4)*(1-clamp(b*1.4)); f=`blur(${{((1-a)*14+b*14).toFixed(1)}}px)`; }}
    else if(ANIM==='zoom'){{ tf=`scale(${{(0.82+0.18*a+0.35*b).toFixed(4)}})`; o=clamp(a*1.3)*(1-clamp(b*1.2)); }}
    const ov=o.toFixed(3); if(s.style.opacity!==ov) s.style.opacity=ov; if(s.style.transform!==tf) s.style.transform=tf; if(cp!=='none'||s.style.clipPath) s.style.clipPath=cp==='none'?'':cp; if(f!=='none'||s.style.filter) s.style.filter=f==='none'?'':f; }});
}}
function render(t){{
  if(!fitted) fit();
  t=((t%LOOP)+LOOP)%LOOP; let k=0; while(k<DUR.length-1&&t>=START[k+1])k++;
  const lt=t-START[k], d=DUR[k];
  if(ANIM){{ sceneAnim(k,lt,d); }} else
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
  glow.style.transform=`translate3d(${{(gx-960).toFixed(1)}}px,${{(gy-560).toFixed(1)}}px,0)`;   // jen posun vrstvy (GPU), bez přepočtu gradientu
  if(KIND[k]==='podcast'){{ ppath.setAttribute('d', 'M6.5 4.5h4v15h-4zM13.5 4.5h4v15h-4z');
    const el=EPS*0.3+lt, f=el/EPS; pfill.style.width=(f*100).toFixed(3)+'%'; pknob.style.left=(f*100).toFixed(3)+'%';
    const z=Math.floor(el); pel.textContent=Math.floor(z/60)+':'+String(z%60).padStart(2,'0'); }}
}}
window.LOOP=LOOP; window.render=render;'''.replace('%ANIM%', json.dumps(ANIM))
    body = "".join(f'<div class="scene" data-kind="{k}"><div class="si">{h}</div></div>' for k, _, h, _ in scenes)
    if not ending:  # odpočet do 9:30 (jen živá webová stránka; v MP4 skrytý)
        body += '<div id="cdp" class="cdpill">Začínáme za <b class="cdt">0:00</b></div>'
    html = f'''<!doctype html><html lang="cs"><head><meta charset="utf-8"><style>{css}</style></head><body><div id="glow"></div>{body}<script>{js}</script></body></html>'''
    holds, t = [], 0
    for i, (k, slug, _, d) in enumerate(scenes):
        holds.append((f"{i+1:02d}_{slug}", t + d - 1.2)); t += d
    return html, sum(durs), holds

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

WEB_JS = """<script>
(function(){
  const fitPage=()=>{const s=Math.min(innerWidth/1920,innerHeight/1080);document.body.style.transform=`translate(${(innerWidth-1920*s)/2}px,${(innerHeight-1080*s)/2}px) scale(${s})`;};
  document.documentElement.style.background='#000'; document.body.style.transformOrigin='0 0'; addEventListener('resize',fitPage); fitPage();
  const q=new URLSearchParams(location.search); const T0=performance.now()-1000*(+q.get('t')||0);
  document.fonts.ready.then(()=>{ let last=0;
    const fmt=new Intl.DateTimeFormat('sv-SE',{timeZone:'Europe/Prague',weekday:'short',hour:'2-digit',minute:'2-digit',second:'2-digit',hour12:false});
    const wd=new Intl.DateTimeFormat('en-US',{timeZone:'Europe/Prague',weekday:'short'});
    const NOW=q.get('now')?Date.parse(q.get('now')+'Z'):null, W0=Date.now();   // test: ?now=2026-12-20T09:17:00
    const cdEls=[...document.querySelectorAll('.cdpill')], tEls=[...document.querySelectorAll('.cdt')];
    function cd(t){ if(!cdEls.length) return;
      let sun,sec; if(NOW!==null){const d=new Date(NOW+(Date.now()-W0));sun=d.getUTCDay()===0;sec=d.getUTCHours()*3600+d.getUTCMinutes()*60+d.getUTCSeconds()}
      else {const p=fmt.format(new Date()).split(' ').pop().split(':').map(Number);sun=wd.format(new Date())==='Sun';sec=p[0]*3600+p[1]*60+p[2]}
      const on=sun&&sec>=8*3600&&sec<9.75*3600, rem=9.5*3600-sec;
      document.body.classList.toggle('cd',on);
      if(on){ const txt=rem>0?(Math.floor(rem/60)+':'+String(rem%60).padStart(2,'0')):'';
        cdEls.forEach(e=>{const b=e.querySelector('.cdt'); if(rem>0){ if(e.firstChild.nodeValue!=='Začínáme za ')e.firstChild.nodeValue='Začínáme za '; b.textContent=txt; b.style.display=''} else { e.firstChild.nodeValue='Brzy začínáme'; b.style.display='none'} }); }
      const lt=((t%LOOP)+LOOP)%LOOP; document.body.classList.toggle('cdo', lt>=DUR[0]);   // pevná pilulka na všech scénách kromě Vítejte
    }
    (function f(now){ const t=(now-T0)/1000; render(t); cd(t);
      const lt=((t%LOOP)+LOOP)%LOOP; last=lt;  // nová verze až na konci smyčky
      requestAnimationFrame(f); })(performance.now()); });
})();
</script>"""

# Automatická aktualizace (stejný kód jako screen/tools/autoupdate.py)
AU_JS = r"""<script>(function(){let ver=null,busy=false;const Q=new URLSearchParams(location.search);
async function go(v){busy=true;Q.set('v',v);const u=location.pathname+'?'+Q;try{await fetch(u,{cache:'reload'})}catch(e){}
const d=document.documentElement;d.style.transition='opacity .35s';d.style.opacity=0;setTimeout(()=>location.replace(u),380)}
window.AU_GO=()=>{if(window.AU_NEW&&!busy)go(window.AU_NEW)};
async function chk(){if(busy)return;try{const v=(await(await fetch('version.txt?'+Date.now(),{cache:'no-store'})).text()).trim();if(!v)return;
if(ver===null){ver=Q.get('v')||v;if(ver===v)return}
if(v!==ver){window.AU_NEW=v;if(window.AU_WAIT)return;if(!window.AU_OK||window.AU_OK())go(v)}}catch(e){}}
chk();setInterval(chk,20000)})();</script>"""

def web_page(html):
    return html.replace("<head>", '<head><meta name="viewport" content="width=device-width,initial-scale=1">', 1).replace("</body>", WEB_JS + AU_JS + "</body>", 1)

def main():
    ap = argparse.ArgumentParser(description="Tmavá smyčka oznámení BJB Olomouc pro projektor")
    ap.add_argument("--sunday", required=True, help="oznamovaná neděle YYYY-MM-DD")
    ap.add_argument("--akce", required=True, help='akce.json: [["30.10.–1.11.", "Konference mládeže BRNO"], ...] (max 4)')
    ap.add_argument("--out", required=True)
    ap.add_argument("--img", action="append", default=[], help="slug=cesta[,cesta2] plakáty, každý jako samostatná scéna přes celou výšku (nikdy vedle sebe)")
    ap.add_argument("--program", help="program.json (seznam řádků {day,title,lines}) místo načtení z webu")
    ap.add_argument("--kotva", choices=["auto", "ano", "ne"], default="auto")
    ap.add_argument("--ending", action="store_true", help="verze na konec bohoslužby")
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--plan", action="store_true", help="jen vypsat program týdne (uloží out/program.json)")
    mode.add_argument("--preview", action="store_true", help="PNG náhledy scén")
    mode.add_argument("--web", action="store_true", help="živá HTML stránka pro GitHub Pages (ProPresenter ji zobrazí jako web na celou obrazovku)")
    a = ap.parse_args()
    out = pathlib.Path(a.out).resolve(); out.mkdir(parents=True, exist_ok=True)
    sunday = dt.date.fromisoformat(a.sunday)
    if a.program:
        rows = json.load(open(a.program))
    else:
        rows = week_program(sunday, None if a.kotva == "auto" else a.kotva == "ano")
        (out / "program.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1))
    if a.plan:
        print(json.dumps({"kotva": is_kotva(sunday), "program": rows}, ensure_ascii=False, indent=1)); return
    akce = json.load(open(a.akce))
    imgs = []
    for spec in a.img:
        slug, paths = spec.split("=", 1)
        srcs = []
        for p in paths.split(","):
            from PIL import Image as _I
            im = _I.open(p).convert("RGB"); im.thumbnail((1800, 1800))
            buf = io.BytesIO(); im.save(buf, "JPEG", quality=92); srcs.append(b64(buf.getvalue(), "image/jpeg"))
        # plakáty vždy po jednom, nikdy vedle sebe: víc obrázků v jednom --img = víc scén za sebou
        for k, src in enumerate(srcs):
            imgs.append(("img", slug if len(srcs) == 1 else f"{slug}_{k+1}", [src], 9))
    html, loop, holds = build(sunday, rows, akce, a.ending, imgs)
    pre = "konec" if a.ending else "zacatek"
    hp = out / f"oznameni_{pre}.html"; hp.write_text(html)
    tag = f"{sunday.day}.{sunday.month}.{str(sunday.year)[2:]}"
    if a.web:
        wp = out / f"projektor_{pre}.html"; wp.write_text(web_page(html)); print("WEB", wp); return
    if a.preview:
        asyncio.run(_frames(hp, out, loop, [(f"nahled_{pre}_{n}.png", t) for n, t in holds])); print("NAHLEDY", out); return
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
