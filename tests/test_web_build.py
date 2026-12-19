"""Tests for the committed static web site generator."""

from __future__ import annotations

import json
import re
import tempfile
import unittest
from datetime import date
from pathlib import Path

from naalmani.web_build import (
    SITE_ORIGIN,
    build_web,
    clamp_local_date,
    day_dates,
    day_html,
    neighbor_href,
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


def _assert_day_fields(test: unittest.TestCase, iso: str, html: str) -> None:
    document = _load_day(iso)
    test.assertIn('lang="ta"', html)
    test.assertIn(document["date"], html)
    if document.get("quote"):
        test.assertIn(document["quote"], html)
    test.assertIn(document.get("weekday_ta") or "", html)
    test.assertIn(document.get("month_ta") or "", html)
    tamil = document.get("tamil") or {}
    if tamil.get("year"):
        test.assertIn(str(tamil["year"]), html)
    if tamil.get("month"):
        test.assertIn(str(tamil["month"]), html)
    if tamil.get("day") is not None:
        test.assertIn(str(tamil["day"]), html)
    hijri = document.get("hijri") or {}
    if hijri.get("month"):
        test.assertIn(str(hijri["month"]), html)
    if hijri.get("day") is not None:
        test.assertIn(str(hijri["day"]), html)
    summary = document.get("summary") or []
    for line in summary:
        if line:
            test.assertIn(line, html)
    strip = document.get("strip") or {}
    for key in ("sunrise", "lagna", "thithi"):
        value = strip.get(key)
        if value:
            test.assertIn(value, html)
    for block_name in ("gowri_nalla_neram", "nalla_neram"):
        block = document.get(block_name) or {}
        for key in ("morning", "evening"):
            value = block.get(key)
            if value:
                test.assertIn(value, html)
    for key in (
        "soolam",
        "parigaram",
        "karanam",
        "raahu_kaalam",
        "kuligai",
        "yemagandam",
        "note",
        "chandirashtamam",
    ):
        value = document.get(key)
        if value:
            for part in str(value).split("\n"):
                if part:
                    test.assertIn(part, html)
    palan = document.get("rasi_palan") or {}
    for label, text in palan.items():
        test.assertIn(label, html)
        if text:
            test.assertIn(text, html)
    chart = document.get("rasi_chart") or {}
    for value in chart.values():
        for part in str(value).split("\n"):
            if part:
                test.assertIn(part, html)


def test_build_emits_site_files(self):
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
        out = build_web(root)
        self.assertEqual(out, root / "web")
        self.assertTrue((out / "index.html").is_file())
        self.assertTrue((out / "404.html").is_file())
        self.assertTrue((out / "assets" / "site.css").is_file())
        self.assertTrue((out / "assets" / "site.js").is_file())
        self.assertEqual(len(list(out.glob("2027-*/index.html"))), 365)
        first = (out / "2027-01-01" / "index.html").read_bytes()
        build_web(root)
        second = (out / "2027-01-01" / "index.html").read_bytes()
        self.assertEqual(first, second)


def test_committed_web_has_365_days(self):
    self.assertTrue(WEB.is_dir(), "web/ must be committed")
    pages = sorted(WEB.glob("2027-*/index.html"))
    self.assertEqual(len(pages), 365)
    self.assertTrue((WEB / "index.html").is_file())
    self.assertTrue((WEB / "404.html").is_file())
    self.assertTrue((WEB / "assets" / "site.css").is_file())
    self.assertTrue((WEB / "assets" / "site.js").is_file())


def test_committed_web_matches_data(self):
    for day in day_dates():
        iso = day.isoformat()
        html = (WEB / iso / "index.html").read_text(encoding="utf-8")
        _assert_day_fields(self, iso, html)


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


def test_date_picker_and_canonical(self):
    page = (WEB / "2027-08-20" / "index.html").read_text(encoding="utf-8")
    self.assertIn('min="2027-01-01"', page)
    self.assertIn('max="2027-12-31"', page)
    self.assertIn('value="2027-08-20"', page)
    self.assertIn(f'href="{SITE_ORIGIN}/2027-08-20/"', page)
    self.assertIn('window.location.href = "/" + value + "/"', site_js())


def test_escaping_and_empty_quote(self):
    document = _load_day("2027-01-01")
    document = dict(document)
    document["quote"] = 'A & B <C> "D"'
    html = day_html(document)
    self.assertIn("A &amp; B &lt;C&gt; &quot;D&quot;", html)
    self.assertNotIn("A & B <C>", html)
    document["quote"] = None
    html = day_html(document)
    self.assertIn('<p class="quote"></p>', html)
    self.assertNotIn("None", html)


def test_css_uses_custom_properties(self):
    css = site_css()
    self.assertIn(":root {", css)
    self.assertIn("--color-paper:", css)
    self.assertIn("--size-webDate:", css)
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


def test_print_tokens_unchanged(self):
    tokens = json.loads(
        (ROOT / "SDD" / "design" / "tokens" / "sheet.json").read_text(encoding="utf-8")
    )
    for (group, key), value in PRINT_LOCKS.items():
        self.assertEqual(tokens[group][key], value)
    self.assertIn("webPad", tokens["spacing"])
    self.assertIn("desktop", tokens["breakpoint"])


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
    self.assertNotIn("This tool does not deploy a site.", stack)


publish(WebBuildTests, "REQ-WEB-001", test_build_emits_site_files)
publish(WebBuildTests, "REQ-WEB-001", test_committed_web_has_365_days)
publish(WebBuildTests, "REQ-WEB-008", test_committed_web_matches_data)
publish(WebBuildTests, "REQ-WEB-002", test_clamp_and_neighbors)
publish(WebBuildTests, "REQ-WEB-002", test_root_and_fallback_wiring)
publish(WebBuildTests, "REQ-WEB-003", test_nav_links_and_keyboard)
publish(WebBuildTests, "REQ-WEB-004", test_date_picker_and_canonical)
publish(WebBuildTests, "REQ-WEB-005", test_escaping_and_empty_quote)
publish(WebBuildTests, "REQ-WEB-006", test_css_uses_custom_properties)
publish(WebBuildTests, "REQ-WEB-006", test_print_tokens_unchanged)
publish(WebBuildTests, "REQ-WEB-007", test_wrangler_config)
publish(WebBuildTests, "REQ-WEB-009", test_tech_stack_web)
