import tempfile
import unittest
from pathlib import Path

from PIL import Image

from app.bot import clean_watermark_text, sheet_watermark
from app.user_preferences import UserPreferences
from app.vthumb import (
    THEME_BY_NAME,
    MediaInfo,
    SourceInfo,
    compose_contact_sheet,
    watermark_slot,
)


class SlotTests(unittest.TestCase):
    def test_slots(self):
        self.assertEqual(watermark_slot(THEME_BY_NAME["potplayer"]), "header_right")
        self.assertEqual(watermark_slot(THEME_BY_NAME["black_bg"]), "header_right")
        self.assertEqual(watermark_slot(THEME_BY_NAME["white_bg"]), "header_right")
        self.assertEqual(watermark_slot(THEME_BY_NAME["minimal_black"]), "footer_left")
        self.assertEqual(watermark_slot(THEME_BY_NAME["minimal_white"]), "footer_left")
        self.assertEqual(watermark_slot(THEME_BY_NAME["pure_image"]), "none")

    def test_clean_text(self):
        self.assertEqual(clean_watermark_text("  hello   world "), "hello world")
        self.assertIsNone(clean_watermark_text("   "))
        self.assertIsNone(clean_watermark_text("x" * 33))


class HideTests(unittest.TestCase):
    def test_grant_required_to_hide(self):
        class Access:
            def has_grant(self, user_id):
                return user_id == 7

        with tempfile.TemporaryDirectory() as directory:
            prefs = UserPreferences(Path(directory) / "preferences.json")
            self.assertEqual(sheet_watermark(Access(), prefs, 9, "zh", "potplayer"), "")
            prefs.watermark_off.add(9)
            prefs.watermark_off.add(7)
            import app.bot as bot
            bot._watermarks = type("S", (), {"text_for": lambda self, lang: "MARK"})()
            try:
                self.assertEqual(sheet_watermark(Access(), prefs, 9, "zh", "potplayer"), "MARK")
                self.assertEqual(sheet_watermark(Access(), prefs, 7, "zh", "potplayer"), "")
                self.assertEqual(sheet_watermark(Access(), prefs, 7, "zh", "pure_image"), "")
            finally:
                bot._watermarks = None


def _sheet(theme: str, mark: str, path: Path) -> Image.Image:
    frame = path / "f.png"
    Image.new("RGB", (32, 18), (40, 80, 120)).save(frame)
    out = path / f"{theme}.png"
    compose_contact_sheet(
        SourceInfo(url="x", filename="clip.mp4", size=1000),
        out,
        [frame, frame],
        [1.0, 2.0],
        MediaInfo(duration=10, width=32, height=18, fps="30", video_codec="h264", audio_codec="aac"),
        800,
        2,
        THEME_BY_NAME[theme],
        watermark=mark,
    )
    return Image.open(out).convert("RGB")


def _mark_sits_above_the_frames(marked: Image.Image, plain: Image.Image) -> bool:
    """True when the only right-side difference is below the filename line."""
    w, h = marked.size
    for y in range(4, 36):
        for x in range(w - 180, w - 8):
            if marked.getpixel((x, y)) != plain.getpixel((x, y)):
                return False
    for y in range(36, h // 2):
        for x in range(w - 180, w - 8):
            if marked.getpixel((x, y)) != plain.getpixel((x, y)):
                return True
    return False


class DrawTests(unittest.TestCase):
    def test_rich_mark_is_in_the_header_not_on_the_frames(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            marked = _sheet("potplayer", "MARK", root)
            plain = _sheet("potplayer", "", root)
            w, h = marked.size
            self.assertTrue(_mark_sits_above_the_frames(marked, plain))
            self.assertEqual(marked.getpixel((w // 2, h // 2)), plain.getpixel((w // 2, h // 2)))
            pure = _sheet("pure_image", "MARK", root)
            pure_plain = _sheet("pure_image", "", root)
            self.assertEqual(list(pure.getdata()), list(pure_plain.getdata()))

    def test_minimal_mark_is_bottom_left(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            marked = _sheet("minimal_black", "MARK", root)
            plain = _sheet("minimal_black", "", root)
            w, h = marked.size
            self.assertFalse(_mark_sits_above_the_frames(marked, plain))
            footer = [(24, y) for y in range(h - 40, h - 4)]
            self.assertTrue(any(marked.getpixel(px) != plain.getpixel(px) for px in footer))
            self.assertEqual(marked.getpixel((w // 2, min(h // 2, h - 50))), plain.getpixel((w // 2, min(h // 2, h - 50))))

    def test_long_filename_wraps_before_the_watermark(self):
        from app.vthumb import build_header_lines, load_font

        font = load_font(37, bold=True)
        name = "给我的继兄加油打气" * 12 + ".mp4"
        source = SourceInfo(url="x", filename=name, size=1000)
        meta = MediaInfo(duration=10, width=32, height=18, fps="30", video_codec="h264", audio_codec="aac")
        first_width = 900
        lines = build_header_lines(source, meta, first_width, 1800, lang="zh", font=font)
        self.assertGreater(len(lines), 1)
        self.assertLessEqual(font.getlength(lines[0]), first_width + 1)
        self.assertFalse(lines[-5].strip().lower() in {".mp4", "mp4", "p4"})
        self.assertTrue(any(".mp4" in line for line in lines[:5]))


if __name__ == "__main__":
    unittest.main()
