#!/usr/bin/env python3
"""Fetch candidate photos (URL + licence + author) for each tank from Wikimedia Commons.

Writes tools/work/candidates/<tank>.json. Resumable. Polite: sequential, delayed, backoff.
Usage: fetch_candidates.py [tank_id ...]   (no args = all tanks without a candidates file)
"""
import json, os, random, re, sys, time, urllib.parse, urllib.request, pathlib, html

ROOT = pathlib.Path(__file__).resolve().parent.parent
WORK = ROOT / "tools" / "work"
CAND = WORK / "candidates"
CAND.mkdir(parents=True, exist_ok=True)
UA = "TankTriviaBuilder/1.0 (educational quiz project; GitHub Pages)"
API = "https://commons.wikimedia.org/w/api.php"
MAX_PER_TANK = 16

BAD = re.compile(r"plaque|model|diagram|drawing|\.svg|blueprint|interior|toy|lego|world of tanks|wot|"
                 r"screenshot|map|logo|badge|insignia|poster|stamp|painting|illustration|cutaway|"
                 r"turret ring|engine|gearbox|crew|soldiers|infantry|statue|sticker|cartoon|"
                 r"war thunder|diorama|paper|render|sketch|kit|trailer|train|rail|ship|aircraft|"
                 r"cover|book|document|scan|manual|drive ?train|damaged|wreck|destroyed|burning|knocked", re.I)
OK_LIC = re.compile(r"^(cc[- ]by|cc0|public domain|pd|attribution|gfdl|fal|ogl|open government)", re.I)

def call(params, tries=6):
    params = dict(params, format="json", formatversion="2")
    url = API + "?" + urllib.parse.urlencode(params)
    delay = 20
    for i in range(10**6):
        time.sleep(3)
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=40) as r:
                raw = r.read().decode("utf-8", "replace")
            if raw.lstrip().startswith("{"):
                return json.loads(raw)
            print("  rate limited, sleeping", delay, flush=True)
        except Exception as e:
            print("  err", e, "sleeping", delay, flush=True)
        time.sleep(delay)
        delay = random.randint(20, 45)
    raise RuntimeError("giving up on " + url)

def cat_exists(title):
    d = call({"action": "query", "titles": title, "prop": "info"})
    p = d["query"]["pages"][0]
    return not p.get("missing", False)

def search_cats(q):
    d = call({"action": "query", "list": "search", "srsearch": q, "srnamespace": 14, "srlimit": 6})
    return [s["title"] for s in d["query"]["search"]]

def members(cat, kind, limit=60):
    out, cont = [], {}
    while True:
        d = call(dict({"action": "query", "list": "categorymembers", "cmtitle": cat,
                       "cmtype": kind, "cmlimit": limit}, **cont))
        out += d["query"]["categorymembers"]
        if "continue" in d and len(out) < 300:
            cont = d["continue"]
        else:
            return out

def file_infos(titles):
    res = []
    for i in range(0, len(titles), 25):
        chunk = titles[i:i + 25]
        d = call({"action": "query", "titles": "|".join(chunk), "prop": "imageinfo",
                  "iiprop": "url|size|mime|extmetadata", "iiurlwidth": 960,
                  "iiextmetadatafilter": "LicenseShortName|Artist|ImageDescription|Categories"})
        for p in d["query"].get("pages", []):
            ii = (p.get("imageinfo") or [None])[0]
            if ii:
                res.append((p["title"], ii))
    return res

def clean(s):
    s = re.sub(r"<[^>]+>", "", s or "")
    return html.unescape(s).strip()

def usable(title, ii):
    if ii.get("mime") != "image/jpeg":
        return None
    w, h = ii["width"], ii["height"]
    if w < 1000 or h < 560 or w / h > 3.2 or w / h < 0.6:
        return None
    if BAD.search(title):
        return None
    em = ii.get("extmetadata", {})
    lic = clean(em.get("LicenseShortName", {}).get("value", ""))
    if not OK_LIC.match(lic):
        return None
    desc = clean(em.get("ImageDescription", {}).get("value", ""))[:160]
    return dict(file=title[len("File:"):], w=w, h=h, thumb=ii["thumburl"], page=ii["descriptionurl"],
                author=clean(em.get("Artist", {}).get("value", ""))[:80] or "Unknown",
                license=lic, desc=desc)

BAD_SUB = re.compile(r"hetzer|jagdpanzer|marder|flak|bergepanzer|munition|ammunition|brummbar|stug|sturmgesch|wespe|hummel|"
                     r"nashorn|replica|model|interior|detail|engine|plans|drawing|in art|in games|video|maintenance|accident|wreck|"
                     r"toy|miniature|crew|people|soldiers|monument|memorial|museum exhibit|signs|stamps|insignia|markings|"
                     r"recovery|bridge|mine ?clear|flamm|crocodile|avre|armoured recovery|arv|ambulance|chassis|prototype drawings|"
                     r"unidentified|trailer|logistics|\bsd\.? ?kfz", re.I)

def cat_files(cat, limit=50):
    """Files directly in `cat`, with image info, in a single API call."""
    d = call({"action": "query", "generator": "categorymembers", "gcmtitle": cat, "gcmtype": "file", "gcmlimit": limit,
              "gcmsort": "timestamp", "prop": "imageinfo", "iiprop": "url|size|mime|extmetadata", "iiurlwidth": 960,
              "iiextmetadatafilter": "LicenseShortName|Artist|ImageDescription"})
    out = []
    for p in d.get("query", {}).get("pages", []):
        ii = (p.get("imageinfo") or [None])[0]
        if ii:
            out.append((p["title"], ii))
    return out

def subcats(cat):
    d = call({"action": "query", "list": "categorymembers", "cmtitle": cat, "cmtype": "subcat", "cmlimit": 200})
    return [m["title"] for m in d["query"]["categorymembers"] if not BAD_SUB.search(m["title"])]

def gather(tank):
    rnd = random.Random(tank["id"])
    for c in tank["cats"]:
        cat = "Category:" + c
        subs = subcats(cat)
        rnd.shuffle(subs)
        buckets = {}
        for src in [cat] + subs[:14]:
            res = cat_files(src)
            got = [u for t, ii in res for u in [usable(t, ii)] if u]
            if got:
                buckets[src] = got
            n = sum(len(v) for v in buckets.values())
            print(f"  [{tank['id']}] {src}: {len(res)} files, {len(got)} usable (total {n})", flush=True)
            if n >= 48:
                break
        # balanced sampling across the category and its variant subcategories
        pick, seen, i = [], set(), 0
        lists = list(buckets.values())
        for l in lists: rnd.shuffle(l)
        while len(pick) < MAX_PER_TANK and any(i < len(l) for l in lists):
            for l in lists:
                if i < len(l) and l[i]["file"] not in seen and len(pick) < MAX_PER_TANK:
                    pick.append(l[i]); seen.add(l[i]["file"])
            i += 1
        print(f"[{tank['id']}] {c}: {len(pick)} candidates from {len(buckets)} categories", flush=True)
        if len(pick) >= 6:
            return dict(category=cat, images=pick)
    return None

def main():
    data = json.loads((ROOT / "data" / "tanks.json").read_text())
    want = set(sys.argv[1:])
    for tank in data["tanks"]:
        if want and tank["id"] not in want:
            continue
        out = CAND / (tank["id"] + ".json")
        if out.exists() and not want:
            continue
        res = gather(tank)
        if res and res["images"]:
            out.write_text(json.dumps(res, indent=1))

if __name__ == "__main__":
    main()
