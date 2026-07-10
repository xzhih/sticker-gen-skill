import unittest
from pathlib import Path

from PIL import Image


ROOT = Path(__file__).resolve().parents[2]
PRESET = "orbit-task-crew"


class PresetAssetTests(unittest.TestCase):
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
