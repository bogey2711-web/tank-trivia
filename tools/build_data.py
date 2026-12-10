#!/usr/bin/env python3
"""Merge roster + candidates + tags into data/vehicles.json and data/images.json.

Tag files: tools/tags/<id>.txt, one line per candidate photo:
   N v d bx0 by0 bx1 by1 | tx0 ty0 tx1 ty1 | m       (all numbers are percent of the photo)
     v: s side, f front, r rear, fq front-3/4, rq rear-3/4, x = reject photo
     d: L/R = direction the vehicle's FRONT points in the photo, - if dead-on front/rear
     b: body box (hull+turret, WITHOUT the gun barrel)   t: turret box or -   m: x of the muzzle tip or -
"""
import json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
WORK = ROOT / "tools" / "work"
TAGS = ROOT / "tools" / "tags"

def pct(x): return None if x in ("-", None) else round(float(x) / 100, 3)

def parse(vid):
    f = TAGS / f"{vid}.txt"
    tags = {}
    if not f.exists(): return tags
    for line in f.read_text().splitlines():
        line = line.split("#")[0].strip()
        if not line: continue
        parts = [p.strip() for p in line.split("|")]
        h = parts[0].split()
        n, v = int(h[0]), h[1]
        if v == "x": tags[n] = None; continue
        d = h[2] if len(h) > 2 and h[2] in "LR" else None
        b = [pct(x) for x in h[3:7]]
        tb = None
        if len(parts) > 1 and parts[1] and parts[1][0] != "-":
            tb = [pct(x) for x in parts[1].split()[:4]]
        m = pct(parts[2]) if len(parts) > 2 and parts[2] else None
        tags[n] = dict(v=v, d=d, b=b, tb=tb, m=m)
    return tags

def main():
    roster = json.loads((ROOT / "data" / "tanks.json").read_text())
    vehicles, images = [], {}
    for t in roster["tanks"]:
        cf = WORK / "candidates" / f"{t['id']}.json"
        if not cf.exists(): continue
        cand = json.loads(cf.read_text())["images"]
        tags = parse(t["id"])
        out = []
        for i, c in enumerate(cand):
            if i not in tags or tags[i] is None: continue
            g = tags[i]
            e = dict(k=c["file"], u=c["thumb"], w=c["w"], h=c["h"], a=c["author"], l=c["license"], p=c["page"], v=g["v"])
            if g["d"]: e["d"] = g["d"]
            e["b"] = g["b"]
            if g["tb"]: e["tb"] = g["tb"]
            if g["m"] is not None: e["m"] = g["m"]
            out.append(e)
        if len(out) >= 3:
            images[t["id"]] = out; vehicles.append(t)
    lk = [l for l in roster["lookalikes"]]
    (ROOT / "data" / "vehicles.json").write_text(json.dumps(dict(vehicles=vehicles, lookalikes=lk), ensure_ascii=False, separators=(",", ":")))
    (ROOT / "data" / "images.json").write_text(json.dumps(images, ensure_ascii=False, separators=(",", ":")))
    tot = sum(len(v) for v in images.values())
    print(f"{len(vehicles)} vehicles, {tot} photos")
    short = [(k, len(v)) for k, v in images.items() if len(v) < 8]
    if short: print("under 8 photos:", short)

if __name__ == "__main__": main()
