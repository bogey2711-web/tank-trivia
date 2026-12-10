#!/usr/bin/env python3
"""Check category-name guesses against Commons in batches of 50 (one API call each).
Reads tools/cat_guesses.json  {vehicle_id: [category names]}  ->  tools/verified_cats.json
{vehicle_id: [{"cat": name, "files": n, "subs": n}, ...]}  (only categories that exist and are non-empty)"""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import fetch_candidates as f
ROOT = f.ROOT
guesses = json.loads((ROOT / "tools" / "cat_guesses.json").read_text())
outp = ROOT / "tools" / "verified_cats.json"
known = json.loads(outp.read_text()) if outp.exists() else {}
cache = json.loads((ROOT / "tools/work/catinfo_cache.json").read_text()) if (ROOT / "tools/work/catinfo_cache.json").exists() else {}
titles = sorted({"Category:" + c for v in guesses.values() for c in v} - set(cache))
print(len(titles), "titles to check", flush=True)
for i in range(0, len(titles), 50):
    chunk = titles[i:i + 50]
    d = f.call({"action": "query", "titles": "|".join(chunk), "prop": "categoryinfo", "redirects": 1})
    pages = d["query"]["pages"]
    for p in pages:
        ci = p.get("categoryinfo", {})
        cache[p["title"]] = None if p.get("missing") else {"files": ci.get("files", 0), "subs": ci.get("subcats", 0)}
    for t in chunk:  # titles normalised by the API: mark any we did not get back as unknown-missing
        cache.setdefault(t, None)
    (ROOT / "tools/work/catinfo_cache.json").write_text(json.dumps(cache))
    print("checked", min(i + 50, len(titles)), flush=True)
res = {}
for vid, cs in guesses.items():
    ok = []
    for c in cs:
        info = cache.get("Category:" + c)
        if info and info["files"] + info["subs"] > 0:
            ok.append(dict(cat=c, files=info["files"], subs=info["subs"]))
    res[vid] = ok
outp.write_text(json.dumps(res, indent=1, ensure_ascii=False))
print("verified for", sum(1 for v in res.values() if v), "of", len(res), "vehicles")
