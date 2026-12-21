"""Tests for web polish, directories, and sheet action bars."""

from __future__ import annotations

import re
import tempfile
import unittest
from pathlib import Path

from naalmani.directories import (
    extract_holiday_entries,
    extract_muhurtham_entries,
    holidays_body_html,
    muhurtham_body_html,
    muhurtham_kind_for_icon_id,
)
from naalmani.render import load_tokens
from naalmani.web_build import (
    build_web,
    day_dates,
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


class WebPolishTests(unittest.TestCase):
    """REQ-POLISH coverage."""


def _load_documents() -> list[dict]:
    import json

    docs = []
    for day in day_dates():
        docs.append(json.loads((DATA_2027 / f"{day.isoformat()}.json").read_text()))
    return docs


def monthly_landing_redirect(self):
    html = monthly_landing_html()
    self.assertIn('meta http-equiv="refresh"', html)
    self.assertIn('content="2; url=/monthly/2027-01/"', html)
    self.assertIn("window.location.replace", html)
    self.assertIn("/monthly/2027-06/", html)
    for month in range(1, 13):
        self.assertIn(f'href="/monthly/2027-{month:02d}/"', html)
    self.assertIn("Holidays", html)
    self.assertIn("data-i18n=\"nav.holidays\"", html)


def action_bar_daily(self):
    import json

    document = json.loads((DATA_2027 / "2027-01-01.json").read_text())
    html = day_html(
        document,
        width=1446,
        height=748,
        monthly_width=1800,
        monthly_height=1272,
    )
    self.assertIn('download="naalmani-2027-01-01.webp"', html)
    self.assertIn('href="/images/2027-01-01.webp"', html)
    self.assertIn("data-sheet-print", html)
    self.assertIn("data-sheet-share", html)
    self.assertIn("Download", html)
    self.assertIn("Print", html)
    self.assertIn("Share", html)
    self.assertIn("Link copied", html)
    self.assertIn("data-i18n=\"action.download\"", html)
    self.assertIn('data-print="portrait"', html)
    self.assertIn('href="/2027-01-01/"', html)
    self.assertIn('href="/monthly/2027-01/"', html)


def action_bar_monthly(self):
    html = month_html(
        "2027-01",
        daily_width=1446,
        daily_height=748,
        monthly_width=1800,
        monthly_height=1272,
    )
    self.assertIn('download="naalmani-2027-01.webp"', html)
    self.assertIn('href="/monthly/2027-01.webp"', html)
    self.assertIn("data-sheet-print", html)
    self.assertIn("data-sheet-share", html)
    self.assertIn('data-print="landscape"', html)
    self.assertIn('href="/2027-01-01/"', html)


def print_and_share_assets(self):
    css = site_css(load_tokens())
    js = site_js()
    self.assertIn("@media print", css)
    self.assertIn(".site-header", css)
    self.assertIn(".sheet-actions", css)
    self.assertIn("navigator.share", js)
    self.assertIn("navigator.clipboard", js)
    self.assertIn("showShareToast", js)
    self.assertIn("data-sheet-print", js)
    self.assertIn("data-dir-filter", js)


def holiday_extraction(self):
    docs = _load_documents()
    entries = extract_holiday_entries(docs)
    self.assertTrue(any(e.iso == "2027-01-01" and e.kind == "govt" for e in entries))
    self.assertTrue(any(e.kind == "festival" for e in entries))
    body = holidays_body_html(entries)
    self.assertIn('href="/2027-01-01/"', body)
    self.assertIn('href="/monthly/2027-01/"', body)
    self.assertIn("அரசு விடுமுறை", body)
    self.assertIn("Festivals", body)
    self.assertIn("data-i18n=\"dir.filter.festival\"", body)
    once = holidays_body_html(entries)
    twice = holidays_body_html(entries)
    self.assertEqual(once, twice)


def muhurtham_extraction(self):
    self.assertEqual(muhurtham_kind_for_icon_id("suba_muhurtham"), "suba_muhurtham")
    self.assertEqual(muhurtham_kind_for_icon_id("amavasai_disc"), "amavasai")
    self.assertEqual(muhurtham_kind_for_icon_id("sarva_ekadashi"), "ekadash")
    docs = _load_documents()
    entries = extract_muhurtham_entries(docs)
    self.assertTrue(any(e.iso == "2027-08-20" and e.kind == "suba_muhurtham" for e in entries))
    body = muhurtham_body_html(entries)
    self.assertIn('href="/2027-08-20/"', body)
    self.assertIn('href="/monthly/2027-08/"', body)
    self.assertIn("Subha Muhurtham", body)
    self.assertIn("data-i18n=\"dir.filter.suba_muhurtham\"", body)
    self.assertIn("சுபமுகூர்த்தம்", body)
    self.assertIn("அமாவாசை", body)
    self.assertEqual(muhurtham_body_html(entries), muhurtham_body_html(entries))


def header_nav_shell_pages(self):
    root = root_html()
    missing = not_found_html()
    for html in (root, missing):
        self.assertIn("Daily", html)
        self.assertIn("Monthly", html)
        self.assertIn("data-i18n=\"nav.daily\"", html)
        self.assertIn('href="/holidays/"', html)
        self.assertIn('href="/muhurtham/"', html)
        self.assertIn('href="/monthly/"', html)
        self.assertIn("lang-toggle", html)
    holidays = directory_page_html(
        title="t",
        canonical_path="/holidays/",
        description="d",
        active="holidays",
        body="<div></div>",
    )
    self.assertIn("site-header-link is-active", holidays)
    self.assertIn('data-site-nav="holidays"', holidays)
    import json

    day = day_html(
        json.loads((DATA_2027 / "2027-06-15.json").read_text()),
        width=1446,
        height=748,
        monthly_width=1800,
        monthly_height=1272,
    )
    self.assertIn('data-site-nav="daily"', day)
    self.assertIn('href="/2027-06-15/"', day)
    self.assertIn('data-site-nav="monthly"', day)
    self.assertIn('href="/monthly/2027-06/"', day)
    self.assertIn('data-view-btn="daily"', day)
    self.assertIn('data-view-btn="monthly"', day)
    month = month_html(
        "2027-06",
        daily_width=1446,
        daily_height=748,
        monthly_width=1800,
        monthly_height=1272,
    )
    self.assertIn('data-site-nav="daily"', month)
    self.assertIn('href="/2027-06-01/"', month)
    self.assertIn('data-site-nav="monthly"', month)
    self.assertIn('href="/monthly/2027-06/"', month)
    self.assertIn('data-view-btn="daily"', month)


def committed_web_polish_surfaces(self):
    landing = WEB / "monthly" / "index.html"
    holidays = WEB / "holidays" / "index.html"
    muhurtham = WEB / "muhurtham" / "index.html"
    day = WEB / "2027-01-01" / "index.html"
    month = WEB / "monthly" / "2027-01" / "index.html"
    for path in (landing, holidays, muhurtham, day, month):
        self.assertTrue(path.is_file(), f"missing {path}")
    day_html_text = day.read_text(encoding="utf-8")
    self.assertIn('download="naalmani-2027-01-01.webp"', day_html_text)
    self.assertIn("site-header", day_html_text)
    month_html_text = month.read_text(encoding="utf-8")
    self.assertIn('download="naalmani-2027-01.webp"', month_html_text)
    holidays_text = holidays.read_text(encoding="utf-8")
    self.assertIn("data-dir-filter", holidays_text)
    self.assertIn("/2027-01-01/", holidays_text)
    muhurtham_text = muhurtham.read_text(encoding="utf-8")
    self.assertIn('data-kind="suba_muhurtham"', muhurtham_text)
    self.assertIn("சுபமுகூர்த்தம்", muhurtham_text)


def _resolve_web_href(href: str) -> Path:
    if href == "/":
        return WEB / "index.html"
    rel = href.lstrip("/")
    target = WEB / rel
    if href.endswith("/"):
        return target / "index.html"
    if target.exists():
        return target
    if target.is_dir() or (WEB / rel).is_dir():
        return WEB / rel / "index.html"
    return target


def link_integrity(self):
    hrefs = set()
    for path in WEB.rglob("*.html"):
        text = path.read_text(encoding="utf-8")
        for match in re.finditer(r'href="(/[^"#?]*)"', text):
            href = match.group(1)
            if href.startswith("/assets/") or href.endswith(".webp") or href.endswith("/"):
                hrefs.add(href)
            elif re.fullmatch(r"/\d{4}-\d{2}-\d{2}", href):
                hrefs.add(href + "/")
    missing = []
    for href in sorted(hrefs):
        target = _resolve_web_href(href)
        if not target.exists():
            missing.append(href)
    self.assertEqual(missing, [], f"broken hrefs: {missing[:20]}")


def rebuild_deterministic_directories(self):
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
        first = build_web(root, clean=True, render_images=False)
        holidays_a = (first / "holidays" / "index.html").read_bytes()
        muhurtham_a = (first / "muhurtham" / "index.html").read_bytes()
        landing_a = (first / "monthly" / "index.html").read_bytes()
        second = build_web(root, clean=True, render_images=False)
        self.assertEqual(holidays_a, (second / "holidays" / "index.html").read_bytes())
        self.assertEqual(muhurtham_a, (second / "muhurtham" / "index.html").read_bytes())
        self.assertEqual(landing_a, (second / "monthly" / "index.html").read_bytes())


def css_token_emission(self):
    css = site_css(load_tokens())
    self.assertIn("--color-paper:", css)
    self.assertIn("--size-webHeader:", css)
    self.assertIn("--space-webActionPadX:", css)
    self.assertIn("--radius-webPill:", css)
    self.assertIn("--z-toast:", css)
    template_body = css.split("}", 1)[1]
    self.assertNotRegex(template_body, r"#[0-9A-Fa-f]{6}")


publish(WebPolishTests, "REQ-POLISH-001", monthly_landing_redirect)
publish(WebPolishTests, "REQ-POLISH-002", action_bar_daily)
publish(WebPolishTests, "REQ-POLISH-002", action_bar_monthly)
publish(WebPolishTests, "REQ-POLISH-002", print_and_share_assets)
publish(WebPolishTests, "REQ-POLISH-003", holiday_extraction)
publish(WebPolishTests, "REQ-POLISH-004", muhurtham_extraction)
publish(WebPolishTests, "REQ-POLISH-005", header_nav_shell_pages)
publish(WebPolishTests, "REQ-POLISH-001", committed_web_polish_surfaces)
publish(WebPolishTests, "REQ-POLISH-005", link_integrity)
publish(WebPolishTests, "REQ-POLISH-003", rebuild_deterministic_directories)
publish(WebPolishTests, "REQ-POLISH-006", css_token_emission)


if __name__ == "__main__":
    unittest.main()
