![Creating Sticker Packs banner](assets/sticker-pack-skill-poster.png)

# Creating Sticker Packs

**English** | [简体中文](README.zh.md)

Create a raster sticker pack from a brief, references or chroma-key sheets. The processor uses deterministic chroma-key extraction, normalization and alpha checks to deliver separate transparent RGBA PNGs.

## What It Creates

- Hand-drawn character and object sticker packs
- Clean UI glyph stickers with colored tile silhouettes
- Original slogan decals with exact short-form typography
- Mascot and reference-derived sticker collections
- Transparent square PNG assets with consistent padding
- A manifest with names, dimensions, style metadata, and checksums
- A checkerboard contact sheet and structured QA report

The skill resolves two independent choices: a **template** for the visual family and a **finish** for surface treatment. Built-in template IDs are `orbit-task-crew`, `pop-slogan-decals`, `colorful-hand-drawn`, `monochrome-doodle`, `retro-print`, `soft-crayon`, and `soft-ui-glyphs`; `reference-derived` uses supplied images. Finish IDs are `clean-flat` (the default), `marker-grain`, `ink-doodle`, `retro-screen-print`, and `soft-crayon`.

## Install

```bash
npx skills@latest add xzhih/sticker-gen-skill --skill creating-sticker-packs
```

## Quick Start

Give your assistant the subjects, style and destination. If it does not recognize `$creating-sticker-packs`, point it to [SKILL.md](skills/creating-sticker-packs/SKILL.md) with the scripts and references alongside it.

```text
Use $creating-sticker-packs with the colorful-hand-drawn template and clean-flat finish to make six productivity mascots. Deliver separate 512×512 transparent PNGs.

Use $creating-sticker-packs to turn these references into a coherent sticker collection while preserving their line weight, palette, and rim treatment.

Use $creating-sticker-packs with the monochrome-doodle template and ink-doodle finish to create presentation stickers: idea, research, draft, review, publish, and celebrate.

Use $creating-sticker-packs with the orbit-task-crew template and clean-flat finish to make three colorful content-workflow mascots plus six celestial and work-object stickers.

Use $creating-sticker-packs with the pop-slogan-decals template and retro-screen-print finish to make six original action stickers: MAKE WAVES, STAY CURIOUS, GO CREATE, KEEP MOMENTUM, BRIGHT IDEA, and PLAY MORE.

Use $creating-sticker-packs with the soft-ui-glyphs template and clean-flat finish to make six product-action icons: focus mode, quick note, upload ready, link flow, search space, and tune controls. Use confident rounded monoline glyphs, generous airy negative space, restrained matte colored tile silhouettes, and no exterior die-cut rim or shadow.
```

## Inputs

Provide as much or as little as you have:

- Sticker names or subjects
- Character, object, or mixed pack direction
- Template, finish, or reference images
- Palette, canvas size, and output location
- Desired count and any traits that must be preserved or avoided

The skill asks a question only when a missing choice would materially change the visual direction or output contract.

## Outputs

A completed run retains:

```text
run/
├── sticker_request.json
├── final/
│   ├── <sticker>.png
│   └── manifest.json
└── qa/
    ├── contact-sheet.png
    └── qa-report.json
```

Every accepted sticker is a square RGBA PNG with transparent corners and consistent padding. The manifest and QA report record `template` and `finish` separately while retaining the compatible `style` field. Packaging is withheld when subject count, clipping, request data, or source validation fails.

## Verification-First Workflow

The workflow establishes one canonical visual anchor, generates source groups on a persistent chroma-key background, and uses the bundled processor for the final cleanup pass. The processor:

- suppresses chroma spill;
- separates subjects using real blank gaps;
- preserves aspect ratio and normalizes padding;
- blocks clipped or count-mismatched groups;
- writes SHA-256 checksums to the manifest;
- produces a checkerboard contact sheet and machine-readable QA report.

For multi-sheet packs, later groups remain grounded in the canonical anchor. Failed groups are regenerated independently while passing groups are preserved.

## Templates and Finishes

Each template defines line, palette roles, silhouette, face and prop language, rim, and composition. Finish is a separate optional surface treatment. `clean-flat` is the default: smooth opaque fills with no visible grain, hatching, halftone, wax, paper texture, or 3D lighting.

| Preview | Template | Default finish | Optional texture finish | Best for |
| --- | --- | --- | --- | --- |
| <img src="assets/templates-gallery/orbit-task-crew__TopicScout.png" width="96" alt="orbit-task-crew template preview"> | `orbit-task-crew` | `clean-flat` | `marker-grain`, `ink-doodle`, `retro-screen-print`, or `soft-crayon` | Product onboarding, task roles, workflow empty states, playful welcome surfaces, and coordinated character-plus-object systems |
| <img src="assets/templates-gallery/pop-slogan-decals__MakeWaves.png" width="96" alt="pop-slogan-decals template preview"> | `pop-slogan-decals` | `clean-flat` | `retro-screen-print` | Original calls to action, campaign graphics, event decals, editorial accents, packaging, and energetic social content |
| <img src="assets/templates-gallery/colorful-hand-drawn__PandaPlanner.png" width="96" alt="colorful-hand-drawn template preview"> | `colorful-hand-drawn` | `clean-flat` | `marker-grain` | Friendly mascots, productivity characters, expressive props, and cheerful social stickers |
| <img src="assets/templates-gallery/monochrome-doodle__CoffeeCup.png" width="96" alt="monochrome-doodle template preview"> | `monochrome-doodle` | `clean-flat` | `ink-doodle` | Editorial annotations, presentations, notes, and crisp low-color utility stickers |
| <img src="assets/templates-gallery/retro-print__CassettePlayer.png" width="96" alt="retro-print template preview"> | `retro-print` | `clean-flat` | `retro-screen-print` | Music, local culture, food, maker projects, souvenirs, and bold poster-like collections |
| <img src="assets/templates-gallery/soft-crayon__Cloud.png" width="96" alt="soft-crayon template preview"> | `soft-crayon` | `clean-flat` | `soft-crayon` | Gentle kids, wellness, journaling, bedtime, and warm playful collections |
| <img src="assets/templates-gallery/soft-ui-glyphs__UploadReady.png" width="96" alt="soft-ui-glyphs template preview"> | `soft-ui-glyphs` | `clean-flat` | None recommended | Product onboarding, settings, shortcuts, developer tools, documentation, and feature callouts |

Some template previews intentionally demonstrate their optional texture finish. They are not the default rendering mode for a new pack.

### Same Sticker, Different Finishes

The comparison below keeps the same `colorful-hand-drawn` star character, palette, and composition while changing only the finish. Read left to right to compare smooth flat color, hand-colored pencil, ink hatching, vintage ink printing, and wax crayon on paper.

| `clean-flat` (default) | `marker-grain` | `ink-doodle` | `retro-screen-print` | `soft-crayon` |
| --- | --- | --- | --- | --- |
| <img src="assets/finish-comparison/clean-flat.png" width="132" alt="clean-flat star sticker with smooth solid color"> | <img src="assets/finish-comparison/marker-grain.png" width="132" alt="marker-grain star sticker with visible colored-pencil strokes"> | <img src="assets/finish-comparison/ink-doodle.png" width="132" alt="ink-doodle star sticker with controlled hatching"> | <img src="assets/finish-comparison/retro-screen-print.png" width="132" alt="retro-screen-print star sticker with vintage stippled ink"> | <img src="assets/finish-comparison/soft-crayon.png" width="132" alt="soft-crayon star sticker with paper tooth and wax strokes"> |
| Smooth opaque fills with no visible material texture | Layered pencil strokes, hand-filled density variation, and pressure-sensitive contour | Sparse hatching and controlled ink marks | Edge stippling, aged ink grain, warm-white backing, and slight registration character | Broken wax strokes, visible paper tooth, and dark-gray crayon contour |

## Requirements

Use any available image generator for new artwork. Existing chroma-key sheets can go straight to [processing](skills/creating-sticker-packs/references/workflow-contract.md#deterministic-processing). The processor needs Python 3.10+, Pillow and NumPy. Use a dedicated run directory because the processor replaces `work/` and `final/`.

## Tests

From the repository root:

```bash
python3 -m unittest discover -s tests/creating-sticker-packs -p 'test_*.py' -v
```

## Repository Layout

- `skills/creating-sticker-packs/` — installable skill
- `skills/creating-sticker-packs/scripts/` — deterministic extraction and packaging processor
- `skills/creating-sticker-packs/references/` — style presets and workflow contract
- `tests/creating-sticker-packs/` — processor unit tests
- `assets/` — bilingual posters, template previews, and validated showcase packs
- `assets/templates-gallery/` — README preview images for the seven built-in presets
- `assets/examples/` — final PNGs, manifests, QA reports, and contact sheets for each showcased pack
