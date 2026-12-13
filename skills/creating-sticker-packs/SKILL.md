---
name: creating-sticker-packs
description: Create raster sticker packs as separate transparent PNGs from a brief, references or chroma-key sheets. Covers hand-drawn characters, mascot cutouts, objects, slogans and UI glyphs. Excludes animated pets, sprite atlases, logos and editable SVGs.
---

# Creating Sticker Packs

Deliver one square RGBA PNG with transparent corners per sticker, a manifest, a checkerboard contact sheet and a QA report. Use an available image generator for missing artwork and the bundled processor for deterministic chroma-key extraction, edge spill suppression and normalization. If the user supplies usable sheets, start with their inspection. If only prompts are requested, stop at the prompts.

## Choose the look and count

Use the brief to set subjects, exact text, count, size, palette and destination. Ask only about missing choices that materially change the look or deliverables. Preserve explicit wording and count.

Use [style presets](references/style-presets.md) for the selected template, finish and chroma key.

- **Template** controls silhouette, line, proportions, face, props, palette roles, rim and composition. Choose `orbit-task-crew`, `pop-slogan-decals`, `soft-ui-glyphs`, `colorful-hand-drawn`, `monochrome-doodle`, `retro-print` or `soft-crayon`. For a supplied style use `reference-derived`.
- **Finish** controls surface treatment only. The default finish is `clean-flat`. Use its exact prompt clause unless a texture is requested. Textured finishes are `marker-grain`, `ink-doodle`, `retro-screen-print` and `soft-crayon`.
- **Chroma key.** Choose the green, magenta or cyan farthest from the palette. Reuse the exact hex from `sticker_request.json` (`chroma_key`) in prompts, processing and QA.

## Canonical visual anchor and source sheets

Follow the [run layout and prompt recipe](references/workflow-contract.md) in a dedicated run directory. Keep one job per sheet. Group three to six subjects where possible, using fewer for small packs. Never pad the requested count.

1. Use the selected preset's bundled anchor or the user's visual reference. Otherwise, inspect and accept the first group before generating later ones. Keep the run’s canonical anchor at `references/canonical-anchor.png` and use it across groups. Match line weight, proportions, palette, style and visual scale without copying the anchor's subjects or phrases.
2. Attach the canonical anchor to each applicable request, including the first when available. For a textured finish add its [finish anchor](references/finish-anchors/README.md). With one image slot keep the canonical image and describe the finish. With no slots, describe the observed traits and compare visually.
3. Request complete opaque subjects on one flat key color, with generous margins and real blank gaps in an informal row or arc. Keep each silhouette connected, including accents. Exclude extra text, scenery, logos, loose fragments, gradients, shadows and glow.
4. Check count, identity, reading order, style, exact lettering, spacing, edges and background. Copy the accepted sheet to its `output_path` in `decoded/`. Record `source_path` in `visual-jobs.json` before setting `status` to `complete`.

## Process and inspect

Use [the bundled processor](references/workflow-contract.md#deterministic-processing) with Python 3.10+, Pillow and NumPy. Require `ok: true` in `qa/qa-report.json` for alpha, clipping and subject count. Match `final/manifest.json` to the requested names and count. A passing run needs no second chroma cleanup.

Inspect `qa/contact-sheet.png` at normal display size for consistent scale, padding, palette, rims, clean edges, complete silhouettes and agreement with the anchor. Check each phrase letter for letter. For `soft-ui-glyphs`, also inspect at about 96 px on light and dark backgrounds. Check the rounded monoline glyph, negative space and [glyph size limits](references/style-presets.md#soft-ui-glyphs). The colored tile is the silhouette. Reject key-color fringe, outlines, shadows and unrequested die-cut rims.

Fix request or runtime errors directly. Regenerate only visually failed groups, preserving passing sources. If the same problem recurs twice, change the layout or simplify the failing detail. For repeated spelling failures use deterministic lettering without changing approved copy. Deliver after both the report and visual review pass. Keep the [final files](references/workflow-contract.md#final-retention).
