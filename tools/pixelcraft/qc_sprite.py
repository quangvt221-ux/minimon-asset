#!/usr/bin/env python3
"""Validate Minimon 8x6 300px sprite sheets and 128px avatars.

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

FRAME_W = 300
FRAME_H = 300
COLS = 8
ROWS = 6
SAFE = 6
AVATAR_SIZE = (128, 128)


def frame_hash(image: Image.Image) -> str:
    return hashlib.sha256(image.tobytes()).hexdigest()


def inspect_sheet(path: Path, min_ratio: float, max_ratio: float) -> dict:
    image = Image.open(path)
    image.load()
    errors: list[str] = []
    warnings: list[str] = []
    if image.format != "PNG":
        errors.append(f"Expected PNG, got {image.format!r}.")
    if image.mode != "RGBA":
        errors.append(f"Expected true RGBA image, got mode {image.mode!r}.")
        image = image.convert("RGBA")
    expected = (FRAME_W * COLS, FRAME_H * ROWS)
    if image.size != expected:
        errors.append(f"Canvas is {image.width}x{image.height}; expected {expected[0]}x{expected[1]}.")
        return {"file": str(path), "status": "FAIL", "errors": errors, "warnings": warnings}

    alpha = image.getchannel("A")
    frames = []
    hashes = {}
    for row in range(ROWS):
        for col in range(COLS):
            box = (col * FRAME_W, row * FRAME_H, (col + 1) * FRAME_W, (row + 1) * FRAME_H)
            frame = image.crop(box)
            a = frame.getchannel("A")
            bbox = a.getbbox()
            index = row * COLS + col + 1
            if bbox is None:
                errors.append(f"Frame r{row+1}c{col+1}: empty/fully transparent.")
                continue
            left, top, right, bottom = bbox
            margins = {"left": left, "top": top, "right": FRAME_W-right, "bottom": FRAME_H-bottom}
            low = min(margins.values())
            if low < SAFE:
                errors.append(f"Frame r{row+1}c{col+1}: alpha content violates {SAFE}px safe margin ({margins}).")
            height_ratio = (bottom - top) / FRAME_H
            if not (min_ratio <= height_ratio <= max_ratio):
                warnings.append(f"Frame r{row+1}c{col+1}: visible height ratio {height_ratio:.3f} outside target band {min_ratio:.2f}-{max_ratio:.2f}.")
            digest = frame_hash(frame)
            if digest in hashes:
                errors.append(f"Duplicate frame: r{row+1}c{col+1} duplicates frame {hashes[digest]}.")
            else:
                hashes[digest] = f"r{row+1}c{col+1}"
            frames.append({
                "frame": index, "row": row + 1, "column": col + 1,
                "bbox": [left, top, right, bottom],
                "safe_margins": margins, "height_ratio": round(height_ratio, 4),
                "sha256": digest
            })

    # A real alpha sheet must contain transparent pixels; a fully opaque sheet is not accepted.
    if alpha.getextrema() == (255, 255):
        errors.append("No transparent pixels found; background is not true alpha.")
    return {
        "file": str(path), "canvas": list(image.size), "grid": [COLS, ROWS],
        "frame_size": [FRAME_W, FRAME_H], "safe_margin_px": SAFE,
        "frame_count": len(frames), "frames": frames,
        "status": "FAIL" if errors else "PASS",
        "errors": errors, "warnings": warnings
    }


def inspect_avatar(path: Path) -> dict:
    image = Image.open(path)
    image.load()
    errors = []
    if image.format != "PNG":
        errors.append(f"Expected PNG, got {image.format!r}.")
    if image.size != AVATAR_SIZE:
        errors.append(f"Avatar is {image.width}x{image.height}; expected 128x128.")
    if image.mode != "RGBA":
        errors.append(f"Expected RGBA avatar, got {image.mode!r}.")
    return {"file": str(path), "size": list(image.size), "mode": image.mode,
            "status": "FAIL" if errors else "PASS", "errors": errors}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sheet", type=Path, required=True, help="SpriteSheet PNG (2400x1800 RGBA)")
    parser.add_argument("--avatar", type=Path, help="Optional avatar PNG (128x128 RGBA)")
    parser.add_argument("--report", type=Path, help="Optional JSON report path")
    parser.add_argument("--min-height-ratio", type=float, default=0.55)
    parser.add_argument("--max-height-ratio", type=float, default=0.85)
    args = parser.parse_args()
    try:
        result = {"sprite_sheet": inspect_sheet(args.sheet, args.min_height_ratio, args.max_height_ratio)}
        if args.avatar:
            result["avatar"] = inspect_avatar(args.avatar)
        passed = result["sprite_sheet"]["status"] == "PASS" and (not args.avatar or result["avatar"]["status"] == "PASS")
        result["status"] = "PASS" if passed else "FAIL"
        payload = json.dumps(result, ensure_ascii=False, indent=2)
        print(payload)
        if args.report:
            args.report.parent.mkdir(parents=True, exist_ok=True)
            args.report.write_text(payload + "\n", encoding="utf-8")
        return 0 if passed else 1
    except Exception as exc:
        print(f"QC ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
