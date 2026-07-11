#!/usr/bin/env python3
"""Extract and package transparent stickers from chroma-key source sheets."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import shutil
import sys
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont


ALPHA_OCCUPIED = 24
SOURCE_EDGE_MARGIN = 2


class ProcessingFailure(RuntimeError):
    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code
        self.message = message


def parse_color(value: str) -> tuple[int, int, int]:
    raw = value.strip()
    if "," in raw:
        parts = [part.strip() for part in raw.split(",")]
        if len(parts) != 3:
            raise ProcessingFailure("invalid-request", f"invalid RGB color: {value!r}")
        try:
            color = tuple(int(part) for part in parts)
        except ValueError as exc:
            raise ProcessingFailure("invalid-request", f"invalid RGB color: {value!r}") from exc
    else:
        hex_value = raw.lstrip("#")
        if len(hex_value) != 6:
            raise ProcessingFailure("invalid-request", f"invalid hex color: {value!r}")
        try:
            color = tuple(int(hex_value[index : index + 2], 16) for index in (0, 2, 4))
        except ValueError as exc:
            raise ProcessingFailure("invalid-request", f"invalid hex color: {value!r}") from exc
    if len(color) != 3 or any(channel < 0 or channel > 255 for channel in color):
        raise ProcessingFailure("invalid-request", f"color channels must be 0-255: {value!r}")
    return color  # type: ignore[return-value]


def remove_chroma(
    rgb: np.ndarray,
    key: tuple[int, int, int],
    transparent: float = 56.0,
    opaque: float = 120.0,
) -> np.ndarray:
    if rgb.ndim != 3 or rgb.shape[2] != 3:
        raise ProcessingFailure("invalid-source", "source image must contain RGB pixels")
    if transparent >= opaque:
        raise ProcessingFailure("invalid-request", "transparent threshold must be below opaque threshold")

    working = rgb.astype(np.float32)
    key_array = np.asarray(key, dtype=np.float32)
    distance = np.sqrt(((working - key_array) ** 2).sum(axis=2))
    alpha = np.clip((distance - transparent) / (opaque - transparent), 0.0, 1.0)

    alpha_bytes = np.rint(alpha * 255.0).clip(0, 255).astype(np.uint8)
    rgb_bytes = np.rint(working).clip(0, 255).astype(np.uint8)
    rgb_bytes[alpha_bytes == 0] = 0
    return _decontaminate_edges(np.dstack((rgb_bytes, alpha_bytes)), key)


def _srgb_to_linear(value: float) -> float:
    if value <= 0.04045:
        return value / 12.92
    return ((value + 0.055) / 1.055) ** 2.4


def _linear_to_srgb(value: float) -> float:
    if value <= 0.0031308:
        return value * 12.92
    return 1.055 * value ** (1 / 2.4) - 0.055


def _edge_band(alpha: Image.Image, radius: int) -> list[bool]:
    visible = (np.asarray(alpha, dtype=np.uint8).reshape(-1) > 0).tolist()
    transparent = Image.new("L", alpha.size)
    transparent.putdata([0 if value else 255 for value in visible])
    expanded = transparent.filter(ImageFilter.MaxFilter(radius * 2 + 1))
    nearby_values = np.asarray(expanded, dtype=np.uint8).reshape(-1).tolist()
    return [is_visible and nearby > 0 for is_visible, nearby in zip(visible, nearby_values)]


def _chroma_similarity(
    color: tuple[float, float, float],
    key: tuple[float, float, float],
) -> float:
    color_mean = sum(color) / 3
    key_mean = sum(key) / 3
    color_chroma = tuple(channel - color_mean for channel in color)
    key_chroma = tuple(channel - key_mean for channel in key)
    denominator = sum(channel * channel for channel in color_chroma) * sum(
        channel * channel for channel in key_chroma
    )
    if denominator <= 1e-12:
        return -1
    return sum(
        color_channel * key_channel
        for color_channel, key_channel in zip(color_chroma, key_chroma)
    ) / denominator**0.5


def _chroma_saturation(color: tuple[float, float, float]) -> float:
    maximum = max(color)
    if maximum <= 0:
        return 0
    return (maximum - min(color)) / maximum


def _decontaminate_edges(
    rgba: np.ndarray,
    key: tuple[int, int, int],
    *,
    edge_radius: int = 5,
    spill_tolerance: float = 0.15,
    minimum_saturation: float = 0.1,
) -> np.ndarray:
    """Extend clean interior colors through the alpha boundary in linear light."""

    image = Image.fromarray(rgba, "RGBA")
    width, height = image.size
    source = [tuple(pixel) for pixel in np.asarray(image, dtype=np.uint8).reshape(-1, 4).tolist()]
    boundary = _edge_band(image.getchannel("A"), edge_radius)
    colors_linear = [
        tuple(_srgb_to_linear(channel / 255) for channel in pixel[:3]) for pixel in source
    ]
    key_linear = tuple(_srgb_to_linear(channel / 255) for channel in key)
    similarity_threshold = 1 - min(spill_tolerance, 1)
    pending = [
        pixel[3] > 0
        and is_boundary
        and (
            pixel[3] < 250
            or (
                _chroma_saturation(color) >= minimum_saturation
                and _chroma_similarity(color, key_linear) >= similarity_threshold
            )
        )
        for pixel, color, is_boundary in zip(source, colors_linear, boundary)
    ]
    filled = [pixel[3] > 0 and not is_pending for pixel, is_pending in zip(source, pending)]
    output = source.copy()

    for _ in range(edge_radius * 2 + 1):
        updates: list[tuple[int, tuple[float, float, float]]] = []
        for index, is_pending in enumerate(pending):
            if not is_pending:
                continue
            x = index % width
            y = index // width
            references: list[tuple[float, float, float]] = []
            for neighbor_y in range(max(0, y - 1), min(height, y + 2)):
                for neighbor_x in range(max(0, x - 1), min(width, x + 2)):
                    neighbor = neighbor_y * width + neighbor_x
                    if neighbor != index and filled[neighbor]:
                        references.append(colors_linear[neighbor])
            if references:
                updates.append(
                    (
                        index,
                        tuple(
                            sum(color[channel] for color in references) / len(references)
                            for channel in range(3)
                        ),
                    )
                )
        if not updates:
            break
        for index, cleaned in updates:
            colors_linear[index] = cleaned
            filled[index] = True
            pending[index] = False
            output[index] = (
                *(round(_linear_to_srgb(min(1, max(0, channel))) * 255) for channel in cleaned),
                source[index][3],
            )

    for index, is_pending in enumerate(pending):
        if not is_pending:
            continue
        observed = colors_linear[index]
        luminance = sum(observed) / 3
        output[index] = (
            *(round(_linear_to_srgb(min(1, max(0, luminance))) * 255) for _ in range(3)),
            source[index][3],
        )

    output = [(0, 0, 0, 0) if pixel[3] == 0 else pixel for pixel in output]
    return np.asarray(output, dtype=np.uint8).reshape((height, width, 4))


def _tight_box(mask: np.ndarray, box: tuple[int, int, int, int]) -> tuple[int, int, int, int]:
    x0, y0, x1, y1 = box
    submask = mask[y0:y1, x0:x1]
    ys, xs = np.where(submask)
    if xs.size == 0:
        raise ProcessingFailure("subject-count-mismatch", "candidate region contains no subject pixels")
    return (
        x0 + int(xs.min()),
        y0 + int(ys.min()),
        x0 + int(xs.max()) + 1,
        y0 + int(ys.max()) + 1,
    )


def _blank_runs(occupied: np.ndarray, min_gap: int) -> list[tuple[int, int]]:
    runs: list[tuple[int, int]] = []
    start: int | None = None
    for index, is_occupied in enumerate(occupied.tolist()):
        if not is_occupied and start is None:
            start = index
        if is_occupied and start is not None:
            if index - start >= min_gap:
                runs.append((start, index))
            start = None
    if start is not None and len(occupied) - start >= min_gap:
        runs.append((start, len(occupied)))
    return runs


def _split_candidates(
    mask: np.ndarray,
    box: tuple[int, int, int, int],
    min_gap: int,
) -> list[tuple[float, tuple[int, int, int, int], tuple[int, int, int, int]]]:
    x0, y0, x1, y1 = box
    submask = mask[y0:y1, x0:x1]
    candidates: list[
        tuple[float, tuple[int, int, int, int], tuple[int, int, int, int]]
    ] = []

    for start, end in _blank_runs(submask.any(axis=0), min_gap):
        if start == 0 or end == submask.shape[1]:
            continue
        left = (x0, y0, x0 + start, y1)
        right = (x0 + end, y0, x1, y1)
        if mask[left[1] : left[3], left[0] : left[2]].any() and mask[
            right[1] : right[3], right[0] : right[2]
        ].any():
            candidates.append(((end - start) / max(1, x1 - x0), left, right))

    for start, end in _blank_runs(submask.any(axis=1), min_gap):
        if start == 0 or end == submask.shape[0]:
            continue
        top = (x0, y0, x1, y0 + start)
        bottom = (x0, y0 + end, x1, y1)
        if mask[top[1] : top[3], top[0] : top[2]].any() and mask[
            bottom[1] : bottom[3], bottom[0] : bottom[2]
        ].any():
            candidates.append(((end - start) / max(1, y1 - y0), top, bottom))

    return candidates


def _reading_order(
    boxes: list[tuple[int, int, int, int]],
) -> list[tuple[int, int, int, int]]:
    rows: list[dict[str, Any]] = []
    for box in sorted(boxes, key=lambda item: (item[1], item[0])):
        x0, y0, x1, y1 = box
        best_row: dict[str, Any] | None = None
        best_overlap = 0.0
        for row in rows:
            overlap = max(0, min(y1, row["bottom"]) - max(y0, row["top"]))
            ratio = overlap / max(1, min(y1 - y0, row["bottom"] - row["top"]))
            if ratio > best_overlap:
                best_overlap = ratio
                best_row = row
        if best_row is not None and best_overlap >= 0.25:
            best_row["boxes"].append(box)
            best_row["top"] = min(best_row["top"], y0)
            best_row["bottom"] = max(best_row["bottom"], y1)
        else:
            rows.append({"top": y0, "bottom": y1, "boxes": [box]})
    rows.sort(key=lambda row: row["top"])
    return [box for row in rows for box in sorted(row["boxes"], key=lambda item: item[0])]


def segment_subjects(
    alpha: np.ndarray,
    expected_count: int,
    min_gap: int = 12,
) -> list[tuple[int, int, int, int]]:
    if alpha.ndim != 2:
        raise ProcessingFailure("invalid-source", "alpha mask must be two-dimensional")
    if expected_count < 1:
        raise ProcessingFailure("invalid-request", "each source group needs at least one name")
    mask = alpha >= ALPHA_OCCUPIED
    ys, xs = np.where(mask)
    if xs.size == 0:
        raise ProcessingFailure("subject-count-mismatch", "source contains no visible subjects")

    boxes = [
        (
            int(xs.min()),
            int(ys.min()),
            int(xs.max()) + 1,
            int(ys.max()) + 1,
        )
    ]
    while True:
        best: tuple[
            float,
            int,
            tuple[int, int, int, int],
            tuple[int, int, int, int],
        ] | None = None
        for index, box in enumerate(boxes):
            for score, first, second in _split_candidates(mask, box, min_gap):
                if best is None or score > best[0]:
                    best = (score, index, first, second)
        if best is None:
            break
        _, index, first, second = best
        boxes[index : index + 1] = [_tight_box(mask, first), _tight_box(mask, second)]
        if len(boxes) > 64:
            raise ProcessingFailure("subject-count-mismatch", "too many disconnected subject regions")

    if len(boxes) != expected_count:
        raise ProcessingFailure(
            "subject-count-mismatch",
            f"expected {expected_count} separated subjects but found {len(boxes)}",
        )
    return _reading_order(boxes)


def normalize_sticker(
    rgba: Image.Image,
    box: tuple[int, int, int, int],
    canvas_size: int,
    padding_ratio: float,
) -> Image.Image:
    if canvas_size < 64:
        raise ProcessingFailure("invalid-request", "canvas_size must be at least 64")
    if not 0.02 <= padding_ratio <= 0.35:
        raise ProcessingFailure("invalid-request", "padding_ratio must be between 0.02 and 0.35")
    crop = rgba.crop(box)
    max_subject = max(1, int(round(canvas_size * (1.0 - 2.0 * padding_ratio))))
    scale = min(max_subject / crop.width, max_subject / crop.height)
    size = (
        max(1, int(round(crop.width * scale))),
        max(1, int(round(crop.height * scale))),
    )
    resized = crop.resize(size, Image.Resampling.LANCZOS)
    canvas = Image.new("RGBA", (canvas_size, canvas_size), (0, 0, 0, 0))
    offset = ((canvas_size - size[0]) // 2, (canvas_size - size[1]) // 2)
    canvas.alpha_composite(resized, offset)
    pixels = np.asarray(canvas).copy()
    pixels[pixels[:, :, 3] == 0, :3] = 0
    return Image.fromarray(pixels, "RGBA")


def _slugify(value: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", value.strip().lower()).strip("-")
    if not slug:
        raise ProcessingFailure("invalid-request", f"sticker name has no usable slug: {value!r}")
    return slug


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _source_touches_edge(alpha: np.ndarray) -> bool:
    mask = alpha >= ALPHA_OCCUPIED
    margin = SOURCE_EDGE_MARGIN
    return bool(
        mask[:margin, :].any()
        or mask[-margin:, :].any()
        or mask[:, :margin].any()
        or mask[:, -margin:].any()
    )


def _checkerboard(size: tuple[int, int], tile: int = 16) -> Image.Image:
    width, height = size
    image = Image.new("RGB", size, "#f7f7f7")
    draw = ImageDraw.Draw(image)
    for y in range(0, height, tile):
        for x in range(0, width, tile):
            if (x // tile + y // tile) % 2:
                draw.rectangle((x, y, x + tile - 1, y + tile - 1), fill="#e6e6e6")
    return image


def _make_contact_sheet(stickers: list[dict[str, Any]], output: Path) -> None:
    columns = min(4, max(1, len(stickers)))
    rows = math.ceil(len(stickers) / columns)
    cell = 220
    label_height = 30
    sheet = Image.new("RGB", (columns * cell, rows * (cell + label_height)), "#ffffff")
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()
    for index, item in enumerate(stickers):
        column = index % columns
        row = index // columns
        x = column * cell
        y = row * (cell + label_height)
        background = _checkerboard((cell, cell))
        sticker = Image.open(item["absolute_path"]).convert("RGBA")
        sticker.thumbnail((cell - 24, cell - 24), Image.Resampling.LANCZOS)
        offset = ((cell - sticker.width) // 2, (cell - sticker.height) // 2)
        background.paste(sticker, offset, sticker)
        sheet.paste(background, (x, y))
        draw.text((x + 8, y + cell + 8), item["name"], fill="#222222", font=font)
    output.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(output, format="PNG")


def _load_request(run_dir: Path) -> dict[str, Any]:
    request_path = run_dir / "sticker_request.json"
    if not request_path.exists():
        raise ProcessingFailure("invalid-request", f"missing request file: {request_path}")
    try:
        request = json.loads(request_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ProcessingFailure("invalid-request", f"cannot read request: {exc}") from exc
    if not isinstance(request, dict) or not isinstance(request.get("groups"), list):
        raise ProcessingFailure("invalid-request", "request must contain a groups array")
    if not request["groups"]:
        raise ProcessingFailure("invalid-request", "request groups cannot be empty")
    return request


def _write_json(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=True, indent=2) + "\n", encoding="utf-8")


def process_run(run_dir: Path) -> dict[str, object]:
    run_dir = run_dir.expanduser().resolve()
    request = _load_request(run_dir)
    work_dir = run_dir / "work"
    final_dir = run_dir / "final"
    qa_dir = run_dir / "qa"
    shutil.rmtree(work_dir, ignore_errors=True)
    shutil.rmtree(final_dir, ignore_errors=True)
    work_dir.mkdir(parents=True, exist_ok=True)
    qa_dir.mkdir(parents=True, exist_ok=True)

    raw_template = request.get("template", request.get("style", "reference-derived"))
    raw_finish = request.get("finish", "clean-flat")

    report: dict[str, Any] = {
        "schema_version": 1,
        "ok": False,
        "pack_name": request.get("pack_name", "sticker-pack"),
        "template": raw_template if isinstance(raw_template, str) else "",
        "finish": raw_finish if isinstance(raw_finish, str) else "",
        "style": raw_template if isinstance(raw_template, str) else "",
        "chroma_key": request.get("chroma_key"),
        "groups": [],
        "errors": [],
        "warnings": [],
    }
    staged: list[dict[str, Any]] = []

    try:
        if not isinstance(raw_template, str) or not raw_template.strip():
            raise ProcessingFailure("invalid-request", "template must be a non-empty string")
        if not isinstance(raw_finish, str) or not raw_finish.strip():
            raise ProcessingFailure("invalid-request", "finish must be a non-empty string")
        template = raw_template.strip()
        finish = raw_finish.strip()
        report.update({"template": template, "finish": finish, "style": template})

        key = parse_color(str(request.get("chroma_key", "")))
        canvas_size = int(request.get("canvas_size", 512))
        padding_ratio = float(request.get("padding_ratio", 0.1))
        used_slugs: set[str] = set()

        for raw_group in request["groups"]:
            if not isinstance(raw_group, dict):
                raise ProcessingFailure("invalid-request", "every group must be an object")
            group_id = _slugify(str(raw_group.get("id", "")))
            names = raw_group.get("names")
            if not isinstance(names, list) or not names or not all(isinstance(name, str) for name in names):
                raise ProcessingFailure("invalid-request", f"group {group_id} needs a non-empty names array")
            slugs = [_slugify(name) for name in names]
            if len(set(slugs)) != len(slugs) or used_slugs.intersection(slugs):
                raise ProcessingFailure("invalid-request", "sticker names must be unique after slugging")
            used_slugs.update(slugs)

            source_value = raw_group.get("source")
            if not isinstance(source_value, str) or not source_value:
                raise ProcessingFailure("invalid-request", f"group {group_id} needs a source path")
            source = (run_dir / source_value).resolve()
            if not source.is_relative_to(run_dir):
                raise ProcessingFailure("invalid-request", f"source escapes run directory: {source_value}")
            if not source.exists():
                raise ProcessingFailure("missing-source", f"source not found: {source}")

            image = Image.open(source).convert("RGB")
            rgba_array = remove_chroma(np.asarray(image), key)
            keyed_path = work_dir / "keyed" / f"{group_id}.png"
            keyed_path.parent.mkdir(parents=True, exist_ok=True)
            Image.fromarray(rgba_array, "RGBA").save(keyed_path)

            group_report: dict[str, Any] = {
                "id": group_id,
                "source": source_value,
                "expected_count": len(slugs),
                "keyed_source": str(keyed_path.relative_to(run_dir)),
                "ok": False,
            }
            try:
                alpha = rgba_array[:, :, 3]
                if _source_touches_edge(alpha):
                    raise ProcessingFailure(
                        "edge-clipped", f"group {group_id} has visible pixels against the source edge"
                    )
                boxes = segment_subjects(alpha, len(slugs))
                rgba_image = Image.fromarray(rgba_array, "RGBA")
                group_items: list[dict[str, Any]] = []
                for name, slug, box in zip(names, slugs, boxes, strict=True):
                    sticker = normalize_sticker(
                        rgba_image,
                        box,
                        canvas_size=canvas_size,
                        padding_ratio=padding_ratio,
                    )
                    alpha_out = np.asarray(sticker)[:, :, 3]
                    if any(
                        int(alpha_out[y, x]) != 0
                        for x, y in (
                            (0, 0),
                            (canvas_size - 1, 0),
                            (0, canvas_size - 1),
                            (canvas_size - 1, canvas_size - 1),
                        )
                    ):
                        raise ProcessingFailure(
                            "edge-clipped", f"normalized sticker {slug} has a nontransparent corner"
                        )
                    extracted_path = work_dir / "extracted" / group_id / f"{slug}.png"
                    extracted_path.parent.mkdir(parents=True, exist_ok=True)
                    sticker.save(extracted_path, format="PNG")
                    group_items.append(
                        {
                            "name": name,
                            "slug": slug,
                            "group": group_id,
                            "box": list(box),
                            "work_path": extracted_path,
                        }
                    )
                group_report.update(
                    {
                        "ok": True,
                        "found_count": len(boxes),
                        "boxes": [list(box) for box in boxes],
                    }
                )
                staged.extend(group_items)
            except ProcessingFailure as exc:
                group_report["error"] = {"code": exc.code, "message": exc.message}
                report["errors"].append(
                    {"code": exc.code, "group": group_id, "message": exc.message}
                )
            report["groups"].append(group_report)

        if report["errors"]:
            _write_json(qa_dir / "qa-report.json", report)
            return report

        final_dir.mkdir(parents=True, exist_ok=True)
        manifest_items: list[dict[str, Any]] = []
        contact_items: list[dict[str, Any]] = []
        for item in staged:
            destination = final_dir / f"{item['slug']}.png"
            shutil.copy2(item["work_path"], destination)
            manifest_item = {
                "name": item["name"],
                "slug": item["slug"],
                "type": "sticker",
                "group": item["group"],
                "width": canvas_size,
                "height": canvas_size,
                "template": report["template"],
                "finish": report["finish"],
                "style": report["style"],
                "path": destination.name,
                "sha256": _sha256(destination),
            }
            manifest_items.append(manifest_item)
            contact_items.append(
                {"name": item["name"], "absolute_path": destination, "path": destination.name}
            )

        manifest = {
            "schema_version": 1,
            "pack_name": report["pack_name"],
            "template": report["template"],
            "finish": report["finish"],
            "style": report["style"],
            "chroma_key": report["chroma_key"],
            "stickers": manifest_items,
        }
        _write_json(final_dir / "manifest.json", manifest)
        _make_contact_sheet(contact_items, qa_dir / "contact-sheet.png")
        report["ok"] = True
        report["outputs"] = {
            "manifest": "final/manifest.json",
            "contact_sheet": "qa/contact-sheet.png",
            "sticker_count": len(manifest_items),
        }
        _write_json(qa_dir / "qa-report.json", report)
        return report
    except ProcessingFailure as exc:
        report["errors"].append({"code": exc.code, "group": None, "message": exc.message})
        _write_json(qa_dir / "qa-report.json", report)
        return report
    except (OSError, ValueError, TypeError) as exc:
        report["errors"].append(
            {"code": "processing-error", "group": None, "message": str(exc)}
        )
        _write_json(qa_dir / "qa-report.json", report)
        return report


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-dir", required=True, help="run directory containing sticker_request.json")
    parser.add_argument("--force", action="store_true", help="replace existing generated work and final files")
    return parser


def main() -> int:
    args = build_parser().parse_args()
    run_dir = Path(args.run_dir).expanduser().resolve()
    final_manifest = run_dir / "final" / "manifest.json"
    if final_manifest.exists() and not args.force:
        print(f"Error: output exists: {final_manifest} (use --force to replace)", file=sys.stderr)
        return 2
    report = process_run(run_dir)
    qa_path = run_dir / "qa" / "qa-report.json"
    print(f"qa_report={qa_path}")
    if report.get("ok"):
        print(f"manifest={run_dir / 'final' / 'manifest.json'}")
        print(f"contact_sheet={run_dir / 'qa' / 'contact-sheet.png'}")
        return 0
    for error in report.get("errors", []):
        print(f"{error['code']}: {error['message']}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
