import json
import unittest
from pathlib import Path

from naalmani.render import (
    _boxes_overlap,
    _normalize_banner_notes,
    _normalize_icons,
    build_html,
    multi_logo_horizontal_layout,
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


def _header(page: str) -> str:
    return page.split('<header class="datehead', 1)[1].split("</header>", 1)[0]


class MultiLogoDateheadTests(unittest.TestCase):
    pass


def two_icons_keep_horizontal_year_cluster(self):
    page = build_html(_load_day("2027-01-01"))
    open_tag = page.split('<header class="datehead', 1)[1].split(">", 1)[0]
    header = _header(page)
    self.assertIn("multi-logo", open_tag)
    self.assertIn("date-full", header)
    self.assertIn("icon-banner scatter multi", header)
    self.assertNotIn("year-stack", page.split("<body>", 1)[1])
    self.assertIn('<span class="digits year">2027</span>', header)
    self.assertNotIn('<span class="digits year">2</span>', header)
    self.assertIn("அரசு விடுமுறை", header)
    self.assertIn("நவமி", header)


def festival_plus_pill_keeps_horizontal_year(self):
    page = build_html(_load_day("2027-01-14"))
    open_tag = page.split('<header class="datehead', 1)[1].split(">", 1)[0]
    header = _header(page)
    self.assertIn("multi-logo", open_tag)
    self.assertIn("date-full", header)
    self.assertNotIn("year-stack", page.split("<body>", 1)[1])
    self.assertIn('<span class="digits year">2027</span>', header)
    self.assertIn("போகிப் பண்டிகை", header)
    self.assertIn("மகரஜோதி தரிசனம்", header)


def dense_five_logo_day_keeps_horizontal_year(self):
    page = build_html(_load_day("2027-12-11"))
    open_tag = page.split('<header class="datehead', 1)[1].split(">", 1)[0]
    header = _header(page)
    self.assertIn("multi-logo", open_tag)
    self.assertIn("density-dense", open_tag)
    self.assertNotIn("year-stack", page.split("<body>", 1)[1])
    self.assertIn('<span class="digits year">2027</span>', header)
    self.assertIn("பாரதியார்", header)
    self.assertIn("சுப்புலெக்ஷ்மி", header)
    self.assertIn("--datehead-scale:", open_tag)


def wide_two_digit_multi_logo_keeps_horizontal_year(self):
    page = build_html(_load_day("2027-11-19"))
    open_tag = page.split('<header class="datehead', 1)[1].split(">", 1)[0]
    header = _header(page)
    self.assertIn("multi-logo", open_tag)
    self.assertNotIn("year-stack", page.split("<body>", 1)[1])
    self.assertIn('<span class="digits year">2027</span>', header)
    self.assertIn("19", header.split("date-full", 1)[1].split("icon-banner", 1)[0])


publish(
    MultiLogoDateheadTests,
    "REQ-HEAD-001",
    two_icons_keep_horizontal_year_cluster,
)
publish(
    MultiLogoDateheadTests,
    "REQ-HEAD-001",
    festival_plus_pill_keeps_horizontal_year,
)
publish(
    MultiLogoDateheadTests,
    "REQ-HEAD-001",
    dense_five_logo_day_keeps_horizontal_year,
)
publish(
    MultiLogoDateheadTests,
    "REQ-HEAD-003",
    wide_two_digit_multi_logo_keeps_horizontal_year,
)


class AllDaysHorizontalYearTests(unittest.TestCase):
    pass


def every_2027_day_keeps_horizontal_year_without_stack(self):
    counts = {0: 0, 1: 0, 2: 0, 3: 0, 4: 0, 5: 0}
    for path in sorted(DATA_2027.glob("2027-*.json")):
        doc = json.loads(path.read_text(encoding="utf-8"))
        logos = _logo_count(doc)
        counts[min(logos, 5)] = counts.get(min(logos, 5), 0) + 1
        page = build_html(doc)
        body = page.split("<body>", 1)[1]
        self.assertNotIn("year-stack", body, msg=doc["date"])
        open_tag = page.split('<header class="datehead', 1)[1].split(">", 1)[0]
        header = _header(page)
        if logos == 0:
            self.assertNotIn("single-logo", open_tag)
            self.assertNotIn("multi-logo", open_tag)
            self.assertNotIn("icon-banner", body)
        elif logos == 1:
            self.assertIn("single-logo", open_tag)
            self.assertNotIn("multi-logo", open_tag)
        else:
            self.assertIn("multi-logo", open_tag)
            self.assertIn("icon-banner scatter multi", header)
        self.assertIn('<span class="digits year">2027</span>', header)
        self.assertNotIn('<span class="digits year">2</span>', header)
    self.assertEqual(counts[0], 94)
    self.assertEqual(counts[1], 139)
    self.assertEqual(counts[2], 85)
    self.assertEqual(counts[3], 33)
    self.assertEqual(counts[4], 7)
    self.assertEqual(counts[5], 7)
    self.assertEqual(sum(counts.values()), 365)


publish(
    AllDaysHorizontalYearTests,
    "REQ-HEAD-001",
    every_2027_day_keeps_horizontal_year_without_stack,
)


class MultiLogoFitTests(unittest.TestCase):
    pass


def multi_logo_boxes_never_overlap_across_2027(self):
    tokens = json.loads(TOKENS.read_text(encoding="utf-8"))
    scale_min = float(str(tokens["spacing"]["iconMultiScaleMin"]))
    sheet_inner = float(str(tokens["spacing"]["sheetWidth"]).removesuffix("px")) - 2 * float(
        str(tokens["spacing"]["sheetPadX"]).removesuffix("px")
    )
    gap = float(str(tokens["spacing"]["iconItemClearance"]).removesuffix("px"))
    canvas_h = float(str(tokens["spacing"]["iconCanvasHeight"]).removesuffix("px"))
    multi_days = 0
    must_cover = (
        "2027-01-01",
        "2027-01-14",
        "2027-01-15",
        "2027-10-28",
        "2027-10-29",
        "2027-11-19",
        "2027-12-11",
    )
    seen = set()
    for path in sorted(DATA_2027.glob("2027-*.json")):
        doc = json.loads(path.read_text(encoding="utf-8"))
        if _logo_count(doc) < 2:
            continue
        multi_days += 1
        iso = doc["date"]
        seen.add(iso)
        _y, month, day = iso.split("-")
        icons = _normalize_icons(doc.get("icons"))
        notes = _normalize_banner_notes(doc.get("banner_notes"))
        layout = multi_logo_horizontal_layout(
            iso,
            icons,
            notes,
            day=str(int(day)),
            month=str(int(month)),
            year="2027",
        )
        self.assertGreaterEqual(layout["scale"], scale_min - 1e-9, msg=iso)
        self.assertLessEqual(layout["content_w"], sheet_inner + 0.55, msg=iso)
        self.assertFalse(
            _boxes_overlap(layout["date_box"], layout["cluster_box"], 0.0),
            msg=f"{iso} date overlaps cluster",
        )
        boxes = layout["boxes"]
        self.assertEqual(
            len([box for box in boxes if box.kind == "icon"]),
            len(icons),
            msg=iso,
        )
        span = max(box.y + box.h for box in boxes) - min(box.y for box in boxes)
        self.assertGreater(
            span,
            canvas_h * 0.40,
            msg=f"{iso} cluster does not fill datehead height (span={span})",
        )
        if len(boxes) >= 3:
            self.assertGreaterEqual(
                max(box.y for box in boxes) - min(box.y for box in boxes),
                20.0,
                msg=f"{iso} marks are still a single horizontal row",
            )
        for box in boxes:
            self.assertGreaterEqual(box.x, -0.05, msg=iso)
            self.assertGreaterEqual(box.y, -0.05, msg=iso)
            self.assertLessEqual(box.x + box.w, layout["canvas_w"] + 0.55, msg=iso)
            self.assertLessEqual(box.y + box.h, layout["canvas_h"] + 0.55, msg=iso)
        for i, left in enumerate(boxes):
            for right in boxes[i + 1 :]:
                self.assertFalse(
                    _boxes_overlap(left, right, gap - 0.05),
                    msg=f"{iso} overlap {left} vs {right}",
                )
        page = build_html(doc)
        open_tag = page.split('<header class="datehead', 1)[1].split(">", 1)[0]
        self.assertIn("multi-logo", open_tag)
        self.assertNotIn("year-stack", page.split("<body>", 1)[1])
    self.assertEqual(multi_days, 132)
    for iso in must_cover:
        self.assertIn(iso, seen)


def zero_and_one_logo_paths_unchanged_contract(self):
    zero = build_html(_load_day("2027-01-02"))
    self.assertIn('<header class="datehead">', zero)
    self.assertNotIn("year-stack", zero.split("<body>", 1)[1])
    self.assertNotIn("single-logo", zero.split("<body>", 1)[1])
    self.assertNotIn("multi-logo", zero.split("<body>", 1)[1])
    one = build_html(_load_day("2027-01-03"))
    one_open = one.split('<header class="datehead', 1)[1].split(">", 1)[0]
    self.assertIn("single-logo", one_open)
    self.assertNotIn("multi-logo", one_open)
    layout = single_logo_layout(
        "2027-01-03",
        _normalize_icons(_load_day("2027-01-03")["icons"]),
        [],
        day="3",
        month="1",
        year="2027",
    )
    self.assertEqual(layout["mark"].kind, "icon")


publish(
    MultiLogoFitTests,
    "REQ-HEAD-003",
    multi_logo_boxes_never_overlap_across_2027,
)
publish(
    MultiLogoFitTests,
    "REQ-HEAD-001",
    zero_and_one_logo_paths_unchanged_contract,
)
