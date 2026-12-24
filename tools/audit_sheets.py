#!/usr/bin/env python3
"""
audit_sheets.py - scan every sprite sheet in ..\\Minimon and rank them by how much manual work they probably need.
Nothing is modified. Output (next to this script):
    audit_report.csv     one line per sheet: score + flags
    audit_frames.csv     one line per flagged frame (sheet, row, column, issue, detail)
    audit_preview\\*.png  (--preview N, default 40) the worst sheets with flagged frames outlined
    audit_log.txt        everything that was printed

Checks (all measured at 128px cells, results are % of the cell so they do not depend on resolution):
  EDGE    opaque pixels touching the cell border (frame probably clipped)           -> red box
  STRAY   small loose fragments touching the border (leftover of a neighbouring frame) -> red box
  JITTER  a frame sits away from the smooth path of its row (position / ground line) -> yellow box
  STATIC  rows 1 and 3 (idle, back view) whose frames wander too much                -> yellow box
  HAZE    faint translucent fog far away from the character                          (sheet level)
  SIZE    file bigger than 3 MB                                                      (sheet level)
Usage:  py audit_sheets.py [FOLDER] [--only A,B] [--preview 40] [--size 3.0]
"""
import argparse, csv, sys, time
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
    _log = open(_here / "audit_log.txt", "w", encoding="utf-8")
    sys.stdout = Tee(sys.__stdout__, _log); sys.stderr = Tee(sys.__stderr__, _log)
    print("audit_sheets.py started | python", sys.version.split()[0], flush=True)

try:
    import numpy as np
    from PIL import Image, ImageDraw
    from scipy import ndimage as ndi
    Image.MAX_IMAGE_PIXELS = None
except Exception as _e:
    print("IMPORT ERROR:", repr(_e)); print("Fix:  py -m pip install pillow numpy scipy"); sys.exit(2)

ROWS = ["Idle", "Walk", "Back", "Attack", "Hurt", "Die"]
CELL = 128

def layout(W, H):
    if H % 6: return None
    cell = H // 6
    if cell < 100: return None
    if W % cell == 0: return cell, W // cell
    cols = round(W / cell)
    if cols >= 6 and abs(W - cols * cell) <= 0.02 * W: return cell, cols
    return None

def smooth_resid(v):
    v = np.asarray(v, float)
    if len(v) < 4: return np.zeros(len(v))
    p = np.r_[v[0], v, v[-1]]
    return v - (0.25 * p[:-2] + 0.5 * p[1:-1] + 0.25 * p[2:])

def analyse(path, size_limit):
    im = Image.open(path); W, H = im.size
    lay = layout(W, H)
    res = dict(file=path.name, size_mb=round(path.stat().st_size / 1e6, 2), layout=f"{W}x{H}", flags=[], frames=[], score=0)
    if lay is None:
        res["layout"] += " (grid not recognised)"; res["flags"].append("LAYOUT?"); res["score"] += 5; return res
    cell, cols = lay
    res["layout"] += f" ({cols}x6 of {cell}px)"
    small = im.convert("RGBA").resize((cols * CELL, 6 * CELL), Image.BOX)
    a = np.array(small); A = a[..., 3]
    if res["size_mb"] > size_limit: res["flags"].append("SIZE"); res["score"] += 1
    edge, stray = [], []
    X = [[None] * cols for _ in range(6)]; Y = [[None] * cols for _ in range(6)]
    far_haze = 0; tot = 0; semi = 0; solid = 0
    for r in range(6):
        for c in range(cols):
            sl = (slice(r * CELL, (r + 1) * CELL), slice(c * CELL, (c + 1) * CELL))
            al = A[sl]; m = al > 60; solid_px = al >= 160
            tot += m.size
            semi += int(((al > 40) & (al <= 200)).sum()); solid += int((al > 200).sum())
            core = al >= 120
            if core.any():
                d = ndi.distance_transform_edt(~core)
                far_haze += int(((al > 0) & (al <= 48) & (d > 7)).sum())
            if not m.any(): continue
            lab, n = ndi.label(ndi.binary_dilation(m, iterations=2), structure=np.ones((3, 3)))
            main = int(np.argmax(ndi.sum(m, lab, range(1, n + 1)))) + 1
            body = m & (lab == main); ys, xs = np.where(body)
            X[r][c] = 0.5 * (xs.mean() + 0.5 * (xs.min() + xs.max())); Y[r][c] = np.percentile(ys, 97)
            sides = {"L": int(solid_px[:, 0].sum()), "R": int(solid_px[:, -1].sum()), "T": int(solid_px[0].sum()), "B": int(solid_px[-1].sum())}
            hit = {k: v for k, v in sides.items() if v >= 3}
            if hit: edge.append((r, c, hit))
            for i in range(1, n + 1):
                if i == main: continue
                comp = m & (lab == i) & solid_px; yy, xx = np.where(comp)
                if comp.any() and comp.sum() < 400 and (xx.min() == 0 or xx.max() == CELL - 1 or yy.min() == 0 or yy.max() == CELL - 1):
                    stray.append((r, c, int(comp.sum()))); break
    for r, c, hit in edge:
        res["frames"].append((r, c, "EDGE", ",".join(f"{k}{v}" for k, v in hit.items()))); 
    for r, c, s in stray: res["frames"].append((r, c, "STRAY", f"{s}px fragment at the border"))
    n_edge = len(edge); n_stray = len(stray)
    if n_edge: res["flags"].append(f"EDGE x{n_edge}"); res["score"] += min(n_edge, 8)
    if n_stray: res["flags"].append(f"STRAY x{n_stray}"); res["score"] += 2 * n_stray
    jit_rows = []; stat_rows = []
    for r in range(6):
        idx = [c for c in range(cols) if X[r][c] is not None]
        if len(idx) < 5: continue
        xs = np.array([X[r][c] for c in idx]); ys = np.array([Y[r][c] for c in idx])
        rx, ry = smooth_resid(xs), smooth_resid(ys)
        for k, c in enumerate(idx):
            jx, jy = abs(rx[k]) / CELL * 100, abs(ry[k]) / CELL * 100
            if jx > 4.0 or jy > 3.5:
                res["frames"].append((r, c, "JITTER", f"off the row's smooth path by x {rx[k]/CELL*100:+.1f}% y {ry[k]/CELL*100:+.1f}% of the cell"))
                jit_rows.append(ROWS[r])
        if r in (0, 2):
            rng_x = np.ptp(xs) / CELL * 100
            if rng_x > 7.0:
                stat_rows.append(ROWS[r])
                far = int(np.argmax(np.abs(xs - np.median(xs))))
                res["frames"].append((r, idx[far], "STATIC", f"{ROWS[r]} row wanders {rng_x:.0f}% of the cell horizontally"))
    if jit_rows: res["flags"].append("JITTER " + "/".join(sorted(set(jit_rows)))); res["score"] += 2 * len(jit_rows)
    if stat_rows: res["flags"].append("STATIC " + "/".join(stat_rows)); res["score"] += 3 * len(stat_rows)
    res["far_haze_pct"] = round(100 * far_haze / max(tot, 1), 1); res["semi_ratio"] = round(semi / max(solid, 1), 2)
    if res["far_haze_pct"] > 2.0: res["flags"].append(f"HAZE {res['far_haze_pct']}%"); res["score"] += 3
    if res["semi_ratio"] > 0.45: res["flags"].append(f"FOG-NEAR {res['semi_ratio']}"); res["score"] += 2
    res["_cols"] = cols; res["_cell"] = cell
    return res

def preview(path, res, outdir):
    cols = res["_cols"]; im = Image.open(path).convert("RGBA")
    scale = 1024 / im.width; sm = im.resize((1024, int(im.height * scale)), Image.LANCZOS)
    b = Image.new("RGBA", sm.size, (40, 44, 60, 255)); b.alpha_composite(sm); b = b.convert("RGB"); d = ImageDraw.Draw(b)
    cw = sm.width / cols; ch = sm.height / 6
    for i in range(1, cols): d.line([(i * cw, 0), (i * cw, sm.height)], fill=(90, 90, 120), width=1)
    for j in range(1, 6): d.line([(0, j * ch), (sm.width, j * ch)], fill=(90, 90, 120), width=1)
    colour = {"EDGE": (255, 60, 60), "STRAY": (255, 60, 60), "JITTER": (255, 230, 0), "STATIC": (255, 230, 0)}
    seen = {}
    for r, c, kind, _ in res["frames"]:
        d.rectangle([c * cw + 2, r * ch + 2, (c + 1) * cw - 3, (r + 1) * ch - 3], outline=colour[kind], width=3)
        k = seen.get((r, c), 0); seen[(r, c)] = k + 1
        d.text((c * cw + 6, r * ch + 5 + 11 * k), kind, fill=colour[kind])
    outdir.mkdir(exist_ok=True); b.save(outdir / (path.stem + ".png"))

def main():
    here = Path(__file__).resolve().parent
    ap = argparse.ArgumentParser()
    ap.add_argument("folder", nargs="?", default=str(here.parent / "Minimon"))
    ap.add_argument("--only", default=""); ap.add_argument("--preview", type=int, default=40); ap.add_argument("--size", type=float, default=3.0)
    a = ap.parse_args()
    folder = Path(a.folder); only = {x.strip().lower() for x in a.only.split(",") if x.strip()}
    files = sorted(p for p in folder.glob("*.png") if not only or p.stem.lower() in only)
    if not files: print("No PNG files in", folder); return 1
    print(f"Auditing {len(files)} sheets in {folder}\n", flush=True)
    results = []; t0 = time.time()
    for i, p in enumerate(files, 1):
        try: r = analyse(p, a.size)
        except Exception as e: r = dict(file=p.name, size_mb=round(p.stat().st_size / 1e6, 2), layout="?", flags=["ERROR " + repr(e)], frames=[], score=99)
        results.append(r)
        print(f"[{i:3d}/{len(files)}] {p.name:22s} score {r['score']:3d}  {'; '.join(r['flags']) or 'clean'}", flush=True)
    results.sort(key=lambda r: -r["score"])
    with open(here / "audit_report.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f); w.writerow(["file", "score", "size_MB", "layout", "far_haze_pct", "semi_ratio", "flags"])
        for r in results: w.writerow([r["file"], r["score"], r["size_mb"], r["layout"], r.get("far_haze_pct", ""), r.get("semi_ratio", ""), "; ".join(r["flags"])])
    with open(here / "audit_frames.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f); w.writerow(["file", "row", "row_name", "frame", "issue", "detail"])
        for r in results:
            for rr, c, kind, det in r["frames"]: w.writerow([r["file"], rr + 1, ROWS[rr], c + 1, kind, det])
    pdir = here / "audit_preview"
    for r in [x for x in results if x["frames"] and "_cols" in x][:a.preview]:
        try: preview(folder / r["file"], r, pdir)
        except Exception as e: print("preview failed for", r["file"], repr(e))
    clean = sum(1 for r in results if r["score"] == 0)
    print(f"\nDone in {time.time()-t0:.0f}s.  clean: {clean}  with findings: {len(results)-clean}")
    print("\nWorst 25 (check these first):")
    for r in results[:25]: print(f"  {r['score']:3d}  {r['file']:22s} {'; '.join(r['flags'])}")
    print(f"\nReports: {here/'audit_report.csv'}\n         {here/'audit_frames.csv'}\n         {pdir} (outlined previews)")
    return 0

if __name__ == "__main__":
    try: code = main()
    except Exception:
        import traceback; traceback.print_exc(); code = 1
    print("exit code", code, flush=True); sys.exit(code)
