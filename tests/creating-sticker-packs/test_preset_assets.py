import json
import unittest
from pathlib import Path

from PIL import Image


ROOT = Path(__file__).resolve().parents[2]
PRESET = "orbit-task-crew"


class PresetAssetTests(unittest.TestCase):
    def test_finish_comparison_assets_are_transparent_and_documented(self) -> None:
        finishes = [
            "clean-flat",
            "marker-grain",
            "ink-doodle",
            "retro-screen-print",
            "soft-crayon",
        ]
        readmes = [
            (ROOT / "README.md").read_text(encoding="utf-8"),
            (ROOT / "README.zh.md").read_text(encoding="utf-8"),
        ]
        for finish in finishes:
            relative_path = f"assets/finish-comparison/{finish}.png"
            for readme in readmes:
                with self.subTest(finish=finish):
                    self.assertIn(relative_path, readme)

            image_path = ROOT / relative_path
            with Image.open(image_path) as image:
                rgba = image.convert("RGBA")
                self.assertEqual(rgba.size, (768, 768))
                self.assertEqual(rgba.getchannel("A").getextrema(), (0, 255))
                self.assertTrue(
                    all(
                        rgba.getpixel(point)[3] == 0
                        for point in ((0, 0), (767, 0), (0, 767), (767, 767))
                    )
                )

            if finish != "clean-flat":
                anchor_path = (
                    ROOT
                    / "skills/creating-sticker-packs/references/finish-anchors"
                    / f"{finish}.png"
                )
                with Image.open(anchor_path) as anchor:
                    rgba = anchor.convert("RGBA")
                    self.assertEqual(rgba.size, (768, 768))
                    self.assertEqual(rgba.getchannel("A").getextrema(), (0, 255))

    def test_showcase_manifests_record_template_and_finish(self) -> None:
        expected = {
            "colorful-hand-drawn": "marker-grain",
            "monochrome-doodle": "ink-doodle",
            "orbit-task-crew": "clean-flat",
            "retro-print": "retro-screen-print",
            "soft-crayon": "soft-crayon",
        }
        for template, finish in expected.items():
            manifest_path = ROOT / "assets/examples" / template / "final/manifest.json"
            report_path = ROOT / "assets/examples" / template / "qa/qa-report.json"
            for path in (manifest_path, report_path):
                data = json.loads(path.read_text(encoding="utf-8"))
                with self.subTest(path=path):
                    self.assertEqual(data["template"], template)
                    self.assertEqual(data["finish"], finish)

            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            for sticker in manifest["stickers"]:
                with self.subTest(path=manifest_path, sticker=sticker["slug"]):
                    self.assertEqual(sticker["template"], template)
                    self.assertEqual(sticker["finish"], finish)

    def test_shipped_text_has_no_source_project_or_host_font_dependency(self) -> None:
        text_files = [
            ROOT / "README.md",
            ROOT / "README.zh.md",
            ROOT / "skills/creating-sticker-packs/SKILL.md",
            ROOT / "skills/creating-sticker-packs/references/style-presets.md",
            ROOT / "skills/creating-sticker-packs/references/workflow-contract.md",
        ]
        forbidden = [
            "to" + "mind",
            "website" + "-redesign",
            "login" + "-stickers",
            "playful " + "login scenes",
            "趣味" + "登录场景",
            "/" + "Users/",
            "/" + "Library/" + "Fonts/",
            "/" + "System/" + "Library/Fonts/",
        ]
        for path in text_files:
            text = path.read_text(encoding="utf-8")
            with self.subTest(path=path):
                for value in forbidden:
                    self.assertNotIn(value, text)

    def test_templates_and_finishes_are_declared_separately(self) -> None:
        paths = [
            ROOT / "README.md",
            ROOT / "README.zh.md",
            ROOT / "skills/creating-sticker-packs/SKILL.md",
            ROOT / "skills/creating-sticker-packs/references/style-presets.md",
            ROOT / "skills/creating-sticker-packs/references/workflow-contract.md",
        ]
        templates = [
            "orbit-task-crew",
            "colorful-hand-drawn",
            "monochrome-doodle",
            "retro-print",
            "soft-crayon",
        ]
        finishes = [
            "clean-flat",
            "marker-grain",
            "ink-doodle",
            "retro-screen-print",
            "soft-crayon",
        ]

        for path in paths:
            text = path.read_text(encoding="utf-8")
            with self.subTest(path=path):
                for template in templates:
                    self.assertIn(template, text)
                for finish in finishes:
                    self.assertIn(finish, text)

        skill = (ROOT / "skills/creating-sticker-packs/SKILL.md").read_text(
            encoding="utf-8"
        )
        self.assertIn("default finish is `clean-flat`", skill)

    def test_orbit_task_crew_is_declared_consistently(self) -> None:
        paths = [
            ROOT / "README.md",
            ROOT / "README.zh.md",
            ROOT / "skills/creating-sticker-packs/SKILL.md",
            ROOT / "skills/creating-sticker-packs/references/style-presets.md",
            ROOT / "skills/creating-sticker-packs/references/workflow-contract.md",
        ]

        for path in paths:
            with self.subTest(path=path):
                self.assertIn(PRESET, path.read_text(encoding="utf-8"))

    def test_orbit_task_crew_visual_assets_are_usable(self) -> None:
        anchor = (
            ROOT
            / "skills/creating-sticker-packs/references/preset-anchors/orbit-task-crew.png"
        )
        preview = ROOT / "assets/templates-gallery/orbit-task-crew__TopicScout.png"

        with Image.open(anchor) as image:
            self.assertGreaterEqual(image.width, 900)
            self.assertGreaterEqual(image.height, 900)
            self.assertIn(image.mode, {"RGB", "RGBA"})

        with Image.open(preview) as image:
            self.assertEqual(image.mode, "RGBA")
            self.assertEqual(image.getchannel("A").getextrema(), (0, 255))


if __name__ == "__main__":
    unittest.main()
