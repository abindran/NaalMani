import json
import struct
import tempfile
import unittest
from pathlib import Path

from naalmani.render import (
    RenderError,
    build_html,
    find_chrome,
    render_png,
    resolve_fonts,
    sheet_pixel_size,
    token_css,
)
from naalmani.sheet import document_to_sheet
from tests.tags import publish

ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "examples" / "1-1-2027.json"
TOKENS = ROOT / "SDD" / "design" / "tokens" / "sheet.json"


def _png_size(path: Path) -> tuple[int, int]:
    header = path.read_bytes()[:24]
    if header[:8] != b"\x89PNG\r\n\x1a\n":
        raise AssertionError("not a png")
    return struct.unpack(">II", header[16:24])


def _fonts_ok() -> bool:
    try:
        resolve_fonts()
    except RenderError:
        return False
    return True


class HtmlTests(unittest.TestCase):
    pass


def specimen_html_keeps_tamil_text(self):
    sheet = json.loads(EXAMPLE.read_text(encoding="utf-8"))
    page = build_html(document_to_sheet(sheet))
    self.assertIn('lang="ta"', page)
    self.assertIn("Noto Sans Tamil", page)
    self.assertIn("நல்ல செயல்களின் மூலம் மற்றவர்களுக்கு வழிகாட்டியாக இருங்கள்", page)
    self.assertIn("வெள்ளி", page)
    self.assertIn("மார்கழி", page)
    self.assertIn("இராசி பலன்", page)
    self.assertNotIn(">None<", page)
    self.assertNotIn(">null<", page)


def missing_fields_leave_the_structure_in_place(self):
    page = build_html(
        {
            "date": "2027-01-01",
            "weekday_ta": "வெள்ளி",
            "month_ta": "ஜனவரி",
            "note": "a < b & c",
        }
    )
    self.assertIn("கௌரி நல்ல நேரம்", page)
    self.assertIn("சந்திராஷ்டமம்", page)
    self.assertIn("மேஷம்", page)
    self.assertIn("a &lt; b &amp; c", page)
    self.assertNotIn(">None<", page)
    self.assertIn('class="quote"', page)


def bad_date_is_rejected(self):
    with self.assertRaises(RenderError):
        build_html({"date": "tomorrow"})


def stylesheet_reads_design_tokens(self):
    css = (ROOT / "naalmani" / "sheet.css").read_text(encoding="utf-8")
    self.assertNotIn("#", css)
    tokens = json.loads(TOKENS.read_text(encoding="utf-8"))
    page = build_html({"date": "2027-01-01", "month_ta": "ஜனவரி", "weekday_ta": "வெள்ளி"})
    self.assertIn(tokens["color"]["primary"], token_css(tokens))
    self.assertIn(tokens["color"]["marigold"], page)
    self.assertIn(tokens["color"]["paper"], page)
    design = (ROOT / "SDD" / "design" / "DESIGN.md").read_text(encoding="utf-8")
    self.assertIn(tokens["color"]["primary"], design)
    self.assertIn(tokens["color"]["marigold"], design)


publish(HtmlTests, "REQ-CAL-008", specimen_html_keeps_tamil_text)
publish(HtmlTests, "REQ-CAL-011", missing_fields_leave_the_structure_in_place)
publish(HtmlTests, "REQ-CAL-008", bad_date_is_rejected)
publish(HtmlTests, "REQ-CAL-012", stylesheet_reads_design_tokens)


@unittest.skipUnless(find_chrome() and _fonts_ok(), "Chrome and Noto fonts are required")
class PngTests(unittest.TestCase):
    pass


def specimen_renders_a_high_resolution_png(self):
    sheet = json.loads(EXAMPLE.read_text(encoding="utf-8"))
    with tempfile.TemporaryDirectory() as tmp:
        output = Path(tmp) / "sheet.png"
        render_png(sheet, output, scale=2)
        self.assertGreater(output.stat().st_size, 50_000)
        width, height = _png_size(output)
        expect_w, expect_h = sheet_pixel_size()
        self.assertGreaterEqual(width, expect_w * 2)
        self.assertGreaterEqual(height, expect_h * 2)


publish(PngTests, "REQ-CAL-009", specimen_renders_a_high_resolution_png)


if __name__ == "__main__":
    unittest.main()
