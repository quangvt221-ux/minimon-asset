#!/usr/bin/env python3
"""Prepare a zero-API Gemini web-relay job for a Minimon 8x6 sheet.

This does not call Gemini or generate images. It writes six ready-to-copy prompts.
Save each Gemini result as row_01.png ... row_06.png, then run --assemble.
"""
from __future__ import annotations
import argparse, json, subprocess, sys
from pathlib import Path

ROW_NAMES = [
    "Front Idle / Expressions",
    "Running Right",
    "Back View",
    "Attack Right — hold, swing and play the instrument; no energy effects",
    "Hurt Right — hit while moving and facing right, recoil and recover",
    "Faint / Knockout — collapse and remain oriented right",
]
STYLE_RULES = {
    "pixel": "TRUE PIXEL ART: crisp intentional square pixel clusters, limited coherent palette, clean closed pixel outlines, no antialiasing, no blur, no painterly gradients.",
    "hd": "HD CARTOON: clean raster cartoon linework, smooth controlled edges, polished painterly shading; do not pixelate.",
}
PROMPT = """Use Image 1 as the exact Minimon character and animation design reference.
Create ONLY the requested animation row as an 8-frame sprite strip in a 2 rows x 4 columns grid.
The top grid row is animation frames 1-4; the bottom grid row is frames 5-8.
Keep the same character identity, silhouette, proportions, palette, face, appendages and accessories.
Preserve the source row's eight poses and their progression as closely as possible; do not invent
new body parts, props or effects. Keep each pose centered in its own equal cell with consistent
scale and a stable ground anchor. Leave clear magenta separation between cells.
OUTPUT: 4:3 image, 2K, exactly 2x4 equal cells. Flat solid #FF00FF background, no text,
no labels, no grid lines, no shadows, no checkerboard. Keep all character pixels inside each cell.
STYLE: {style}
ANIMATION ROW: {row}
SPECIAL RULE: Attack is strictly physical instrument acting only: hold the instrument, swing it,
and play/strum it. Absolutely no energy rays, projectiles, magic beams, aura, elemental blasts
or emitted attack effects. Do not add any attack VFX.
Return the 8-frame 2x4 strip only."""

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source",type=Path,required=True,help="Existing Minimon source PNG (8x6 sheet)")
    p.add_argument("--name",required=True,help="Output character basename, e.g. Bambi")
    p.add_argument("--style",choices=["pixel","hd"],default="pixel")
    p.add_argument("--workspace",type=Path,default=Path("pixel_chars"))
    p.add_argument("--upstream",type=Path,default=Path("vendor/nb3-pixel-character-craft"))
    p.add_argument("--assemble",action="store_true",help="Extract six saved row_01.png..row_06.png and assemble final sheet")
    a=p.parse_args()
    if not a.source.is_file(): raise SystemExit(f"Source not found: {a.source}")
    job=a.workspace/a.name
    raw=job/"raw"; strips=job/"strips"; out=job/"out"
    for d in (raw,strips,out): d.mkdir(parents=True,exist_ok=True)
    if not a.assemble:
        prompts=[]
        for i,row in enumerate(ROW_NAMES,1):
            prompts.append({"row":i,"name":row,"save_as":str(raw/f"row_{i:02d}.png"),
                            "prompt":PROMPT.format(style=STYLE_RULES[a.style],row=row)})
        (job/"relay_prompts.json").write_text(json.dumps(prompts,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        (job/"GEMINI_RELAY.txt").write_text(
            "ZERO-API WEB RELAY\n1. Open https://gemini.google.com/ and use image generation if available on your free account.\n"
            "2. Attach the source image: "+str(a.source.resolve())+" as Image 1.\n"
            "3. Copy each prompt from relay_prompts.json and generate six separate 2x4 row images.\n"
            "4. Save results exactly as row_01.png ... row_06.png in "+str(raw.resolve())+".\n"
            "5. Run this script again with --assemble.\n"
            "Gemini feature availability and daily limits vary by account. No API key or paid API is used.\n",encoding="utf-8")
        print(f"Prepared 6 Gemini relay prompts in {job}.\nRead {job/'GEMINI_RELAY.txt'}")
        return 0
    extractor=a.upstream/"tools"/"extract_nb3_strip.py"
    if not extractor.is_file(): raise SystemExit(f"Upstream extractor not found: {extractor}. Run setup_windows.ps1 first.")
    missing=[str(raw/f"row_{i:02d}.png") for i in range(1,7) if not (raw/f"row_{i:02d}.png").is_file()]
    if missing: raise SystemExit("Missing Gemini row images:\n"+"\n".join(missing))
    from PIL import Image
    import numpy as np
    for i in range(1,7):
        src=raw/f"row_{i:02d}.png"; dst=strips/f"row_{i:02d}_8f.png"
        cmd=[sys.executable,str(extractor),"--input",str(src),"--archetype","studio_64","--layout","2x4","--output",str(dst)]
        subprocess.run(cmd,check=True)
    sheet=Image.new("RGBA",(512,384),(0,0,0,0))
    for row in range(1,7):
        strip=Image.open(strips/f"row_{row:02d}_8f.png").convert("RGBA")
        if strip.size!=(512,64):
            raise SystemExit(f"Row {row}: extractor produced {strip.size}; expected (512, 64). Do not silently resize.")
        for col in range(8):
            frame=strip.crop((col*64,0,(col+1)*64,64))
            alpha=frame.getchannel("A")
            bbox=alpha.getbbox()
            if bbox is None: raise SystemExit(f"Row {row}, frame {col+1} is empty.")
            if min(bbox[0],bbox[1],64-bbox[2],64-bbox[3])<6:
                raise SystemExit(f"Row {row}, frame {col+1} violates 6px safe margin: {bbox}.")
            sheet.alpha_composite(frame,dest=(col*64,(row-1)*64))
    target=out/f"{a.name}_pixel_64.png"
    sheet.save(target)
    print(f"Created {target} (512x384 RGBA). Run Minimon QC with --profile pixel-64.")
    return 0
if __name__=="__main__": raise SystemExit(main())
