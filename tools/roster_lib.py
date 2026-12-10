import re, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import tanks_src as T
from variants_src import VARIANTS

def key(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())

def make_records(cats_for):
    """cats_for(id) -> list of verified Commons categories. Returns (records, dropped_ids)."""
    records, dropped = [], []
    for f in T.TANKS:
        base = {k: f[k] for k in ("country", "eras", "groups", "cls", "turret", "tell")}
        vs = []
        for code, name, aliases, _ in VARIANTS.get(f["id"], []):
            vid = f"{f['id']}_{code}"
            c = cats_for(vid)
            if c:
                vs.append(dict(base, id=vid, name=name, aliases=aliases, family=f["id"], familyName=f["name"],
                               isFamily=False, isVariant=True, cats=c))
        fc = cats_for(f["id"])
        if vs:
            # family aliases must not duplicate a specific variant's names ("T-90A", "M1A2", ...)
            vkeys = {key(x) for v in vs for x in [v["name"]] + v["aliases"]}
            keep = key(f["name"])
            fal = [a for a in f["aliases"] if key(a) == keep or key(a) not in vkeys]
            allc = list(dict.fromkeys(fc + [c for v in vs for c in v["cats"]]))
            records.append(dict(base, id=f["id"], name=f["name"], aliases=fal, family=f["id"], familyName=f["name"],
                                isFamily=True, isVariant=False, cats=allc))
            records.extend(vs)
        elif fc:
            records.append(dict(base, id=f["id"], name=f["name"], aliases=f["aliases"], family=f["id"], familyName=f["name"],
                                isFamily=True, isVariant=True, cats=fc))
        else:
            dropped.append(f["id"])
    return records, dropped
