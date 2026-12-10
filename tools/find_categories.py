#!/usr/bin/env python3
"""For each vehicle, list Commons categories matching its name with file/subcat counts."""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import fetch_candidates as f
ROOT = f.ROOT
data = json.loads((ROOT / "data" / "tanks.json").read_text())
out = open(ROOT / "tools" / "work" / "catsearch.txt", "a")
done = set(l.split("\t")[0] for l in open(ROOT / "tools" / "work" / "catsearch.txt")) if (ROOT / "tools/work/catsearch.txt").exists() else set()
for t in data["tanks"]:
    if t["id"] in done: continue
    q = t["name"]
    d = f.call({"action": "query", "generator": "search", "gsrsearch": q, "gsrnamespace": 14, "gsrlimit": 10,
                "prop": "categoryinfo"})
    rows = []
    for p in d.get("query", {}).get("pages", []):
        ci = p.get("categoryinfo", {})
        rows.append((p.get("index", 99), p["title"], ci.get("files", 0), ci.get("subcats", 0)))
    rows.sort()
    out.write(t["id"] + "\t" + " | ".join(f"{r[1][9:]} [{r[2]}f/{r[3]}s]" for r in rows) + "\n"); out.flush()
