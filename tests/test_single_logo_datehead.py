import json
import unittest
from pathlib import Path

from naalmani.render import (
    _boxes_overlap,
    _normalize_banner_notes,
    _normalize_icons,
    build_html,
    single_logo_layout,
)
from tests.tags import publish

ROOT = Path(__file__).resolve().parents[1]
DATA_2027 = ROOT / "data" / "2027"
TOKENS = ROOT / "SDD" / "design" / "tokens" / "sheet.json"


def _load_day(iso: str) -> dict:
    return json.loads((DATA_2027 / f"{iso}.json").read_text(encoding="utf-8"))


def _logo_count(doc: dict) -> int:
    return len(doc.get("icons") or []) + len(doc.get("banner_notes") or [])


class SingleLogoDateheadTests(unittest.TestCase):
    pass


def zero_logo_keeps_horizontal_year_without_stack(self):
    page = build_html(_load_day("2027-01-02"))
    body = page.split("<body>", 1)[1]
    header = body.split("datehead", 1)[1].split("</header>", 1)[0]
    self.assertNotIn("year-stack", body)
    self.assertNotIn("single-logo", body)
    self.assertNotIn("icon-banner", body)
    self.assertIn('<span class="digits year">2027</span>', header)
    self.assertNotIn('<span class="digits year">2</span>', header)


def one_icon_keeps_horizontal_year_beside_mark(self):
    page = build_html(_load_day("2027-01-03"))
    body = page.split("<body>", 1)[1]
    header = body.split("datehead", 1)[1].split("</header>", 1)[0]
    self.assertIn("single-logo", header)
    self.assertIn("date-full", header)
    self.assertIn("icon-banner single", header)
    self.assertNotIn("year-stack", body)
    self.assertIn('<span class="digits year">2027</span>', header)
    self.assertNotIn('<span class="digits year">2</span>', header)
    self.assertIn("சர்வ ஏகாதசி", header)


def one_pill_wide_date_keeps_horizontal_year(self):
    page = build_html(_load_day("2027-10-30"))
    body = page.split("<body>", 1)[1]
    header = body.split("datehead", 1)[1].split("</header>", 1)[0]
    self.assertIn("single-logo", header)
    self.assertIn("date-full", header)
    self.assertNotIn("year-stack", body)
    self.assertIn('<span class="digits year">2027</span>', header)
    self.assertIn("பசும்பொன் முத்துராமலிங்க தேவர் ஜயந்தி", header)
    self.assertIn("--datehead-scale:", header)


def one_banner_note_only_uses_single_logo_horizontal_year(self):
    page = build_html(
        {
            "date": "2027-06-01",
            "icons": [],
            "banner_notes": ["ஆடி பெருக்கு"],
            "weekday_ta": "செவ்வாய்",
            "month_ta": "ஜூன்",
        }
    )
    body = page.split("<body>", 1)[1]
    header = body.split("datehead", 1)[1].split("</header>", 1)[0]
    self.assertIn("single-logo", header)
    self.assertIn("has-banner", header)
    self.assertIn("date-full", header)
    self.assertNotIn("year-stack", body)
    self.assertIn('<span class="digits year">2027</span>', header)
    self.assertIn("ஆடி பெருக்கு", header)
    layout = single_logo_layout(
        "2027-06-01",
        [],
        ["ஆடி பெருக்கு"],
        day="1",
        month="6",
        year="2027",
    )
    self.assertEqual(layout["mark"].kind, "note")
    self.assertFalse(_boxes_overlap(layout["date_box"], layout["mark"], 0.0))


def multi_logo_uses_horizontal_year_not_stack(self):
    for iso in ("2027-12-11", "2027-10-28", "2027-01-01"):
        with self.subTest(iso=iso):
            page = build_html(_load_day(iso))
            body = page.split("<body>", 1)[1]
            open_tag = page.split('<header class="datehead', 1)[1].split(">", 1)[0]
            header = page.split('<header class="datehead', 1)[1].split("</header>", 1)[0]
            self.assertNotIn("single-logo", open_tag)
            self.assertIn("multi-logo", open_tag)
            self.assertNotIn("year-stack", body)
            self.assertIn("date-full", header)
            self.assertIn("icon-banner scatter multi", header)
            self.assertIn('<span class="digits year">2027</span>', header)
            self.assertNotIn('<span class="digits year">2</span>', header)


publish(
    SingleLogoDateheadTests,
    "REQ-HEAD-001",
    zero_logo_keeps_horizontal_year_without_stack,
)
publish(
    SingleLogoDateheadTests,
    "REQ-HEAD-001",
    one_icon_keeps_horizontal_year_beside_mark,
)
publish(
    SingleLogoDateheadTests,
    "REQ-HEAD-001",
    one_pill_wide_date_keeps_horizontal_year,
)
publish(
    SingleLogoDateheadTests,
    "REQ-HEAD-001",
    one_banner_note_only_uses_single_logo_horizontal_year,
)
publish(
    SingleLogoDateheadTests,
    "REQ-HEAD-001",
    multi_logo_uses_horizontal_year_not_stack,
)


class SingleLogoFitTests(unittest.TestCase):
    pass


def single_logo_boxes_never_overlap_across_2027(self):
    tokens = json.loads(TOKENS.read_text(encoding="utf-8"))
    scale_min = float(str(tokens["spacing"]["iconSingleScaleMin"]))
    sheet_inner = float(str(tokens["spacing"]["sheetWidth"]).removesuffix("px")) - 2 * float(
        str(tokens["spacing"]["sheetPadX"]).removesuffix("px")
    )
    one_logo_days = 0
    must_cover = (
        "2027-01-03",
        "2027-07-15",
        "2027-10-11",
        "2027-10-30",
        "2027-12-24",
    )
    seen = set()
    for path in sorted(DATA_2027.glob("2027-*.json")):
        doc = json.loads(path.read_text(encoding="utf-8"))
        if _logo_count(doc) != 1:
            continue
        one_logo_days += 1
        iso = doc["date"]
        seen.add(iso)
        _y, month, day = iso.split("-")
        icons = _normalize_icons(doc.get("icons"))
        notes = _normalize_banner_notes(doc.get("banner_notes"))
        layout = single_logo_layout(
            iso,
            icons,
            notes,
            day=str(int(day)),
            month=str(int(month)),
            year="2027",
        )
        self.assertGreaterEqual(layout["scale"], scale_min - 1e-9)
        self.assertLessEqual(layout["content_w"], sheet_inner + 0.55)
        self.assertFalse(
            _boxes_overlap(layout["date_box"], layout["mark"], 0.0),
            msg=f"{iso} date overlaps mark",
        )
        page = build_html(doc)
        header = page.split("datehead", 1)[1].split("</header>", 1)[0]
        self.assertIn("single-logo", header)
        self.assertNotIn("year-stack", page.split("<body>", 1)[1])
        self.assertIn('<span class="digits year">2027</span>', header)
    self.assertEqual(one_logo_days, 139)
    for iso in must_cover:
        self.assertIn(iso, seen)


publish(
    SingleLogoFitTests,
    "REQ-HEAD-002",
    single_logo_boxes_never_overlap_across_2027,
)
