"""Derive and render printable Tamil monthly calendar sheets for 2027.

Month models and digests come only from ``data/2027/*.json`` and the
``004`` icon catalog. No per-month festival tables.
"""

from __future__ import annotations

import calendar
import html
import json
import re
import shutil
import subprocess
import tempfile
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path

from naalmani.render import (
    _FONT_FACE,
    RenderError,
    find_chrome,
    icons_root,
    load_tokens,
    resolve_fonts,
    token_css,
)

_WEEKDAYS_TA = (
    "ஞாயிறு",
    "திங்கள்",
    "செவ்வாய்",
    "புதன்",
    "வியாழன்",
    "வெள்ளி",
    "சனி",
)

_WEEKDAYS_EN = (
    "SUN",
    "MON",
    "TUE",
    "WED",
    "THU",
    "FRI",
    "SAT",
)

_ENGLISH_MONTHS = (
    "",
    "JANUARY",
    "FEBRUARY",
    "MARCH",
    "APRIL",
    "MAY",
    "JUNE",
    "JULY",
    "AUGUST",
    "SEPTEMBER",
    "OCTOBER",
    "NOVEMBER",
    "DECEMBER",
)

_MINI_ICON_IDS = frozenset(
    {
        "amavasai_disc",
        "pournami_circle",
        "pradosham_nandi",
        "pradosham",
        "ekadashi_icon",
        "sarva_ekadashi",
        "karthigai_star",
        "ashtami_square",
        "navami_triangle",
        "suba_muhurtham",
        "karinaal_sun",
        "govt_holiday_emblem",
        "chathurthi_viratham",
        "sashti_viratham",
    }
)

_VIRATHAM_GROUPS: tuple[tuple[str, frozenset[str]], ...] = (
    ("சுப முகூர்த்தம்", frozenset({"suba_muhurtham"})),
    ("அமாவாசை", frozenset({"amavasai_disc"})),
    ("பௌர்ணமி", frozenset({"pournami_circle"})),
    ("பிரதோஷம்", frozenset({"pradosham_nandi", "pradosham"})),
    ("ஏகாதசி", frozenset({"ekadashi_icon", "sarva_ekadashi"})),
    ("கார்த்திகை", frozenset({"karthigai_star"})),
    ("சஷ்டி", frozenset({"sashti_viratham"})),
    ("சதுர்த்தி", frozenset({"chathurthi_viratham"})),
    ("கரிநாள்", frozenset({"karinaal_sun"})),
)

_GOVT_IDS = frozenset({"govt_holiday_emblem", "tamilnadu_day_emblem"})
_TIER3 = "tier_3_festival"
_TIER4 = "tier_4_label_badge"
_NAKSHATRA_NAMES = (
    "மிருகசீருஷம்",
    "மிருகசீரிடம்",
    "உத்திரட்டாதி",
    "பூரட்டாதி",
    "உத்திராடம்",
    "திருவாதிரை",
    "புனர்பூசம்",
    "கார்த்திகை",
    "திருவோணம்",
    "உத்திரம்",
    "பூராடம்",
    "அவிட்டம்",
    "ஆயில்யம்",
    "சித்திரை",
    "விசாகம்",
    "அனுஷம்",
    "கேட்டை",
    "ரோகிணி",
    "அசுவதி",
    "அசுபதி",
    "ரேவதி",
    "சுவாதி",
    "ஹஸ்தம்",
    "அஸ்தம்",
    "சதயம்",
    "பரணி",
    "பூசம்",
    "மகம்",
    "பூரம்",
    "மூலம்",
)
_LEGEND_PRIORITY = (
    "govt_holiday_emblem",
    "suba_muhurtham",
    "amavasai_disc",
    "pournami_circle",
    "pradosham_nandi",
    "pradosham",
    "ekadashi_icon",
    "sarva_ekadashi",
    "karthigai_star",
    "ashtami_square",
    "navami_triangle",
    "karinaal_sun",
    "chathurthi_viratham",
    "sashti_viratham",
)

_CATALOG_CACHE: dict[str, dict] | None = None


@dataclass(frozen=True)
class MiniIcon:
    """Compact Tier 1–2 icon shown in a month cell or legend."""

    id: str
    tamil_label: str
    asset: str
    svg: str


@dataclass(frozen=True)
class FestivalMark:
    """Tier-3 festival label and optional illustration."""

    id: str
    tamil_label: str
    asset: str | None
    svg: str


@dataclass
class DayCell:
    """One populated or empty grid cell."""

    empty: bool = True
    iso: str | None = None
    day: int | None = None
    weekday: int | None = None
    english_vermilion: bool = False
    tamil_day: str | None = None
    month_badge: str | None = None
    mini_icons: list[MiniIcon] = field(default_factory=list)
    festivals: list[FestivalMark] = field(default_factory=list)
    layout: str = "plain"
    is_govt_holiday: bool = False
    show_observance_writing: bool = False
    observance_rows: list[MiniIcon] = field(default_factory=list)
    tier4_labels: list[str] = field(default_factory=list)
    tithi: str | None = None
    nakshatra: str | None = None
    show_panchangam: bool = False
    panchangam_inline: bool = False


@dataclass(frozen=True)
class FestivalDigestLine:
    """One footer festivals/holidays row."""

    day: int
    label: str
    is_govt: bool


@dataclass(frozen=True)
class VirathamGroup:
    """One viratham / auspicious-date group."""

    label: str
    days: tuple[int, ...]


@dataclass
class MonthModel:
    """Full view model for one Gregorian month sheet."""

    year: int
    month: int
    month_key: str
    month_ta: str
    english_month: str
    tamil_years: tuple[str, ...]
    tamil_months: tuple[str, ...]
    hijri_months: tuple[str, ...]
    week_rows: int
    dense: bool
    cells: list[DayCell]
    festivals: list[FestivalDigestLine]
    viratham: list[VirathamGroup]
    legend: list[MiniIcon]


def data_dir(root: Path | None = None) -> Path:
    """Return ``data/2027`` from the repo or an override root."""
    if root is not None:
        return root / "data" / "2027"
    here = Path(__file__).resolve()
    for parent in here.parents:
        candidate = parent / "data" / "2027"
        if candidate.is_dir():
            return candidate
    raise RenderError("Could not find data/2027.")


def catalog_by_id() -> dict[str, dict]:
    """Load the 2027 icon catalog keyed by id."""
    global _CATALOG_CACHE
    if _CATALOG_CACHE is not None:
        return _CATALOG_CACHE
    path = icons_root() / "icon_catalog_2027.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    _CATALOG_CACHE = {item["id"]: item for item in data.get("icons") or []}
    return _CATALOG_CACHE


def monthly_pixel_size(tokens: dict | None = None) -> tuple[int, int]:
    """Return the locked monthly sheet width and height in CSS pixels."""
    data = load_tokens() if tokens is None else tokens
    spacing = data["spacing"]
    return _px(spacing["monthlySheetWidth"]), _px(spacing["monthlySheetHeight"])


def load_month_days(year: int, month: int, *, root: Path | None = None) -> list[dict]:
    """Load day JSON documents for one Gregorian month, sorted by date."""
    folder = data_dir(root)
    days: list[dict] = []
    for day in range(1, calendar.monthrange(year, month)[1] + 1):
        iso = f"{year:04d}-{month:02d}-{day:02d}"
        path = folder / f"{iso}.json"
        if not path.is_file():
            raise RenderError(f"Missing day JSON: {path}")
        document = json.loads(path.read_text(encoding="utf-8"))
        if document.get("date") != iso:
            raise RenderError(f"{path} date field does not match file name")
        days.append(document)
    return days


def week_row_count(year: int, month: int) -> int:
    """Return Sunday-first week rows required by the civil month."""
    cal = calendar.Calendar(firstweekday=6)
    return len(cal.monthdayscalendar(year, month))


def build_month_model(year: int, month: int, *, root: Path | None = None) -> MonthModel:
    """Derive the monthly sheet model from day JSON and the icon catalog."""
    if year != 2027 or month < 1 or month > 12:
        raise RenderError(f"Monthly sheets support 2027-01..2027-12, got {year}-{month:02d}")
    days = load_month_days(year, month, root=root)
    catalog = catalog_by_id()
    week_rows = week_row_count(year, month)
    dense = week_rows >= 6

    month_ta = _first_nonempty(days, "month_ta") or ""
    tamil_years = _ordered_unique(d.get("tamil", {}).get("year") for d in days)
    tamil_months = _ordered_unique(d.get("tamil", {}).get("month") for d in days)
    hijri_months = _ordered_unique(d.get("hijri", {}).get("month") for d in days)

    by_day = {int(doc["date"].split("-")[2]): doc for doc in days}
    cal = calendar.Calendar(firstweekday=6)
    cells: list[DayCell] = []
    legend_ids: set[str] = set()

    for week in cal.monthdayscalendar(year, month):
        for weekday, day_num in enumerate(week):
            if day_num == 0:
                cells.append(DayCell(empty=True))
                continue
            doc = by_day[day_num]
            cell = _build_cell(doc, weekday=weekday, catalog=catalog, dense=dense)
            for icon in cell.mini_icons:
                legend_ids.add(icon.id)
            cells.append(cell)

    festivals = _festival_digest(days)
    viratham = _viratham_digest(days)
    legend = [_mini_icon(icon_id, catalog) for icon_id in _LEGEND_PRIORITY if icon_id in legend_ids]
    legend = [item for item in legend if item is not None]

    return MonthModel(
        year=year,
        month=month,
        month_key=f"{year:04d}-{month:02d}",
        month_ta=month_ta,
        english_month=_ENGLISH_MONTHS[month],
        tamil_years=tuple(tamil_years),
        tamil_months=tuple(tamil_months),
        hijri_months=tuple(hijri_months),
        week_rows=week_rows,
        dense=dense,
        cells=cells,
        festivals=festivals,
        viratham=viratham,
        legend=legend,
    )


def build_monthly_html(model: MonthModel) -> str:
    """Build the monthly sheet HTML document from a month model."""
    css = (
        token_css()
        + _FONT_FACE
        + (Path(__file__).with_name("monthly.css")).read_text(encoding="utf-8")
    )
    template = (Path(__file__).with_name("templates") / "monthly.html").read_text(encoding="utf-8")
    dense_class = " is-dense" if model.dense else ""
    title_ta = f"{_esc(model.month_ta)} {model.year}"
    title_en = f"{_esc(model.english_month)} {model.year}"
    tamil_span = _tamil_year_span(model)
    hijri_span = " – ".join(_esc(name) for name in model.hijri_months)
    subtitle = tamil_span
    if hijri_span:
        subtitle = f'{tamil_span}<span class="month-sep">|</span><span class="month-hijri">{hijri_span}</span>'

    weekday_cells = []
    for index, name in enumerate(_WEEKDAYS_TA):
        cls = "weekday sunday" if index == 0 else "weekday"
        weekday_cells.append(
            f'<div class="{cls}">'
            f'<span class="weekday-ta">{_esc(name)}</span>'
            f'<span class="weekday-en">{_WEEKDAYS_EN[index]}</span>'
            f"</div>"
        )

    grid_cells = [_cell_html(cell) for cell in model.cells]

    festival_rows = []
    for line in model.festivals:
        pill = (
            '<span class="govt-pill">அரசு விடுமுறை</span>' if line.is_govt else ""
        )
        festival_rows.append(
            f'<li><span class="digest-day">{line.day}</span>'
            f'<span class="digest-label">{_esc(line.label)}</span>{pill}</li>'
        )
    festival_body = (
        '<div class="footer-body"><ul class="digest-list">'
        + "".join(festival_rows)
        + "</ul></div>"
        if festival_rows
        else '<div class="footer-body"><p class="digest-empty"></p></div>'
    )

    viratham_rows = []
    for group in model.viratham:
        days = ", ".join(str(day) for day in group.days)
        viratham_rows.append(
            f'<li><span class="digest-group">{_esc(group.label)}</span>'
            f'<span class="digest-days">{days}</span></li>'
        )
    viratham_body = (
        '<div class="footer-body"><ul class="digest-list two-col">'
        + "".join(viratham_rows)
        + "</ul></div>"
        if viratham_rows
        else '<div class="footer-body"><p class="digest-empty"></p></div>'
    )

    legend_rows = []
    for icon in model.legend:
        legend_rows.append(
            f'<li><span class="legend-icon" aria-hidden="true">{icon.svg}</span>'
            f'<span class="legend-label">{_esc(icon.tamil_label)}</span></li>'
        )
    legend_body = (
        '<div class="footer-body"><ul class="legend-list">'
        + "".join(legend_rows)
        + "</ul></div>"
        if legend_rows
        else '<div class="footer-body"><p class="digest-empty"></p></div>'
    )

    return (
        template.replace("{{CSS}}", css)
        .replace("{{DENSE_CLASS}}", dense_class)
        .replace("{{TITLE_TA}}", title_ta)
        .replace("{{TITLE_EN}}", title_en)
        .replace("{{SUBTITLE}}", subtitle)
        .replace("{{WEEKDAYS}}", "".join(weekday_cells))
        .replace("{{GRID}}", "".join(grid_cells))
        .replace("{{FESTIVAL_BODY}}", festival_body)
        .replace("{{VIRATHAM_BODY}}", viratham_body)
        .replace("{{LEGEND_BODY}}", legend_body)
        .replace("{{WEEK_ROWS}}", str(model.week_rows))
    )


def festival_label_clearance_violations(
    *,
    root: Path | None = None,
    clearance_px: float | None = None,
) -> list[str]:
    """Return festival-label bottom overflow findings for all twelve months.

    Each label bottom must stay at least ``clearance_px`` above its cell bottom.
    """
    try:
        from playwright.sync_api import sync_playwright
    except ImportError as exc:
        raise RenderError(
            "Playwright is required for festival-label clearance checks."
        ) from exc

    tokens = load_tokens()
    if clearance_px is None:
        clearance_px = float(tokens["spacing"]["monthlyLabelClearance"])
    width, height = monthly_pixel_size(tokens)
    fonts = resolve_fonts()
    findings: list[str] = []
    with tempfile.TemporaryDirectory(prefix="naalmani-month-qa-") as tmp:
        folder = Path(tmp)
        for name, source in fonts.items():
            (folder / name).symlink_to(source)
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(headless=True)
            page = browser.new_page(viewport={"width": width, "height": height})
            for month in range(1, 13):
                model = build_month_model(2027, month, root=root)
                html_path = folder / f"{model.month_key}.html"
                html_path.write_text(build_monthly_html(model), encoding="utf-8")
                page.goto(html_path.as_uri(), wait_until="networkidle")
                rows = page.evaluate(
                    """(clearance) => {
                      const hits = [];
                      const nodes = document.querySelectorAll(
                        '[data-festival-label], [data-cell-text]'
                      );
                      for (const label of nodes) {
                        const cell = label.closest('.cell');
                        if (!cell) continue;
                        const labelBox = label.getBoundingClientRect();
                        const cellBox = cell.getBoundingClientRect();
                        const room = cellBox.bottom - labelBox.bottom;
                        if (room < clearance) {
                          hits.push({
                            iso: cell.getAttribute('data-iso') || '',
                            room: room,
                            text: (label.textContent || '').trim(),
                          });
                        }
                      }
                      return hits;
                    }""",
                    clearance_px,
                )
                for hit in rows:
                    findings.append(
                        f"{hit['iso'] or model.month_key}: "
                        f"label {hit['text']!r} clearance {hit['room']:.2f}px "
                        f"< {clearance_px}px"
                    )
            browser.close()
    return findings


def render_monthly_png(
    model: MonthModel,
    output: str | Path,
    *,
    scale: float = 2,
) -> Path:
    """Capture one monthly sheet as a PNG at ``scale`` device pixels."""
    width, height = monthly_pixel_size()
    destination = Path(output)
    destination.parent.mkdir(parents=True, exist_ok=True)
    chrome = find_chrome()
    if not chrome:
        raise RenderError(
            "Chrome or Chromium is required to render the monthly sheet. "
            "Install google-chrome or chromium, or set NAALMANI_CHROME."
        )
    fonts = resolve_fonts()
    scale_text = str(int(scale)) if float(scale).is_integer() else str(scale)
    with tempfile.TemporaryDirectory(prefix="naalmani-month-") as tmp:
        folder = Path(tmp)
        for name, source in fonts.items():
            (folder / name).symlink_to(source)
        html_path = folder / "monthly.html"
        html_path.write_text(build_monthly_html(model), encoding="utf-8")
        screenshot = folder / "monthly.png"
        command = [
            chrome,
            "--headless",
            "--disable-gpu",
            "--no-sandbox",
            "--disable-dev-shm-usage",
            "--hide-scrollbars",
            "--allow-file-access-from-files",
            "--no-first-run",
            "--disable-extensions",
            "--font-render-hinting=medium",
            "--virtual-time-budget=8000",
            "--run-all-compositor-stages-before-draw",
            f"--user-data-dir={folder / 'profile'}",
            f"--force-device-scale-factor={scale_text}",
            f"--window-size={width},{height}",
            "--default-background-color=FFFFFFFF",
            f"--screenshot={screenshot}",
            html_path.as_uri(),
        ]
        last_detail = ""
        for _attempt in range(3):
            if screenshot.exists():
                screenshot.unlink()
            process = subprocess.Popen(
                command,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
            )
            try:
                stdout, stderr = process.communicate(timeout=90)
            except subprocess.TimeoutExpired:
                process.kill()
                stdout, stderr = process.communicate()
                last_detail = "Chrome timed out while rendering the monthly sheet."
                if screenshot.is_file() and screenshot.stat().st_size >= 1000:
                    break
                continue
            if screenshot.is_file() and screenshot.stat().st_size >= 1000:
                break
            last_detail = (stderr or stdout or "").strip() or "no output"
        else:
            tail = last_detail[-1200:] if last_detail else "no output"
            raise RenderError(f"Chrome could not render the monthly sheet: {tail}")
        shutil.copyfile(screenshot, destination)
    return destination


def _build_cell(
    doc: dict,
    *,
    weekday: int,
    catalog: dict[str, dict],
    dense: bool,
) -> DayCell:
    iso = str(doc["date"])
    day = int(iso.split("-")[2])
    icons = [item for item in (doc.get("icons") or []) if isinstance(item, dict) and item.get("id")]
    festivals = [
        mark
        for mark in (_festival_mark(item, catalog) for item in icons if item.get("render_tier") == _TIER3)
        if mark is not None
    ]
    is_govt = any(str(item.get("id")) in _GOVT_IDS for item in icons)
    english_vermilion = weekday == 0 or is_govt or bool(festivals)
    tamil = doc.get("tamil") or {}
    tamil_day_value = tamil.get("day")
    tamil_day = str(tamil_day_value) if tamil_day_value is not None else None
    tamil_month = tamil.get("month")
    month_badge = None
    if tamil_month and (day == 1 or tamil_day_value == 1):
        month_badge = str(tamil_month)

    mini_candidates: list[MiniIcon] = []
    for item in icons:
        icon_id = str(item.get("id"))
        if icon_id not in _MINI_ICON_IDS:
            continue
        mini = _mini_icon(icon_id, catalog, fallback_label=str(item.get("tamil_label") or ""))
        if mini is not None:
            mini_candidates.append(mini)

    if len(festivals) >= 2:
        layout = "multi_festival"
        festivals = festivals[:2]
    elif len(festivals) == 1:
        layout = "single_festival"
    else:
        layout = "plain"

    tier4_candidates = [
        str(item.get("tamil_label") or "").strip()
        for item in icons
        if item.get("render_tier") == _TIER4 and str(item.get("tamil_label") or "").strip()
    ]
    tithi = _clean_tithi((doc.get("strip") or {}).get("thithi"))
    nakshatra = _extract_nakshatra(doc.get("summary") or [])

    festivals, mini_icons, tier4_labels, tithi, nakshatra = _dedupe_cell_text(
        festivals=festivals,
        mini_icons=mini_candidates,
        tier4_labels=tier4_candidates,
        tithi=tithi,
        nakshatra=nakshatra,
    )
    mini_icons = _cap_mini_icons(mini_icons, layout=layout, dense=dense)

    spacing = load_tokens()["spacing"]
    show_observance_writing = layout == "plain"
    observance_rows: list[MiniIcon] = []
    kept_tier4: list[str] = []
    if show_observance_writing:
        obs_cap = int(
            spacing[
                "monthlyObservanceCapPlainDense" if dense else "monthlyObservanceCapPlain"
            ]
        )
        rows_max = int(spacing["monthlyObservanceRowsMax"])
        observance_rows = mini_icons[:obs_cap]
        tier4_cap = int(
            spacing["monthlyTier4CapPlainDense" if dense else "monthlyTier4CapPlain"]
        )
        remaining = max(0, min(rows_max - len(observance_rows), tier4_cap))
        kept_tier4 = tier4_labels[:remaining]
    else:
        kept_tier4 = []

    show_panchangam = show_observance_writing and bool(tithi or nakshatra)
    observance_count = len(observance_rows) + len(kept_tier4)
    inline_at = int(spacing["monthlyPanchangamInlineAt"])
    panchangam_inline = show_panchangam and observance_count >= inline_at

    return DayCell(
        empty=False,
        iso=iso,
        day=day,
        weekday=weekday,
        english_vermilion=english_vermilion,
        tamil_day=tamil_day,
        month_badge=month_badge,
        mini_icons=mini_icons,
        festivals=festivals,
        layout=layout,
        is_govt_holiday=is_govt,
        show_observance_writing=show_observance_writing,
        observance_rows=observance_rows,
        tier4_labels=kept_tier4,
        tithi=tithi,
        nakshatra=nakshatra,
        show_panchangam=show_panchangam,
        panchangam_inline=panchangam_inline,
    )


def _normalize_label(value: str) -> str:
    text = unicodedata.normalize("NFC", str(value))
    text = re.sub(r"[\u200b-\u200d\ufeff]", "", text)
    return re.sub(r"\s+", " ", text).strip()


def _dedupe_cell_text(
    *,
    festivals: list[FestivalMark],
    mini_icons: list[MiniIcon],
    tier4_labels: list[str],
    tithi: str | None,
    nakshatra: str | None,
) -> tuple[list[FestivalMark], list[MiniIcon], list[str], str | None, str | None]:
    claimed: set[str] = set()
    kept_festivals: list[FestivalMark] = []
    for mark in festivals:
        key = _normalize_label(mark.tamil_label)
        if not key or key in claimed:
            continue
        claimed.add(key)
        kept_festivals.append(mark)

    ranked = sorted(
        mini_icons,
        key=lambda icon: (
            _LEGEND_PRIORITY.index(icon.id) if icon.id in _LEGEND_PRIORITY else 99,
            icon.id,
        ),
    )
    kept_minis: list[MiniIcon] = []
    for icon in ranked:
        key = _normalize_label(icon.tamil_label)
        if not key or key in claimed:
            continue
        claimed.add(key)
        kept_minis.append(icon)

    kept_tier4: list[str] = []
    for label in tier4_labels:
        key = _normalize_label(label)
        if not key or key in claimed:
            continue
        claimed.add(key)
        kept_tier4.append(label)

    kept_tithi = tithi
    if kept_tithi:
        key = _normalize_label(kept_tithi)
        if not key or key in claimed:
            kept_tithi = None
        else:
            claimed.add(key)

    kept_nakshatra = nakshatra
    if kept_nakshatra:
        key = _normalize_label(kept_nakshatra)
        if not key or key in claimed:
            kept_nakshatra = None
        else:
            claimed.add(key)

    return kept_festivals, kept_minis, kept_tier4, kept_tithi, kept_nakshatra


def _cap_mini_icons(
    icons: list[MiniIcon],
    *,
    layout: str,
    dense: bool,
) -> list[MiniIcon]:
    if not icons:
        return icons
    spacing = load_tokens()["spacing"]
    if dense:
        caps = {
            "plain": int(spacing["monthlyIconCapDensePlain"]),
            "single_festival": int(spacing["monthlyIconCapDenseSingle"]),
            "multi_festival": int(spacing["monthlyIconCapDenseMulti"]),
        }
    else:
        caps = {
            "plain": int(spacing["monthlyIconCapPlain"]),
            "single_festival": int(spacing["monthlyIconCapSingle"]),
            "multi_festival": int(spacing["monthlyIconCapMulti"]),
        }
    limit = caps[layout]
    ranked = sorted(
        icons,
        key=lambda icon: (
            _LEGEND_PRIORITY.index(icon.id) if icon.id in _LEGEND_PRIORITY else 99,
            icon.id,
        ),
    )
    return ranked[:limit]


def _festival_digest(days: list[dict]) -> list[FestivalDigestLine]:
    lines: list[FestivalDigestLine] = []
    for doc in days:
        day = int(str(doc["date"]).split("-")[2])
        icons = [item for item in (doc.get("icons") or []) if isinstance(item, dict)]
        festivals = [item for item in icons if item.get("render_tier") == _TIER3]
        is_govt = any(str(item.get("id")) in _GOVT_IDS for item in icons)
        if not festivals and not is_govt:
            continue
        if festivals:
            for item in festivals:
                label = str(item.get("tamil_label") or "").strip()
                if not label:
                    continue
                lines.append(FestivalDigestLine(day=day, label=label, is_govt=is_govt))
        else:
            label = next(
                (
                    str(item.get("tamil_label") or "").strip()
                    for item in icons
                    if str(item.get("id")) in _GOVT_IDS
                ),
                "அரசு விடுமுறை",
            )
            lines.append(FestivalDigestLine(day=day, label=label or "அரசு விடுமுறை", is_govt=True))
    return lines


def _viratham_digest(days: list[dict]) -> list[VirathamGroup]:
    groups: list[VirathamGroup] = []
    for label, ids in _VIRATHAM_GROUPS:
        matched: list[int] = []
        for doc in days:
            day = int(str(doc["date"]).split("-")[2])
            icon_ids = {str(item.get("id")) for item in (doc.get("icons") or []) if isinstance(item, dict)}
            if icon_ids & ids:
                matched.append(day)
        if matched:
            groups.append(VirathamGroup(label=label, days=tuple(matched)))
    return groups


def _mini_icon(
    icon_id: str,
    catalog: dict[str, dict],
    *,
    fallback_label: str = "",
) -> MiniIcon | None:
    meta = catalog.get(icon_id) or {}
    asset = meta.get("asset")
    if not asset:
        return None
    label = str(meta.get("tamil_label") or fallback_label or icon_id)
    return MiniIcon(id=icon_id, tamil_label=label, asset=str(asset), svg=_svg_markup(str(asset)))


def _festival_mark(item: dict, catalog: dict[str, dict]) -> FestivalMark | None:
    icon_id = str(item.get("id") or "")
    if not icon_id:
        return None
    meta = catalog.get(icon_id) or {}
    asset = meta.get("asset")
    label = str(item.get("tamil_label") or meta.get("tamil_label") or "").strip()
    if not label:
        return None
    svg = _svg_markup(str(asset)) if asset else ""
    return FestivalMark(id=icon_id, tamil_label=label, asset=str(asset) if asset else None, svg=svg)


def _svg_markup(asset: str) -> str:
    path = icons_root() / asset
    if not path.is_file():
        raise RenderError(f"Missing icon asset: {path}")
    text = path.read_text(encoding="utf-8").strip()
    if text.startswith("<?xml"):
        text = text.split("?>", 1)[-1].strip()
    return text


def _cell_html(cell: DayCell) -> str:
    if cell.empty:
        return '<div class="cell is-empty" data-empty="1"></div>'
    classes = ["cell", f"layout-{cell.layout}"]
    if cell.english_vermilion:
        classes.append("is-vermilion")
    if cell.show_observance_writing:
        classes.append("has-observance-writing")
    if cell.show_panchangam:
        classes.append("has-panchangam")
    if cell.panchangam_inline:
        classes.append("has-panchangam-inline")
    day_cls = "en-day vermilion" if cell.english_vermilion else "en-day"
    if cell.show_observance_writing:
        written_ids = {icon.id for icon in cell.observance_rows}
        top_icons = [icon for icon in cell.mini_icons if icon.id not in written_ids]
    else:
        top_icons = cell.mini_icons
    top = _cell_top_html(cell, day_cls=day_cls, top_icons=top_icons)
    iso_attr = f' data-iso="{_esc(cell.iso)}"' if cell.iso else ""
    if cell.layout == "single_festival" and cell.festivals:
        festival = cell.festivals[0]
        art = f'<div class="festival-art">{festival.svg}</div>' if festival.svg else ""
        labels = (
            f'<div class="festival-label" data-festival-label="1" data-cell-text="1">'
            f"{_esc(festival.tamil_label)}</div>"
        )
        return (
            f'<div class="{" ".join(classes)}"{iso_attr}>'
            f"{top}"
            f'<div class="festival-body">{art}{labels}</div></div>'
        )
    if cell.layout == "multi_festival":
        labels = "".join(
            f'<div class="festival-label" data-festival-label="1" data-cell-text="1">'
            f"{_esc(festival.tamil_label)}</div>"
            for festival in cell.festivals
        )
        return (
            f'<div class="{" ".join(classes)}"{iso_attr}>'
            f"{top}"
            f'<div class="festival-body"><div class="festival-stack">{labels}</div></div></div>'
        )
    return (
        f'<div class="{" ".join(classes)}"{iso_attr}>'
        f"{top}"
        f"{_plain_middle_html(cell)}"
        f"{_panchangam_strip_html(cell)}</div>"
    )


def _cell_top_html(cell: DayCell, *, day_cls: str, top_icons: list[MiniIcon]) -> str:
    badge = (
        f'<span class="month-badge">{_esc(cell.month_badge)}</span>'
        if cell.month_badge
        else ""
    )
    tamil = f'<span class="ta-day">{_esc(cell.tamil_day or "")}</span>' if cell.tamil_day else ""
    icons_html = "".join(
        f'<span class="mini-icon" title="{_esc(icon.tamil_label)}">{icon.svg}</span>'
        for icon in top_icons
    )
    mini_block = f'<div class="mini-icons">{icons_html}</div>' if icons_html else ""
    return (
        f'<div class="cell-top"><span class="{day_cls}">{cell.day}</span>'
        f'<div class="cell-meta"><div class="meta-dates">{badge}{tamil}</div>'
        f"{mini_block}</div></div>"
    )


def _plain_middle_html(cell: DayCell) -> str:
    if not cell.show_observance_writing:
        return '<div class="cell-middle is-empty-middle"></div>'
    rows = "".join(
        (
            f'<div class="observance-row" data-cell-text="1">'
            f'<span class="observance-icon">{icon.svg}</span>'
            f'<span class="observance-label">{_esc(icon.tamil_label)}</span>'
            f"</div>"
        )
        for icon in cell.observance_rows
    )
    rows += "".join(
        (
            f'<div class="observance-row tier4" data-cell-text="1">'
            f'<span class="observance-label">{_esc(label)}</span>'
            f"</div>"
        )
        for label in cell.tier4_labels
    )
    if not rows:
        return '<div class="cell-middle is-empty-middle"></div>'
    return f'<div class="cell-middle"><div class="observance-stack">{rows}</div></div>'


def _panchangam_strip_html(cell: DayCell) -> str:
    if not cell.show_panchangam:
        return '<div class="panchangam-strip is-empty"></div>'
    classes = ["panchangam-strip"]
    if cell.panchangam_inline:
        classes.append("is-inline")
        parts = [part for part in (cell.nakshatra, cell.tithi) if part]
        text = " · ".join(parts)
        return (
            f'<div class="{" ".join(classes)}" data-cell-text="1">'
            f"{_esc(text)}</div>"
        )
    lines = ""
    if cell.nakshatra:
        lines += (
            f'<div class="panchangam-line" data-cell-text="1">'
            f"{_esc(cell.nakshatra)}</div>"
        )
    if cell.tithi:
        lines += (
            f'<div class="panchangam-line" data-cell-text="1">'
            f"{_esc(cell.tithi)}</div>"
        )
    return f'<div class="{" ".join(classes)}">{lines}</div>'


def clean_tithi(raw) -> str | None:
    """Strip a ``திதி:`` prefix from sheet strip text when present."""
    if raw is None:
        return None
    text = str(raw).strip()
    if not text:
        return None
    for prefix in ("திதி:", "திதி :", "திதி "):
        if text.startswith(prefix):
            text = text[len(prefix) :].strip()
            break
    return text or None


def extract_nakshatra(summary) -> str | None:
    """Return the first known nakshatra name found in summary prose."""
    if isinstance(summary, str):
        lines = [summary]
    elif isinstance(summary, list):
        lines = [str(item) for item in summary if item]
    else:
        return None
    if not lines:
        return None
    blob = lines[0]
    for name in _NAKSHATRA_NAMES:
        if name in blob:
            if name == "அசுபதி":
                return "அசுவதி"
            if name == "மிருகசீருஷம்":
                return "மிருகசீரிடம்"
            if name == "ஹஸ்தம்":
                return "அஸ்தம்"
            return name
    return None


_clean_tithi = clean_tithi
_extract_nakshatra = extract_nakshatra


def _tamil_year_span(model: MonthModel) -> str:
    years = list(model.tamil_years)
    if not years:
        year_text = ""
    elif len(years) == 1:
        year_text = f"ஸ்ரீ {_esc(years[0])}"
    else:
        year_text = " / ".join(f"ஸ்ரீ {_esc(name)}" for name in years)
    months = " – ".join(_esc(name) for name in model.tamil_months)
    if year_text and months:
        return f'<span class="month-tamil-span">{year_text} · {months}</span>'
    if year_text:
        return f'<span class="month-tamil-span">{year_text}</span>'
    if months:
        return f'<span class="month-tamil-span">{months}</span>'
    return '<span class="month-tamil-span"></span>'


def _ordered_unique(values) -> list[str]:
    result: list[str] = []
    for value in values:
        if value is None:
            continue
        text = str(value).strip()
        if not text:
            continue
        if not result or result[-1] != text:
            if text not in result:
                result.append(text)
    return result


def _first_nonempty(days: list[dict], key: str) -> str | None:
    for doc in days:
        value = doc.get(key)
        if value is not None and str(value).strip():
            return str(value)
    return None


def _px(value: str) -> int:
    text = str(value).strip().removesuffix("px")
    return int(float(text))


def _esc(value) -> str:
    if value is None:
        return ""
    return html.escape(str(value), quote=True)
