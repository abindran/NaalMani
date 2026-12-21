"""Deterministic RFC 5545 calendar feeds for the 2027 NaalMani dataset."""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path

from naalmani.directories import MUHURTHAM_CATEGORIES, muhurtham_kind_for_icon_id

YEAR = 2027
SITE_ORIGIN = "https://naalmani.uyil.org"
PRODID = "-//NaalMani//2027 Tamil Calendar//EN"
DTSTAMP = f"{YEAR}0101T000000Z"
CRLF = "\r\n"
MAX_LINE_OCTETS = 75

FEED_FILES = (
    "naalmani-2027-holidays.ics",
    "naalmani-2027-festivals.ics",
    "naalmani-2027-muhurtham.ics",
    "naalmani-2027-all.ics",
)

CAL_NAMES = {
    "naalmani-2027-holidays.ics": "NaalMani 2027 Government Holidays",
    "naalmani-2027-festivals.ics": "NaalMani 2027 Festivals & Observances",
    "naalmani-2027-muhurtham.ics": "NaalMani 2027 Subha Muhurtham",
    "naalmani-2027-all.ics": "NaalMani 2027 Tamil Calendar",
}


@dataclass(frozen=True, order=True)
class CalendarEvent:
    """One all-day VEVENT derived from a day JSON icon."""

    iso: str
    icon_id: str
    summary: str
    description: str = ""


def escape_text(value: str) -> str:
    """Escape TEXT property values per RFC 5545."""
    return (
        value.replace("\\", "\\\\")
        .replace(";", "\\;")
        .replace(",", "\\,")
        .replace("\r\n", "\\n")
        .replace("\n", "\\n")
        .replace("\r", "\\n")
    )


def fold_line(line: str) -> str:
    """Fold a content line to at most 75 octets with CRLF continuations."""
    raw = line.encode("utf-8")
    if len(raw) <= MAX_LINE_OCTETS:
        return line
    chunks: list[str] = []
    start = 0
    limit = MAX_LINE_OCTETS
    while start < len(raw):
        end = min(start + limit, len(raw))
        while end > start:
            try:
                chunk = raw[start:end].decode("utf-8")
            except UnicodeDecodeError:
                end -= 1
                continue
            break
        else:
            raise ValueError("Unable to fold ICS line on UTF-8 boundaries")
        chunks.append(chunk)
        start = end
        limit = MAX_LINE_OCTETS - 1
    return (CRLF + " ").join(chunks)


def _iso_to_date(iso: str) -> date:
    year_s, month_s, day_s = iso.split("-")
    return date(int(year_s), int(month_s), int(day_s))


def _ymd(value: date) -> str:
    return value.strftime("%Y%m%d")


def _day_url(iso: str) -> str:
    return f"{SITE_ORIGIN}/{iso}/"


def _uid(icon_id: str, iso: str) -> str:
    stamp = iso.replace("-", "")
    return f"{icon_id}-{stamp}@naalmani.uyil.org"


def _is_dash_placeholder(value: object) -> bool:
    text = str(value or "").strip()
    return not text or bool(re.fullmatch(r"-{3,}", text))


def _format_window(label: str, morning: object, evening: object) -> str | None:
    parts: list[str] = []
    if morning and not _is_dash_placeholder(morning):
        parts.append(f"காலை {morning}")
    if evening and not _is_dash_placeholder(evening):
        parts.append(f"மாலை {evening}")
    if not parts:
        return None
    return f"{label}: {'; '.join(parts)}"


def muhurtham_description(document: dict) -> str:
    """Build DESCRIPTION text from auspicious timing fields when present."""
    lines: list[str] = []
    strip = document.get("strip") or {}
    lagna = (strip.get("lagna") or "").strip()
    if lagna:
        lines.append(lagna)
    nalla = document.get("nalla_neram") or {}
    nalla_line = _format_window(
        "நல்ல நேரம்", nalla.get("morning"), nalla.get("evening")
    )
    if nalla_line:
        lines.append(nalla_line)
    gowri = document.get("gowri_nalla_neram") or {}
    gowri_line = _format_window(
        "கௌரி நல்ல நேரம்", gowri.get("morning"), gowri.get("evening")
    )
    if gowri_line:
        lines.append(gowri_line)
    return "\n".join(lines)


def _label_for_icon(icon: dict, fallback: str) -> str:
    label = (icon.get("tamil_label") or "").strip()
    return label or fallback


def extract_govt_events(documents: list[dict]) -> list[CalendarEvent]:
    """Build government holiday events."""
    events: list[CalendarEvent] = []
    seen: set[str] = set()
    for document in documents:
        iso = document["date"]
        for icon in document.get("icons") or []:
            if icon.get("id") != "govt_holiday_emblem":
                continue
            icon_id = "govt_holiday_emblem"
            summary = _label_for_icon(icon, "அரசு விடுமுறை")
            uid = _uid(icon_id, iso)
            if uid in seen:
                continue
            seen.add(uid)
            events.append(
                CalendarEvent(iso=iso, icon_id=icon_id, summary=summary)
            )
    return sorted(events)


def extract_festival_events(documents: list[dict]) -> list[CalendarEvent]:
    """Build festival and viratham observance events (excluding Subha Muhurtham)."""
    chosen: dict[tuple[str, str, str], CalendarEvent] = {}
    label_by_kind = {
        key: label_ta for key, label_ta, _en, _i18n in MUHURTHAM_CATEGORIES
    }
    for document in documents:
        iso = document["date"]
        for icon in document.get("icons") or []:
            icon_id = (icon.get("id") or "").strip()
            if not icon_id:
                continue
            kind: str | None = None
            fallback = icon_id
            if icon.get("render_tier") == "tier_3_festival":
                kind = "festival"
            else:
                muh_kind = muhurtham_kind_for_icon_id(icon_id)
                if muh_kind and muh_kind != "suba_muhurtham":
                    kind = muh_kind
                    fallback = label_by_kind[muh_kind]
            if kind is None:
                continue
            summary = _label_for_icon(icon, fallback)
            key = (iso, kind, summary)
            event = CalendarEvent(iso=iso, icon_id=icon_id, summary=summary)
            prior = chosen.get(key)
            if prior is None or icon_id < prior.icon_id:
                chosen[key] = event
    return sorted(chosen.values())


def extract_muhurtham_events(documents: list[dict]) -> list[CalendarEvent]:
    """Build Subha Muhurtham events with timing DESCRIPTION when available."""
    events: list[CalendarEvent] = []
    seen: set[str] = set()
    for document in documents:
        iso = document["date"]
        for icon in document.get("icons") or []:
            if icon.get("id") != "suba_muhurtham":
                continue
            icon_id = "suba_muhurtham"
            summary = _label_for_icon(icon, "சுபமுகூர்த்தம்")
            uid = _uid(icon_id, iso)
            if uid in seen:
                continue
            seen.add(uid)
            events.append(
                CalendarEvent(
                    iso=iso,
                    icon_id=icon_id,
                    summary=summary,
                    description=muhurtham_description(document),
                )
            )
    return sorted(events)


def merge_events(*groups: list[CalendarEvent]) -> list[CalendarEvent]:
    """Union event lists, deduplicating by UID while preserving sort order."""
    seen: set[str] = set()
    merged: list[CalendarEvent] = []
    for group in groups:
        for event in group:
            uid = _uid(event.icon_id, event.iso)
            if uid in seen:
                continue
            seen.add(uid)
            merged.append(event)
    return sorted(merged)


def render_vevent(event: CalendarEvent) -> str:
    """Serialize one VEVENT block (without trailing calendar CRLF)."""
    start = _iso_to_date(event.iso)
    end = start + timedelta(days=1)
    lines = [
        "BEGIN:VEVENT",
        f"UID:{_uid(event.icon_id, event.iso)}",
        f"DTSTAMP:{DTSTAMP}",
        f"DTSTART;VALUE=DATE:{_ymd(start)}",
        f"DTEND;VALUE=DATE:{_ymd(end)}",
        f"SUMMARY:{escape_text(event.summary)}",
        f"URL:{_day_url(event.iso)}",
    ]
    if event.description:
        lines.append(f"DESCRIPTION:{escape_text(event.description)}")
    lines.append("END:VEVENT")
    return CRLF.join(fold_line(line) for line in lines)


def render_calendar(events: list[CalendarEvent], *, cal_name: str) -> bytes:
    """Serialize a full VCALENDAR document as CRLF bytes."""
    header = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        f"PRODID:{PRODID}",
        "CALSCALE:GREGORIAN",
        "METHOD:PUBLISH",
        f"X-WR-CALNAME:{escape_text(cal_name)}",
        "X-WR-TIMEZONE:Asia/Kolkata",
    ]
    body = [render_vevent(event) for event in events]
    footer = ["END:VCALENDAR"]
    text = CRLF.join(
        [*(fold_line(line) for line in header), *body, *footer]
    )
    if not text.endswith(CRLF):
        text += CRLF
    return text.encode("utf-8")


def build_feed_payloads(documents: list[dict]) -> dict[str, bytes]:
    """Build the four committed feed byte payloads from day documents."""
    holidays = extract_govt_events(documents)
    festivals = extract_festival_events(documents)
    muhurtham = extract_muhurtham_events(documents)
    combined = merge_events(holidays, festivals, muhurtham)
    return {
        "naalmani-2027-holidays.ics": render_calendar(
            holidays, cal_name=CAL_NAMES["naalmani-2027-holidays.ics"]
        ),
        "naalmani-2027-festivals.ics": render_calendar(
            festivals, cal_name=CAL_NAMES["naalmani-2027-festivals.ics"]
        ),
        "naalmani-2027-muhurtham.ics": render_calendar(
            muhurtham, cal_name=CAL_NAMES["naalmani-2027-muhurtham.ics"]
        ),
        "naalmani-2027-all.ics": render_calendar(
            combined, cal_name=CAL_NAMES["naalmani-2027-all.ics"]
        ),
    }


def write_feeds(destination: Path, documents: list[dict]) -> Path:
    """Write feed files under ``destination/feeds`` and return that directory."""
    feeds_dir = destination / "feeds"
    feeds_dir.mkdir(parents=True, exist_ok=True)
    for name, payload in build_feed_payloads(documents).items():
        (feeds_dir / name).write_bytes(payload)
    return feeds_dir


def headers_file() -> str:
    """Return Cloudflare Workers Static Assets ``_headers`` contents."""
    return (
        "/feeds/*.ics\n"
        "  Content-Type: text/calendar; charset=utf-8\n"
        "  Cache-Control: public, max-age=3600\n"
    )


def expected_counts(documents: list[dict]) -> dict[str, int]:
    """Return expected VEVENT counts from the ICS extractors."""
    holidays = extract_govt_events(documents)
    festivals = extract_festival_events(documents)
    muhurtham = extract_muhurtham_events(documents)
    return {
        "naalmani-2027-holidays.ics": len(holidays),
        "naalmani-2027-festivals.ics": len(festivals),
        "naalmani-2027-muhurtham.ics": len(muhurtham),
        "naalmani-2027-all.ics": len(merge_events(holidays, festivals, muhurtham)),
    }


def count_vevents(payload: bytes) -> int:
    """Count VEVENT blocks in an ICS payload."""
    return payload.count(b"BEGIN:VEVENT")

