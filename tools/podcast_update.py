#!/usr/bin/env python3
"""Stáhne nejnovější díl podcastu BJB Olomouc z RSS a zapíše media/podcast.json + media/podcast_cover.jpg.
Spouští se při týdenní přípravě obrazovky (ručně: python3 tools/podcast_update.py). Stránka si podcast.json čte sama."""
import hashlib, io, json, pathlib, re, urllib.request
from xml.etree import ElementTree as ET

RSS = "https://baptisteolomouc.cz/feed/kazani-podcast/"
ROOT = pathlib.Path(__file__).resolve().parent.parent
MES = ["ledna", "února", "března", "dubna", "května", "června", "července", "srpna", "září", "října", "listopadu", "prosince"]
NS = {"itunes": "http://www.itunes.com/dtds/podcast-1.0.dtd"}


def get(u):
    return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 (BJB obrazovka)"}), timeout=40).read()


def secs(s):
    p = [int(x) for x in re.findall(r"\d+", s or "")]
    return 0 if not p else sum(v * 60 ** i for i, v in enumerate(reversed(p)))


def main():
    ch = ET.fromstring(get(RSS)).find("channel")
    it = ch.find("item")
    full = it.findtext("title", "").strip()
    m = re.search(r"\((\d{1,2})\.(\d{1,2})\.(\d{4})\)\s*$", full)
    title = re.sub(r"\s*\(\d{1,2}\.\d{1,2}\.\d{4}\)\s*$", "", full).strip()
    nice = f"{int(m.group(1))}. {MES[int(m.group(2)) - 1]} {m.group(3)}" if m else ""
    author = it.findtext("itunes:author", "", NS) or ch.findtext("itunes:author", "", NS)
    img = it.find("itunes:image", NS)
    img = (img.get("href") if img is not None else None) or ch.find("itunes:image", NS).get("href")
    media = ROOT / "media"
    media.mkdir(exist_ok=True)
    data = get(img)
    h = hashlib.sha1(data).hexdigest()[:8]
    from PIL import Image
    im = Image.open(io.BytesIO(data)).convert("RGB")
    im.thumbnail((600, 600))
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=90)
    (media / "podcast_cover.jpg").write_bytes(buf.getvalue())
    out = dict(title=title, author=author, date=nice, who=f"{author} · neděle {nice}" if nice else author,
               dur=secs(it.findtext("itunes:duration", "", NS)), cover=f"media/podcast_cover.jpg?v={h}")
    txt = json.dumps(out, ensure_ascii=False, indent=1) + "\n"
    f = media / "podcast.json"
    if not f.exists() or f.read_text(encoding="utf-8") != txt:
        f.write_text(txt, encoding="utf-8")
    print(txt)


if __name__ == "__main__":
    main()
