"""Tests for deterministic RFC 5545 calendar feeds and subscribe UI."""

from __future__ import annotations

import hashlib
import re
import tempfile
import unittest
from pathlib import Path

from naalmani.directories import (
    holidays_body_html,
    load_year_documents,
    muhurtham_body_html,
)
from naalmani.ics_feeds import (
    CAL_NAMES,
    DTSTAMP,
    FEED_FILES,
    MAX_LINE_OCTETS,
    PRODID,
    build_feed_payloads,
    count_vevents,
    escape_text,
    expected_counts,
    extract_govt_events,
    extract_muhurtham_events,
    fold_line,
    headers_file,
    muhurtham_description,
    render_calendar,
    write_feeds,
)
from naalmani.web_build import build_web, feeds_cta_html, root_html, site_js
from tests.tags import publish

ROOT = Path(__file__).resolve().parents[1]
DATA_2027 = ROOT / "data" / "2027"
WEB = ROOT / "web"


class IcsFeedsTests(unittest.TestCase):
    """REQ-ICS coverage."""


def _documents() -> list[dict]:
    return load_year_documents(DATA_2027)


def _unfold(payload: bytes) -> str:
    text = payload.decode("utf-8")
    return text.replace("\r\n ", "").replace("\r\n\t", "")


def feeds_written_and_counts(self):
    from naalmani.directories import extract_holiday_entries

    docs = _documents()
    payloads = build_feed_payloads(docs)
    counts = expected_counts(docs)
    self.assertEqual(set(payloads), set(FEED_FILES))
    for name in FEED_FILES:
        self.assertGreater(count_vevents(payloads[name]), 0, name)
        self.assertEqual(count_vevents(payloads[name]), counts[name], name)
    govt_dir = sum(
        1 for entry in extract_holiday_entries(docs) if entry.kind == "govt"
    )
    self.assertEqual(
        count_vevents(payloads["naalmani-2027-holidays.ics"]), govt_dir
    )
    self.assertEqual(len(extract_govt_events(docs)), govt_dir)
    with tempfile.TemporaryDirectory() as tmp:
        feeds_dir = write_feeds(Path(tmp), docs)
        for name in FEED_FILES:
            path = feeds_dir / name
            self.assertTrue(path.is_file(), name)
            self.assertEqual(path.read_bytes(), payloads[name])


def rfc5545_formatting(self):
    docs = _documents()
    payloads = build_feed_payloads(docs)
    for name, payload in payloads.items():
        self.assertTrue(payload.endswith(b"\r\n"), name)
        self.assertNotIn(b"\n", payload.replace(b"\r\n", b""), name)
        text = payload.decode("utf-8")
        for line in text.split("\r\n"):
            if not line:
                continue
            self.assertLessEqual(
                len(line.encode("utf-8")),
                MAX_LINE_OCTETS,
                f"{name}: {line[:80]!r}",
            )
        unfolded = _unfold(payload)
        self.assertIn("BEGIN:VCALENDAR", unfolded)
        self.assertIn("END:VCALENDAR", unfolded)
        self.assertIn(f"PRODID:{PRODID}", unfolded)
        self.assertIn("METHOD:PUBLISH", unfolded)
        self.assertIn("X-WR-TIMEZONE:Asia/Kolkata", unfolded)
        self.assertIn(f"X-WR-CALNAME:{CAL_NAMES[name]}", unfolded)
        self.assertIn(f"DTSTAMP:{DTSTAMP}", unfolded)
        self.assertRegex(unfolded, r"DTSTART;VALUE=DATE:\d{8}")
        self.assertRegex(unfolded, r"DTEND;VALUE=DATE:\d{8}")
        starts = re.findall(r"DTSTART;VALUE=DATE:(\d{8})", unfolded)
        ends = re.findall(r"DTEND;VALUE=DATE:(\d{8})", unfolded)
        self.assertEqual(len(starts), len(ends), name)
        from datetime import date, timedelta

        for start, end in zip(starts, ends, strict=True):
            y, m, d = int(start[:4]), int(start[4:6]), int(start[6:8])
            expected_end = (date(y, m, d) + timedelta(days=1)).strftime("%Y%m%d")
            self.assertEqual(end, expected_end, name)
        self.assertIn("URL:https://naalmani.uyil.org/", unfolded)
        self.assertNotIn("datetime.now", unfolded)


def determinism_and_escaping(self):
    docs = _documents()
    once = build_feed_payloads(docs)
    twice = build_feed_payloads(docs)
    for name in FEED_FILES:
        self.assertEqual(once[name], twice[name], name)
        self.assertEqual(
            hashlib.sha256(once[name]).hexdigest(),
            hashlib.sha256(twice[name]).hexdigest(),
            name,
        )
    self.assertEqual(escape_text("a;b,c\\d\ne"), "a\\;b\\,c\\\\d\\ne")
    long = "அ" * 80
    folded = fold_line(f"SUMMARY:{long}")
    for part in folded.split("\r\n"):
        self.assertLessEqual(len(part.encode("utf-8")), MAX_LINE_OCTETS)
    sample = render_calendar(
        extract_govt_events(docs)[:1],
        cal_name="Test",
    )
    self.assertIn(b"UID:", sample)
    self.assertIn(b"@naalmani.uyil.org", sample)


def muhurtham_description_and_uid(self):
    docs = _documents()
    events = extract_muhurtham_events(docs)
    self.assertGreater(len(events), 0)
    with_desc = [event for event in events if event.description]
    self.assertGreater(len(with_desc), 0)
    sample_doc = next(
        doc
        for doc in docs
        if any(icon.get("id") == "suba_muhurtham" for icon in doc.get("icons") or [])
        and (doc.get("strip") or {}).get("lagna")
        and (doc.get("nalla_neram") or {}).get("morning")
    )
    description = muhurtham_description(sample_doc)
    lagna = (sample_doc.get("strip") or {}).get("lagna")
    nalla_morning = (sample_doc.get("nalla_neram") or {}).get("morning")
    self.assertIn(lagna, description)
    self.assertIn(str(nalla_morning), description)
    payload = build_feed_payloads(docs)["naalmani-2027-muhurtham.ics"]
    unfolded = _unfold(payload)
    self.assertIn("DESCRIPTION:", unfolded)
    self.assertIn(escape_text(lagna), unfolded)
    self.assertIn(escape_text(str(nalla_morning)), unfolded)
    event = next(item for item in events if item.iso == sample_doc["date"])
    self.assertEqual(
        f"{event.icon_id}-{event.iso.replace('-', '')}@naalmani.uyil.org",
        f"suba_muhurtham-{event.iso.replace('-', '')}@naalmani.uyil.org",
    )
    self.assertIn(f"URL:https://naalmani.uyil.org/{event.iso}/", unfolded)


def html_links_and_i18n(self):
    holidays = feeds_cta_html(keys=("all", "holidays", "festivals"))
    self.assertIn("naalmani-2027-all.ics", holidays)
    self.assertIn("naalmani-2027-holidays.ics", holidays)
    self.assertIn("naalmani-2027-festivals.ics", holidays)
    self.assertIn("webcal://naalmani.uyil.org/feeds/naalmani-2027-holidays.ics", holidays)
    self.assertIn("Subscribe (.ics)", holidays)
    self.assertIn("Download .ics", holidays)
    self.assertIn("Copy URL", holidays)
    self.assertIn('data-i18n="feeds.subscribe"', holidays)
    muhurtham = feeds_cta_html(keys=("all", "muhurtham"))
    self.assertIn("naalmani-2027-all.ics", muhurtham)
    self.assertIn("naalmani-2027-muhurtham.ics", muhurtham)
    self.assertNotIn("naalmani-2027-holidays.ics", muhurtham)
    root = root_html()
    for name in FEED_FILES:
        self.assertIn(name, root)
    js = site_js()
    for key in (
        "feeds.title",
        "feeds.blurb",
        "feeds.all",
        "feeds.holidays",
        "feeds.festivals",
        "feeds.muhurtham",
        "feeds.subscribe",
        "feeds.download",
        "feeds.copy",
        "feeds.subscribe_aria",
        "feeds.download_aria",
        "feeds.copy_aria",
    ):
        self.assertIn(f'"{key}"', js)
    body = holidays_body_html([], feeds_cta=holidays)
    self.assertIn("feeds-cta", body)
    body_m = muhurtham_body_html([], feeds_cta=muhurtham)
    self.assertIn("naalmani-2027-muhurtham.ics", body_m)


def design_docs_and_deploy_smoke(self):
    design = (ROOT / "SDD" / "design" / "DESIGN.md").read_text(encoding="utf-8")
    shell = (ROOT / "SDD" / "design" / "layouts" / "web-shell.md").read_text(
        encoding="utf-8"
    )
    tech = (ROOT / "SDD" / "project" / "tech-stack.md").read_text(encoding="utf-8")
    deploy = (ROOT / ".github" / "workflows" / "deploy.yml").read_text(
        encoding="utf-8"
    )
    self.assertIn("Web calendar feeds", design)
    self.assertIn("web-calendar-feeds", design)
    self.assertIn("/feeds/", shell)
    self.assertIn("web/feeds/*.ics", tech)
    self.assertIn(
        "https://naalmani.uyil.org/feeds/naalmani-2027-holidays.ics",
        deploy,
    )


def headers_and_html_rebuild(self):
    headers = headers_file()
    self.assertIn("/feeds/*.ics", headers)
    self.assertIn("Content-Type: text/calendar; charset=utf-8", headers)
    self.assertIn("Cache-Control: public, max-age=3600", headers)
    webp_paths = sorted((WEB / "images").glob("*.webp"))[:3]
    monthly = sorted((WEB / "monthly").glob("*.webp"))[:1]
    pdf = WEB / "downloads" / "naalmani-2027-monthly.pdf"
    before = {str(path): path.read_bytes() for path in [*webp_paths, *monthly, pdf]}
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        data = root / "data" / "2027"
        data.mkdir(parents=True)
        for src in DATA_2027.glob("*.json"):
            (data / src.name).write_bytes(src.read_bytes())
        web = root / "web"
        web.mkdir()
        (web / "images").mkdir()
        (web / "monthly").mkdir()
        (web / "downloads").mkdir()
        for path, payload in before.items():
            rel = Path(path).relative_to(WEB)
            target = web / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(payload)
        build_web(root, clean=True, render_images=False)
        feeds = web / "feeds"
        for name in FEED_FILES:
            self.assertTrue((feeds / name).is_file(), name)
        built_headers = (web / "_headers").read_text(encoding="utf-8")
        self.assertIn(headers.strip(), built_headers)
        holidays_html = (web / "holidays" / "index.html").read_text(encoding="utf-8")
        self.assertIn("naalmani-2027-holidays.ics", holidays_html)
        self.assertIn("naalmani-2027-festivals.ics", holidays_html)
        muhurtham_html = (web / "muhurtham" / "index.html").read_text(encoding="utf-8")
        self.assertIn("naalmani-2027-muhurtham.ics", muhurtham_html)
        index_html = (web / "index.html").read_text(encoding="utf-8")
        self.assertIn("naalmani-2027-all.ics", index_html)
        for path, payload in before.items():
            rel = Path(path).relative_to(WEB)
            self.assertEqual((web / rel).read_bytes(), payload, rel)


publish(IcsFeedsTests, "REQ-ICS-001", feeds_written_and_counts)
publish(IcsFeedsTests, "REQ-ICS-002", rfc5545_formatting)
publish(IcsFeedsTests, "REQ-ICS-002", determinism_and_escaping)
publish(IcsFeedsTests, "REQ-ICS-003", muhurtham_description_and_uid)
publish(IcsFeedsTests, "REQ-ICS-004", html_links_and_i18n)
publish(IcsFeedsTests, "REQ-ICS-005", headers_and_html_rebuild)
publish(IcsFeedsTests, "REQ-ICS-006", design_docs_and_deploy_smoke)
