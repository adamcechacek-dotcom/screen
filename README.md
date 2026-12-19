# Obrazovka BJB Olomouc

Statické stránky na GitHub Pages, generované každý týden v rámci přípravy neděle (skill `nedele`).

| Stránka | Generátor | Použití |
|---|---|---|
| `index.html` (`?screen=tv`) | `tools/gen_tv.py` | TV v předsálí: od pondělí odpočet do neděle 9:30, v neděli 9:30–9:40 „Bohoslužba začíná“, pak hodiny; stream 9:35–10:30; plakáty vždy po jednom a celé |
| `obs.html` (`?screen=obs`) | `tools/gen_obs.py` | OBS před streamem: od pondělí odpočet do neděle 9:30, v neděli po 9:30 „Brzy začínáme“; plakáty po jednom a celé |
| `outro.html` | `tools/gen_outro.py` | smyčka po bohoslužbě |
| `oznameni_program_1–3.html`, `oznameni_akce.html` | `tools/gen_oznameni.py` (jen při změně vzhledu) | bílé snímky oznámení pro ProPresenter (web na celou obrazovku, vzhled jako původní JPG); data čtou živě z `data/program.json` a `data/akce.json` – rychlá oprava = upravit JSON a pushnout |
| `ztiseni.html` | `tools/ztiseni_gen.py` (+ `prayer.py`) | stálá stránka Ztišení na stream |

Týdenní vstupy (vše v repozitáři):
- `data/program.json`, `data/akce.json` – program týdne a akce
- `data/posters.json` – seznam plakátů (soubory v `media/`)
- `media/podcast.json` + `media/podcast_cover.jpg` – `python3 tools/podcast_update.py`

Postup: aktualizovat vstupy, spustit všechny čtyři generátory (`python3 tools/gen_tv.py` atd.), zkontrolovat náhledy, `date +%Y%m%d%H%M%S > version.txt`, commit a push. Test: `?now=2026-12-06T09:12:00&freeze=1&slide=N`, nebo `?demo=HH:MM` pro zkoušku v jiný den.
