import hashlib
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
            "pop-slogan-decals": "retro-screen-print",
            "retro-print": "retro-screen-print",
            "soft-crayon": "soft-crayon",
            "soft-ui-glyphs": "clean-flat",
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
            "pop-slogan-decals",
            "soft-ui-glyphs",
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

    def test_pop_slogan_decals_visual_assets_are_usable(self) -> None:
        anchor = (
            ROOT
            / "skills/creating-sticker-packs/references/preset-anchors/pop-slogan-decals.png"
        )
        preview = ROOT / "assets/templates-gallery/pop-slogan-decals__MakeWaves.png"
        manifest_path = (
            ROOT / "assets/examples/pop-slogan-decals/final/manifest.json"
        )
        expected_slugs = [
            "make-waves",
            "stay-curious",
            "go-create",
            "keep-momentum",
            "bright-idea",
            "play-more",
        ]

        with Image.open(anchor) as image:
            self.assertGreaterEqual(image.width, 1600)
            self.assertGreaterEqual(image.height, 1000)
            self.assertIn(image.mode, {"RGB", "RGBA"})

        with Image.open(preview) as image:
            self.assertEqual(image.mode, "RGBA")
            self.assertEqual(image.getchannel("A").getextrema(), (0, 255))

        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        self.assertEqual(
            [sticker["slug"] for sticker in manifest["stickers"]],
            expected_slugs,
        )
        for slug in expected_slugs:
            sticker_path = ROOT / "assets/examples/pop-slogan-decals/final" / f"{slug}.png"
            with Image.open(sticker_path) as image:
                rgba = image.convert("RGBA")
                self.assertEqual(rgba.size, (1024, 1024))
                self.assertTrue(
                    all(
                        rgba.getpixel(point)[3] == 0
                        for point in ((0, 0), (1023, 0), (0, 1023), (1023, 1023))
                    )
                )

    def test_soft_ui_glyphs_are_rimless_and_usable(self) -> None:
        anchor = (
            ROOT
            / "skills/creating-sticker-packs/references/preset-anchors/soft-ui-glyphs.png"
        )
        preview = ROOT / "assets/templates-gallery/soft-ui-glyphs__UploadReady.png"
        manifest_path = ROOT / "assets/examples/soft-ui-glyphs/final/manifest.json"
        expected_slugs = [
            "focus-mode",
            "quick-note",
            "upload-ready",
            "link-flow",
            "search-space",
            "tune-controls",
        ]
        with Image.open(anchor) as image:
            self.assertGreaterEqual(image.width, 1536)
            self.assertGreaterEqual(image.height, 1000)
            self.assertIn(image.mode, {"RGB", "RGBA"})

        with Image.open(preview) as image:
            self.assertEqual(image.mode, "RGBA")
            self.assertEqual(image.getchannel("A").getextrema(), (0, 255))

        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        self.assertEqual(
            [sticker["slug"] for sticker in manifest["stickers"]],
            expected_slugs,
        )
        key = tuple(
            int(manifest["chroma_key"].lstrip("#")[index : index + 2], 16)
            for index in (0, 2, 4)
        )
        for slug in expected_slugs:
            sticker_path = ROOT / "assets/examples/soft-ui-glyphs/final" / f"{slug}.png"
            with Image.open(sticker_path) as image:
                rgba = image.convert("RGBA")
                self.assertEqual(rgba.size, (1024, 1024))
                self.assertTrue(
                    all(
                        rgba.getpixel(point)[3] == 0
                        for point in ((0, 0), (1023, 0), (0, 1023), (1023, 1023))
                    )
                )
                partial_edge_colors = set()
                opaque = []
                glyph = []
                for y in range(rgba.height):
                    for x in range(rgba.width):
                        red, green, blue, alpha = rgba.getpixel((x, y))
                        if 0 < alpha < 255:
                            partial_edge_colors.add((red, green, blue))
                        if alpha >= 250:
                            opaque.append((x, y))
                            if max(red, green, blue) < 70:
                                glyph.append((x, y))

                self.assertTrue(partial_edge_colors)
                visible_edge_count = 0
                key_like_edge_count = 0
                light_neutral_edge_count = 0
                for red, green, blue, alpha in rgba.get_flattened_data():
                    if not 24 <= alpha < 255:
                        continue
                    visible_edge_count += 1
                    key_distance = sum(
                        (channel - key_channel) ** 2
                        for channel, key_channel in zip(
                            (red, green, blue), key, strict=True
                        )
                    ) ** 0.5
                    if key_distance < 50:
                        key_like_edge_count += 1
                    if (
                        min(red, green, blue) > 180
                        and max(red, green, blue) - min(red, green, blue) < 8
                    ):
                        light_neutral_edge_count += 1
                self.assertGreater(visible_edge_count, 0)
                self.assertLess(key_like_edge_count / visible_edge_count, 0.005)
                self.assertLess(light_neutral_edge_count / visible_edge_count, 0.12)

                def bounding_box(
                    points: list[tuple[int, int]],
                ) -> tuple[int, int, int, int]:
                    return (
                        min(x for x, _ in points),
                        min(y for _, y in points),
                        max(x for x, _ in points) + 1,
                        max(y for _, y in points) + 1,
                    )

                tile_box = bounding_box(opaque)
                glyph_box = bounding_box(glyph)
                tile_width = tile_box[2] - tile_box[0]
                tile_height = tile_box[3] - tile_box[1]
                glyph_width = glyph_box[2] - glyph_box[0]
                glyph_height = glyph_box[3] - glyph_box[1]
                width_ratio = glyph_width / tile_width
                height_ratio = glyph_height / tile_height
                self.assertGreaterEqual(width_ratio, 0.52)
                self.assertLessEqual(width_ratio, 0.72)
                self.assertGreaterEqual(height_ratio, 0.52)
                self.assertLessEqual(height_ratio, 0.72)
                self.assertLessEqual(min(width_ratio, height_ratio), 0.66)

            manifest_item = next(
                sticker for sticker in manifest["stickers"] if sticker["slug"] == slug
            )
            self.assertEqual(
                hashlib.sha256(sticker_path.read_bytes()).hexdigest(),
                manifest_item["sha256"],
            )

        style_contract = (
            ROOT / "skills/creating-sticker-packs/references/style-presets.md"
        ).read_text(encoding="utf-8")
        self.assertIn("no exterior white or gray die-cut rim", style_contract)
        self.assertIn("colored tile is the complete sticker silhouette", style_contract)
        self.assertIn("5–6.5%", style_contract)
        self.assertIn("54–64%", style_contract)
        self.assertIn("visual breathing room", style_contract)


if __name__ == "__main__":
    unittest.main()
