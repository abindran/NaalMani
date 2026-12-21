"""Tests for the committed static web site generator."""

from __future__ import annotations

import json
import re
import struct
import tempfile
import unittest
from datetime import date
from pathlib import Path

from naalmani.render import RenderError, find_chrome, resolve_fonts, sheet_pixel_size
from naalmani.web_build import (
    IMAGE_EXT,
    SITE_ORIGIN,
    build_web,
    clamp_local_date,
    day_alt_text,
    day_dates,
    day_html,
    image_href,
    image_path,
    neighbor_href,
    render_day_image,
    site_css,
    site_js,
)
from tests.tags import publish

ROOT = Path(__file__).resolve().parents[1]
DATA_2027 = ROOT / "data" / "2027"
WEB = ROOT / "web"

PRINT_LOCKS = {
    ("spacing", "sheetWidth"): "1446px",
    ("spacing", "sheetHeight"): "748px",
    ("fontSize", "date"): "286px",
    ("color", "primary"): "#1B2A6B",
}


class WebBuildTests(unittest.TestCase):
    """REQ-WEB coverage for build-web."""


def _load_day(iso: str) -> dict:
    return json.loads((DATA_2027 / f"{iso}.json").read_text(encoding="utf-8"))


def _sheet_size() -> tuple[int, int]:
    return sheet_pixel_size()


def _webp_size(path: Path) -> tuple[int, int]:
    data = path.read_bytes()
    if len(data) < 30 or data[0:4] != b"RIFF" or data[8:12] != b"WEBP":
        raise AssertionError(f"not a webp: {path}")
    offset = 12
    while offset + 8 <= len(data):
        chunk = data[offset : offset + 4]
        size = struct.unpack("<I", data[offset + 4 : offset + 8])[0]
        payload = offset + 8
        if chunk == b"VP8X" and payload + 10 <= len(data):
            width = 1 + int.from_bytes(data[payload + 4 : payload + 7], "little")
            height = 1 + int.from_bytes(data[payload + 7 : payload + 10], "little")
            return width, height
        if chunk == b"VP8 " and payload + 10 <= len(data):
            width = struct.unpack("<H", data[payload + 6 : payload + 8])[0] & 0x3FFF
            height = struct.unpack("<H", data[payload + 8 : payload + 10])[0] & 0x3FFF
            return width, height
        if chunk == b"VP8L" and payload + 5 <= len(data):
            bits = struct.unpack("<I", data[payload + 1 : payload + 5])[0]
            width = (bits & 0x3FFF) + 1
            height = ((bits >> 14) & 0x3FFF) + 1
            return width, height
        offset = payload + size + (size & 1)
    raise AssertionError(f"could not read webp size: {path}")


def _assert_day_image_page(test: unittest.TestCase, iso: str, html: str) -> None:
    width, height = _sheet_size()
    document = _load_day(iso)
    test.assertIn('lang="en"', html)
    test.assertIn(f'src="{image_href(iso)}"', html)
    test.assertIn(f'width="{width}"', html)
    test.assertIn(f'height="{height}"', html)
    test.assertIn(iso, html)
    test.assertIn(day_alt_text(document).split(" / ")[0], html)
    test.assertNotIn('class="ygowri"', html)
    test.assertNotIn('class="ynalla"', html)
    test.assertNotIn('class="rasi-list"', html)
    image = WEB / "images" / f"{iso}.{IMAGE_EXT}"
    test.assertTrue(image.is_file(), f"missing {image}")
    test.assertGreater(image.stat().st_size, 1000)
    test.assertEqual(_webp_size(image), (width, height))


def _chrome_ready() -> bool:
    if not find_chrome():
        return False
    try:
        resolve_fonts()
    except RenderError:
        return False
    return True


def test_build_emits_site_files(self):
    width, height = _sheet_size()
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        data = root / "data" / "2027"
        data.mkdir(parents=True)
        for day in day_dates():
            src = DATA_2027 / f"{day.isoformat()}.json"
            (data / src.name).write_text(src.read_text(encoding="utf-8"), encoding="utf-8")
        design = root / "SDD" / "design" / "tokens"
        design.mkdir(parents=True)
        (design / "sheet.json").write_text(
            (ROOT / "SDD" / "design" / "tokens" / "sheet.json").read_text(encoding="utf-8"),
            encoding="utf-8",
        )
        out = build_web(root, render_images=False)
        self.assertEqual(out, root / "web")
        self.assertTrue((out / "index.html").is_file())
        self.assertTrue((out / "404.html").is_file())
        self.assertTrue((out / "assets" / "site.css").is_file())
        self.assertTrue((out / "assets" / "site.js").is_file())
        self.assertTrue((out / "images").is_dir())
        self.assertEqual(len(list(out.glob("2027-*/index.html"))), 365)
        first = (out / "2027-01-01" / "index.html").read_bytes()
        self.assertIn(f'width="{width}"'.encode(), first)
        self.assertIn(f'height="{height}"'.encode(), first)
        self.assertIn(b"/images/2027-01-01.webp", first)
        build_web(root, render_images=False)
        second = (out / "2027-01-01" / "index.html").read_bytes()
        self.assertEqual(first, second)


def test_day_image_render_is_deterministic(self):
    if not _chrome_ready():
        self.skipTest("Chrome and Noto fonts are required to render sheet images")
    width, height = _sheet_size()
    document = _load_day("2027-01-01")
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp) / "web"
        first = render_day_image(document, root, width=width, height=height)
        second_root = Path(tmp) / "web-b"
        second = render_day_image(document, second_root, width=width, height=height)
        self.assertEqual(first.name, f"2027-01-01.{IMAGE_EXT}")
        self.assertEqual(_webp_size(first), (width, height))
        self.assertEqual(first.read_bytes(), second.read_bytes())
        self.assertEqual(image_path(root, "2027-01-01"), first)


def test_committed_web_has_365_days(self):
    self.assertTrue(WEB.is_dir(), "web/ must be committed")
    pages = sorted(WEB.glob("2027-*/index.html"))
    self.assertEqual(len(pages), 365)
    self.assertTrue((WEB / "index.html").is_file())
    self.assertTrue((WEB / "404.html").is_file())
    self.assertTrue((WEB / "assets" / "site.css").is_file())
    self.assertTrue((WEB / "assets" / "site.js").is_file())


def test_committed_web_has_365_images(self):
    images = sorted((WEB / "images").glob(f"2027-*.{IMAGE_EXT}"))
    self.assertEqual(len(images), 365)
    width, height = _sheet_size()
    sample = WEB / "images" / f"2027-01-01.{IMAGE_EXT}"
    self.assertTrue(sample.is_file())
    self.assertEqual(_webp_size(sample), (width, height))
    mid = WEB / "images" / f"2027-06-15.{IMAGE_EXT}"
    self.assertTrue(mid.is_file())
    self.assertEqual(_webp_size(mid), (width, height))


def test_committed_web_matches_data(self):
    for day in day_dates():
        iso = day.isoformat()
        html = (WEB / iso / "index.html").read_text(encoding="utf-8")
        _assert_day_image_page(self, iso, html)


def test_clamp_and_neighbors(self):
    self.assertEqual(clamp_local_date(date(2026, 12, 19)), ("2027-01-01", True))
    self.assertEqual(clamp_local_date(date(2028, 1, 1)), ("2027-12-31", True))
    self.assertEqual(clamp_local_date(date(2027, 6, 15)), ("2027-06-15", False))
    self.assertIsNone(neighbor_href(date(2027, 1, 1), -1))
    self.assertEqual(neighbor_href(date(2027, 1, 1), 1), "/2027-01-02/")
    self.assertIsNone(neighbor_href(date(2027, 12, 31), 1))
    self.assertEqual(neighbor_href(date(2027, 12, 31), -1), "/2027-12-30/")


def test_root_and_fallback_wiring(self):
    root = (WEB / "index.html").read_text(encoding="utf-8")
    self.assertIn("window.location.replace", root)
    self.assertIn("2027-01-01", root)
    self.assertIn("fallback=1", root)
    self.assertIn('href="/2027-01-01/"', root)
    day = (WEB / "2027-01-01" / "index.html").read_text(encoding="utf-8")
    self.assertIn("data-fallback-cue", day)
    self.assertIn('params.get("fallback") === "1"', site_js())


def test_nav_links_and_keyboard(self):
    mid = (WEB / "2027-06-15" / "index.html").read_text(encoding="utf-8")
    self.assertIn('href="/2027-06-14/"', mid)
    self.assertIn('href="/2027-06-16/"', mid)
    first = (WEB / "2027-01-01" / "index.html").read_text(encoding="utf-8")
    self.assertIn("nav-disabled nav-prev", first)
    self.assertIn('href="/2027-01-02/"', first)
    last = (WEB / "2027-12-31" / "index.html").read_text(encoding="utf-8")
    self.assertIn("nav-disabled nav-next", last)
    self.assertIn('href="/2027-12-30/"', last)
    script = site_js()
    self.assertIn("ArrowLeft", script)
    self.assertIn("ArrowRight", script)
    self.assertIn("INPUT", script)
    self.assertIn("touchstart", script)
    self.assertIn("touchend", script)


def test_date_picker_and_canonical(self):
    page = (WEB / "2027-08-20" / "index.html").read_text(encoding="utf-8")
    self.assertIn('min="2027-01-01"', page)
    self.assertIn('max="2027-12-31"', page)
    self.assertIn('value="2027-08-20"', page)
    self.assertIn(f'href="{SITE_ORIGIN}/2027-08-20/"', page)
    self.assertIn('window.location.href = "/" + value + "/"', site_js())


def test_image_markup_and_alt(self):
    from naalmani.monthly import monthly_pixel_size

    width, height = _sheet_size()
    monthly_width, monthly_height = monthly_pixel_size()
    document = _load_day("2027-01-01")
    html = day_html(
        document,
        width=width,
        height=height,
        monthly_width=monthly_width,
        monthly_height=monthly_height,
    )
    self.assertIn('src="/images/2027-01-01.webp"', html)
    self.assertIn(f'width="{width}"', html)
    self.assertIn(f'height="{height}"', html)
    self.assertIn("NaalMani daily calendar sheet for 2027-01-01", html)
    self.assertIn("நாள்மணி நாட்காட்டி", html)
    self.assertIn("Daily", html)
    self.assertIn("Monthly", html)
    self.assertIn("data-i18n=\"view.daily\"", html)
    self.assertNotIn("None", html)


def test_css_uses_custom_properties(self):
    css = site_css()
    self.assertIn(":root {", css)
    self.assertIn("--color-paper:", css)
    self.assertIn("--color-page:", css)
    self.assertIn("--size-webDate:", css)
    self.assertIn(".sheet-image", css)
    self.assertIn("var(--color-page)", css)
    self.assertIn("var(--color-paper)", css)
    self.assertIn("var(--space-webFrameLine)", css)
    self.assertIn("var(--space-webFramePad)", css)
    self.assertIn("var(--space-webFramePadLg)", css)
    self.assertIn("var(--radius-webFrame)", css)
    self.assertIn(".sheet-frame", css)
    self.assertRegex(css, r"@media \(min-width: ")
    body = css.split("}", 1)[1] if "}" in css else css
    hard_colors = re.findall(r"#[0-9A-Fa-f]{3,8}\b", body)
    self.assertEqual(hard_colors, [], hard_colors)
    self.assertNotIn("100vh", body)
    self.assertNotIn("line-height: 1.4", body)
    self.assertIn("var(--space-webViewport)", body)
    self.assertIn("--breakpoint-desktop:", css)
    tokens = json.loads(
        (ROOT / "SDD" / "design" / "tokens" / "sheet.json").read_text(encoding="utf-8")
    )
    self.assertIn(f"@media (min-width: {tokens['breakpoint']['desktop']})", css)
    self.assertEqual(tokens["color"]["page"], "#FFFFFF")
    self.assertEqual(tokens["color"]["paper"], "#FBF4E6")
    self.assertEqual(tokens["color"]["primary"], "#1B2A6B")
    self.assertEqual(tokens["spacing"]["webFrameLine"], "3.5px")
    self.assertEqual(tokens["radius"]["webFrame"], "14px")


def test_print_tokens_unchanged(self):
    tokens = json.loads(
        (ROOT / "SDD" / "design" / "tokens" / "sheet.json").read_text(encoding="utf-8")
    )
    for (group, key), value in PRINT_LOCKS.items():
        self.assertEqual(tokens[group][key], value)
    self.assertIn("webPad", tokens["spacing"])
    self.assertIn("webFramePad", tokens["spacing"])
    self.assertIn("desktop", tokens["breakpoint"])
    self.assertEqual(tokens["spacing"]["webMax"], "1446px")


def test_wrangler_config(self):
    text = (ROOT / "wrangler.jsonc").read_text(encoding="utf-8")
    self.assertIn('"name": "naalmani"', text)
    self.assertIn('"directory": "web"', text)
    self.assertIn('"pattern": "naalmani.uyil.org"', text)
    self.assertIn('"custom_domain": true', text)
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    self.assertIn("naalmani build-web", readme)
    self.assertIn("wrangler deploy", readme)


def test_tech_stack_web(self):
    stack = (ROOT / "SDD" / "project" / "tech-stack.md").read_text(encoding="utf-8")
    self.assertIn("naalmani build-web", stack)
    self.assertIn("https://naalmani.uyil.org", stack)
    self.assertIn("web/images/", stack)
    self.assertNotIn("This tool does not deploy a site.", stack)


publish(WebBuildTests, "REQ-WEB-001", test_build_emits_site_files)
publish(WebBuildTests, "REQ-WEB-001", test_committed_web_has_365_days)
publish(WebBuildTests, "REQ-WEB-001", test_committed_web_has_365_images)
publish(WebBuildTests, "REQ-WEB-008", test_day_image_render_is_deterministic)
publish(WebBuildTests, "REQ-WEB-008", test_committed_web_matches_data)
publish(WebBuildTests, "REQ-WEB-002", test_clamp_and_neighbors)
publish(WebBuildTests, "REQ-WEB-002", test_root_and_fallback_wiring)
publish(WebBuildTests, "REQ-WEB-003", test_nav_links_and_keyboard)
publish(WebBuildTests, "REQ-WEB-004", test_date_picker_and_canonical)
publish(WebBuildTests, "REQ-WEB-005", test_image_markup_and_alt)
publish(WebBuildTests, "REQ-WEB-006", test_css_uses_custom_properties)
publish(WebBuildTests, "REQ-WEB-006", test_print_tokens_unchanged)
publish(WebBuildTests, "REQ-WEB-007", test_wrangler_config)
publish(WebBuildTests, "REQ-WEB-009", test_tech_stack_web)
