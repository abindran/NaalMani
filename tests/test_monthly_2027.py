"""Tests for 2027 monthly calendar sheets (REQ-MONTH-*)."""

from __future__ import annotations

import calendar
import json
import tempfile
import unittest
from pathlib import Path

from naalmani.monthly import (
    build_month_model,
    build_monthly_html,
    monthly_pixel_size,
    week_row_count,
)
from naalmani.render import find_chrome, load_tokens, resolve_fonts
from naalmani.web_build import month_html, site_js
from tests.tags import publish

ROOT = Path(__file__).resolve().parents[1]
DATA_2027 = ROOT / "data" / "2027"

EXPECTED_ROWS = {
    1: 6,
    2: 5,
    3: 5,
    4: 5,
    5: 6,
    6: 5,
    7: 5,
    8: 5,
    9: 5,
    10: 6,
    11: 5,
    12: 5,
}


class Monthly2027Tests(unittest.TestCase):
    """REQ-MONTH coverage for monthly sheets."""


def _has_chrome_and_fonts() -> bool:
    try:
        return bool(find_chrome()) and bool(resolve_fonts())
    except Exception:
        return False


def all_twelve_months_derive_from_day_json(self):
    for month in range(1, 13):
        model = build_month_model(2027, month, root=ROOT)
        self.assertEqual(model.month_key, f"2027-{month:02d}")
        self.assertTrue(model.month_ta)
        self.assertEqual(len(model.cells), model.week_rows * 7)
        for cell in model.cells:
            if cell.empty:
                continue
            path = DATA_2027 / f"{cell.iso}.json"
            self.assertTrue(path.is_file(), cell.iso)
            doc = json.loads(path.read_text(encoding="utf-8"))
            for festival in cell.festivals:
                ids = {item.get("id") for item in doc.get("icons") or []}
                self.assertIn(festival.id, ids)


def identical_models_are_deterministic(self):
    left = build_month_model(2027, 1, root=ROOT)
    right = build_month_model(2027, 1, root=ROOT)
    self.assertEqual(build_monthly_html(left), build_monthly_html(right))


def raster_tokens_locked_to_1800x1272(self):
    tokens = load_tokens()
    self.assertEqual(tokens["spacing"]["monthlySheetWidth"], "1800px")
    self.assertEqual(tokens["spacing"]["monthlySheetHeight"], "1272px")
    self.assertEqual(monthly_pixel_size(tokens), (1800, 1272))


def january_header_spans(self):
    model = build_month_model(2027, 1, root=ROOT)
    self.assertEqual(model.month_ta, "ஜனவரி")
    self.assertEqual(model.english_month, "JANUARY")
    self.assertEqual(model.tamil_years, ("பராபவ",))
    self.assertEqual(model.tamil_months, ("மார்கழி", "தை"))
    self.assertEqual(model.hijri_months, ("ரஜப்", "ஷஃபான்"))
    html = build_monthly_html(model)
    self.assertIn("ஜனவரி 2027", html)
    self.assertIn("JANUARY 2027", html)
    self.assertIn("title-ta", html)
    self.assertIn("title-en", html)
    self.assertIn("month-tamil-span", html)
    self.assertIn("month-hijri", html)
    self.assertIn("weekday-en", html)
    self.assertIn(">SUN<", html)
    self.assertIn(">SAT<", html)
    self.assertIn("footer-panel", html)
    self.assertIn("festival-body", html)
    self.assertIn("--radius-monthlySheet", html)
    self.assertIn("month-badge", html)


def april_dual_tamil_years(self):
    model = build_month_model(2027, 4, root=ROOT)
    self.assertEqual(model.tamil_years, ("பராபவ", "பிலவங்க"))
    self.assertEqual(model.tamil_months, ("பங்குனி", "சித்திரை"))


def week_rows_match_2027_table(self):
    for month, rows in EXPECTED_ROWS.items():
        self.assertEqual(week_row_count(2027, month), rows)
        model = build_month_model(2027, month, root=ROOT)
        self.assertEqual(model.week_rows, rows)
        self.assertEqual(model.dense, rows >= 6)
        cal = calendar.Calendar(firstweekday=6)
        self.assertEqual(len(cal.monthdayscalendar(2027, month)), rows)


def january_cell_layouts(self):
    model = build_month_model(2027, 1, root=ROOT)
    by_day = {cell.day: cell for cell in model.cells if not cell.empty}
    pongal = by_day[15]
    self.assertEqual(pongal.layout, "single_festival")
    self.assertTrue(pongal.english_vermilion)
    self.assertEqual(pongal.month_badge, "தை")
    self.assertEqual([f.tamil_label for f in pongal.festivals], ["தைப்பொங்கல்"])
    self.assertTrue(pongal.festivals[0].svg)
    self.assertFalse(pongal.show_observance_writing)
    self.assertFalse(pongal.show_panchangam)
    mini_ids = {icon.id for icon in pongal.mini_icons}
    self.assertEqual(len(pongal.mini_icons), 2)
    self.assertIn("govt_holiday_emblem", mini_ids)
    self.assertIn("ashtami_square", mini_ids)
    self.assertNotIn("karinaal_sun", mini_ids)
    multi = by_day[16]
    self.assertEqual(multi.layout, "multi_festival")
    self.assertEqual(
        [f.tamil_label for f in multi.festivals],
        ["மாட்டுப் பொங்கல்", "திருவள்ளுவர் தினம்"],
    )
    self.assertLessEqual(len(multi.mini_icons), 2)
    self.assertFalse(multi.show_observance_writing)
    sunday = by_day[3]
    self.assertEqual(sunday.weekday, 0)
    self.assertTrue(sunday.english_vermilion)
    self.assertTrue(sunday.show_observance_writing)
    self.assertEqual(
        [icon.tamil_label for icon in sunday.observance_rows],
        ["சர்வ ஏகாதசி"],
    )
    self.assertTrue(sunday.show_panchangam)
    self.assertEqual(sunday.tithi, "ஏகாதசி")
    self.assertEqual(sunday.nakshatra, "விசாகம்")
    pradosham = by_day[5]
    self.assertTrue(pradosham.show_observance_writing)
    self.assertEqual(
        [icon.tamil_label for icon in pradosham.observance_rows],
        ["பிரதோஷம்"],
    )
    dual = by_day[20]
    self.assertTrue(dual.show_observance_writing)
    self.assertEqual(
        {icon.id for icon in dual.observance_rows},
        {"pradosham", "suba_muhurtham"},
    )
    self.assertTrue(dual.show_panchangam)
    self.assertFalse(dual.panchangam_inline)
    self.assertEqual(len(by_day[5].tier4_labels), 1)
    ashtami = by_day[29]
    self.assertEqual(
        [icon.tamil_label for icon in ashtami.observance_rows],
        ["அஷ்டமி"],
    )
    self.assertIsNone(ashtami.tithi)
    self.assertEqual(ashtami.nakshatra, "சுவாதி")
    amavasai = by_day[7]
    self.assertEqual(
        [icon.tamil_label for icon in amavasai.observance_rows],
        ["அமாவாசை"],
    )
    self.assertIsNone(amavasai.tithi)
    plain = by_day[2]
    self.assertEqual(plain.layout, "plain")
    self.assertFalse(plain.festivals)
    self.assertTrue(plain.show_panchangam)
    html = build_monthly_html(model)
    self.assertIn("observance-row", html)
    self.assertIn("cell-meta", html)
    self.assertIn("panchangam-strip", html)
    self.assertIn("சர்வ ஏகாதசி", html)
    self.assertIn("விசாகம்", html)
    february = build_month_model(2027, 2, root=ROOT)
    self.assertFalse(february.dense)
    feb_tier4 = next(cell for cell in february.cells if cell.tier4_labels)
    self.assertEqual(len(feb_tier4.tier4_labels), 1)


def may_day_and_empty_icons_cells(self):
    may = build_month_model(2027, 5, root=ROOT)
    may_day = next(cell for cell in may.cells if cell.day == 1)
    self.assertTrue(may_day.english_vermilion)
    self.assertTrue(
        may_day.is_govt_holiday
        or any(icon.id == "govt_holiday_emblem" for icon in may_day.mini_icons)
        or may_day.festivals
    )
    empty_day = next(
        cell
        for cell in build_month_model(2027, 2, root=ROOT).cells
        if not cell.empty
        and not json.loads((DATA_2027 / f"{cell.iso}.json").read_text(encoding="utf-8")).get("icons")
    )
    self.assertEqual(empty_day.layout, "plain")
    self.assertFalse(empty_day.mini_icons)
    self.assertFalse(empty_day.festivals)
    self.assertIsNotNone(empty_day.tamil_day)
    self.assertTrue(empty_day.show_panchangam)
    self.assertTrue(empty_day.tithi or empty_day.nakshatra)


def christmas_vermilion_from_tier3(self):
    model = build_month_model(2027, 12, root=ROOT)
    cell = next(cell for cell in model.cells if cell.day == 25)
    self.assertTrue(cell.english_vermilion)
    self.assertEqual(cell.layout, "single_festival")


def festival_digest_january(self):
    model = build_month_model(2027, 1, root=ROOT)
    labels = {(line.day, line.label) for line in model.festivals}
    self.assertIn((15, "தைப்பொங்கல்"), labels)
    self.assertIn((16, "மாட்டுப் பொங்கல்"), labels)
    self.assertIn((16, "திருவள்ளுவர் தினம்"), labels)
    self.assertTrue(any(line.is_govt for line in model.festivals if line.day == 15))
    html = build_monthly_html(model)
    self.assertIn("பண்டிகைகள் &amp; அரசு விடுமுறைகள்", html)
    self.assertIn("govt-pill", html)


def february_festivals_without_invented_govt(self):
    model = build_month_model(2027, 2, root=ROOT)
    self.assertFalse(any(line.is_govt for line in model.festivals))
    for line in model.festivals:
        doc = json.loads((DATA_2027 / f"2027-02-{line.day:02d}.json").read_text(encoding="utf-8"))
        labels = {
            str(item.get("tamil_label"))
            for item in doc.get("icons") or []
            if isinstance(item, dict) and item.get("render_tier") == "tier_3_festival"
        }
        self.assertIn(line.label, labels)


def viratham_and_legend_omit_unused(self):
    model = build_month_model(2027, 1, root=ROOT)
    groups = {group.label: group.days for group in model.viratham}
    self.assertIn("அமாவாசை", groups)
    self.assertEqual(groups["அமாவாசை"], (7,))
    self.assertIn("சுப முகூர்த்தம்", groups)
    legend_ids = {icon.id for icon in model.legend}
    self.assertIn("amavasai_disc", legend_ids)
    june = build_month_model(2027, 6, root=ROOT)
    used_ids: set[str] = set()
    for day in range(1, calendar.monthrange(2027, 6)[1] + 1):
        doc = json.loads((DATA_2027 / f"2027-06-{day:02d}.json").read_text(encoding="utf-8"))
        for item in doc.get("icons") or []:
            if isinstance(item, dict) and item.get("id"):
                used_ids.add(str(item["id"]))
    for icon in june.legend:
        self.assertIn(icon.id, used_ids)
    if "navami_triangle" not in used_ids:
        self.assertNotIn("navami_triangle", {icon.id for icon in june.legend})
    html = build_monthly_html(model)
    self.assertIn("விரத &amp; சுப நாட்கள்", html)
    self.assertIn("குறியீடுகள்", html)


def monthly_html_uses_token_custom_properties(self):
    model = build_month_model(2027, 10, root=ROOT)
    html = build_monthly_html(model)
    self.assertIn("--space-monthlySheetWidth", html)
    self.assertIn("--color-marigold", html)
    self.assertNotRegex(html, r"style=\"[^\"]*#(?:[0-9a-fA-F]{3,8})")
    self.assertIn('data-week-rows="6"', html)
    self.assertIn("is-dense", html)
    self.assertNotIn("ellipsis", html.lower())
    css = (ROOT / "naalmani" / "monthly.css").read_text(encoding="utf-8")
    self.assertNotRegex(css, r"(?<![\w-])\d+(?:\.\d+)?px")
    self.assertNotIn("text-overflow", css)
    self.assertNotIn("ellipsis", css.lower())
    self.assertIn("overflow: visible", css)
    self.assertIn("minmax(0, 1fr)", css)
    self.assertIn("--cell-art-min", css)
    self.assertIn("--space-monthlyFestivalArtDense", css)
    self.assertIn("--space-monthlyFrameLine", css)
    self.assertIn(".footer-panel", css)
    self.assertIn("--color-templeGreen", css)
    self.assertIn("--color-onPrimary", css)
    self.assertIn("weekday-en", html)
    self.assertIn("footer-panel", html)
    self.assertIn("month-badge", html)
    self.assertIn("cell-meta", html)
    for month in (1, 5, 10, 12):
        text = build_monthly_html(build_month_model(2027, month, root=ROOT))
        self.assertNotIn("text-overflow", text)
        self.assertNotIn("ellipsis", text.lower())


def festival_labels_keep_bottom_clearance(self):
    try:
        import playwright  # noqa: F401
    except ImportError:
        self.skipTest("Playwright required for festival-label clearance QA")
    from naalmani.monthly import festival_label_clearance_violations

    clearance = float(load_tokens()["spacing"]["monthlyLabelClearance"])
    findings = festival_label_clearance_violations(
        root=ROOT,
        clearance_px=clearance,
    )
    self.assertEqual(findings, [], findings)


def site_js_supports_monthly_deep_links(self):
    script = site_js()
    self.assertIn("#monthly/", script)
    self.assertIn('params.get("view") === "monthly"', script)
    self.assertIn("data-view-btn", script)
    page = month_html(
        "2027-10",
        daily_width=1446,
        daily_height=748,
        monthly_width=1800,
        monthly_height=1272,
    )
    self.assertIn('data-view="monthly"', page)
    self.assertIn("/monthly/2027-10.webp", page)
    self.assertIn("Monthly", page)
    self.assertIn("Daily", page)
    self.assertIn('data-i18n="view.monthly"', page)


@unittest.skipUnless(_has_chrome_and_fonts(), "Chrome and Noto fonts required")
def monthly_png_and_webp_outputs(self):
    from naalmani.monthly_render import render_month

    with tempfile.TemporaryDirectory() as tmp:
        png_dir = Path(tmp) / "png"
        webp_dir = Path(tmp) / "webp"
        png_path, webp_path = render_month(
            2027,
            1,
            root=ROOT,
            png_dir=png_dir,
            webp_dir=webp_dir,
            scale=1,
        )
        self.assertTrue(png_path.is_file())
        self.assertTrue(webp_path.is_file())
        self.assertGreater(png_path.stat().st_size, 1000)
        from PIL import Image

        with Image.open(png_path) as image:
            self.assertEqual(image.size, (1800, 1272))
        with Image.open(webp_path) as image:
            self.assertEqual(image.size, (1800, 1272))
        second_png, second_webp = render_month(
            2027,
            1,
            root=ROOT,
            png_dir=png_dir,
            webp_dir=webp_dir,
            scale=1,
        )
        self.assertEqual(png_path.read_bytes(), second_png.read_bytes())
        self.assertEqual(webp_path.read_bytes(), second_webp.read_bytes())


def no_hardcoded_festival_tables_in_monthly_sources(self):
    sources = [
        ROOT / "naalmani" / "monthly.py",
        ROOT / "naalmani" / "monthly_render.py",
        ROOT / "naalmani" / "monthly.css",
        ROOT / "naalmani" / "templates" / "monthly.html",
    ]
    banned = ("தைப்பொங்கல்", "மாட்டுப் பொங்கல்", "தீபாவளி", "நவராத்திரி")
    for path in sources:
        text = path.read_text(encoding="utf-8")
        for needle in banned:
            self.assertNotIn(needle, text, path.name)


def apr09_karthigai_written_once(self):
    from naalmani.monthly import _cell_html, _normalize_label

    model = build_month_model(2027, 4, root=ROOT)
    cell = next(item for item in model.cells if item.day == 9)
    self.assertEqual(cell.layout, "plain")
    labels = [icon.tamil_label for icon in cell.observance_rows] + list(cell.tier4_labels)
    self.assertEqual(labels.count("கார்த்திகை விரதம்"), 1)
    self.assertEqual(len(labels), 1)
    self.assertEqual(_cell_html(cell).count("கார்த்திகை விரதம்"), 1)
    self.assertEqual(_normalize_label("கார்த்திகை  விரதம்"), "கார்த்திகை விரதம்")


def no_duplicate_text_in_any_cell(self):
    from collections import Counter

    from naalmani.monthly import _normalize_label

    for month in range(1, 13):
        model = build_month_model(2027, month, root=ROOT)
        for cell in model.cells:
            if cell.empty:
                continue
            texts = [festival.tamil_label for festival in cell.festivals]
            if cell.show_observance_writing:
                texts.extend(icon.tamil_label for icon in cell.observance_rows)
                texts.extend(cell.tier4_labels)
            if cell.show_panchangam:
                if cell.tithi:
                    texts.append(cell.tithi)
                if cell.nakshatra:
                    texts.append(cell.nakshatra)
            keys = [_normalize_label(text) for text in texts if text]
            counts = Counter(keys)
            dups = {key: count for key, count in counts.items() if key and count > 1}
            self.assertEqual(dups, {}, f"{cell.iso}: {dups}")


publish(Monthly2027Tests, "REQ-MONTH-001", all_twelve_months_derive_from_day_json)
publish(Monthly2027Tests, "REQ-MONTH-001", identical_models_are_deterministic)
publish(Monthly2027Tests, "REQ-MONTH-001", no_hardcoded_festival_tables_in_monthly_sources)
publish(Monthly2027Tests, "REQ-MONTH-002", raster_tokens_locked_to_1800x1272)
publish(Monthly2027Tests, "REQ-MONTH-003", january_header_spans)
publish(Monthly2027Tests, "REQ-MONTH-003", april_dual_tamil_years)
publish(Monthly2027Tests, "REQ-MONTH-004", week_rows_match_2027_table)
publish(Monthly2027Tests, "REQ-MONTH-005", january_cell_layouts)
publish(Monthly2027Tests, "REQ-MONTH-005", may_day_and_empty_icons_cells)
publish(Monthly2027Tests, "REQ-MONTH-005", christmas_vermilion_from_tier3)
publish(Monthly2027Tests, "REQ-MONTH-005", apr09_karthigai_written_once)
publish(Monthly2027Tests, "REQ-MONTH-005", no_duplicate_text_in_any_cell)
publish(Monthly2027Tests, "REQ-MONTH-006", festival_digest_january)
publish(Monthly2027Tests, "REQ-MONTH-006", february_festivals_without_invented_govt)
publish(Monthly2027Tests, "REQ-MONTH-007", viratham_and_legend_omit_unused)
publish(Monthly2027Tests, "REQ-MONTH-008", monthly_png_and_webp_outputs)
publish(Monthly2027Tests, "REQ-MONTH-009", site_js_supports_monthly_deep_links)
publish(Monthly2027Tests, "REQ-MONTH-010", monthly_html_uses_token_custom_properties)
publish(Monthly2027Tests, "REQ-MONTH-010", festival_labels_keep_bottom_clearance)
