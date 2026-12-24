"""Tests for AdSense readiness: trust pages, footer, day-details, ads scaffolding."""

from __future__ import annotations

import json
import os
import re
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from unittest import mock

from naalmani.pwa import CACHE_NAME, PRECACHE_URLS
from naalmani.trust import (
    GITHUB_ISSUES,
    GITHUB_REPO,
    UYIL_URL,
    ads_txt_body,
    adsense_pub_id,
    contact_body_html,
    day_details_html,
    site_footer_html,
)
from naalmani.web_build import (
    SITE_ORIGIN,
    build_web,
    day_html,
    month_html,
    monthly_landing_html,
    search_html,
    site_css,
    site_js,
    sitemap_xml,
    web_headers,
)
from tests.tags import publish

ROOT = Path(__file__).resolve().parents[1]
DATA_2027 = ROOT / "data" / "2027"
WEB = ROOT / "web"
SITEMAP_NS = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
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


def _load_day(iso: str) -> dict:
    return json.loads((DATA_2027 / f"{iso}.json").read_text(encoding="utf-8"))


def _visible_text(html: str) -> str:
    text = re.sub(r"<script[\s\S]*?</script>", "", html)
    text = re.sub(r"<style[\s\S]*?</style>", "", text)
    text = re.sub(r"<[^>]+>", " ", text)
    return re.sub(r"\s+", " ", text).strip()


class AdsenseReadinessTests(unittest.TestCase):
    """REQ-ADS coverage."""


def trust_pages_exist_with_i18n(self):
    for path, marker in (
        ("about", 'data-trust="about"'),
        ("privacy", 'data-trust="privacy"'),
        ("contact", 'data-trust="contact"'),
    ):
        html = (WEB / path / "index.html").read_text(encoding="utf-8")
        self.assertIn('lang="en"', html)
        self.assertIn(marker, html)
        self.assertIn('class="site-footer"', html)
        keys = _collect_keys(html)
        self.assertTrue(keys)
        dicts = _parse_dicts(site_js())
        for key in keys:
            self.assertIn(key, dicts["en"])
            self.assertIn(key, dicts["ta"])
            self.assertTrue(dicts["en"][key])
            self.assertTrue(dicts["ta"][key])
    about = (WEB / "about" / "index.html").read_text(encoding="utf-8")
    self.assertIn("Sivakasi-style", about)
    self.assertIn("data/2027/", about)
    self.assertIn("AGPL-3.0-only", about)
    self.assertIn(".ics", about)
    self.assertIn(UYIL_URL, about)
    self.assertIn(GITHUB_REPO, about)
    self.assertIn("Verification means", about)


def privacy_adsense_disclosures(self):
    html = (WEB / "privacy" / "index.html").read_text(encoding="utf-8")
    self.assertIn(
        "Third-party vendors, including Google, use cookies to serve ads",
        html,
    )
    self.assertIn(
        "Google's use of advertising cookies enables it and its partners",
        html,
    )
    self.assertIn("https://myadcenter.google.com/", html)
    self.assertIn("https://adssettings.google.com/", html)
    self.assertIn("https://www.aboutads.info/", html)
    self.assertIn(
        "https://policies.google.com/technologies/partner-sites",
        html,
    )
    self.assertIn("naalmani.lang", html)
    self.assertIn("service worker", html.lower())
    self.assertIn("December 2026", html)
    self.assertIn('href="/contact/"', html)


def contact_uses_verified_links(self):
    html = (WEB / "contact" / "index.html").read_text(encoding="utf-8")
    self.assertIn(GITHUB_ISSUES, html)
    self.assertIn(GITHUB_REPO, html)
    self.assertIn(UYIL_URL, html)
    self.assertNotIn("hello@uyil.org", html)
    self.assertNotIn("contact@naalmani.uyil.org", html)
    self.assertNotIn("mailto:", html)

    with mock.patch.dict(os.environ, {"NAALMANI_CONTACT_EMAIL": "owner@example.com"}):
        body = contact_body_html()
    self.assertIn('mailto:owner@example.com', body)
    self.assertIn("owner@example.com", body)


def footer_on_shell_pages(self):
    samples = [
        WEB / "index.html",
        WEB / "about" / "index.html",
        WEB / "privacy" / "index.html",
        WEB / "contact" / "index.html",
        WEB / "2027-01-01" / "index.html",
        WEB / "monthly" / "index.html",
        WEB / "holidays" / "index.html",
        WEB / "muhurtham" / "index.html",
        WEB / "search" / "index.html",
        WEB / "offline" / "index.html",
        WEB / "404.html",
    ]
    footer = site_footer_html()
    self.assertIn('href="/about/"', footer)
    self.assertIn('href="/privacy/"', footer)
    self.assertIn('href="/contact/"', footer)
    self.assertIn(UYIL_URL, footer)
    self.assertIn(GITHUB_REPO, footer)
    css = site_css()
    self.assertIn("--space-webFooterLinkMin", css)
    self.assertIn("min-height: var(--space-webFooterLinkMin)", css)
    for path in samples:
        html = path.read_text(encoding="utf-8")
        self.assertIn('class="site-footer"', html)
        self.assertIn('data-i18n="footer.about"', html)
        self.assertIn('data-i18n="footer.privacy"', html)
        self.assertIn('data-i18n="footer.contact"', html)
        self.assertIn('data-i18n="footer.uyil"', html)


def day_details_rich_indexable_text(self):
    for iso in ("2027-01-01", "2027-01-15", "2027-04-14"):
        document = _load_day(iso)
        html = day_html(
            document,
            width=1446,
            height=748,
            monthly_width=1800,
            monthly_height=1272,
        )
        self.assertIn('class="day-details"', html)
        self.assertNotIn("<details", html.split('class="day-details"', 1)[1][:200])
        details = day_details_html(document)
        text = _visible_text(details)
        self.assertGreater(len(text), 399)
        self.assertIn(iso, details)
        committed = (WEB / iso / "index.html").read_text(encoding="utf-8")
        self.assertIn('class="day-details"', committed)
        committed_text = _visible_text(committed)
        self.assertGreater(len(committed_text), 399)

    pongal = _load_day("2027-01-15")
    details = day_details_html(pongal)
    self.assertIn("தைப்பொங்கல்", details)
    self.assertIn("அஷ்டமி", details)
    self.assertIn('data-i18n="day.lede_prefix"', details)
    self.assertIn("NaalMani day sheet for", details)
    self.assertIn("data-i18n=\"day.label.thithi\"", details)
    self.assertIn("Raahu Kaalam", details)
    self.assertIn("Panchangam notes", details)
    self.assertIn("day-details-summary", details)
    late = day_details_html(_load_day("2027-11-01"))
    if _load_day("2027-11-01").get("soolam") is None:
        self.assertNotIn("data-i18n=\"day.label.soolam\"", late)


def editorial_intros_present(self):
    monthly = monthly_landing_html()
    self.assertIn('data-i18n="monthly.intro"', monthly)
    month = month_html(
        "2027-01",
        daily_width=1446,
        daily_height=748,
        monthly_width=1800,
        monthly_height=1272,
    )
    self.assertIn('data-i18n="monthly.month_intro"', month)
    holidays = (WEB / "holidays" / "index.html").read_text(encoding="utf-8")
    muhurtham = (WEB / "muhurtham" / "index.html").read_text(encoding="utf-8")
    search = search_html()
    self.assertIn('data-i18n="dir.holidays_intro"', holidays)
    self.assertIn('data-i18n="dir.muhurtham_intro"', muhurtham)
    self.assertIn('data-i18n="search.intro"', search)


def adsense_scaffolding_no_fake_pub(self):
    self.assertFalse((WEB / "ads.txt").exists())
    for path in WEB.rglob("*.html"):
        text = path.read_text(encoding="utf-8")
        self.assertNotIn("pub-0000000000000000", text)
        self.assertNotIn("ca-pub-0000000000000000", text)
    self.assertIn("/ads.txt", web_headers())
    self.assertIn("text/plain; charset=utf-8", web_headers())

    with mock.patch.dict(os.environ, {"NAALMANI_ADSENSE_PUB_ID": "pub-1234567890123456"}):
        self.assertEqual(adsense_pub_id(), "pub-1234567890123456")
        self.assertEqual(
            ads_txt_body("pub-1234567890123456"),
            "google.com, pub-1234567890123456, DIRECT, f08c47fec0942fa0\n",
        )
    with mock.patch.dict(os.environ, {"NAALMANI_ADSENSE_PUB_ID": "not-a-pub-id"}):
        self.assertIsNone(adsense_pub_id())

    with tempfile.TemporaryDirectory() as tmp:
        root_dir = Path(tmp)
        (root_dir / "data" / "2027").mkdir(parents=True)
        for day_path in DATA_2027.glob("*.json"):
            (root_dir / "data" / "2027" / day_path.name).write_bytes(day_path.read_bytes())
        with mock.patch.dict(
            os.environ, {"NAALMANI_ADSENSE_PUB_ID": "pub-1234567890123456"}
        ):
            web = build_web(root_dir, clean=True, render_images=False)
            ads = (web / "ads.txt").read_text(encoding="utf-8")
            self.assertEqual(
                ads,
                "google.com, pub-1234567890123456, DIRECT, f08c47fec0942fa0\n",
            )
            about = (web / "about" / "index.html").read_text(encoding="utf-8")
            self.assertIn("ca-pub-1234567890123456", about)
        with mock.patch.dict(os.environ, {"NAALMANI_ADSENSE_PUB_ID": ""}):
            web2 = build_web(root_dir, clean=True, render_images=False)
            self.assertFalse((web2 / "ads.txt").exists())


def sitemap_and_sw_trust_pages(self):
    self.assertEqual(CACHE_NAME, "naalmani-v1-016")
    for path in ("/about/", "/privacy/", "/contact/"):
        self.assertIn(path, PRECACHE_URLS)
    xml_text = sitemap_xml()
    root = ET.fromstring(xml_text)
    locs = [node.text for node in root.findall("sm:url/sm:loc", SITEMAP_NS)]
    self.assertEqual(len(locs), 385)
    for path in ("/about/", "/privacy/", "/contact/"):
        self.assertIn(f"{SITE_ORIGIN}{path}", locs)
    priorities = {
        node.find("sm:loc", SITEMAP_NS).text: (
            node.find("sm:changefreq", SITEMAP_NS).text,
            node.find("sm:priority", SITEMAP_NS).text,
        )
        for node in root.findall("sm:url", SITEMAP_NS)
    }
    self.assertEqual(priorities[f"{SITE_ORIGIN}/about/"], ("weekly", "0.8"))
    self.assertEqual(priorities[f"{SITE_ORIGIN}/privacy/"], ("weekly", "0.8"))
    self.assertEqual(priorities[f"{SITE_ORIGIN}/contact/"], ("weekly", "0.8"))
    committed = (WEB / "sitemap.xml").read_text(encoding="utf-8")
    self.assertIn(f"{SITE_ORIGIN}/about/", committed)
    sw = (WEB / "sw.js").read_text(encoding="utf-8")
    self.assertIn("naalmani-v1-016", sw)
    self.assertIn('"/about/"', sw)


def i18n_and_bytes_unchanged_on_html_rebuild(self):
    dicts = _parse_dicts(site_js())
    self.assertEqual(set(dicts["en"]), set(dicts["ta"]))
    html_keys: set[str] = set()
    for path in [
        site_footer_html(),
        day_details_html(_load_day("2027-01-15")),
        (WEB / "about" / "index.html").read_text(encoding="utf-8"),
        (WEB / "privacy" / "index.html").read_text(encoding="utf-8"),
        (WEB / "contact" / "index.html").read_text(encoding="utf-8"),
        monthly_landing_html(),
        search_html(),
        (WEB / "holidays" / "index.html").read_text(encoding="utf-8"),
        (WEB / "muhurtham" / "index.html").read_text(encoding="utf-8"),
    ]:
        html_keys.update(_collect_keys(path if isinstance(path, str) else path))
    for key in html_keys:
        self.assertIn(key, dicts["en"], key)
        self.assertIn(key, dicts["ta"], key)

    webp = WEB / "images" / "2027-01-15.webp"
    pdf = WEB / "downloads" / "naalmani-2027-monthly.pdf"
    before_webp = webp.read_bytes()
    before_pdf = pdf.read_bytes()
    with tempfile.TemporaryDirectory() as tmp:
        root_dir = Path(tmp)
        (root_dir / "data" / "2027").mkdir(parents=True)
        for day_path in DATA_2027.glob("*.json"):
            (root_dir / "data" / "2027" / day_path.name).write_bytes(day_path.read_bytes())
        dest = root_dir / "web"
        dest.mkdir()
        images = dest / "images"
        images.mkdir()
        (images / "2027-01-15.webp").write_bytes(before_webp)
        downloads = dest / "downloads"
        downloads.mkdir()
        (downloads / "naalmani-2027-monthly.pdf").write_bytes(before_pdf)
        monthly = dest / "monthly"
        monthly.mkdir()
        build_web(root_dir, clean=True, render_images=False)
        self.assertEqual((images / "2027-01-15.webp").read_bytes(), before_webp)
        self.assertEqual(
            (downloads / "naalmani-2027-monthly.pdf").read_bytes(),
            before_pdf,
        )


publish(AdsenseReadinessTests, "REQ-ADS-001", trust_pages_exist_with_i18n)
publish(AdsenseReadinessTests, "REQ-ADS-002", privacy_adsense_disclosures)
publish(AdsenseReadinessTests, "REQ-ADS-003", contact_uses_verified_links)
publish(AdsenseReadinessTests, "REQ-ADS-004", footer_on_shell_pages)
publish(AdsenseReadinessTests, "REQ-ADS-005", day_details_rich_indexable_text)
publish(AdsenseReadinessTests, "REQ-ADS-006", editorial_intros_present)
publish(AdsenseReadinessTests, "REQ-ADS-007", adsense_scaffolding_no_fake_pub)
publish(AdsenseReadinessTests, "REQ-ADS-008", sitemap_and_sw_trust_pages)
publish(AdsenseReadinessTests, "REQ-ADS-008", i18n_and_bytes_unchanged_on_html_rebuild)


if __name__ == "__main__":
    unittest.main()
