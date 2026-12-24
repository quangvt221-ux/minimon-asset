#!/usr/bin/env python3
"""Validate Minimon 8x6 sprite sheets in HD-new or Pixel-64 profile.

Requires Pillow: python -m pip install Pillow
Exit code: 0 = PASS, 1 = QC failure, 2 = usage/runtime error.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import sys
from pathlib import Path
from PIL import Image

PROFILES = {
    "hd-new": {"frame_w": 300, "frame_h": 300, "cols": 8, "rows": 6, "safe": 6, "canvas": [2400, 1800]},
    "pixel-64": {"frame_w": 64, "frame_h": 64, "cols": 8, "rows": 6, "safe": 6, "canvas": [512, 384]},
}
AVATAR_SIZE = (128, 128)

def frame_hash(image: Image.Image) -> str:
    return hashlib.sha256(image.tobytes()).hexdigest()

def inspect_sheet(path: Path, profile_name: str, min_ratio: float, max_ratio: float) -> dict:
    cfg = PROFILES[profile_name]
    fw, fh, cols, rows, safe = (cfg[k] for k in ("frame_w", "frame_h", "cols", "rows", "safe"))
    image = Image.open(path)
    image.load()
    errors, warnings, frames, hashes = [], [], [], {}
    if image.format != "PNG":
        errors.append(f"Expected PNG, got {image.format!r}.")
    if image.mode != "RGBA":
        errors.append(f"Expected true RGBA image, got mode {image.mode!r}.")
        return {"file": str(path), "profile": profile_name, "status": "FAIL", "errors": errors, "warnings": warnings}
    if list(image.size) != cfg["canvas"]:
        errors.append(f"Canvas is {image.width}x{image.height}; expected {cfg['canvas'][0]}x{cfg['canvas'][1]}.")
        return {"file": str(path), "profile": profile_name, "status": "FAIL", "errors": errors, "warnings": warnings}
    alpha = image.getchannel("A")
    for row in range(rows):
        for col in range(cols):
            frame = image.crop((col*fw, row*fh, (col+1)*fw, (row+1)*fh))
            bbox = frame.getchannel("A").getbbox()
            if bbox is None:
                errors.append(f"Frame r{row+1}c{col+1}: empty/fully transparent.")
                continue
            left, top, right, bottom = bbox
            margins = {"left": left, "top": top, "right": fw-right, "bottom": fh-bottom}
            if min(margins.values()) < safe:
                errors.append(f"Frame r{row+1}c{col+1}: violates {safe}px safe margin ({margins}).")
            ratio = (bottom-top)/fh
            if not min_ratio <= ratio <= max_ratio:
                warnings.append(f"Frame r{row+1}c{col+1}: visible height ratio {ratio:.3f} outside {min_ratio:.2f}-{max_ratio:.2f}.")
            digest = frame_hash(frame)
            if digest in hashes:
                errors.append(f"Duplicate frame r{row+1}c{col+1} duplicates {hashes[digest]}.")
            else:
                hashes[digest] = f"r{row+1}c{col+1}"
            frames.append({"frame": row*cols+col+1, "row": row+1, "column": col+1,
                           "bbox": [left, top, right, bottom], "safe_margins": margins,
                           "height_ratio": round(ratio, 4), "sha256": digest})
    if alpha.getextrema() == (255, 255):
        errors.append("No transparent pixels found; background is not true alpha.")
    return {"file": str(path), "profile": profile_name, "canvas": list(image.size),
            "grid": [cols, rows], "frame_size": [fw, fh], "safe_margin_px": safe,
            "frame_count": len(frames), "frames": frames,
            "status": "FAIL" if errors else "PASS", "errors": errors, "warnings": warnings}

def inspect_avatar(path: Path) -> dict:
    image = Image.open(path); image.load(); errors = []
    if image.format != "PNG": errors.append(f"Expected PNG, got {image.format!r}.")
    if image.size != AVATAR_SIZE: errors.append(f"Avatar is {image.width}x{image.height}; expected 128x128.")
    if image.mode != "RGBA": errors.append(f"Expected RGBA avatar, got {image.mode!r}.")
    return {"file": str(path), "size": list(image.size), "mode": image.mode,
            "status": "FAIL" if errors else "PASS", "errors": errors}

def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--sheet", type=Path, required=True)
    p.add_argument("--profile", choices=PROFILES, default="hd-new")
    p.add_argument("--avatar", type=Path)
    p.add_argument("--report", type=Path)
    p.add_argument("--min-height-ratio", type=float, default=0.40)
    p.add_argument("--max-height-ratio", type=float, default=0.95)
    a = p.parse_args()
    try:
        result = {"sprite_sheet": inspect_sheet(a.sheet, a.profile, a.min_height_ratio, a.max_height_ratio)}
        if a.avatar: result["avatar"] = inspect_avatar(a.avatar)
        passed = result["sprite_sheet"]["status"] == "PASS" and (not a.avatar or result["avatar"]["status"] == "PASS")
        result["status"] = "PASS" if passed else "FAIL"
        payload = json.dumps(result, ensure_ascii=False, indent=2)
        print(payload)
        if a.report:
            a.report.parent.mkdir(parents=True, exist_ok=True)
            a.report.write_text(payload + "\n", encoding="utf-8")
        return 0 if passed else 1
    except Exception as exc:
        print(f"QC ERROR: {exc}", file=sys.stderr); return 2

if __name__ == "__main__":
    raise SystemExit(main())
