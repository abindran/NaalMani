"""Tests for festival search index, search UI, and public README."""

from __future__ import annotations

import json
import re
import tempfile
import unittest
from pathlib import Path

from naalmani.directories import (
    extract_holiday_entries,
    extract_muhurtham_entries,
    holidays_body_html,
    load_year_documents,
    muhurtham_body_html,
)
from naalmani.search_index import (
    SEARCH_INDEX_HREF,
    extract_search_records,
    matches_query,
    search_blob,
    search_index_json,
    write_search_index,
)
from naalmani.web_build import (
    build_web,
    day_dates,
    search_html,
    site_header_html,
    site_js,
    sitemap_xml,
)
from tests.tags import publish

ROOT = Path(__file__).resolve().parents[1]
DATA_2027 = ROOT / "data" / "2027"
WEB = ROOT / "web"
README = ROOT / "README.md"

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


class SearchAndReadmeTests(unittest.TestCase):
    """REQ-SEARCH coverage."""


def search_index_deterministic_and_keyword_hits(self):
    documents = load_year_documents(DATA_2027)
    records = extract_search_records(documents)
    self.assertGreater(len(records), 0)
    categories = {record.category for record in records}
    self.assertEqual(categories, {"holiday", "festival", "muhurtham"})
    payload = search_index_json(records)
    parsed = json.loads(payload)
    self.assertIsInstance(parsed, list)
    self.assertEqual(len(parsed), len(records))
    self.assertTrue(payload.endswith("\n"))
    self.assertEqual(payload, search_index_json(extract_search_records(documents)))

    committed = WEB / "assets" / "search-index-2027.json"
    self.assertTrue(committed.is_file())
    committed_text = committed.read_text(encoding="utf-8")
    self.assertEqual(committed_text, payload)

    def hits(query: str) -> int:
        return sum(
            1 for record in records if matches_query(search_blob(record.keywords), query)
        )

    for query in (
        "pongal",
        "deepavali",
        "diwali",
        "amavasai",
        "muhurtham",
        "பொங்கல்",
        "அமாவாசை",
        "2027-01-15",
    ):
        self.assertGreater(hits(query), 0, query)

    sample = next(record for record in records if record.iso == "2027-01-15")
    self.assertEqual(sample.href, "/2027-01-15/")
    self.assertIn(sample.category, {"holiday", "festival", "muhurtham"})
    self.assertTrue(sample.title_ta)
    self.assertTrue(sample.date_en)
    self.assertTrue(sample.keywords)


def directory_and_search_ui_i18n(self):
    documents = load_year_documents(DATA_2027)
    holidays = holidays_body_html(extract_holiday_entries(documents))
    muhurtham = muhurtham_body_html(extract_muhurtham_entries(documents))
    search_page = search_html()
    header = site_header_html(active="search", daily_href="/", monthly_href="/monthly/")

    self.assertIn("data-dir-search", holidays)
    self.assertIn("data-dir-search", muhurtham)
    self.assertIn('data-i18n-placeholder="dir.search_placeholder_holidays"', holidays)
    self.assertIn('data-i18n-placeholder="dir.search_placeholder_muhurtham"', muhurtham)
    self.assertIn("Search festivals and holidays", holidays)
    self.assertIn("Search muhurtham and observances", muhurtham)
    self.assertIn("data-search=", holidays)
    self.assertIn("data-search=", muhurtham)
    self.assertIn("pongal", holidays.lower())
    self.assertIn("அமாவாசை", muhurtham)

    self.assertIn('lang="en"', search_page)
    self.assertIn("data-search-page", search_page)
    self.assertIn("data-site-search", search_page)
    self.assertIn(SEARCH_INDEX_HREF, site_js())
    self.assertIn('href="/search/"', header)
    self.assertIn('data-i18n="nav.search"', header)
    self.assertIn(">Search<", header)

    js = site_js()
    dicts = _parse_dicts(js)
    self.assertIn("data-i18n-placeholder", js)
    used = set()
    used |= _collect_keys(holidays)
    used |= _collect_keys(muhurtham)
    used |= _collect_keys(search_page)
    used |= _collect_keys(header)
    for key in used:
        self.assertIn(key, dicts["en"], key)
        self.assertIn(key, dicts["ta"], key)

    committed_holidays = (WEB / "holidays" / "index.html").read_text(encoding="utf-8")
    committed_search = (WEB / "search" / "index.html").read_text(encoding="utf-8")
    self.assertIn("data-dir-search", committed_holidays)
    self.assertIn("data-search-page", committed_search)
    self.assertIn("/search/", sitemap_xml())
    from naalmani.pwa import CACHE_NAME, PRECACHE_URLS, service_worker_js

    sw = (WEB / "sw.js").read_text(encoding="utf-8")
    self.assertEqual(sw, service_worker_js())
    self.assertEqual(CACHE_NAME, "naalmani-v1-014")
    self.assertIn(CACHE_NAME, sw)
    self.assertNotEqual(CACHE_NAME, "naalmani-v1-013")
    self.assertIn("/search/", PRECACHE_URLS)
    self.assertIn(SEARCH_INDEX_HREF, PRECACHE_URLS)
    self.assertIn(json.dumps("/search/"), sw)
    self.assertIn(json.dumps(SEARCH_INDEX_HREF), sw)
    self.assertRegex(sw, r"webp\|png\|css\|js\|json\|ics")


def readme_public_showcase(self):
    text = README.read_text(encoding="utf-8")
    self.assertTrue(README.is_file())
    self.assertIn("https://naalmani.uyil.org", text)
    self.assertIn(
        "https://github.com/abindran/NaalMani/actions/workflows/ci.yml/badge.svg",
        text,
    )
    self.assertIn("AGPL", text)
    self.assertIn("web/images/2027-01-15.webp", text)
    self.assertIn("web/monthly/2027-01.webp", text)
    self.assertTrue((WEB / "images" / "2027-01-15.webp").is_file())
    self.assertTrue((WEB / "monthly" / "2027-01.webp").is_file())
    self.assertIn("ruff check naalmani tests", text)
    self.assertIn("python3 -m unittest discover -s tests -v", text)
    self.assertIn("npx @google/design.md lint SDD/design/DESIGN.md", text)
    self.assertIn("EN | தமிழ்", text)
    self.assertIn(".ics", text)
    self.assertIn("PWA", text)
    self.assertIn("search", text.lower())
    self.assertIn("Cloudflare", text)
    self.assertIn("SDD/", text)


def html_rebuild_preserves_binaries_and_writes_index(self):
    day_webp = WEB / "images" / "2027-01-01.webp"
    month_webp = WEB / "monthly" / "2027-01.webp"
    pdf = WEB / "downloads" / "naalmani-2027-monthly.pdf"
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
        index_path = web_out / "assets" / "search-index-2027.json"
        self.assertTrue(index_path.is_file())
        self.assertTrue((web_out / "search" / "index.html").is_file())
        write_search_index(web_out, load_year_documents(data))
        self.assertEqual(
            index_path.read_text(encoding="utf-8"),
            search_index_json(extract_search_records(load_year_documents(data))),
        )


def directory_search_ui(self):
    directory_and_search_ui_i18n(self)


def site_search_page_and_nav(self):
    directory_and_search_ui_i18n(self)


def service_worker_and_sitemap_search(self):
    directory_and_search_ui_i18n(self)


publish(SearchAndReadmeTests, "REQ-SEARCH-001", search_index_deterministic_and_keyword_hits)
publish(SearchAndReadmeTests, "REQ-SEARCH-002", directory_search_ui)
publish(SearchAndReadmeTests, "REQ-SEARCH-003", site_search_page_and_nav)
publish(SearchAndReadmeTests, "REQ-SEARCH-004", service_worker_and_sitemap_search)
publish(SearchAndReadmeTests, "REQ-SEARCH-005", readme_public_showcase)
publish(SearchAndReadmeTests, "REQ-SEARCH-006", html_rebuild_preserves_binaries_and_writes_index)


if __name__ == "__main__":
    unittest.main()
