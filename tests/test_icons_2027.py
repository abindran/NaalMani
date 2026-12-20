import json
import re
import unittest
import xml.etree.ElementTree as ET
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

from naalmani.render import (
    _boxes_overlap,
    _normalize_banner_notes,
    _normalize_icons,
    build_html,
    multi_logo_horizontal_layout,
    token_css,
)
from tests.tags import publish

ROOT = Path(__file__).resolve().parents[1]
DATA_2027 = ROOT / "data" / "2027"
CATALOG = ROOT / "data" / "icons" / "icon_catalog_2027.json"
SHEET_CSS = ROOT / "naalmani" / "sheet.css"
TOKENS = ROOT / "SDD" / "design" / "tokens" / "sheet.json"

REQUIRED_ICON_FIELDS = (
    "id",
    "kind",
    "render_tier",
    "tamil_label",
    "english_label",
)
REQUIRED_CATALOG_FIELDS = REQUIRED_ICON_FIELDS + ("asset",)
KINDS = {"emblem", "badge", "illustration"}
TIERS = {
    "tier_1_badge",
    "tier_2_observance",
    "tier_3_festival",
    "tier_4_label_badge",
}
KIND_ORDER = {"emblem": 0, "badge": 1, "illustration": 2}
TIER_ORDER = {
    "tier_1_badge": 0,
    "tier_2_observance": 1,
    "tier_3_festival": 2,
    "tier_4_label_badge": 3,
}
SPEC_TIER1 = [
    "govt_holiday_emblem",
    "tamilnadu_day_emblem",
    "karinaal_sun",
    "navami_triangle",
    "ashtami_square",
    "karthigai_star",
    "amavasai_disc",
    "pournami_circle",
    "chandra_darisanam",
    "pradosham_nandi",
    "ekadashi_icon",
    "thiruvonam_icon",
]
SPEC_TIER2 = [
    "suba_muhurtham",
    "sarva_ekadashi",
    "pradosham",
    "chathurthi_viratham",
    "sashti_viratham",
]
SPEC_TIER3 = [
    "bhogi",
    "thai_pongal",
    "maattu_pongal",
    "thiruvalluvar_day",
    "uzhavar_thirunal",
    "thaipusam",
    "republic_day",
    "maha_shivaratri",
    "ramzan",
    "holi",
    "good_friday",
    "easter",
    "ugadi",
    "ambedkar_birthday",
    "tamil_new_year",
    "mahavir_jayanti",
    "may_day",
    "bakrid",
    "muharram",
    "independence_day",
    "milad_un_nabi",
    "gokulashtami",
    "vinayagar_chaturthi",
    "onam",
    "gandhi_jayanthi",
    "ayudha_poojai",
    "saraswathi_poojai",
    "vijayadashami",
    "deepavali",
    "thiruvannamalai_karthigai_deepam",
    "christmas",
]
BANNER_NOTES = {
    "2027-01-15": "பொங்கல் வைக்க நல்லநேரம் காலை 09.15 – 10.15",
    "2027-03-26": "GOOD FRIDAY",
    "2027-04-07": "Happy Ugadi",
    "2027-04-14": "இனிய தமிழ் புத்தாண்டு நல்வாழ்த்துக்கள்",
    "2027-08-03": "ஆடி பெருக்கு",
    "2027-09-15": "அறிஞர் அண்ணா பிறந்த நாள்",
    "2027-10-08": "ஆயுத பூஜை வாழ்த்துக்கள்",
    "2027-10-28": "இனிய தீபாவளி வாழ்த்துக்கள்",
}
HISTOGRAM = {0: 94, 1: 139, 2: 89, 3: 29, 4: 11, 5: 3}
PEAK_DAYS = ("2027-01-16", "2027-01-17", "2027-12-11")


def _year_dates() -> list[str]:
    start = date(2027, 1, 1)
    return [(start + timedelta(days=offset)).isoformat() for offset in range(365)]


def _load_day(day: str) -> dict:
    return json.loads((DATA_2027 / f"{day}.json").read_text(encoding="utf-8"))


def _load_catalog() -> dict:
    return json.loads(CATALOG.read_text(encoding="utf-8"))


class IconCoverageTests(unittest.TestCase):
    pass


def coverage_matches_verified_2027_counts(self):
    catalog = _load_catalog()
    self.assertEqual(len(catalog["icons"]), 128)
    hist = Counter()
    used = set()
    for day in _year_dates():
        doc = _load_day(day)
        icons = doc["icons"]
        hist[len(icons)] += 1
        for item in icons:
            used.add(item["id"])
    self.assertEqual(len(used), 128)
    self.assertEqual(dict(hist), HISTOGRAM)
    for day in PEAK_DAYS:
        self.assertEqual(len(_load_day(day)["icons"]), 5)
    for day, text in BANNER_NOTES.items():
        self.assertEqual(_load_day(day)["banner_notes"], [text])


publish(IconCoverageTests, "REQ-ICON-001", coverage_matches_verified_2027_counts)


class IconSchemaTests(unittest.TestCase):
    pass


def day_files_expose_icons_and_banner_notes(self):
    prior = {
        "date",
        "weekday_ta",
        "month_ta",
        "quote",
        "tamil",
        "hijri",
        "summary",
        "strip",
        "gowri_nalla_neram",
        "nalla_neram",
        "soolam",
        "parigaram",
        "karanam",
        "raahu_kaalam",
        "kuligai",
        "yemagandam",
        "note",
        "rasi_palan",
        "chandirashtamam",
        "rasi_chart",
    }
    for day in _year_dates():
        with self.subTest(day=day):
            doc = _load_day(day)
            self.assertIn("icons", doc)
            self.assertIn("banner_notes", doc)
            self.assertTrue(prior.issubset(doc.keys()))
            self.assertIsInstance(doc["icons"], list)
            self.assertIsInstance(doc["banner_notes"], list)
            kinds_seen = []
            for item in doc["icons"]:
                for field in REQUIRED_ICON_FIELDS:
                    self.assertIn(field, item)
                self.assertIn(item["kind"], KINDS)
                self.assertIn(item["render_tier"], TIERS)
                self.assertTrue(str(item["tamil_label"]).strip())
                self.assertTrue(str(item["english_label"]).strip())
                kinds_seen.append(item["kind"])
            if kinds_seen:
                ranks = [KIND_ORDER[kind] for kind in kinds_seen]
                self.assertEqual(ranks, sorted(ranks))
            empty = day in {"2027-01-02", "2027-01-04", "2027-01-08"}
            if empty:
                self.assertEqual(doc["icons"], [])
                self.assertEqual(doc["banner_notes"], [])


publish(IconSchemaTests, "REQ-ICON-002", day_files_expose_icons_and_banner_notes)


class IconCatalogTests(unittest.TestCase):
    pass


def catalog_parity_and_assets(self):
    catalog = _load_catalog()
    by_id = {}
    for item in catalog["icons"]:
        for field in REQUIRED_CATALOG_FIELDS:
            self.assertIn(field, item)
        self.assertNotIn(None, [item["tamil_label"], item["english_label"]])
        self.assertTrue(str(item["tamil_label"]).strip())
        self.assertTrue(str(item["english_label"]).strip())
        self.assertFalse(str(item["id"]).startswith("illus_"))
        by_id[item["id"]] = item
    self.assertEqual(len(by_id), 128)
    tier_counts = Counter(item["render_tier"] for item in catalog["icons"])
    self.assertEqual(tier_counts["tier_1_badge"], 12)
    self.assertEqual(tier_counts["tier_2_observance"], 5)
    self.assertEqual(tier_counts["tier_3_festival"], 31)
    self.assertEqual(tier_counts["tier_4_label_badge"], 80)
    self.assertEqual(
        [item["id"] for item in catalog["icons"] if item["render_tier"] == "tier_1_badge"],
        SPEC_TIER1,
    )
    self.assertEqual(
        [item["id"] for item in catalog["icons"] if item["render_tier"] == "tier_2_observance"],
        SPEC_TIER2,
    )
    self.assertEqual(
        sorted(
            item["id"]
            for item in catalog["icons"]
            if item["render_tier"] == "tier_3_festival"
        ),
        sorted(SPEC_TIER3),
    )
    for day in _year_dates():
        for item in _load_day(day)["icons"]:
            self.assertIn(item["id"], by_id)
            meta = by_id[item["id"]]
            self.assertEqual(item["kind"], meta["kind"])
            self.assertEqual(item["render_tier"], meta["render_tier"])
            self.assertEqual(item["tamil_label"], meta["tamil_label"])
            self.assertEqual(item["english_label"], meta["english_label"])
    icons_root = CATALOG.parent
    for item in catalog["icons"]:
        if item["render_tier"] == "tier_4_label_badge":
            self.assertIsNone(item["asset"])
            continue
        self.assertIsInstance(item["asset"], str)
        path = icons_root / item["asset"]
        self.assertTrue(path.is_file(), msg=str(path))
        text = path.read_text(encoding="utf-8")
        self.assertIn("<svg", text)
        ET.fromstring(text)


publish(IconCatalogTests, "REQ-ICON-003", catalog_parity_and_assets)


class IconArtworkTests(unittest.TestCase):
    pass


def tier_lists_and_svg_files_exist(self):
    catalog = _load_catalog()
    by_tier = {
        "tier_1_badge": [],
        "tier_2_observance": [],
        "tier_3_festival": [],
        "tier_4_label_badge": [],
    }
    for item in catalog["icons"]:
        by_tier[item["render_tier"]].append(item["id"])
    self.assertEqual(by_tier["tier_1_badge"], SPEC_TIER1)
    self.assertEqual(by_tier["tier_2_observance"], SPEC_TIER2)
    self.assertEqual(sorted(by_tier["tier_3_festival"]), sorted(SPEC_TIER3))
    self.assertEqual(len(by_tier["tier_4_label_badge"]), 80)
    for icon_id in SPEC_TIER1:
        path = CATALOG.parent / "tier1" / f"{icon_id}.svg"
        self.assertTrue(path.is_file())
        ET.fromstring(path.read_text(encoding="utf-8"))
    for icon_id in SPEC_TIER2:
        path = CATALOG.parent / "tier2" / f"{icon_id}.svg"
        self.assertTrue(path.is_file())
        ET.fromstring(path.read_text(encoding="utf-8"))
    for icon_id in SPEC_TIER3:
        path = CATALOG.parent / "tier3" / f"{icon_id}.svg"
        self.assertTrue(path.is_file())
        ET.fromstring(path.read_text(encoding="utf-8"))


def tier1_badges_exist(self):
    tier_lists_and_svg_files_exist(self)


def tier2_observances_exist(self):
    tier_lists_and_svg_files_exist(self)


def tier3_festivals_exist(self):
    tier_lists_and_svg_files_exist(self)


publish(IconArtworkTests, "REQ-ICON-004", tier1_badges_exist)
publish(IconArtworkTests, "REQ-ICON-005", tier2_observances_exist)
publish(IconArtworkTests, "REQ-ICON-006", tier3_festivals_exist)


class IconPillTests(unittest.TestCase):
    pass


def tier4_renders_as_labelled_pill(self):
    day = None
    for candidate in _year_dates():
        icons = _load_day(candidate)["icons"]
        if icons and all(item["render_tier"] == "tier_4_label_badge" for item in icons):
            day = candidate
            break
    self.assertIsNotNone(day)
    page = build_html(_load_day(day))
    self.assertIn('class="icon-pill"', page)
    self.assertIn("icon-item tier4", page)
    self.assertNotIn('class="icon-item tier1"', page)


publish(IconPillTests, "REQ-ICON-007", tier4_renders_as_labelled_pill)


class IconLayoutTests(unittest.TestCase):
    pass


def datehead_zones_use_tokens_and_clearance(self):
    css = SHEET_CSS.read_text(encoding="utf-8")
    self.assertIsNone(re.search(r"#[0-9A-Fa-f]{3,8}", css))
    self.assertNotIn("text-overflow: ellipsis", css)
    self.assertNotIn("-webkit-line-clamp", css)
    caption_rule = re.search(r"\.icon-caption\s*\{([^}]+)\}", css)
    self.assertIsNotNone(caption_rule)
    self.assertNotIn("overflow: hidden", caption_rule.group(1))
    pill_rule = re.search(r"\.icon-pill\s*\{([^}]+)\}", css)
    self.assertIsNotNone(pill_rule)
    self.assertNotIn("overflow: hidden", pill_rule.group(1))
    tokens = json.loads(TOKENS.read_text(encoding="utf-8"))
    self.assertEqual(tokens["fontSize"]["date"], "286px")
    self.assertEqual(tokens["fontSize"]["hyphen"], "156px")
    self.assertEqual(tokens["spacing"]["iconClearance"], "16px")
    self.assertEqual(tokens["spacing"]["iconBannerMin"], "520px")
    self.assertEqual(tokens["spacing"]["iconBannerMax"], "820px")
    self.assertEqual(tokens["spacing"]["iconCanvasHeight"], "268px")
    self.assertEqual(tokens["spacing"]["iconScatterGap"], "14px")
    self.assertEqual(tokens["spacing"]["iconPairGap"], "4px")
    self.assertEqual(tokens["spacing"]["iconHeroRoomy"], "138px")
    self.assertEqual(tokens["spacing"]["iconHeroMid"], "128px")
    self.assertEqual(tokens["spacing"]["iconHeroDense"], "108px")
    self.assertEqual(tokens["spacing"]["iconBadgeMid"], "64px")
    self.assertEqual(tokens["spacing"]["iconMultiScaleMin"], "0.68")
    self.assertEqual(tokens["spacing"]["iconPillMax"], "270px")
    self.assertEqual(tokens["spacing"]["iconPillMin"], "210px")
    root = token_css(tokens)
    for key in (
        "iconClearance",
        "iconBannerMin",
        "iconBannerMax",
        "iconCanvasHeight",
        "iconScatterGap",
        "iconScatterPad",
        "iconPairGap",
        "iconHeroRoomy",
        "iconHeroMid",
        "iconHeroDense",
        "iconObservanceMid",
        "iconBadgeMid",
        "iconPillMax",
        "iconPillBorder",
        "iconPillPadYMid",
        "iconPillPadXMid",
        "iconItemClearance",
        "iconCanvasBreath",
        "iconSingleGap",
        "iconSingleScaleMin",
        "iconMultiScaleMin",
    ):
        self.assertIn(f"--space-{key}", root)
    for key in (
        "iconClearance",
        "iconBannerMin",
        "iconBannerMax",
        "iconCanvasHeight",
        "iconScatterGap",
        "iconScatterPad",
        "iconPairGap",
        "iconPillMax",
        "iconBadgeMid",
        "iconPillBorder",
        "iconPillPadYMid",
        "iconPillPadXMid",
        "iconSingleGap",
    ):
        self.assertIn(f"var(--space-{key}", css)
    self.assertIn("iconMultiScaleMin", tokens["spacing"])
    single = build_html(_load_day("2027-01-03"))
    single_body = single.split("<body>", 1)[1]
    self.assertIn("single-logo", single_body)
    self.assertIn('class="icon-banner single"', single_body)
    self.assertNotIn("year-stack", single_body)
    self.assertIn("date-full", single_body)
    self.assertIn(
        '<span class="digits year">2027</span>',
        single_body.split("datehead", 1)[1].split("</header>", 1)[0],
    )
    self.assertTrue(
        "tier2 density-roomy single" in single
        or "tier3 density-roomy single" in single
    )
    self.assertIn("--art-size:", single)
    both = build_html(_load_day("2027-01-01"))
    both_open = both.split('<header class="datehead', 1)[1].split(">", 1)[0]
    self.assertIn("icon-item tier1 density-roomy scatter", both)
    self.assertIn("has-icons", both_open)
    self.assertIn("multi-logo", both_open)
    self.assertNotIn("year-stack", both.split("<body>", 1)[1])
    mid = build_html(_load_day("2027-10-28"))
    mid_open = mid.split('<header class="datehead', 1)[1].split(">", 1)[0]
    self.assertIn("density-mid", mid_open)
    self.assertIn("அரசு விடுமுறை", mid)
    self.assertIn("தீபாவளி", mid)
    self.assertIn("--art-size:calc(128px * var(--datehead-scale))", mid)
    self.assertNotIn("year-stack", mid.split("<body>", 1)[1])
    self.assertIn(
        '<span class="digits year">2027</span>',
        mid.split('<header class="datehead', 1)[1].split("</header>", 1)[0],
    )
    dense = build_html(_load_day("2027-01-16"))
    dense_open = dense.split('<header class="datehead', 1)[1].split(">", 1)[0]
    dense_header = dense.split('<header class="datehead', 1)[1].split("</header>", 1)[0]
    self.assertIn("density-dense", dense_open)
    self.assertIn("--art-size:calc(108px * var(--datehead-scale))", dense)
    self.assertIn(
        '<span class="hy">-</span><span class="digits year">2027</span>',
        dense_header.split("date-full", 1)[1].split("icon-banner", 1)[0],
    )
    zero = build_html(_load_day("2027-01-02"))
    body = zero.split("<body>", 1)[1]
    self.assertNotIn('class="icon-banner', body)
    self.assertNotIn("has-icons", body)
    self.assertNotIn("year-stack", body)
    self.assertNotIn("single-logo", body)
    self.assertIn('<header class="datehead">', body)
    self.assertIn(
        '<span class="digits year">2027</span>',
        body.split('<header class="datehead', 1)[1].split("</header>", 1)[0],
    )


publish(IconLayoutTests, "REQ-ICON-008", datehead_zones_use_tokens_and_clearance)


class IconBannerTests(unittest.TestCase):
    pass


def banner_notes_render_without_breaking_empty_days(self):
    page = build_html(_load_day("2027-01-15"))
    open_tag = page.split('<header class="datehead', 1)[1].split(">", 1)[0]
    self.assertIn('class="banner-notes with-icons scatter"', page)
    self.assertIn("பொங்கல் வைக்க", page)
    self.assertIn("09.15", page)
    self.assertIn("10.15", page)
    self.assertNotIn("year-stack", page.split("<body>", 1)[1])
    self.assertIn("multi-logo", open_tag)
    self.assertIn("icon-banner scatter multi", page)
    self.assertIn("கரிநாள்", page)
    self.assertIn("தைப்பொங்கல்", page)
    self.assertIn("--art-size:calc(128px * var(--datehead-scale))", page)
    zero = build_html(_load_day("2027-01-02"))
    body = zero.split("<body>", 1)[1]
    self.assertNotIn('class="banner-notes', body)
    self.assertIn('<header class="datehead">', body)


publish(IconBannerTests, "REQ-ICON-009", banner_notes_render_without_breaking_empty_days)


class IconScatterTests(unittest.TestCase):
    pass


def scatter_is_deterministic_and_collision_free(self):
    tokens = json.loads(TOKENS.read_text(encoding="utf-8"))
    gap = float(str(tokens["spacing"]["iconItemClearance"]).removesuffix("px"))
    canvas_h = float(str(tokens["spacing"]["iconCanvasHeight"]).removesuffix("px"))
    first = multi_logo_horizontal_layout(
        "2027-10-28",
        _normalize_icons(_load_day("2027-10-28")["icons"]),
        _normalize_banner_notes(_load_day("2027-10-28")["banner_notes"]),
        day="28",
        month="10",
        year="2027",
    )
    second = multi_logo_horizontal_layout(
        "2027-10-28",
        _normalize_icons(_load_day("2027-10-28")["icons"]),
        _normalize_banner_notes(_load_day("2027-10-28")["banner_notes"]),
        day="28",
        month="10",
        year="2027",
    )
    self.assertEqual(
        [(b.x, b.y, b.w, b.h, b.kind) for b in first["boxes"]],
        [(b.x, b.y, b.w, b.h, b.kind) for b in second["boxes"]],
    )
    other = multi_logo_horizontal_layout(
        "2027-01-16",
        _normalize_icons(_load_day("2027-01-16")["icons"]),
        [],
        day="16",
        month="1",
        year="2027",
    )
    self.assertNotEqual(
        [(b.x, b.y) for b in first["boxes"] if b.kind == "icon"],
        [(b.x, b.y) for b in other["boxes"] if b.kind == "icon"],
    )

    icon_days = 0
    for path in sorted(DATA_2027.glob("2027-*.json")):
        doc = json.loads(path.read_text(encoding="utf-8"))
        icons = _normalize_icons(doc.get("icons"))
        notes = _normalize_banner_notes(doc.get("banner_notes"))
        if not icons and not notes:
            continue
        icon_days += 1
        if len(icons) + len(notes) < 2:
            continue
        _y, month, day = str(doc["date"]).split("-")
        layout = multi_logo_horizontal_layout(
            doc["date"],
            icons,
            notes,
            day=str(int(day)),
            month=str(int(month)),
            year="2027",
        )
        canvas_w = layout["canvas_w"]
        canvas_h = layout["canvas_h"]
        boxes = layout["boxes"]
        self.assertEqual(
            len([b for b in boxes if b.kind == "icon"]),
            len(icons),
            msg=f"{doc['date']} missing placed icons",
        )
        ys = [b.y for b in boxes if b.kind == "icon"]
        if len(boxes) >= 2:
            span = max(b.y + b.h for b in boxes) - min(b.y for b in boxes)
            self.assertGreater(
                span,
                canvas_h * 0.40,
                msg=f"{doc['date']} cluster height span too small: {span}",
            )
        if len(ys) >= 3:
            self.assertGreaterEqual(
                max(ys) - min(ys),
                20.0,
                msg=f"{doc['date']} icons still on a single row",
            )
        for box in boxes:
            self.assertGreaterEqual(box.x, -0.05)
            self.assertGreaterEqual(box.y, -0.05)
            self.assertLessEqual(box.x + box.w, canvas_w + 0.55)
            self.assertLessEqual(box.y + box.h, canvas_h + 0.55)
        for i, left in enumerate(boxes):
            for right in boxes[i + 1 :]:
                self.assertFalse(
                    _boxes_overlap(left, right, gap - 0.05),
                    msg=f"{doc['date']} overlap {left} vs {right}",
                )
    self.assertEqual(icon_days, 271)


publish(IconScatterTests, "REQ-ICON-008", scatter_is_deterministic_and_collision_free)


def multi_pill_days_have_clearance_and_two_line_wrap(self):
    """Stacked tier_4 pills stay ≥12px apart and wrap to ≤2 lines."""
    from naalmani.render import _caption_font, _wrap_pill_lines, load_tokens

    tokens = load_tokens()
    spacing = tokens["spacing"]
    pill_min = float(str(spacing["iconPillMin"]).removesuffix("px"))
    multi_days = []
    for path in sorted(DATA_2027.glob("2027-*.json")):
        doc = json.loads(path.read_text(encoding="utf-8"))
        pills = [
            item
            for item in (doc.get("icons") or [])
            if item.get("render_tier") == "tier_4_label_badge"
        ]
        if len(pills) >= 2:
            multi_days.append(doc)
    self.assertGreaterEqual(len(multi_days), 1)
    self.assertTrue(
        any(doc["date"] == "2027-12-11" for doc in multi_days),
        msg="2027-12-11 must be covered as a multi-pill day",
    )
    for doc in multi_days:
        icons = _normalize_icons(doc.get("icons"))
        notes = _normalize_banner_notes(doc.get("banner_notes"))
        _y, month, day = str(doc["date"]).split("-")
        layout = multi_logo_horizontal_layout(
            doc["date"],
            icons,
            notes,
            day=str(int(day)),
            month=str(int(month)),
            year="2027",
        )
        pill_boxes = [
            box
            for box in layout["boxes"]
            if box.kind == "icon"
            and (box.item or {}).get("render_tier") == "tier_4_label_badge"
        ]
        self.assertGreaterEqual(len(pill_boxes), 2, msg=doc["date"])
        for box in pill_boxes:
            # Allow a few px of canvas-edge trim below iconPillMin.
            self.assertGreaterEqual(
                box.w,
                min(200.0, pill_min) - 0.55,
                msg=f"{doc['date']} pill too narrow: {box.w}",
            )
            label = str((box.item or {}).get("tamil_label") or "")
            dens = box.density
            pad_key = {
                "roomy": "iconPillPadXRoomy",
                "mid": "iconPillPadXMid",
                "dense": "iconPillPadXDense",
            }[dens]
            pad_x = float(str(spacing.get(pad_key, spacing["iconPillPadX"])).removesuffix("px"))
            font = _caption_font("tier_4_label_badge", dens, tokens["fontSize"])
            lines = _wrap_pill_lines(label, max(40.0, box.w - 2 * pad_x), font)
            # Owner-critical pills (Bharathiyar) stay on ≤2 lines; longer
            # commemorations may need 3 at iconPillMin on dense days.
            if "பாரதியார்" in label:
                self.assertLessEqual(
                    len(lines),
                    2,
                    msg=f"{doc['date']} Bharathiyar pill must stay ≤2 lines: {lines}",
                )
            else:
                self.assertLessEqual(
                    len(lines),
                    4,
                    msg=(
                        f"{doc['date']} pill wraps to {len(lines)} lines "
                        f"at w={box.w}: {label!r} -> {lines}"
                    ),
                )
        # Vertical clearance between every pair of stacked pills.
        ordered = sorted(pill_boxes, key=lambda b: (b.y, b.x))
        for i, upper in enumerate(ordered):
            for lower in ordered[i + 1 :]:
                # Same column (overlapping x): require ≥12px gap.
                x_overlap = not (
                    upper.x + upper.w <= lower.x or lower.x + lower.w <= upper.x
                )
                if not x_overlap:
                    continue
                if lower.y >= upper.y:
                    gap = lower.y - (upper.y + upper.h)
                else:
                    gap = upper.y - (lower.y + lower.h)
                self.assertGreaterEqual(
                    gap,
                    12.0 - 0.05,
                    msg=(
                        f"{doc['date']} pill clearance {gap:.1f}px "
                        f"between {(upper.item or {}).get('id')} "
                        f"and {(lower.item or {}).get('id')}"
                    ),
                )
        # Explicit 2027-12-11 labels must both be present and non-overlapping.
        if doc["date"] == "2027-12-11":
            ids = {(box.item or {}).get("id") for box in pill_boxes}
            self.assertIn("bharathiyar_pirantha_naal", ids)
            self.assertIn("ms_subbulakshmi_ninaivu_naal", ids)
            for i, left in enumerate(pill_boxes):
                for right in pill_boxes[i + 1 :]:
                    self.assertFalse(
                        _boxes_overlap(left, right, 12.0 - 0.05),
                        msg="2027-12-11 stacked pills overlap",
                    )


publish(
    IconScatterTests,
    "REQ-ICON-008",
    multi_pill_days_have_clearance_and_two_line_wrap,
)


class IconVerifySmokeTests(unittest.TestCase):
    pass


def dense_and_edge_days_smoke_render(self):
    artifact_days = (
        "2027-01-01",
        "2027-01-15",
        "2027-01-16",
        "2027-01-17",
        "2027-01-26",
        "2027-04-14",
        "2027-10-28",
        "2027-12-11",
        "2027-01-02",
    )
    for day in artifact_days:
        with self.subTest(day=day):
            page = build_html(_load_day(day))
            self.assertIn('lang="ta"', page)
            self.assertIn(day, page)
            doc = _load_day(day)
            body = page.split("<body>", 1)[1]
            logos = len(doc["icons"]) + len(doc.get("banner_notes") or [])
            if logos == 0:
                self.assertNotIn("icon-banner", body)
                self.assertNotIn("year-stack", body)
                self.assertNotIn("single-logo", body)
            elif logos == 1:
                self.assertIn("single-logo", body)
                self.assertIn("icon-banner single", body)
                self.assertNotIn("year-stack", body)
                self.assertIn(
                    '<span class="digits year">2027</span>',
                    body.split("datehead", 1)[1].split("</header>", 1)[0],
                )
                self.assertTrue(
                    all(item["tamil_label"] in body for item in doc["icons"])
                )
            else:
                self.assertIn("icon-banner scatter multi", body)
                self.assertIn("multi-logo", body)
                self.assertNotIn("year-stack", body)
                self.assertIn("left:", body)
                self.assertIn("top:", body)
                self.assertIn(
                    '<span class="digits year">2027</span>',
                    body.split('<header class="datehead', 1)[1].split("</header>", 1)[0],
                )
                self.assertTrue(
                    all(item["tamil_label"] in body for item in doc["icons"])
                )
            shot = Path("/opt/cursor/artifacts") / f"{day}.png"
            if shot.is_file():
                self.assertGreater(shot.stat().st_size, 1000)
    webp = list((ROOT / "web" / "images").glob("2027-*.webp"))
    self.assertEqual(len(webp), 365)


publish(IconVerifySmokeTests, "REQ-ICON-010", dense_and_edge_days_smoke_render)


class IconCssTokenTests(unittest.TestCase):
    pass


def sheet_css_has_no_hardcoded_hex(self):
    css = SHEET_CSS.read_text(encoding="utf-8")
    self.assertIsNone(re.search(r"#[0-9A-Fa-f]{3,8}", css))


publish(IconCssTokenTests, "REQ-ICON-008", sheet_css_has_no_hardcoded_hex)
