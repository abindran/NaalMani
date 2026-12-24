"""Tests for SEO, Open Graph, Twitter Card, sitemap, and robots."""

from __future__ import annotations

import json
import re
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

from naalmani.web_build import (
    SITE_ORIGIN,
    build_web,
    day_dates,
    day_description,
    day_html,
    directory_page_html,
    month_html,
    month_keys,
    monthly_landing_html,
    robots_txt,
    root_html,
    sitemap_xml,
)
from tests.tags import publish

ROOT = Path(__file__).resolve().parents[1]
DATA_2027 = ROOT / "data" / "2027"
WEB = ROOT / "web"
SITEMAP_NS = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}


class SeoTests(unittest.TestCase):
    """REQ-SEO coverage."""


def _load_day(iso: str) -> dict:
    return json.loads((DATA_2027 / f"{iso}.json").read_text(encoding="utf-8"))


def _load_documents() -> list[dict]:
    return [_load_day(day.isoformat()) for day in day_dates()]


def _meta_content(html: str, *, attr: str, name: str) -> str | None:
    pattern = (
        rf'<meta\s+(?:[^>]*?\s)?{attr}="{re.escape(name)}"[^>]*?\scontent="([^"]*)"'
        rf'|<meta\s+(?:[^>]*?\s)?content="([^"]*)"[^>]*?\s{attr}="{re.escape(name)}"'
    )
    match = re.search(pattern, html)
    if not match:
        return None
    return match.group(1) or match.group(2)


def _canonical(html: str) -> str | None:
    match = re.search(r'<link\s+rel="canonical"\s+href="([^"]+)"', html)
    return match.group(1) if match else None


def _assert_social_head(
    test: unittest.TestCase,
    html: str,
    *,
    canonical: str,
    image: str,
    width: int,
    height: int,
) -> None:
    test.assertEqual(_canonical(html), canonical)
    test.assertEqual(_meta_content(html, attr="property", name="og:type"), "website")
    test.assertEqual(
        _meta_content(html, attr="property", name="og:site_name"),
        "நாள்மணி · NaalMani",
    )
    test.assertEqual(_meta_content(html, attr="property", name="og:locale"), "ta_IN")
    test.assertEqual(_meta_content(html, attr="property", name="og:url"), canonical)
    test.assertEqual(_meta_content(html, attr="property", name="og:image"), image)
    test.assertEqual(
        _meta_content(html, attr="property", name="og:image:type"),
        "image/webp",
    )
    test.assertEqual(
        _meta_content(html, attr="property", name="og:image:width"),
        str(width),
    )
    test.assertEqual(
        _meta_content(html, attr="property", name="og:image:height"),
        str(height),
    )
    alt = _meta_content(html, attr="property", name="og:image:alt")
    test.assertIsNotNone(alt)
    test.assertTrue(alt)
    test.assertEqual(
        _meta_content(html, attr="name", name="twitter:card"),
        "summary_large_image",
    )
    test.assertEqual(_meta_content(html, attr="name", name="twitter:image"), image)
    title = _meta_content(html, attr="property", name="og:title")
    description = _meta_content(html, attr="property", name="og:description")
    test.assertEqual(_meta_content(html, attr="name", name="twitter:title"), title)
    test.assertEqual(
        _meta_content(html, attr="name", name="twitter:description"),
        description,
    )
    meta_desc = _meta_content(html, attr="name", name="description")
    test.assertEqual(meta_desc, description)
    test.assertTrue(title)
    test.assertTrue(description)


def daily_og_twitter_canonical(self):
    document = _load_day("2027-10-18")
    html = day_html(
        document,
        width=1446,
        height=748,
        monthly_width=1800,
        monthly_height=1272,
    )
    _assert_social_head(
        self,
        html,
        canonical=f"{SITE_ORIGIN}/2027-10-18/",
        image=f"{SITE_ORIGIN}/images/2027-10-18.webp",
        width=1446,
        height=748,
    )
    description = day_description(document)
    self.assertIn("2027-10-18", description)
    self.assertIn("சூன்ய", description)
    self.assertIn("ஐப்பசி", description)
    self.assertIn("சங்கடஹர சதுர்த்தி", description)
    self.assertIn(description, html)
    self.assertTrue((WEB / "images" / "2027-10-18.webp").is_file())
    committed = (WEB / "2027-10-18" / "index.html").read_text(encoding="utf-8")
    self.assertIn(f'property="og:image" content="{SITE_ORIGIN}/images/2027-10-18.webp"', committed)


def monthly_og_twitter_canonical(self):
    docs = _load_documents()
    html = month_html(
        "2027-10",
        daily_width=1446,
        daily_height=748,
        monthly_width=1800,
        monthly_height=1272,
        documents=docs,
    )
    _assert_social_head(
        self,
        html,
        canonical=f"{SITE_ORIGIN}/monthly/2027-10/",
        image=f"{SITE_ORIGIN}/monthly/2027-10.webp",
        width=1800,
        height=1272,
    )
    self.assertIn("அக்டோபர்", html)
    self.assertIn("October", html)
    self.assertTrue((WEB / "monthly" / "2027-10.webp").is_file())


def root_holidays_muhurtham_og(self):
    root = root_html()
    _assert_social_head(
        self,
        root,
        canonical=f"{SITE_ORIGIN}/",
        image=f"{SITE_ORIGIN}/images/2027-01-01.webp",
        width=1446,
        height=748,
    )
    match = re.search(
        r'<script type="application/ld\+json">(.*?)</script>',
        root,
        flags=re.S,
    )
    self.assertIsNotNone(match)
    payload = json.loads(match.group(1))
    self.assertEqual(payload.get("@context"), "https://schema.org")
    self.assertEqual(payload.get("@type"), "WebSite")
    self.assertIn("நாள்மணி", payload.get("name", ""))
    self.assertIn("NaalMani", payload.get("name", ""))
    self.assertEqual(payload.get("url"), f"{SITE_ORIGIN}/")

    landing = monthly_landing_html()
    _assert_social_head(
        self,
        landing,
        canonical=f"{SITE_ORIGIN}/monthly/",
        image=f"{SITE_ORIGIN}/monthly/2027-01.webp",
        width=1800,
        height=1272,
    )

    for path, active, title_snip in (
        ("/holidays/", "holidays", "விடுமுறைகள்"),
        ("/muhurtham/", "muhurtham", "முகூர்த்தம்"),
    ):
        html = directory_page_html(
            title=f"நாள்மணி — {title_snip} 2027 · NaalMani",
            canonical_path=path,
            description=f"directory {path}",
            active=active,
            body="<main></main>",
        )
        _assert_social_head(
            self,
            html,
            canonical=f"{SITE_ORIGIN}{path}",
            image=f"{SITE_ORIGIN}/monthly/2027-01.webp",
            width=1800,
            height=1272,
        )
        committed = (WEB / path.strip("/") / "index.html").read_text(encoding="utf-8")
        self.assertIn(
            f'property="og:image" content="{SITE_ORIGIN}/monthly/2027-01.webp"',
            committed,
        )
        self.assertIn('property="og:image:width" content="1800"', committed)
        self.assertIn('property="og:image:height" content="1272"', committed)

    self.assertTrue((WEB / "images" / "2027-01-01.webp").is_file())
    self.assertTrue((WEB / "monthly" / "2027-01.webp").is_file())


def sitemap_and_robots(self):
    xml_text = sitemap_xml()
    self.assertNotIn("<lastmod>", xml_text)
    root = ET.fromstring(xml_text)
    locs = [node.text for node in root.findall("sm:url/sm:loc", SITEMAP_NS)]
    self.assertEqual(len(locs), 385)
    expected = [
        f"{SITE_ORIGIN}/",
        f"{SITE_ORIGIN}/monthly/",
        f"{SITE_ORIGIN}/holidays/",
        f"{SITE_ORIGIN}/muhurtham/",
        f"{SITE_ORIGIN}/search/",
        f"{SITE_ORIGIN}/about/",
        f"{SITE_ORIGIN}/privacy/",
        f"{SITE_ORIGIN}/contact/",
    ]
    expected.extend(f"{SITE_ORIGIN}/monthly/{key}/" for key in month_keys())
    expected.extend(f"{SITE_ORIGIN}/{day.isoformat()}/" for day in day_dates())
    self.assertEqual(locs, expected)

    priorities = {
        node.find("sm:loc", SITEMAP_NS).text: (
            node.find("sm:changefreq", SITEMAP_NS).text,
            node.find("sm:priority", SITEMAP_NS).text,
        )
        for node in root.findall("sm:url", SITEMAP_NS)
    }
    self.assertEqual(priorities[f"{SITE_ORIGIN}/"], ("weekly", "1.0"))
    self.assertEqual(priorities[f"{SITE_ORIGIN}/monthly/"], ("weekly", "0.8"))
    self.assertEqual(priorities[f"{SITE_ORIGIN}/holidays/"], ("weekly", "0.8"))
    self.assertEqual(priorities[f"{SITE_ORIGIN}/muhurtham/"], ("weekly", "0.8"))
    self.assertEqual(priorities[f"{SITE_ORIGIN}/search/"], ("weekly", "0.8"))
    self.assertEqual(priorities[f"{SITE_ORIGIN}/about/"], ("weekly", "0.8"))
    self.assertEqual(priorities[f"{SITE_ORIGIN}/privacy/"], ("weekly", "0.8"))
    self.assertEqual(priorities[f"{SITE_ORIGIN}/contact/"], ("weekly", "0.8"))
    self.assertEqual(priorities[f"{SITE_ORIGIN}/monthly/2027-06/"], ("monthly", "0.7"))
    self.assertEqual(priorities[f"{SITE_ORIGIN}/2027-06-15/"], ("monthly", "0.6"))

    robots = robots_txt()
    self.assertEqual(
        robots,
        "User-agent: *\nAllow: /\nSitemap: https://naalmani.uyil.org/sitemap.xml\n",
    )

    with tempfile.TemporaryDirectory() as tmp:
        root_dir = Path(tmp)
        (root_dir / "data" / "2027").mkdir(parents=True)
        for day in day_dates():
            src = DATA_2027 / f"{day.isoformat()}.json"
            (root_dir / "data" / "2027" / src.name).write_bytes(src.read_bytes())
        web = build_web(root_dir, clean=True, render_images=False)
        built_sitemap = (web / "sitemap.xml").read_text(encoding="utf-8")
        built_robots = (web / "robots.txt").read_text(encoding="utf-8")
        self.assertEqual(built_sitemap, xml_text)
        self.assertEqual(built_robots, robots)
        again = build_web(root_dir, clean=True, render_images=False)
        self.assertEqual(
            (again / "sitemap.xml").read_text(encoding="utf-8"),
            built_sitemap,
        )


def seo_validation_surfaces(self):
    self.assertTrue((WEB / "sitemap.xml").is_file())
    self.assertTrue((WEB / "robots.txt").is_file())
    self.assertEqual(
        (WEB / "robots.txt").read_text(encoding="utf-8"),
        robots_txt(),
    )
    document = _load_day("2027-01-01")
    html = day_html(
        document,
        width=1446,
        height=748,
        monthly_width=1800,
        monthly_height=1272,
    )
    self.assertIn('property="og:type" content="website"', html)
    self.assertIn("summary_large_image", html)
    self.assertEqual(sitemap_xml().count("<loc>"), 385)
    self.assertIn("Sitemap: https://naalmani.uyil.org/sitemap.xml", robots_txt())
    self.assertIn("og:image", (WEB / "index.html").read_text(encoding="utf-8"))
    self.assertIn(
        "application/ld+json",
        (WEB / "index.html").read_text(encoding="utf-8"),
    )


publish(SeoTests, "REQ-SEO-001", daily_og_twitter_canonical)
publish(SeoTests, "REQ-SEO-002", monthly_og_twitter_canonical)
publish(SeoTests, "REQ-SEO-003", root_holidays_muhurtham_og)
publish(SeoTests, "REQ-SEO-004", sitemap_and_robots)
publish(SeoTests, "REQ-SEO-005", seo_validation_surfaces)


if __name__ == "__main__":
    unittest.main()
