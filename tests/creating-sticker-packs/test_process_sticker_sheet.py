from __future__ import annotations

import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image, ImageDraw


SKILL_DIR = Path(__file__).resolve().parents[2] / "skills" / "creating-sticker-packs"
SCRIPT_PATH = SKILL_DIR / "scripts" / "process_sticker_sheet.py"
SPEC = importlib.util.spec_from_file_location("process_sticker_sheet", SCRIPT_PATH)
assert SPEC is not None and SPEC.loader is not None
PROCESSOR = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = PROCESSOR
SPEC.loader.exec_module(PROCESSOR)


class StickerProcessorTests(unittest.TestCase):
    key = "#ff00ff"

    def make_run(
        self,
        root: Path,
        image: Image.Image,
        names: list[str],
        *,
        group_id: str = "group-a",
        canvas_size: int = 256,
    ) -> Path:
        run_dir = root / "run"
        decoded = run_dir / "decoded"
        decoded.mkdir(parents=True)
        source = decoded / f"{group_id}.png"
        image.save(source)
        request = {
            "pack_name": "test-pack",
            "template": "colorful-hand-drawn",
            "finish": "marker-grain",
            "style": "colorful-hand-drawn",
            "canvas_size": canvas_size,
            "padding_ratio": 0.1,
            "chroma_key": self.key,
            "groups": [
                {
                    "id": group_id,
                    "source": f"decoded/{group_id}.png",
                    "names": names,
                }
            ],
        }
        (run_dir / "sticker_request.json").write_text(
            json.dumps(request), encoding="utf-8"
        )
        return run_dir

    def error_codes(self, report: dict[str, object]) -> set[str]:
        errors = report.get("errors", [])
        self.assertIsInstance(errors, list)
        return {str(item["code"]) for item in errors}

    def test_irregular_layout_and_wide_subjects_are_split_by_real_gaps(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            image = Image.new("RGB", (900, 620), self.key)
            draw = ImageDraw.Draw(image)
            draw.rounded_rectangle((45, 40, 390, 260), 40, fill="#ff7043")
            draw.ellipse((555, 55, 840, 250), fill="#ffd43b")
            draw.rounded_rectangle((70, 350, 430, 575), 55, fill="#43f25f")
            draw.polygon(
                [(590, 350), (850, 350), (790, 575), (635, 560)],
                fill="#438bff",
            )
            names = ["planner", "sun", "editor", "pencil"]
            run_dir = self.make_run(Path(temp), image, names)

            report = PROCESSOR.process_run(run_dir)

            self.assertTrue(report["ok"], report)
            self.assertEqual(
                sorted(path.stem for path in (run_dir / "final").glob("*.png")),
                sorted(names),
            )

    def test_magenta_key_preserves_bright_green_subject_pixels(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            image = Image.new("RGB", (500, 420), self.key)
            ImageDraw.Draw(image).rounded_rectangle(
                (90, 65, 410, 360), 70, fill="#43f25f"
            )
            run_dir = self.make_run(Path(temp), image, ["green-subject"])

            report = PROCESSOR.process_run(run_dir)

            self.assertTrue(report["ok"], report)
            sticker = Image.open(run_dir / "final" / "green-subject.png").convert("RGBA")
            red, green, blue, alpha = sticker.getpixel((128, 128))
            self.assertGreater(alpha, 250)
            self.assertGreater(green, 220)
            self.assertLess(red, 110)
            self.assertLess(blue, 150)

    def test_antialiased_white_rim_has_no_green_dominant_edge_pixels(self) -> None:
        high_resolution = Image.new("RGB", (800, 800), "#00ff00")
        ImageDraw.Draw(high_resolution).ellipse((120, 120, 680, 680), fill="#ffffff")
        source = high_resolution.resize((200, 200), Image.Resampling.LANCZOS)

        rgba = PROCESSOR.remove_chroma(
            PROCESSOR.np.asarray(source), PROCESSOR.parse_color("#00ff00")
        )

        edge = (rgba[:, :, 3] > 16) & (rgba[:, :, 3] < 250)
        self.assertTrue(edge.any())
        edge_rgb = rgba[:, :, :3][edge].astype("int16")
        green_excess = edge_rgb[:, 1] - edge_rgb[:, [0, 2]].max(axis=1)
        self.assertLessEqual(int(green_excess.max()), 8)

    def test_clipped_source_blocks_packaging_with_edge_clipped_code(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            image = Image.new("RGB", (500, 420), self.key)
            ImageDraw.Draw(image).ellipse((-20, 80, 250, 350), fill="#ffd43b")
            run_dir = self.make_run(Path(temp), image, ["clipped"])

            report = PROCESSOR.process_run(run_dir)

            self.assertFalse(report["ok"])
            self.assertIn("edge-clipped", self.error_codes(report))
            self.assertFalse((run_dir / "final" / "manifest.json").exists())
            self.assertTrue((run_dir / "qa" / "qa-report.json").exists())

    def test_expected_count_mismatch_blocks_packaging(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            image = Image.new("RGB", (700, 420), self.key)
            draw = ImageDraw.Draw(image)
            draw.rectangle((55, 70, 270, 350), fill="#ff7043")
            draw.rectangle((430, 70, 650, 350), fill="#438bff")
            run_dir = self.make_run(Path(temp), image, ["one", "two", "three"])

            report = PROCESSOR.process_run(run_dir)

            self.assertFalse(report["ok"])
            self.assertIn("subject-count-mismatch", self.error_codes(report))
            self.assertFalse((run_dir / "final" / "manifest.json").exists())

    def test_successful_pack_has_transparent_corners_manifest_and_contact_sheet(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            image = Image.new("RGB", (700, 420), self.key)
            draw = ImageDraw.Draw(image)
            draw.ellipse((65, 75, 285, 340), fill="#ffd43b")
            draw.rounded_rectangle((430, 75, 650, 340), 45, fill="#9a70ff")
            run_dir = self.make_run(Path(temp), image, ["moon", "planet"])

            report = PROCESSOR.process_run(run_dir)

            self.assertTrue(report["ok"], report)
            self.assertTrue((run_dir / "final" / "manifest.json").exists())
            self.assertTrue((run_dir / "qa" / "qa-report.json").exists())
            self.assertTrue((run_dir / "qa" / "contact-sheet.png").exists())
            manifest = json.loads(
                (run_dir / "final" / "manifest.json").read_text(encoding="utf-8")
            )
            self.assertEqual(manifest["template"], "colorful-hand-drawn")
            self.assertEqual(manifest["finish"], "marker-grain")
            self.assertEqual(report["template"], "colorful-hand-drawn")
            self.assertEqual(report["finish"], "marker-grain")
            self.assertEqual([item["name"] for item in manifest["stickers"]], ["moon", "planet"])
            for item in manifest["stickers"]:
                self.assertEqual(item["template"], "colorful-hand-drawn")
                self.assertEqual(item["finish"], "marker-grain")
            for name in ("moon", "planet"):
                sticker = Image.open(run_dir / "final" / f"{name}.png").convert("RGBA")
                self.assertEqual(sticker.size, (256, 256))
                self.assertEqual(
                    [
                        sticker.getpixel((0, 0))[3],
                        sticker.getpixel((255, 0))[3],
                        sticker.getpixel((0, 255))[3],
                        sticker.getpixel((255, 255))[3],
                    ],
                    [0, 0, 0, 0],
                )

    def test_legacy_style_defaults_to_clean_flat_finish(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            image = Image.new("RGB", (500, 420), self.key)
            ImageDraw.Draw(image).ellipse((90, 65, 410, 360), fill="#ffd43b")
            run_dir = self.make_run(Path(temp), image, ["legacy"])
            request_path = run_dir / "sticker_request.json"
            request = json.loads(request_path.read_text(encoding="utf-8"))
            request.pop("template")
            request.pop("finish")
            request_path.write_text(json.dumps(request), encoding="utf-8")

            report = PROCESSOR.process_run(run_dir)

            self.assertTrue(report["ok"], report)
            self.assertEqual(report["template"], "colorful-hand-drawn")
            self.assertEqual(report["finish"], "clean-flat")
            manifest = json.loads(
                (run_dir / "final" / "manifest.json").read_text(encoding="utf-8")
            )
            self.assertEqual(manifest["template"], "colorful-hand-drawn")
            self.assertEqual(manifest["finish"], "clean-flat")


if __name__ == "__main__":
    unittest.main()
