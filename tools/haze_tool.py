#!/usr/bin/env python3
"""
haze_tool.py - find and remove the light, translucent "fog blocks" that were left behind by a bad background removal.

    py haze_tool.py                    SCAN: rank all sheets by amount of fog (changes nothing)
    py haze_tool.py --clean            CLEAN every sheet that is flagged (backup first)
    py haze_tool.py --clean --only Solvi,Eacheft
    py haze_tool.py --threshold 2.0    flag sheets whose fog is more than 2% of the pixels (default 3.0)
    py haze_tool.py --dry-run --clean  show what would be cleaned

Outputs (next to this script): haze_report.csv, haze_log.txt, haze_preview\\<sheet>.png
(preview = original on dark | cleaned on dark | cleaned on green)

How it decides what is fog: solid pixels (alpha >= 220) form the character. Pixels that are translucent AND light
coloured AND further than 3px from the character are fog; they are faded out over the next ~7px, so the thin
anti-aliased edge of the character is kept. Colour and alpha limits are measured per sheet. Cells that have almost no
solid pixels (ghost-like / empty frames) are never touched.
"""
import argparse, csv, io, os, shutil, sys, time
from pathlib import Path

class Tee:
    def __init__(self, *s): self.s = s
    def write(self, x):
        for f in self.s:
            try: f.write(x); f.flush()
            except Exception: pass
    def flush(self):
        for f in self.s:
            try: f.flush()
            except Exception: pass

if __name__ == "__main__":
    _here = Path(__file__).resolve().parent
    _log = open(_here / "haze_log.txt", "w", encoding="utf-8")
    sys.stdout = Tee(sys.__stdout__, _log); sys.stderr = Tee(sys.__stderr__, _log)
    print("haze_tool.py started | python", sys.version.split()[0], flush=True)

try:
    import numpy as np
    from PIL import Image
    from scipy import ndimage as ndi
    Image.MAX_IMAGE_PIXELS = None
except Exception as _e:
    print("IMPORT ERROR:", repr(_e)); print("Fix:  py -m pip install pillow numpy scipy"); sys.exit(2)

CORE = 220          # alpha of solid pixels
KEEP_PX = 3         # edge ring that is always kept
FADE_PX = 7         # fog fades out over this distance
MIN_CORE_FRAC = 0.01

def measure(arr):
    """returns dict with fog percentage and automatic thresholds; also the distance map"""
    A = arr[..., 3].astype(np.int16); mn = arr[..., :3].min(2).astype(np.int16)
    core = A >= CORE
    d = ndi.distance_transform_edt(~core) if core.any() else np.full(A.shape, 999.0)
    far = (A > 8) & (A <= 215) & (d > 12)
    n_far = int(far.sum())
    if n_far > 500:
        white_thr = int(np.clip(np.percentile(mn[far], 10) - 25, 90, 175))
        max_alpha = int(np.clip(np.percentile(A[far], 97) + 20, 120, 235))
    else:
        white_thr, max_alpha = 150, 215
    fog = (A > 8) & (A <= max_alpha) & (mn >= white_thr) & (d > KEEP_PX + 3)
    return dict(pct=100.0 * fog.sum() / A.size, white_thr=white_thr, max_alpha=max_alpha, d=d, fog=fog, core=core)

def clean(arr, m):
    out = arr.copy()
    A = arr[..., 3].astype(np.float32); mn = arr[..., :3].min(2).astype(np.int16)
    d = m["d"]
    haze = (A > 8) & (A <= m["max_alpha"]) & (mn >= m["white_thr"])
    f = np.where(haze, np.clip(1 - (d - KEEP_PX) / FADE_PX, 0, 1), 1.0)
    H, W = A.shape; cell = max(64, H // 6)
    for y in range(0, H, cell):                    # never touch tiles that have (almost) no solid pixels
        for x in range(0, W, cell):
            if m["core"][y:y + cell, x:x + cell].mean() < MIN_CORE_FRAC:
                f[y:y + cell, x:x + cell] = 1.0
    out[..., 3] = (A * f).astype(np.uint8)
    out[..., :3] = np.where(out[..., 3:4] > 0, out[..., :3], 0)
    return out

def encode(arr):
    b = io.BytesIO(); Image.fromarray(arr, "RGBA").save(b, "PNG", optimize=True); return b.getvalue()

def onbg(im, bg):
    b = Image.new("RGBA", im.size, bg + (255,)); b.alpha_composite(im); return b.convert("RGB")

def preview(path, before, after, outdir):
    H, W = before.shape[:2]; cell = H // 6
    box = (0, 0, min(cell, W), cell)
    o = Image.fromarray(before, "RGBA").crop(box); c = Image.fromarray(after, "RGBA").crop(box)
    tiles = [onbg(o, (40, 44, 60)), onbg(c, (40, 44, 60)), onbg(c, (70, 140, 90))]
    s = 360; m = Image.new("RGB", (3 * s, s))
    for i, t in enumerate(tiles): m.paste(t.resize((s, s), Image.LANCZOS), (i * s, 0))
    outdir.mkdir(exist_ok=True); m.save(outdir / (path.stem + ".png"))

def main():
    here = Path(__file__).resolve().parent
    ap = argparse.ArgumentParser()
    ap.add_argument("folder", nargs="?", default=str(here.parent / "Minimon"))
    ap.add_argument("--clean", action="store_true"); ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--only", default=""); ap.add_argument("--threshold", type=float, default=3.0)
    ap.add_argument("--backup", default=str(here.parent.parent / (here.parent.name + "_backup_original")))
    a = ap.parse_args()
    folder = Path(a.folder); backup = Path(a.backup)
    only = {x.strip().lower() for x in a.only.split(",") if x.strip()}
    files = sorted(p for p in folder.glob("*.png") if not only or p.stem.lower() in only)
    if not files: print("No PNG files in", folder); return 1
    print(f"{'CLEAN' if a.clean else 'SCAN'}{' (dry run)' if a.dry_run else ''}: {len(files)} sheets in {folder}; fog threshold {a.threshold}% of pixels\n", flush=True)
    rows = []; t0 = time.time()
    for i, p in enumerate(files, 1):
        try:
            im = Image.open(p).convert("RGBA"); arr = np.array(im)
            m = measure(arr); flagged = m["pct"] > a.threshold
            status = "FOG" if flagged else "ok"; size0 = p.stat().st_size; size1 = size0; note = ""
            if a.clean and flagged:
                new = clean(arr, m); m2 = measure(new)
                data = encode(new); size1 = len(data)
                note = f"fog {m['pct']:.1f}% -> {m2['pct']:.1f}%  (colour>={m['white_thr']}, alpha<={m['max_alpha']})"
                preview(p, arr, new, here / "haze_preview")
                if not a.dry_run:
                    backup.mkdir(parents=True, exist_ok=True)
                    bk = backup / p.name
                    if not bk.exists(): shutil.copy2(p, bk)
                    tmp = p.with_suffix(".tmp_haze"); tmp.write_bytes(data); os.replace(tmp, p)
                status = "CLEANED" if not a.dry_run else "would-clean"
            print(f"[{i:3d}/{len(files)}] {p.name:22s} fog {m['pct']:5.1f}%  {status:11s} {size0/1e6:5.2f} -> {size1/1e6:5.2f} MB  {note}", flush=True)
            rows.append([p.name, round(m["pct"], 1), status, round(size0 / 1e6, 2), round(size1 / 1e6, 2), note])
        except Exception as e:
            print(f"[{i:3d}/{len(files)}] {p.name:22s} ERROR {e!r}", flush=True); rows.append([p.name, "", "ERROR", "", "", repr(e)])
    rows.sort(key=lambda r: -(r[1] if isinstance(r[1], float) else -1))
    rep = here / "haze_report.csv"
    with open(rep, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f); w.writerow(["file", "fog_pct", "status", "before_MB", "after_MB", "note"]); w.writerows(rows)
    nflag = sum(1 for r in rows if isinstance(r[1], float) and r[1] > a.threshold)
    print(f"\nDone in {time.time()-t0:.0f}s. Sheets with fog above {a.threshold}%: {nflag} of {len(rows)}")
    print("Most fog:"); [print(f"  {r[1]:5.1f}%  {r[0]}") for r in rows[:15] if isinstance(r[1], float)]
    print(f"\nReport : {rep}" + (f"\nPreview: {here/'haze_preview'}" if a.clean else "\n(to clean the flagged sheets run: py haze_tool.py --clean)"))
    return 0

if __name__ == "__main__":
    try: code = main()
    except Exception:
        import traceback; traceback.print_exc(); code = 1
    print("exit code", code, flush=True); sys.exit(code)
