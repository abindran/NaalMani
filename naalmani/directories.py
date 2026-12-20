"""Deterministic 2027 holiday and muhurtham directory extraction."""

from __future__ import annotations

import html
from collections import defaultdict
from dataclasses import dataclass
from datetime import date
from pathlib import Path

YEAR = 2027

MONTH_TA = (
    "",
    "ஜனவரி",
    "பிப்ரவரி",
    "மார்ச்",
    "ஏப்ரல்",
    "மே",
    "ஜூன்",
    "ஜூலை",
    "ஆகஸ்ட்",
    "செப்டம்பர்",
    "அக்டோபர்",
    "நவம்பர்",
    "டிசம்பர்",
)

HOLIDAY_FILTERS = (
    ("all", "அனைத்தும்"),
    ("govt", "அரசு விடுமுறை"),
    ("festival", "பண்டிகைகள்"),
)

MUHURTHAM_CATEGORIES = (
    ("suba_muhurtham", "சுபமுகூர்த்தம்"),
    ("amavasai", "அமாவாசை"),
    ("pournami", "பௌர்ணமி"),
    ("pradosham", "பிரதோஷம்"),
    ("ekadash", "ஏகாதசி"),
    ("sashti", "சஷ்டி"),
    ("chathurthi", "சதுர்த்தி"),
    ("karthigai", "கார்த்திகை"),
)


@dataclass(frozen=True, order=True)
class DirectoryEntry:
    """One dated directory row derived from day JSON icons."""

    iso: str
    kind: str
    label_ta: str
    month_key: str


def _esc(value: object) -> str:
    if value is None:
        return ""
    return html.escape(str(value), quote=True)


def muhurtham_kind_for_icon_id(icon_id: str) -> str | None:
    """Return the muhurtham/viratham category key for an icon id."""
    if icon_id == "suba_muhurtham":
        return "suba_muhurtham"
    for key, _label in MUHURTHAM_CATEGORIES[1:]:
        if key in icon_id:
            return key
    return None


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
            if icon_id == "govt_holiday_emblem":
                kind = "govt"
                label = label or "அரசு விடுமுறை"
            elif icon.get("render_tier") == "tier_3_festival":
                kind = "festival"
                label = label or icon_id
            if kind is None:
                continue
            key = (iso, kind, label)
            if key in seen:
                continue
            seen.add(key)
            entries.append(
                DirectoryEntry(iso=iso, kind=kind, label_ta=label, month_key=month_key)
            )
    return sorted(entries)


def extract_muhurtham_entries(documents: list[dict]) -> list[DirectoryEntry]:
    """Build sorted muhurtham/viratham entries from day documents."""
    seen: set[tuple[str, str, str]] = set()
    entries: list[DirectoryEntry] = []
    label_by_kind = dict(MUHURTHAM_CATEGORIES)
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
            entries.append(
                DirectoryEntry(iso=iso, kind=kind, label_ta=label, month_key=month_key)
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


def _month_heading(month_key: str) -> str:
    month = int(month_key.split("-")[1])
    return f"{MONTH_TA[month]} {YEAR}"


def _entry_row(entry: DirectoryEntry) -> str:
    day_href = f"/{entry.iso}/"
    month_href = f"/monthly/{entry.month_key}/"
    return (
        f'<li class="dir-entry" data-kind="{_esc(entry.kind)}">'
        f'<a class="dir-date" href="{_esc(day_href)}">{_esc(entry.iso)}</a>'
        f'<span class="dir-label">{_esc(entry.label_ta)}</span>'
        f'<a class="dir-month" href="{_esc(month_href)}">{_esc(entry.month_key)}</a>'
        f"</li>"
    )


def holidays_body_html(entries: list[DirectoryEntry], *, pdf_cta: str = "") -> str:
    """Render holidays directory body markup."""
    filters = "".join(
        f'<button type="button" class="dir-filter{" is-active" if key == "all" else ""}" '
        f'data-dir-filter="{_esc(key)}">{_esc(label)}</button>'
        for key, label in HOLIDAY_FILTERS
    )
    sections: list[str] = []
    for month_key, month_entries in _group_by_month(entries).items():
        rows = "".join(_entry_row(entry) for entry in month_entries)
        sections.append(
            f'<section class="dir-month-block" data-month="{_esc(month_key)}">'
            f"<h2>{_esc(_month_heading(month_key))}</h2>"
            f'<ul class="dir-list">{rows}</ul>'
            f"</section>"
        )
    return (
        f'<div class="dir-page" data-dir="holidays">'
        f"<h1>விடுமுறைகள் &amp; பண்டிகைகள் · {YEAR}</h1>"
        f"{pdf_cta}"
        f'<div class="dir-filters" role="tablist" aria-label="வகை">{filters}</div>'
        f'{"".join(sections)}'
        f"</div>"
    )


def muhurtham_body_html(entries: list[DirectoryEntry], *, pdf_cta: str = "") -> str:
    """Render muhurtham directory body markup."""
    pills = [
        '<button type="button" class="dir-filter is-active" data-dir-filter="all">'
        "அனைத்தும்</button>"
    ]
    for key, label in MUHURTHAM_CATEGORIES:
        pills.append(
            f'<button type="button" class="dir-filter" data-dir-filter="{_esc(key)}">'
            f"{_esc(label)}</button>"
        )
    sections: list[str] = []
    for month_key, month_entries in _group_by_month(entries).items():
        rows = "".join(_entry_row(entry) for entry in month_entries)
        sections.append(
            f'<section class="dir-month-block" data-month="{_esc(month_key)}">'
            f"<h2>{_esc(_month_heading(month_key))}</h2>"
            f'<ul class="dir-list">{rows}</ul>'
            f"</section>"
        )
    return (
        f'<div class="dir-page" data-dir="muhurtham">'
        f"<h1>சுபமுகூர்த்தம் &amp; விரதங்கள் · {YEAR}</h1>"
        f"{pdf_cta}"
        f'<div class="dir-filters" role="tablist" aria-label="வகை">{"".join(pills)}</div>'
        f'{"".join(sections)}'
        f"</div>"
    )
