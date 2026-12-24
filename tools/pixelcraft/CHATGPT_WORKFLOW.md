# ChatGPT workflow — Minimon Pixel / HD Cartoon

This workflow complements the local GitHub toolchain. ChatGPT is the creative production
surface; this repository is the durable specification and technical QC source.

## Intake

Confirm only missing essentials: concept/reference, selected style (Pixel Art or HD Cartoon),
perspective, and requested animation scope. Do not restart onboarding when those choices
are already clear in the conversation. Preserve approved concept traits and never silently
reuse discarded image references.

## Generation gate

For a new character, establish a clean design master first. Obtain approval before creating
a large animation batch. For a major restyle or RESET, start from the newly approved
concept/reference only; do not patch old spritesheets or feed rejected images as references.

## Fixed output

- 8x6 cells, each 300x300; final canvas 2400x1800.
- True RGBA alpha, drawn on transparent canvas from the beginning.
- Minimum 6px transparent margin on every cell edge.
- Consistent proportions, silhouette, scale and ground anchor.
- Separate 128x128 RGBA avatar with gold rounded-square border.
- No grid lines, frame borders, checkerboard or visible guides in final sprite sheet.

## Six animation rows

1. Front Idle / Expressions.
2. Running Right.
3. Back View.
4. Attack Right — character preparation, strike and recovery only; no energy effects unless requested.
5. Hurt Right — hit while moving/facing right, recoil and recovery.
6. Faint / Knockout — collapse and remain oriented right.

Use all 8 columns as distinct meaningful frames. Do not pad a row with duplicates.

## Pixel Art vs HD Cartoon

- Pixel Art: deliberate pixel clusters, controlled palette, crisp pixel edges, no accidental
  antialiasing or resampling blur.
- HD Cartoon: clean raster linework, smooth controlled edges, painterly/high-resolution
  shading; do not pixelate or force a low-resolution archetype.
- Both styles share the same Minimon output dimensions and QC contract.

## Handoff

Provide the sheet, avatar, and QC report separately. If exact files cannot be created or
measured in the current environment, state that limitation rather than claiming a pass.
