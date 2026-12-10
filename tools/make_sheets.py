#!/usr/bin/env python3
"""Download 500px thumbs for candidate photos and build one numbered contact sheet per vehicle
(with a 10% grid) so views/boxes can be tagged by eye.  Usage: make_sheets.py [id ...]"""
import json, pathlib, sys, time, urllib.request, random, re
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parent.parent
WORK = ROOT / "tools" / "work"
UA = "TankTriviaBuilder/1.0 (educational quiz project; GitHub Pages)"
CW, CH, COLS = 400, 250, 4

def fetch(url, dest):
    if dest.exists() and dest.stat().st_size > 2000:
        return True
    delay = 10
    for _ in range(40):
        time.sleep(1.0)
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=40) as r:
                data = r.read()
            if data[:2] == b"\xff\xd8":
                dest.write_bytes(data); return True
        except Exception as e:
            code = getattr(e, "code", None)
            if code in (404, 400):
                return False
        time.sleep(delay); delay = random.randint(10, 30)
    return False

def sheet(vid):
    cand = json.loads((WORK / "candidates" / f"{vid}.json").read_text())["images"]
    tdir = WORK / "thumbs" / vid; tdir.mkdir(parents=True, exist_ok=True)
    cells = []
    for i, im in enumerate(cand):
        url = re.sub(r"/\d+px-", "/500px-", im["thumb"])
        ok = fetch(url, tdir / f"{i}.jpg")
        cells.append((i, tdir / f"{i}.jpg" if ok else None))
    rows = (len(cells) + COLS - 1) // COLS
    S = Image.new("RGB", (COLS * CW, rows * CH), (20, 20, 20))
    d = ImageDraw.Draw(S)
    font = ImageFont.load_default(size=22)
    small = ImageFont.load_default(size=11)
    for i, p in cells:
        cx, cy = (i % COLS) * CW, (i // COLS) * CH
        if p:
            im = Image.open(p).convert("RGB"); im.thumbnail((CW - 4, CH - 4))
            ox, oy = cx + 2, cy + 2
            S.paste(im, (ox, oy)); w, h = im.size
            for k in range(1, 10):   # 10% grid
                x = ox + w * k // 10; y = oy + h * k // 10
                col = (255, 255, 0) if k == 5 else (255, 255, 255)
                d.line([(x, oy), (x, oy + h)], fill=col + (0,), width=1) if False else None
                d.line([(x, oy), (x, oy + 5)], fill=col, width=1); d.line([(x, oy + h - 5), (x, oy + h)], fill=col, width=1)
                d.line([(ox, y), (ox + 5, y)], fill=col, width=1); d.line([(ox + w - 5, y), (ox + w, y)], fill=col, width=1)
                for xx in range(ox, ox + w, 6): d.point((xx, y), fill=(255, 255, 255)) if k % 5 == 0 else None
                for yy in range(oy, oy + h, 6): d.point((x, yy), fill=(255, 255, 255)) if k % 5 == 0 else None
            for k in (2, 4, 6, 8):
                d.text((ox + w * k // 10 - 6, oy + h - 14), str(k * 10), fill=(255, 255, 0), font=small)
                d.text((ox + 2, oy + h * k // 10 - 6), str(k * 10), fill=(255, 255, 0), font=small)
        d.rectangle([cx, cy, cx + 34, cy + 28], fill=(200, 0, 0))
        d.text((cx + 4, cy + 2), str(i), fill=(255, 255, 255), font=font)
    out = WORK / "sheets"; out.mkdir(exist_ok=True)
    S.save(out / f"{vid}.jpg", quality=82)
    print("sheet", vid, len(cells))

if __name__ == "__main__":
    ids = sys.argv[1:] or [p.stem for p in sorted((WORK / "candidates").glob("*.json"))]
    for v in ids: sheet(v)
