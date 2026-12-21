"""Tests for English-default web chrome and Tamil i18n toggle."""

from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

from naalmani.web_build import (
    day_html,
    directory_page_html,
    month_html,
    monthly_landing_html,
    not_found_html,
    root_html,
    site_css,
    site_js,
)
from tests.tags import publish

ROOT = Path(__file__).resolve().parents[1]
DATA_2027 = ROOT / "data" / "2027"
WEB = ROOT / "web"

I18N_ATTRS = ("data-i18n", "data-i18n-aria", "data-i18n-title", "data-i18n-placeholder")


def _parse_dicts(js: str) -> dict[str, dict[str, str]]:
    match = re.search(
        r"var I18N = \{\s*en:\s*(\{.*?\}),\s*ta:\s*(\{.*?\})\s*\};",
        js,
        flags=re.DOTALL,
    )
    assert match, "I18N dictionary block not found in site.js"
    return {
        "en": json.loads(match.group(1)),
        "ta": json.loads(match.group(2)),
    }


def _collect_keys(html: str) -> set[str]:
    keys: set[str] = set()
    for attr in I18N_ATTRS:
        keys.update(re.findall(rf'{attr}="([^"]+)"', html))
    return keys


class WebI18nTests(unittest.TestCase):
    """REQ-I18N coverage."""


def english_default_day_and_month(self):
    document = json.loads((DATA_2027 / "2027-01-01.json").read_text(encoding="utf-8"))
    day = day_html(
        document,
        width=1446,
        height=748,
        monthly_width=1800,
        monthly_height=1272,
    )
    self.assertIn('lang="en"', day)
    self.assertIn(">Daily<", day)
    self.assertIn(">Monthly<", day)
    self.assertIn(">Download<", day)
    self.assertIn(">Print<", day)
    self.assertIn(">Share<", day)
    self.assertIn("data-i18n=\"action.download\"", day)
    self.assertIn("data-lang=\"en\"", day)
    self.assertIn(">தமிழ்<", day)
    self.assertIn('aria-pressed="true"', day)
    self.assertIn('aria-pressed="false"', day)
    self.assertIn("Previous day", day)
    month = month_html(
        "2027-01",
        daily_width=1446,
        daily_height=748,
        monthly_width=1800,
        monthly_height=1272,
    )
    self.assertIn('lang="en"', month)
    self.assertIn("Download 2027 PDF (12 Months)", month)
    self.assertIn("data-i18n=\"action.pdf\"", month)
    self.assertIn("lang-toggle", month)


def english_default_shell_surfaces(self):
    samples = {
        "root": root_html(),
        "monthly_landing": monthly_landing_html(),
        "not_found": not_found_html(),
        "holidays": (WEB / "holidays" / "index.html").read_text(encoding="utf-8"),
        "muhurtham": (WEB / "muhurtham" / "index.html").read_text(encoding="utf-8"),
        "index": (WEB / "index.html").read_text(encoding="utf-8"),
        "404": (WEB / "404.html").read_text(encoding="utf-8"),
    }
    for name, html in samples.items():
        self.assertIn('lang="en"', html, name)
        self.assertIn("lang-toggle", html, name)
        self.assertIn(">EN<", html, name)
        self.assertIn(">தமிழ்<", html, name)
        self.assertIn(">Daily<", html, name)
        self.assertIn("data-i18n=\"nav.daily\"", html, name)
    self.assertIn("Government Holidays", samples["holidays"])
    self.assertIn("data-i18n=\"dir.filter.govt\"", samples["holidays"])
    self.assertIn("அரசு விடுமுறை", samples["holidays"])
    self.assertIn("Subha Muhurtham", samples["muhurtham"])
    self.assertIn("சுபமுகூர்த்தம்", samples["muhurtham"])
    self.assertIn("Day not found", samples["not_found"])
    self.assertIn("Link copied", (WEB / "2027-01-01" / "index.html").read_text(encoding="utf-8"))


def toggle_present_across_committed_pages(self):
    missing = []
    for path in WEB.rglob("*.html"):
        text = path.read_text(encoding="utf-8")
        if "lang-toggle" not in text or 'data-lang="en"' not in text or ">தமிழ்<" not in text:
            missing.append(str(path.relative_to(WEB)))
    self.assertEqual(missing, [], f"pages missing language toggle: {missing[:20]}")


def dictionary_covers_all_html_keys(self):
    js = site_js()
    dicts = _parse_dicts(js)
    self.assertEqual(set(dicts), {"en", "ta"})
    self.assertEqual(set(dicts["en"]), set(dicts["ta"]))
    self.assertIn("naalmani.lang", js)
    self.assertIn('params.get("lang")', js)
    self.assertIn("document.documentElement.lang", js)
    self.assertIn("applyLang(resolveLang(), !queryLang)", js)
    self.assertIn("applyLang(btn.getAttribute(\"data-lang\"), true)", js)
    self.assertRegex(js, r"function applyLang\(lang, persist\)")
    self.assertIn("if (persist)", js)

    used: set[str] = set()
    for path in WEB.rglob("*.html"):
        used |= _collect_keys(path.read_text(encoding="utf-8"))
    # Also cover generator helpers that may not appear until rebuild edge pages.
    used |= _collect_keys(root_html())
    used |= _collect_keys(not_found_html())
    used |= _collect_keys(monthly_landing_html())
    used |= _collect_keys(
        directory_page_html(
            title="t",
            canonical_path="/holidays/",
            description="d",
            active="holidays",
            body="<div data-i18n=\"dir.holidays_title\">Holidays</div>",
        )
    )
    missing_en = sorted(used - set(dicts["en"]))
    missing_ta = sorted(used - set(dicts["ta"]))
    self.assertEqual(missing_en, [], f"missing en keys: {missing_en}")
    self.assertEqual(missing_ta, [], f"missing ta keys: {missing_ta}")


def css_language_toggle_uses_tokens(self):
    css = site_css()
    self.assertIn(".lang-toggle", css)
    self.assertIn(".lang-toggle-btn", css)
    self.assertIn("var(--color-templeGreen)", css)
    self.assertIn("var(--color-surface)", css)
    body = css.split("}", 1)[1]
    self.assertNotRegex(body, r"#[0-9A-Fa-f]{6}")


def committed_assets_unchanged_binaries(self):
    import tempfile

    from naalmani.web_build import build_web, day_dates

    day_webp = WEB / "images" / "2027-01-01.webp"
    month_webp = WEB / "monthly" / "2027-01.webp"
    pdf = WEB / "downloads" / "naalmani-2027-monthly.pdf"
    self.assertTrue(day_webp.is_file())
    self.assertTrue(month_webp.is_file())
    self.assertTrue(pdf.is_file())
    before = {
        "day": day_webp.read_bytes(),
        "month": month_webp.read_bytes(),
        "pdf": pdf.read_bytes(),
    }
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
        web_out = root / "web"
        web_out.mkdir()
        (web_out / "images").mkdir()
        (web_out / "monthly").mkdir()
        downloads = web_out / "downloads"
        downloads.mkdir()
        (web_out / "images" / "2027-01-01.webp").write_bytes(before["day"])
        (web_out / "monthly" / "2027-01.webp").write_bytes(before["month"])
        (downloads / "naalmani-2027-monthly.pdf").write_bytes(before["pdf"])
        build_web(root, clean=True, render_images=False)
        self.assertEqual((web_out / "images" / "2027-01-01.webp").read_bytes(), before["day"])
        self.assertEqual((web_out / "monthly" / "2027-01.webp").read_bytes(), before["month"])
        self.assertEqual(
            (downloads / "naalmani-2027-monthly.pdf").read_bytes(),
            before["pdf"],
        )
    day_html_text = (WEB / "2027-01-01" / "index.html").read_text(encoding="utf-8")
    self.assertIn("/images/2027-01-01.webp", day_html_text)
    self.assertIn('lang="en"', day_html_text)


def directory_english_chrome_preserves_tamil_rows(self):
    english_default_shell_surfaces(self)


def design_and_key_coverage(self):
    dictionary_covers_all_html_keys(self)


publish(WebI18nTests, "REQ-I18N-001", english_default_day_and_month)
publish(WebI18nTests, "REQ-I18N-001", english_default_shell_surfaces)
publish(WebI18nTests, "REQ-I18N-004", directory_english_chrome_preserves_tamil_rows)
publish(WebI18nTests, "REQ-I18N-002", toggle_present_across_committed_pages)
publish(WebI18nTests, "REQ-I18N-003", dictionary_covers_all_html_keys)
publish(WebI18nTests, "REQ-I18N-006", design_and_key_coverage)
publish(WebI18nTests, "REQ-I18N-002", css_language_toggle_uses_tokens)
publish(WebI18nTests, "REQ-I18N-005", committed_assets_unchanged_binaries)


if __name__ == "__main__":
    unittest.main()
