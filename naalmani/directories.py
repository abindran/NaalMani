"""Deterministic 2027 holiday and muhurtham directory extraction."""

from __future__ import annotations

import html
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

YEAR = 2027

MONTH_EN = (
    "",
    "January",
    "February",
    "March",
    "April",
    "May",
    "June",
    "July",
    "August",
    "September",
    "October",
    "November",
    "December",
)

HOLIDAY_FILTERS = (
    ("all", "All", "dir.filter.all"),
    ("govt", "Government Holidays", "dir.filter.govt"),
    ("festival", "Festivals", "dir.filter.festival"),
)

MUHURTHAM_CATEGORIES = (
    ("suba_muhurtham", "சுபமுகூர்த்தம்", "Subha Muhurtham", "dir.filter.suba_muhurtham"),
    ("amavasai", "அமாவாசை", "Amavasai", "dir.filter.amavasai"),
    ("pournami", "பௌர்ணமி", "Pournami", "dir.filter.pournami"),
    ("pradosham", "பிரதோஷம்", "Pradosham", "dir.filter.pradosham"),
    ("ekadash", "ஏகாதசி", "Ekadasi", "dir.filter.ekadash"),
    ("sashti", "சஷ்டி", "Sashti", "dir.filter.sashti"),
    ("chathurthi", "சதுர்த்தி", "Chathurthi", "dir.filter.chathurthi"),
    ("karthigai", "கார்த்திகை", "Karthigai", "dir.filter.karthigai"),
)


@dataclass(frozen=True, order=True)
class DirectoryEntry:
    """One dated directory row derived from day JSON icons."""

    iso: str
    kind: str
    label_ta: str
    month_key: str
    search_text: str = field(default="", compare=False)


def _esc(value: object) -> str:
    if value is None:
        return ""
    return html.escape(str(value), quote=True)


def muhurtham_kind_for_icon_id(icon_id: str) -> str | None:
    """Return the muhurtham/viratham category key for an icon id."""
    if icon_id == "suba_muhurtham":
        return "suba_muhurtham"
    for key, _label_ta, _label_en, _i18n in MUHURTHAM_CATEGORIES[1:]:
        if key in icon_id:
            return key
    return None


def _tamil_parts(document: dict) -> tuple[str, str]:
    tamil = document.get("tamil") or {}
    month = str(tamil.get("month") or "").strip()
    day_value = tamil.get("day")
    day = "" if day_value is None else str(day_value).strip()
    return month, day


def _entry_keywords(
    *,
    document: dict,
    iso: str,
    category: str,
    kind: str,
    title_ta: str,
    icon: dict,
    details: str = "",
) -> str:
    from naalmani.search_index import build_keywords, search_blob

    day = date.fromisoformat(iso)
    tamil_month, tamil_day = _tamil_parts(document)
    keywords = build_keywords(
        iso=iso,
        category=category,
        kind=kind,
        title_ta=title_ta,
        english_label=(icon.get("english_label") or "").strip(),
        icon_id=(icon.get("id") or "").strip(),
        month_en=MONTH_EN[day.month],
        tamil_month=tamil_month,
        tamil_day=tamil_day,
        details=details,
    )
    return search_blob(keywords)


def extract_holiday_entries(documents: list[dict]) -> list[DirectoryEntry]:
    """Build sorted holiday/festival entries from day documents."""
    seen: set[tuple[str, str, str]] = set()
    entries: list[DirectoryEntry] = []
    for document in documents:
        iso = document["date"]
        month_key = iso[:7]
        for icon in document.get("icons") or []:
            icon_id = icon.get("id") or ""
            label = (icon.get("tamil_label") or "").strip()
            kind: str | None = None
            category = ""
            if icon_id == "govt_holiday_emblem":
                kind = "govt"
                category = "holiday"
                label = label or "அரசு விடுமுறை"
            elif icon.get("render_tier") == "tier_3_festival":
                kind = "festival"
                category = "festival"
                label = label or icon_id
            if kind is None:
                continue
            key = (iso, kind, label)
            if key in seen:
                continue
            seen.add(key)
            entries.append(
                DirectoryEntry(
                    iso=iso,
                    kind=kind,
                    label_ta=label,
                    month_key=month_key,
                    search_text=_entry_keywords(
                        document=document,
                        iso=iso,
                        category=category,
                        kind=kind,
                        title_ta=label,
                        icon=icon,
                    ),
                )
            )
    return sorted(entries)


def extract_muhurtham_entries(documents: list[dict]) -> list[DirectoryEntry]:
    """Build sorted muhurtham/viratham entries from day documents."""
    seen: set[tuple[str, str, str]] = set()
    entries: list[DirectoryEntry] = []
    label_by_kind = {key: label_ta for key, label_ta, _en, _i18n in MUHURTHAM_CATEGORIES}
    for document in documents:
        iso = document["date"]
        month_key = iso[:7]
        for icon in document.get("icons") or []:
            icon_id = icon.get("id") or ""
            kind = muhurtham_kind_for_icon_id(icon_id)
            if kind is None:
                continue
            label = (icon.get("tamil_label") or "").strip() or label_by_kind[kind]
            key = (iso, kind, label)
            if key in seen:
                continue
            seen.add(key)
            details = ""
            if kind == "suba_muhurtham":
                from naalmani.ics_feeds import muhurtham_description

                details = muhurtham_description(document)
            entries.append(
                DirectoryEntry(
                    iso=iso,
                    kind=kind,
                    label_ta=label,
                    month_key=month_key,
                    search_text=_entry_keywords(
                        document=document,
                        iso=iso,
                        category="muhurtham",
                        kind=kind,
                        title_ta=label,
                        icon=icon,
                        details=details,
                    ),
                )
            )
    return sorted(entries)


def load_year_documents(data_path: Path) -> list[dict]:
    """Load every 2027 day JSON in civil-date order."""
    import json

    documents: list[dict] = []
    cursor = date(YEAR, 1, 1)
    last = date(YEAR, 12, 31)
    while cursor <= last:
        path = data_path / f"{cursor.isoformat()}.json"
        document = json.loads(path.read_text(encoding="utf-8"))
        if document.get("date") != cursor.isoformat():
            raise ValueError(f"{path} date field does not match file name")
        documents.append(document)
        cursor = date.fromordinal(cursor.toordinal() + 1)
    return documents


def _group_by_month(entries: list[DirectoryEntry]) -> dict[str, list[DirectoryEntry]]:
    grouped: dict[str, list[DirectoryEntry]] = defaultdict(list)
    for entry in entries:
        grouped[entry.month_key].append(entry)
    return dict(sorted(grouped.items()))


def _month_heading_en(month_key: str) -> str:
    month = int(month_key.split("-")[1])
    return f"{MONTH_EN[month]} {YEAR}"


def _month_i18n_key(month_key: str) -> str:
    month = int(month_key.split("-")[1])
    return f"month.{month:02d}"


def _entry_row(entry: DirectoryEntry) -> str:
    day_href = f"/{entry.iso}/"
    month_href = f"/monthly/{entry.month_key}/"
    search = _esc(entry.search_text)
    return (
        f'<li class="dir-entry" data-kind="{_esc(entry.kind)}" '
        f'data-search="{search}">'
        f'<a class="dir-date" href="{_esc(day_href)}">{_esc(entry.iso)}</a>'
        f'<span class="dir-label">{_esc(entry.label_ta)}</span>'
        f'<a class="dir-month" href="{_esc(month_href)}">{_esc(entry.month_key)}</a>'
        f"</li>"
    )


def _month_sections(entries: list[DirectoryEntry]) -> list[str]:
    sections: list[str] = []
    for month_key, month_entries in _group_by_month(entries).items():
        rows = "".join(_entry_row(entry) for entry in month_entries)
        sections.append(
            f'<section class="dir-month-block" data-month="{_esc(month_key)}">'
            f'<h2 data-i18n="{_esc(_month_i18n_key(month_key))}">'
            f"{_esc(_month_heading_en(month_key))}</h2>"
            f'<ul class="dir-list">{rows}</ul>'
            f"</section>"
        )
    return sections


def _dir_search_controls(*, placeholder: str, placeholder_key: str) -> str:
    return (
        f'<div class="dir-search">'
        f'<label class="visually-hidden" for="dir-search-input" '
        f'data-i18n="dir.search_label">Search</label>'
        f'<input type="search" id="dir-search-input" class="dir-search-input" '
        f'data-dir-search autocomplete="off" spellcheck="false" '
        f'data-i18n-aria="dir.search_aria" aria-label="Search observances" '
        f'data-i18n-placeholder="{_esc(placeholder_key)}" '
        f'placeholder="{_esc(placeholder)}">'
        f'<p class="dir-search-empty" data-dir-search-empty hidden '
        f'data-i18n="dir.search_empty">No matching observances.</p>'
        f"</div>"
    )


def holidays_body_html(
    entries: list[DirectoryEntry], *, pdf_cta: str = "", feeds_cta: str = ""
) -> str:
    """Render holidays directory body markup."""
    filters = "".join(
        f'<button type="button" class="dir-filter{" is-active" if key == "all" else ""}" '
        f'data-dir-filter="{_esc(key)}" data-i18n="{_esc(i18n)}">{_esc(label)}</button>'
        for key, label, i18n in HOLIDAY_FILTERS
    )
    sections = _month_sections(entries)
    search = _dir_search_controls(
        placeholder="Search holidays or festivals…",
        placeholder_key="dir.search_placeholder_holidays",
    )
    return (
        f'<div class="dir-page" id="main-content" data-dir="holidays">'
        f'<h1 data-i18n="dir.holidays_title">Holidays &amp; Festivals · {YEAR}</h1>'
        f'<p class="dir-intro" data-i18n="dir.holidays_intro">'
        f"Scan 2027 government holidays and festivals derived from verified day "
        f"JSON. Search or filter by category, then open a day sheet or subscribe "
        f"to calendar feeds."
        f"</p>"
        f"{pdf_cta}"
        f"{search}"
        f'<div class="dir-filters" role="tablist" data-i18n-aria="dir.filter_aria" '
        f'aria-label="Category">{filters}</div>'
        f"{feeds_cta}"
        f'{"".join(sections)}'
        f"</div>"
    )


def muhurtham_body_html(
    entries: list[DirectoryEntry], *, pdf_cta: str = "", feeds_cta: str = ""
) -> str:
    """Render muhurtham directory body markup."""
    pills = [
        '<button type="button" class="dir-filter is-active" data-dir-filter="all" '
        'data-i18n="dir.filter.all">All</button>'
    ]
    for key, _label_ta, label_en, i18n in MUHURTHAM_CATEGORIES:
        pills.append(
            f'<button type="button" class="dir-filter" data-dir-filter="{_esc(key)}" '
            f'data-i18n="{_esc(i18n)}">{_esc(label_en)}</button>'
        )
    sections = _month_sections(entries)
    search = _dir_search_controls(
        placeholder="Search month or date…",
        placeholder_key="dir.search_placeholder_muhurtham",
    )
    return (
        f'<div class="dir-page" id="main-content" data-dir="muhurtham">'
        f'<h1 data-i18n="dir.muhurtham_title">'
        f"Subha Muhurtham &amp; Observances · {YEAR}</h1>"
        f'<p class="dir-intro" data-i18n="dir.muhurtham_intro">'
        f"Find Subha Muhurtham and key viratham dates for 2027. Search by month "
        f"or date, filter by observance type, and subscribe to the muhurtham feed "
        f"when you want reminders."
        f"</p>"
        f"{pdf_cta}"
        f"{search}"
        f'<div class="dir-filters" role="tablist" data-i18n-aria="dir.filter_aria" '
        f'aria-label="Category">{"".join(pills)}</div>'
        f"{feeds_cta}"
        f'{"".join(sections)}'
        f"</div>"
    )
