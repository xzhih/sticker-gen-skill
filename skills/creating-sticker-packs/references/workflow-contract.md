# Sticker Pack Workflow Contract

## Run Layout

```text
run/
  sticker_request.json
  visual-jobs.json
  prompts/<group>.md
  references/canonical-anchor.png
  decoded/<group>.png
  work/
  final/<sticker>.png
  final/manifest.json
  qa/contact-sheet.png
  qa/qa-report.json
```

## Request Schema

Use a dedicated directory for this run. Write `sticker_request.json` before processing.

```json
{
  "pack_name": "content-space",
  "template": "colorful-hand-drawn",
  "finish": "clean-flat",
  "style": "colorful-hand-drawn",
  "canvas_size": 512,
  "padding_ratio": 0.1,
  "chroma_key": "#ff00ff",
  "groups": [
    {
      "id": "characters",
      "source": "decoded/characters.png",
      "names": ["topic-scout", "outline-editor", "publish-planner"]
    }
  ]
}
```

Names define the expected subject count and final reading order. Keep names unique after lowercase hyphen normalization. Keep every source path inside the run directory. `template` defines the visual family; `finish` defines surface treatment and defaults to `clean-flat`. Keep `style` equal to `template` so the existing processor can write compatible manifest metadata. A legacy request that has only `style` treats that value as `template` and defaults `finish` to `clean-flat`.

Template IDs are `orbit-task-crew`, `pop-slogan-decals`, `soft-ui-glyphs`, `colorful-hand-drawn`, `monochrome-doodle`, `retro-print`, and `soft-crayon`. Use `reference-derived` for a supplied visual style. Finish IDs are `clean-flat`, `marker-grain`, `ink-doodle`, `retro-screen-print`, and `soft-crayon`.

For the `orbit-task-crew` preset, use the built-in two-group architecture unless the brief calls for a smaller pack:

```json
{
  "pack_name": "content-orbit",
  "template": "orbit-task-crew",
  "finish": "clean-flat",
  "style": "orbit-task-crew",
  "canvas_size": 512,
  "padding_ratio": 0.1,
  "chroma_key": "#00ff00",
  "groups": [
    {
      "id": "task-crew",
      "source": "decoded/task-crew.png",
      "names": ["topic-scout", "outline-editor", "publish-planner"]
    },
    {
      "id": "orbit-objects",
      "source": "decoded/orbit-objects.png",
      "names": ["sun", "moon", "planet", "comet", "paper-plane", "pencil"]
    }
  ]
}
```

Choose the chroma key by palette distance as usual; the value above is illustrative. Copy `references/preset-anchors/orbit-task-crew.png` from the installed skill to the run's `references/canonical-anchor.png`, then provide that run-local anchor to every visual job when the selected image-generation capability supports reference images.

## Visual Job Manifest

Use one job per source group in `visual-jobs.json`. With no preset or user anchor, the first accepted sheet doubles as the anchor. Copy it to `references/canonical-anchor.png` before starting dependent groups.

```json
{
  "jobs": [
    {
      "id": "characters",
      "status": "pending",
      "depends_on": [],
      "prompt_file": "prompts/characters.md",
      "input_images": [],
      "output_path": "decoded/characters.png"
    },
    {
      "id": "objects",
      "status": "pending",
      "depends_on": ["characters"],
      "prompt_file": "prompts/objects.md",
      "input_images": ["references/canonical-anchor.png"],
      "output_path": "decoded/objects.png"
    }
  ]
}
```

After selecting a generated result, copy that exact file into `output_path`, record its original path as `source_path`, and set `status` to `complete`. Do not mark a visual job complete before its source sanity check passes.

## Source Prompt Recipe

Write one concise prompt per source group in this order:

1. Exact subject list and count.
2. Approved template contract and canonical-anchor cues.
3. Separate finish clause; use the `clean-flat` clause when finish is omitted.
4. Informal row or arc arrangement with large real blank gaps.
5. Complete silhouette and generous outer margins.
6. Exact persisted chroma key as a perfectly flat solid background.
7. Rim/backing treatment that keeps intended accents connected. For `soft-ui-glyphs`, state that the colored tile is the complete silhouette and require no exterior white or gray die-cut rim.
8. No unrequested text, labels, logos, scenery, gradients, shadows, glow, crop, overlap, or loose fragments. For `pop-slogan-decals`, require only the exact requested phrase on each sticker and reject every extra or misspelled word.

For a non-flat finish, also attach its bundled `references/finish-anchors/<finish>.png` when the image-generation capability supports multiple references. Template and canonical references take precedence for geometry and character identity; the finish reference takes precedence only for surface material. If only one reference is supported, encode the finish anchor's observable material traits in the prompt and keep the canonical template anchor attached.

Aim for three to six subjects per sheet. Keep smaller requests exact and split larger packs into jobs. Do not request equal grid cells; deterministic processing finds real blank gaps.

For `orbit-task-crew`, state the role and oversized prop for every mascot. Prompt supporting objects as a separate family that inherits the same black contour, saturated palette, and white rim. Use `clean-flat` unless another finish is requested. Do not ask the image generator to render the final planetary website composition; arrangement belongs to the consuming layout.

For `pop-slogan-decals`, keep phrases to one through three short words when the brief permits. State the exact phrase, badge silhouette, type contrast, spot color, and connected accent for each subject. Use original wording and geometry when references are supplied; treat references as design-language evidence, not layouts or slogans to reproduce. Inspect spelling before processing because alpha and count QA cannot detect incorrect lettering.

For `soft-ui-glyphs`, state the exact action or concept, one controlled geometric tile silhouette in a muted matte color, and a confident medium-bold near-black monoline glyph. Require fully round caps and joins, a stroke width of 5–6.5% of the backing's short edge, glyph bounds of 54–64% in each axis, and generous optical breathing room. A clearly directional glyph may reach 72% in one axis only while the other stays at or below 66%. Favor long strokes, large-radius turns, and calm rhythmic alignment while letting component count follow the subject. Use the exact phrase `no exterior white or gray die-cut rim; the colored tile itself is the complete sticker silhouette`. Permit only very gentle diffuse tonal modulation with no readable light direction. Forbid offset underlays, strong or directional gradients, lighting, cast or drop shadows, texture, text, an outline around the tile, hard-threshold edges, and key-color fringe. Treat supplied references as evidence for visual grammar rather than glyphs to trace.

Before selection, visually check exact count, identity, style, spacing, complete edges, flat background, and accidental text.

## Deterministic Processing

Run from the directory containing this skill's `SKILL.md`. Set `PYTHON` to an interpreter with Python 3.10+, Pillow and NumPy, or use the default `python3` below. Use absolute paths when running from elsewhere.

```bash
PYTHON="${PYTHON:-python3}"
"$PYTHON" scripts/process_sticker_sheet.py --run-dir /absolute/path/to/run
```

The processor recreates `work/` and `final/` and writes into `qa/`. Keep user inputs outside those directories. Use `--force` only to replace an existing manifest and generated files in this same task-owned run. Check the current exit result and QA report. A new `final/manifest.json` requires all groups to pass.

## Failure Map

| Code | Action |
|---|---|
| `subject-count-mismatch` | Regenerate only the affected group with exact count and clearer separation. |
| `edge-clipped` | Regenerate that group with larger outer margins. |
| `missing-source` | Re-run the missing visual job and copy its selected output. |
| `invalid-request` | Correct request fields or chroma value without regenerating images. |
| `processing-error` | Fix the deterministic input or runtime before considering regeneration. |
| visual `style-drift` | Regenerate the drifting group with the canonical anchor attached. |
| visual `subjects-overlap` | Regenerate the affected group with larger blank gaps. |

Preserve every decoded source group that passed. If the same visual root failure occurs twice, change the arrangement or simplify the disconnected detail instead of merely rewording the same prompt.

## Final Retention

Keep `sticker_request.json`, final PNGs, `final/manifest.json`, `qa/contact-sheet.png`, and `qa/qa-report.json`. Keep source groups while repairing. After success, clean up only disposable files generated inside this run, unless debug artifacts were requested. Preserve user inputs and originals.
