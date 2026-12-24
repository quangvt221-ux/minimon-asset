# Zero-cost Windows NB3 relay for Minimon

This is a practical Windows 10/11 setup for the upstream NB3 Pixel Character Craft repo.
It uses the free Gemini web interface as a manual image-generation relay and the upstream
local Python extractor. It does not use an API key, paid API or paid ChatGPT plan.

## Install

From PowerShell in the Minimon asset repository:

```powershell
powershell -ExecutionPolicy Bypass -File tools/pixelcraft/setup_windows.ps1
```

The script clones the upstream repository into `vendor/nb3-pixel-character-craft` and creates
a local Python virtual environment with Pillow and NumPy. It does not install paid services.

## Convert one existing Minimon sheet

```powershell
.\.venv-nb3\Scripts\python.exe tools\pixelcraft\minimon_nb3_relay.py --source Minimon\Bambi.png --name Bambi --style pixel
```

Open the generated `pixel_chars\Bambi\GEMINI_RELAY.txt`. In Gemini web, attach the source
sheet and use the six prompts from `relay_prompts.json`. Save the six generated 2x4 images
as `raw\row_01.png` through `raw\row_06.png`.

Then run:

```powershell
.\.venv-nb3\Scripts\python.exe tools\pixelcraft\minimon_nb3_relay.py --source Minimon\Bambi.png --name Bambi --style pixel --assemble
```

The script calls the upstream `tools/extract_nb3_strip.py` with `studio_64` / `2x4` for
each row, then assembles six 8-frame strips into one 8x6 sheet. The expected output is
`pixel_chars\Bambi\out\Bambi_pixel_64.png`, 512x384 RGBA.

## Important limitations

- Gemini free image generation is manual; availability, model labels and daily limits vary.
- The relay does not bypass quotas, automate Gemini or guarantee six generations per day.
- The upstream extractor uses magenta chroma-key extraction. It creates transparent output
  but cannot guarantee perfect alpha at antialiased boundaries; inspect edges and QC.
- The source is attached as a design reference; prompt adherence to every original pose is
  not guaranteed. Review all 48 frames before copying output into `Pixcelmon/`.
- The Minimon Attack row is instrument-only: hold, swing and play/strum; no energy rays,
  projectiles, magic beams, auras or emitted attack VFX.
- The caterpillar is not a quadruped. Do not use `quad_pet_64` for its rig. This relay
  instead uses source-row pose preservation; if Gemini cannot preserve segmented body
  articulation, a custom caterpillar mannequin is required.
- This relay currently targets the 64x64 Pixel workflow. New 300x300 character creation
  remains a separate workflow.
