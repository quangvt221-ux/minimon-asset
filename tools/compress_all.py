#!/usr/bin/env python3
"""
compress_all.py - shrink Minimon sprite sheets under a size target. Layout is never changed
(8 columns x 6 rows). Original files are copied to a backup folder first and keep their names.

Usage (run from the tools folder):
    python compress_all.py                      # process ..\\Minimon with target 3.0 MB
    python compress_all.py --dry-run            # only report what would happen
    python compress_all.py --target 2.5
    python compress_all.py --only Ageutro,Aquavi
    python compress_all.py "D:\\some\\other\\folder"

Everything printed is also written to compress_log.txt (same folder as this script).

What it does for every PNG that is bigger than the target:
  * sheets with 512px (or bigger) cells are halved to 256px cells (premultiplied Lanczos) and get a light edge clean-up
  * pixels with alpha 1-8 (invisible haze) are removed, colour of fully transparent pixels is zeroed
  * colour depth is lowered 8 -> 7 -> 6 -> 5 bits per channel ONLY as far as needed to reach the target
Files with an unusual layout are never touched, only reported.
"""
import argparse, csv, io, os, shutil, sys, time
from pathlib import Path

class Tee:
    """print to the console AND to a log file"""
    def __init__(self, *streams):
        self.streams = streams
    def write(self, x):
        for f in self.streams:
            try:
                f.write(x); f.flush()
            except Exception:
                pass
    def flush(self):
        for f in self.streams:
            try:
                f.flush()
            except Exception:
                pass

if __name__ == "__main__":
    _here = Path(__file__).resolve().parent
    _log = open(_here / "compress_log.txt", "w", encoding="utf-8")
    sys.stdout = Tee(sys.__stdout__, _log)
    sys.stderr = Tee(sys.__stderr__, _log)
    print("compress_all.py started | python", sys.version.split()[0], "| script folder:", _here, flush=True)

try:
    import numpy as np
    from PIL import Image, ImageFilter
    Image.MAX_IMAGE_PIXELS = None
except Exception as _e:
    print("IMPORT ERROR (missing library?):", repr(_e))
    print("Fix:  py -m pip install pillow numpy scipy")
    sys.exit(2)

def quant(arr, bits):
    p = arr.copy()
    if bits < 8:
        m = (0xFF << (8 - bits)) & 0xFF
        step = (1 << (8 - bits)) >> 1
        p[..., :3] = (p[..., :3] & np.uint8(m)) | np.uint8(step)
        p[..., 3] = np.where(p[..., 3] >= 250, 255, p[..., 3] & np.uint8(0xFC))
    p[..., :3] = np.where(p[..., 3:4] > 0, p[..., :3], 0)
    return p

def encode(arr):
    b = io.BytesIO()
    Image.fromarray(arr, "RGBA").save(b, "PNG", optimize=True)
    return b.getvalue()

def edge_clean(arr):
    """remove light halos (recolour the edge ring from the solid interior) + gentle alpha smoothing + light sharpen"""
    from scipy import ndimage as ndi
    a = arr.astype(np.float32)
    rgb, A = a[..., :3], a[..., 3] / 255.0
    H, W = A.shape
    cell = W // 8
    out_rgb, out_A = rgb.copy(), A.copy()
    for r in range(H // cell):
        for c in range(8):
            sl = (slice(r * cell, (r + 1) * cell), slice(c * cell, (c + 1) * cell))
            al = A[sl]; col = rgb[sl].copy()
            dist = ndi.distance_transform_edt(al > 0.05)
            core = (al > 0.9) & (dist >= 2)
            if core.any():
                d, (iy, ix) = ndi.distance_transform_edt(~core, return_indices=True)
                ring = (al > 0) & ~core & (d <= 3)
                col = np.where(ring[..., None], col[iy, ix], col)
            al2 = ndi.gaussian_filter(al, 0.45)
            al2 = np.clip((al2 - 0.06) / 0.88, 0, 1)
            al2 = np.where(al > 0.97, np.maximum(al2, 0.97), al2)
            out_rgb[sl] = col; out_A[sl] = al2
    rgb_img = Image.fromarray(np.clip(out_rgb, 0, 255).astype(np.uint8), "RGB").filter(
        ImageFilter.UnsharpMask(radius=0.8, percent=35, threshold=2))
    al8 = np.clip(np.round(out_A * 255), 0, 255).astype(np.uint8)
    return np.dstack([np.array(rgb_img), al8])

def process(path, target, dry, backup_dir, force_clean):
    size0 = path.stat().st_size
    if size0 <= target:
        return "skip", "already under target", size0, size0, ""
    im = Image.open(path)
    W, H = im.size
    if W % 8 != 0 or H * 8 != W * 6:
        return "SKIP-CHECK", f"unusual layout {W}x{H} (expected 8 columns x 6 rows of square cells) - not touched", size0, size0, ""
    cell = W // 8
    if cell < 256 or cell % 256 != 0:
        return "SKIP-CHECK", f"cell size {cell}px is not 256 or a multiple of 256 - not touched", size0, size0, ""
    factor = cell // 256
    rgba = im.convert("RGBA")
    if factor > 1:
        rgba = rgba.convert("RGBa").resize((W // factor, H // factor), Image.LANCZOS).convert("RGBA")
    arr = np.array(rgba)
    arr[..., 3] = np.where(arr[..., 3] <= 8, 0, arr[..., 3])
    if factor > 1 or force_clean:
        try:
            arr = edge_clean(arr)
        except ImportError:
            print("      (scipy not installed: edge clean-up skipped. Run: py -m pip install scipy)")
    best = None
    for bits in (8, 7, 6, 5):
        data = encode(quant(arr, bits))
        best = (bits, data)
        if len(data) <= target:
            break
    bits, data = best
    note = f"{bits}-bit colour" + (f", halved {cell}->256px cells" if factor > 1 else "")
    if len(data) >= size0:
        return "SKIP-CHECK", "result would not be smaller - not touched", size0, size0, note
    status = "ok" if len(data) <= target else "STILL-ABOVE-TARGET"
    if not dry:
        backup_dir.mkdir(parents=True, exist_ok=True)
        bk = backup_dir / path.name
        if not bk.exists():
            shutil.copy2(path, bk)
        tmp = path.with_suffix(".tmp_compress")
        tmp.write_bytes(data)
        os.replace(tmp, path)
    return status, note, size0, len(data), note

def main():
    here = Path(__file__).resolve().parent
    ap = argparse.ArgumentParser()
    ap.add_argument("folder", nargs="?", default=str(here.parent / "Minimon"))
    ap.add_argument("--target", type=float, default=3.0, help="target size in MB (default 3.0)")
    ap.add_argument("--dry-run", action="store_true", help="report only, change nothing")
    ap.add_argument("--clean", action="store_true", help="also run the edge clean-up on sheets that are already 256px")
    ap.add_argument("--only", default="", help="comma separated names without .png")
    ap.add_argument("--backup", default=str(here.parent.parent / (here.parent.name + "_backup_original")))   # OUTSIDE the git repo
    a = ap.parse_args()
    folder = Path(a.folder); backup = Path(a.backup); target = a.target * 1_000_000
    only = {x.strip().lower() for x in a.only.split(",") if x.strip()}
    print("Looking in:", folder, "| exists:", folder.exists(), flush=True)
    files = sorted(p for p in folder.glob("*.png") if not only or p.stem.lower() in only)
    if not files:
        print("No PNG files found in", folder); return 1
    print(f"Folder : {folder}\nBackup : {backup}\nTarget : {a.target} MB   Mode: {'DRY RUN (no changes)' if a.dry_run else 'REAL RUN'}\nFiles  : {len(files)}\n", flush=True)
    rows = []; t0 = time.time(); saved = 0
    for i, p in enumerate(files, 1):
        try:
            status, msg, s0, s1, note = process(p, target, a.dry_run, backup, a.clean)
        except Exception as e:
            status, msg, s0, s1, note = "ERROR", repr(e), p.stat().st_size, p.stat().st_size, ""
        saved += max(0, s0 - s1)
        print(f"[{i:3d}/{len(files)}] {p.name:22s} {status:19s} {s0/1e6:6.2f} -> {s1/1e6:6.2f} MB  {msg}", flush=True)
        rows.append([p.name, status, round(s0 / 1e6, 2), round(s1 / 1e6, 2), msg])
    rep = here / ("compress_report_dryrun.csv" if a.dry_run else "compress_report.csv")
    with open(rep, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f); w.writerow(["file", "status", "before_MB", "after_MB", "note"]); w.writerows(rows)
    cnt = lambda s: sum(1 for r in rows if r[1] == s)
    print(f"\nDone in {time.time()-t0:.0f}s. ok: {cnt('ok')}  skipped (already small): {cnt('skip')}  "
          f"still above target: {cnt('STILL-ABOVE-TARGET')}  need manual check: {cnt('SKIP-CHECK')}  errors: {cnt('ERROR')}")
    print(f"Space {'that would be ' if a.dry_run else ''}saved: {saved/1e6:.0f} MB\nReport: {rep}")
    return 0

if __name__ == "__main__":
    try:
        code = main()
    except Exception:
        import traceback
        traceback.print_exc()
        code = 1
    print("exit code", code, flush=True)
    sys.exit(code)
