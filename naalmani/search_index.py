"""Deterministic 2027 festival / holiday / muhurtham search index."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from datetime import date

from naalmani.directories import (
    MONTH_EN,
    MUHURTHAM_CATEGORIES,
    muhurtham_kind_for_icon_id,
)
from naalmani.ics_feeds import muhurtham_description

YEAR = 2027
SEARCH_INDEX_HREF = "/assets/search-index-2027.json"

TAMIL_MONTH_ALIASES: dict[str, tuple[str, ...]] = {
    "சித்திரை": ("chithirai", "chitirai"),
    "வைகாசி": ("vaikasi", "vaigasi"),
    "ஆனி": ("aani", "ani"),
    "ஆடி": ("aadi", "adi"),
    "ஆவணி": ("avani", "aavani"),
    "புரட்டாசி": ("purattasi", "puratasi"),
    "ஐப்பசி": ("aippasi", "aipasi", "aipassi"),
    "கார்த்திகை": ("karthigai", "krithigai", "kritigai", "karthikai"),
    "மார்கழி": ("margazhi", "margali"),
    "தை": ("thai", "tai"),
    "மாசி": ("masi", "maasi"),
    "பங்குனி": ("panguni",),
}

ICON_ALIASES: dict[str, tuple[str, ...]] = {
    "thai_pongal": ("pongal", "thai pongal", "thaipongal"),
    "maattu_pongal": ("pongal", "maattu pongal", "mattu pongal"),
    "uzhavar_thirunal": ("pongal", "kaanum pongal", "uzhavar"),
    "bhogi": ("bhogi", "boghi"),
    "deepavali": ("deepavali", "diwali", "deepawali"),
    "amavasai_disc": ("amavasai", "amavasya", "amaavasai"),
    "sarva_amavasai": ("amavasai", "amavasya"),
    "pournami_circle": ("pournami", "purnima", "poornima"),
    "pradosham": ("pradosham", "pradosha"),
    "ekadashi": ("ekadashi", "ekadasi", "ekadash"),
    "smartha_ekadashi": ("ekadashi", "ekadasi", "ekadash"),
    "vaishnava_ekadashi": ("ekadashi", "ekadasi", "ekadash"),
    "sarva_ekadashi": ("ekadashi", "ekadasi", "ekadash"),
    "sashti": ("sashti", "shashti", "sashti"),
    "sankatahara_chathurthi": ("chathurthi", "chaturthi"),
    "karthigai_star": ("karthigai", "krithigai", "kritigai"),
    "suba_muhurtham": (
        "muhurtham",
        "muhurtam",
        "subha muhurtham",
        "suba muhurtham",
        "முகூர்த்தம்",
        "சுபமுகூர்த்தம்",
    ),
    "govt_holiday_emblem": ("holiday", "government holiday", "govt"),
}

CATEGORY_ALIASES: dict[str, tuple[str, ...]] = {
    "holiday": ("holiday", "holidays", "விடுமுறை", "அரசு விடுமுறை"),
    "festival": ("festival", "festivals", "பண்டிகை", "பண்டிகைகள்"),
    "muhurtham": (
        "muhurtham",
        "muhurtam",
        "subha muhurtham",
        "முகூர்த்தம்",
        "சுபமுகூர்த்தம்",
    ),
}

KIND_ALIASES: dict[str, tuple[str, ...]] = {
    "amavasai": ("amavasai", "amavasya", "அமாவாசை"),
    "pournami": ("pournami", "purnima", "poornima", "பௌர்ணமி"),
    "pradosham": ("pradosham", "pradosha", "பிரதோஷம்"),
    "ekadash": ("ekadashi", "ekadasi", "ekadash", "ஏகாதசி"),
    "sashti": ("sashti", "shashti", "சஷ்டி"),
    "chathurthi": ("chathurthi", "chaturthi", "சதுர்த்தி"),
    "karthigai": ("karthigai", "krithigai", "kritigai", "கார்த்திகை"),
    "suba_muhurtham": (
        "muhurtham",
        "muhurtam",
        "subha muhurtham",
        "suba muhurtham",
        "முகூர்த்தம்",
        "சுபமுகூர்த்தம்",
    ),
}

_ASCII_TOKEN_SPLIT = re.compile(r"[^a-zA-Z0-9]+")


@dataclass(frozen=True, order=True)
class SearchRecord:
    """One searchable observance derived from a day JSON icon."""

    iso: str
    category: str
    kind: str
    title_ta: str
    month_en: str
    date_en: str
    tamil_month: str
    tamil_day: str
    details: str
    href: str
    keywords: tuple[str, ...]


def _normalize_keyword(value: str) -> str:
    text = value.strip()
    if not text:
        return ""
    if re.fullmatch(r"-{3,}", text):
        return ""
    text = re.sub(r"-{3,}", " ", text).strip()
    if not text:
        return ""
    if any(ord(ch) > 127 for ch in text):
        return text
    return text.casefold()


def _add_keyword(bucket: list[str], seen: set[str], value: str) -> None:
    normalized = _normalize_keyword(value)
    if not normalized or normalized in seen:
        return
    seen.add(normalized)
    bucket.append(normalized)


def _add_tokenized(bucket: list[str], seen: set[str], value: str) -> None:
    _add_keyword(bucket, seen, value)
    if not value.strip():
        return
    if any(ord(ch) > 127 for ch in value):
        for part in value.split():
            _add_keyword(bucket, seen, part)
        return
    for part in _ASCII_TOKEN_SPLIT.split(value):
        _add_keyword(bucket, seen, part)


def build_keywords(
    *,
    iso: str,
    category: str,
    kind: str,
    title_ta: str,
    english_label: str,
    icon_id: str,
    month_en: str,
    tamil_month: str,
    tamil_day: str,
    details: str,
) -> tuple[str, ...]:
    """Build a deterministic lowercase / Tamil keyword list for matching."""
    bucket: list[str] = []
    seen: set[str] = set()
    day = date.fromisoformat(iso)
    _add_keyword(bucket, seen, iso)
    _add_keyword(bucket, seen, str(YEAR))
    _add_keyword(bucket, seen, f"{day.month:02d}")
    _add_keyword(bucket, seen, str(day.day))
    _add_keyword(bucket, seen, month_en)
    _add_tokenized(bucket, seen, title_ta)
    _add_tokenized(bucket, seen, english_label)
    _add_tokenized(bucket, seen, icon_id.replace("_", " "))
    _add_keyword(bucket, seen, icon_id)
    _add_keyword(bucket, seen, tamil_month)
    _add_keyword(bucket, seen, tamil_day)
    _add_tokenized(bucket, seen, details)
    for alias in CATEGORY_ALIASES.get(category, ()):
        _add_keyword(bucket, seen, alias)
    for alias in KIND_ALIASES.get(kind, ()):
        _add_keyword(bucket, seen, alias)
    for alias in ICON_ALIASES.get(icon_id, ()):
        _add_keyword(bucket, seen, alias)
    for alias in TAMIL_MONTH_ALIASES.get(tamil_month, ()):
        _add_keyword(bucket, seen, alias)
    if kind == "govt":
        _add_keyword(bucket, seen, "holiday")
        _add_keyword(bucket, seen, "அரசு விடுமுறை")
    return tuple(bucket)


def search_blob(keywords: tuple[str, ...] | list[str]) -> str:
    """Join keywords into a single ``data-search`` haystack string."""
    return " ".join(keywords)


def _tamil_parts(document: dict) -> tuple[str, str]:
    tamil = document.get("tamil") or {}
    month = str(tamil.get("month") or "").strip()
    day_value = tamil.get("day")
    day = "" if day_value is None else str(day_value).strip()
    return month, day


def _date_en(iso: str) -> tuple[str, str]:
    day = date.fromisoformat(iso)
    month_en = MONTH_EN[day.month]
    return month_en, f"{day.day} {month_en} {YEAR}"


def _label_ta(icon: dict, fallback: str) -> str:
    return (icon.get("tamil_label") or "").strip() or fallback


def extract_search_records(documents: list[dict]) -> list[SearchRecord]:
    """Build sorted search records for holidays, festivals, and muhurtham."""
    records: list[SearchRecord] = []
    seen: set[tuple[str, str, str, str]] = set()
    label_by_kind = {
        key: label_ta for key, label_ta, _en, _i18n in MUHURTHAM_CATEGORIES
    }

    for document in documents:
        iso = document["date"]
        month_en, date_en = _date_en(iso)
        tamil_month, tamil_day = _tamil_parts(document)
        href = f"/{iso}/"
        for icon in document.get("icons") or []:
            icon_id = (icon.get("id") or "").strip()
            if not icon_id:
                continue
            english_label = (icon.get("english_label") or "").strip()
            category: str | None = None
            kind: str | None = None
            details = ""
            fallback = icon_id

            if icon_id == "govt_holiday_emblem":
                category = "holiday"
                kind = "govt"
                fallback = "அரசு விடுமுறை"
            elif icon.get("render_tier") == "tier_3_festival":
                category = "festival"
                kind = "festival"
            else:
                muh_kind = muhurtham_kind_for_icon_id(icon_id)
                if muh_kind is not None:
                    category = "muhurtham"
                    kind = muh_kind
                    fallback = label_by_kind[muh_kind]
                    if muh_kind == "suba_muhurtham":
                        details = muhurtham_description(document)

            if category is None or kind is None:
                continue

            title_ta = _label_ta(icon, fallback)
            key = (iso, category, kind, title_ta)
            if key in seen:
                continue
            seen.add(key)
            keywords = build_keywords(
                iso=iso,
                category=category,
                kind=kind,
                title_ta=title_ta,
                english_label=english_label,
                icon_id=icon_id,
                month_en=month_en,
                tamil_month=tamil_month,
                tamil_day=tamil_day,
                details=details,
            )
            records.append(
                SearchRecord(
                    iso=iso,
                    category=category,
                    kind=kind,
                    title_ta=title_ta,
                    month_en=month_en,
                    date_en=date_en,
                    tamil_month=tamil_month,
                    tamil_day=tamil_day,
                    details=details,
                    href=href,
                    keywords=keywords,
                )
            )
    return sorted(records)


def record_to_json_object(record: SearchRecord) -> dict:
    """Serialize one record with stable key order for the public index."""
    return {
        "iso": record.iso,
        "month_en": record.month_en,
        "date_en": record.date_en,
        "tamil_month": record.tamil_month,
        "tamil_day": record.tamil_day,
        "title_ta": record.title_ta,
        "category": record.category,
        "kind": record.kind,
        "details": record.details,
        "href": record.href,
        "keywords": list(record.keywords),
    }


def search_index_json(records: list[SearchRecord]) -> str:
    """Serialize search records as a deterministic top-level JSON array."""
    payload = [record_to_json_object(record) for record in records]
    return json.dumps(payload, ensure_ascii=False, indent=2) + "\n"


def write_search_index(destination, documents: list[dict]):
    """Write ``assets/search-index-2027.json`` under ``destination``."""
    from pathlib import Path

    root = Path(destination)
    assets = root / "assets"
    assets.mkdir(parents=True, exist_ok=True)
    records = extract_search_records(documents)
    path = assets / "search-index-2027.json"
    path.write_text(search_index_json(records), encoding="utf-8", newline="\n")
    return path


def matches_query(haystack: str, query: str) -> bool:
    """Return True when ``query`` is a case-insensitive substring of ``haystack``."""
    needle = query.strip()
    if not needle:
        return True
    if any(ord(ch) > 127 for ch in needle):
        return needle in haystack
    return needle.casefold() in haystack.casefold()


__all__ = [
    "SEARCH_INDEX_HREF",
    "SearchRecord",
    "build_keywords",
    "extract_search_records",
    "matches_query",
    "record_to_json_object",
    "search_blob",
    "search_index_json",
    "write_search_index",
]
