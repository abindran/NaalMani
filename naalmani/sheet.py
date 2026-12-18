"""Turn scraped JSON, or a hand-written sheet document, into render data.

A scrape document keeps today's table under ``server_today`` when it does
not belong to the requested date. This module never copies that table onto
another day.
"""

from __future__ import annotations

import re

RASIS: tuple[tuple[str, str], ...] = (
    ("mesham", "மேஷம்"),
    ("rishabam", "ரிஷபம்"),
    ("mithunam", "மிதுனம்"),
    ("katakam", "கடகம்"),
    ("simmam", "சிம்மம்"),
    ("kanni", "கன்னி"),
    ("thulam", "துலாம்"),
    ("viruchigam", "விருச்சி"),
    ("dhanusu", "தனுசு"),
    ("makaram", "மகரம்"),
    ("kumbam", "கும்பம்"),
    ("meenam", "மீனம்"),
)

CHART_CELLS: tuple[tuple[str, int, int], ...] = (
    ("meenam", 1, 1),
    ("mesham", 2, 1),
    ("rishabam", 3, 1),
    ("mithunam", 4, 1),
    ("kumbam", 1, 2),
    ("katakam", 4, 2),
    ("makaram", 1, 3),
    ("simmam", 4, 3),
    ("dhanusu", 1, 4),
    ("viruchigam", 2, 4),
    ("thulam", 3, 4),
    ("kanni", 4, 4),
)


def document_to_sheet(data: dict) -> dict:
    """Accept either a scrape document or a sheet document."""
    if "requested" in data and "source" in data:
        return to_sheet(data)
    if "date" not in data:
        raise ValueError("JSON is neither a scrape result nor a sheet document.")
    return data


def to_sheet(scraped: dict) -> dict:
    """Map scrape JSON to sheet fields. A mismatched table contributes nothing."""
    requested = scraped["requested"]
    panchangam = scraped.get("panchangam") or {}
    tamil_date = panchangam.get("tamil_date") or {}
    summary: list[str] = []
    for key, prefix in (
        ("thithi", ""),
        ("star", ""),
        ("naal", "நாள்: "),
        ("today", ""),
    ):
        text = _text(panchangam.get(key))
        if text:
            summary.append(f"{prefix}{text}" if prefix else text)

    sraardha = _text(panchangam.get("sraardha_thithi"))
    sunrise = _strip_meridiem(_text(panchangam.get("sunrise")))
    return {
        "date": requested["date"],
        "weekday_ta": tamil_date.get("weekday_ta") or requested.get("weekday_ta"),
        "month_ta": requested.get("month_ta"),
        "quote": None,
        "tamil": {
            "year": tamil_date.get("year"),
            "month": tamil_date.get("month"),
            "day": tamil_date.get("day"),
        },
        "hijri": {"month": None, "day": None},
        "summary": summary,
        "strip": {
            "sunrise": f"சூ.உ. {sunrise}" if sunrise else None,
            "lagna": _text(panchangam.get("lagnam")),
            "thithi": f"திதி: {sraardha}" if sraardha else None,
        },
        "gowri_nalla_neram": _times(panchangam.get("gowri_nalla_neram")),
        "nalla_neram": _times(panchangam.get("nalla_neram")),
        "soolam": _tamil_name(panchangam.get("soolam")),
        "parigaram": _tamil_name(panchangam.get("parigaram")),
        "karanam": None,
        "raahu_kaalam": _text(panchangam.get("raahu_kaalam")),
        "kuligai": _text(panchangam.get("kuligai")),
        "yemagandam": _text(panchangam.get("yemagandam")),
        "note": _text(panchangam.get("subakariyam")),
        "rasi_palan": {},
        "chandirashtamam": _text(panchangam.get("chandirashtamam")),
        "rasi_chart": {},
        "data_from": "panchangam" if scraped.get("panchangam") else "date-only",
    }


def _text(block) -> str | None:
    if not block:
        return None
    if isinstance(block, str):
        text = block.strip()
        return text or None
    text = (block.get("text") or "").strip()
    return text or None


def _tamil_name(block) -> str | None:
    if not block:
        return None
    if isinstance(block, str):
        return block.strip() or None
    return (block.get("ta") or block.get("text") or "").strip() or None


def _times(block) -> dict[str, str | None]:
    if not isinstance(block, dict):
        return {"morning": None, "evening": None}
    return {"morning": block.get("morning"), "evening": block.get("evening")}


def _strip_meridiem(text: str | None) -> str | None:
    if not text:
        return None
    short = re.sub(r"\s*(கா|மா)\s*/\s*(AM|PM)\s*$", "", text, flags=re.I).strip()
    return short or None
