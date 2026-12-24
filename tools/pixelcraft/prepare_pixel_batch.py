#!/usr/bin/env python3
"""Create a non-destructive AI conversion queue for Minimon -> Pixcelmon.

This tool does NOT downscale or recolor images. It prepares one AI redraw task per
HD source that has no same-named Pixel output, preserving the original assets.
"""
from __future__ import annotations
import argparse, csv, json
from pathlib import Path

PROMPT = """Restyle the supplied Minimon spritesheet as TRUE PIXEL ART.
Treat the source sheet as the sole design and animation reference. Preserve the exact
8-column x 6-row frame order, all 48 distinct poses, facing directions, timing/progression,
silhouette, species identity, palette identity, accessories and held props. Redraw every
frame with deliberate pixel clusters, crisp pixel edges and controlled pixel shading;
do NOT merely resize, blur, posterize or apply a pixel filter to the HD image.
Output exactly 8 columns x 6 rows, each cell exactly 64x64 px, total canvas 512x384 px.
Keep every frame centered consistently, preserve a stable ground anchor and scale, and
leave at least 6 transparent pixels on all four sides of every cell. Use true RGBA
transparency from the start; no black/white/colored matte, no checkerboard, no grid lines,
no labels, no frame borders. Do not crop, merge, reorder, duplicate or omit frames.
Keep attack row character-only unless source explicitly contains VFX that belong to it;
preserve all existing source effects/expressions in their original frames.
Return a clean game-ready PNG spritesheet only."""

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source-dir",type=Path,default=Path("Minimon"))
    p.add_argument("--target-dir",type=Path,default=Path("Pixcelmon"))
    p.add_argument("--out-dir",type=Path,default=Path("build/pixelcraft"))
    a=p.parse_args()
    if not a.source_dir.is_dir(): raise SystemExit(f"Source directory not found: {a.source_dir}")
    a.out_dir.mkdir(parents=True,exist_ok=True)
    sources=sorted(x for x in a.source_dir.iterdir() if x.is_file() and x.suffix.lower()==".png")
    tasks=[]
    for src in sources:
        dst=a.target_dir/(src.stem+".png")
        tasks.append({"name":src.stem,"source":str(src),"target":str(dst),
                      "status":"already_exists" if dst.exists() else "pending_ai_redraw",
                      "profile":"pixel-64","prompt":PROMPT})
    (a.out_dir/"pixel_conversion_queue.json").write_text(json.dumps(tasks,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with (a.out_dir/"pixel_conversion_queue.csv").open("w",newline="",encoding="utf-8-sig") as f:
        w=csv.DictWriter(f,fieldnames=["name","source","target","status","profile"]);w.writeheader()
        for t in tasks:w.writerow({k:t[k] for k in w.fieldnames})
    pending=sum(t["status"]=="pending_ai_redraw" for t in tasks)
    print(json.dumps({"source_count":len(sources),"already_exists":len(sources)-pending,
                      "pending_ai_redraw":pending,"target_dir":str(a.target_dir),
                      "queue_json":str(a.out_dir/"pixel_conversion_queue.json"),
                      "queue_csv":str(a.out_dir/"pixel_conversion_queue.csv")},ensure_ascii=False,indent=2))
if __name__=="__main__":main()
