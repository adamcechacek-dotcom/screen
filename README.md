# Obrazovka BJB Olomouc

Statické stránky na GitHub Pages, generované každý týden v rámci přípravy neděle (skill `nedele`).

| Stránka | Generátor | Použití |
|---|---|---|
| `index.html` (`?screen=tv`) | `tools/gen_tv.py` | TV v předsálí: odpočet 9:00–9:30, stream 9:35–10:30, jinak lišta „Přejeme…“ + slidy |
| `obs.html` (`?screen=obs`) | `tools/gen_obs.py` | OBS před streamem |
| `outro.html` | `tools/gen_outro.py` | smyčka po bohoslužbě |
| `ztiseni.html` | `tools/ztiseni_gen.py` (+ `prayer.py`) | stálá stránka Ztišení na stream |

Týdenní vstupy (vše v repozitáři):
- `data/program.json`, `data/akce.json` – program týdne a akce
- `data/posters.json` – seznam plakátů (soubory v `media/`)
- `media/podcast.json` + `media/podcast_cover.jpg` – `python3 tools/podcast_update.py`

Postup: aktualizovat vstupy, spustit všechny čtyři generátory (`python3 tools/gen_tv.py` atd.), zkontrolovat náhledy, `date +%Y%m%d%H%M%S > version.txt`, commit a push. Test: `?now=2026-12-06T09:12:00&freeze=1&slide=N`, nebo `?demo=HH:MM` pro zkoušku v jiný den.
