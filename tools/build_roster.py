#!/usr/bin/env python3
"""Roster (families + variants) + verified Commons categories -> data/tanks.json.
Vehicles / variants with no verified Commons category are dropped, so the app never guesses at photos."""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import tanks_src as T
from roster_lib import make_records
ROOT = pathlib.Path(__file__).resolve().parent.parent
ver = json.loads((ROOT / "tools" / "verified_cats.json").read_text())

def cats_for(vid):
    c = sorted(ver.get(vid, []), key=lambda x: -(x["files"] + 3 * x["subs"]))
    return [x["cat"] for x in c]

records, dropped = make_records(cats_for)
(ROOT / "data" / "tanks.json").write_text(json.dumps(
    dict(tanks=records, lookalikes=[dict(id=i, name=n, members=m) for i, n, m in T.LOOKALIKES]), ensure_ascii=False, separators=(",", ":")))
nf = sum(1 for r in records if r["isFamily"]); nv = sum(1 for r in records if r["isVariant"])
print(f"{len(records)} records: {nf} family-level, {nv} variant-level")
print("dropped (no verified category):", dropped)
