# Tank Trivia

A static quiz (HTML/CSS/JS, no build step) for learning to tell armoured vehicles apart. Runs on GitHub Pages.

* **Vehicle classes** - light / medium / heavy tanks, MBTs, tank destroyers, SPGs, SPAA, IFVs, APCs (tick any combination, or use a preset).
* **Narrow by** era (WWII / Cold War / Modern), hand-picked **look-alike sets**, region/bloc (NATO/West, East, Axis, Asia-Pacific, Other) or country.
* **Full vehicle** or **focus on a part** (front, hull, turret, side, rear, gun, or a random part).
* Many randomised photos per vehicle; less-seen photos and vehicles you miss most are shown more often.
* Forgiving answers: aliases, roman numerals, punctuation, typos and variant suffixes ("Panzer IV Ausf. H", "Leopard 2A6") - without letting "T-54" pass for "T-55".

Photos are hotlinked from Wikimedia Commons (free licences). Credits for every photo are in the app ("Photo credits").

## Layout
| Path | What |
| --- | --- |
| `index.html`, `css/`, `js/` | the app (`js/matcher.js` is the answer checker; `node` test cases in `tools/`) |
| `data/vehicles.json`, `data/images.json` | generated roster + tagged photo list |
| `tools/tanks_src.py` | the roster: names, aliases, class, era, bloc, look-alike sets |
| `tools/fetch_candidates.py` | pulls candidate photos + licences from Commons categories |
| `tools/make_sheets.py` | builds contact sheets used to tag each photo's view / part boxes |
| `tools/tags/*.txt` | per-photo tags (view, body box, turret box, muzzle) |
| `tools/build_data.py` | merges everything into `data/*.json` |

Part crops are *estimated* from the tags, so the odd crop will be off - use "Flag bad crop" in the app to hide it for yourself.

## Run locally
`python3 -m http.server` in the repo root, then open http://localhost:8000.
