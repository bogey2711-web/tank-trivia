#!/usr/bin/env python3
"""List sub-categories (with counts) of the verified primary category of given vehicles -> tools/work/subcats.txt"""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import fetch_candidates as f
ver = json.loads((f.ROOT / "tools" / "verified_cats.json").read_text())
out = open(f.ROOT / "tools" / "work" / "subcats.txt", "a")
for arg in sys.argv[1:]:
    vid, _, explicit = arg.partition(":")   # "m1" or "m1:M1 Abrams tanks"
    cs = [dict(cat=explicit, files=0, subs=0)] if explicit else sorted(ver.get(vid, []), key=lambda x: -(x["files"] + 3 * x["subs"]))
    if not cs: out.write(f"{vid}\t(no verified category)\n"); continue
    cat = "Category:" + cs[0]["cat"]
    cont, rows = {}, []
    while True:
        d = f.call(dict({"action": "query", "generator": "categorymembers", "gcmtitle": cat, "gcmtype": "subcat", "gcmlimit": 100, "prop": "categoryinfo"}, **cont))
        for p in d.get("query", {}).get("pages", []):
            ci = p.get("categoryinfo", {}); rows.append((p["title"][9:], ci.get("files", 0), ci.get("subcats", 0)))
        if "continue" in d: cont = d["continue"]
        else: break
    rows.sort()
    out.write(f"{vid}\t{cs[0]['cat']} [{cs[0]['files']}f/{cs[0]['subs']}s]\n")
    for r in rows: out.write(f"   {r[0]} [{r[1]}f/{r[2]}s]\n")
    out.flush()
