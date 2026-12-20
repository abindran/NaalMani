#!/usr/bin/env python3
"""Build catalog, day icons, and original SVG assets for 004-sheet-holiday-icons."""

from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG_SRC = ROOT / "data" / "icons" / "icon_catalog_2027.json"
DAILY_SRC = ROOT / "data" / "icons" / "daily_icons_2027.json"
DATA_2027 = ROOT / "data" / "2027"
TIER1 = ROOT / "data" / "icons" / "tier1"
TIER2 = ROOT / "data" / "icons" / "tier2"
TIER3 = ROOT / "data" / "icons" / "tier3"

# Catalog ids → Spec REQ-ICON-006 canonical ids
TIER3_RENAME = {
    "bhogi_pandigai": "bhogi",
    "thai_pongal": "thai_pongal",
    "maattu_pongal": "maattu_pongal",
    "thiruvalluvar_thinam": "thiruvalluvar_day",
    "uzhavar_thirunaal": "uzhavar_thirunal",
    "thaipusam": "thaipusam",
    "india_republic_day": "republic_day",
    "maha_sivarathiri": "maha_shivaratri",
    "ramalan_pandigai": "ramzan",
    "holi_pandigai": "holi",
    "punitha_velli": "good_friday",
    "easter": "easter",
    "ugadi_telugu_varuda_pirappu": "ugadi",
    "ambedkar_pirantha_naal": "ambedkar_birthday",
    "tamil_puthandu": "tamil_new_year",
    "mahaveer_jayanthi": "mahavir_jayanti",
    "may_day": "may_day",
    "bakrid_pandigai": "bakrid",
    "moharam_pandigai": "muharram",
    "india_independence_day": "independence_day",
    "meeladi_nabi": "milad_un_nabi",
    "gokulashtami": "gokulashtami",
    "sri_vinayagar_chathurthi": "vinayagar_chaturthi",
    "onam_pandigai": "onam",
    "gandhi_jayanthi": "gandhi_jayanthi",
    "aayudha_poojai": "ayudha_poojai",
    "saraswathi_poojai": "saraswathi_poojai",
    "vijayadasami": "vijayadashami",
    "deepavali": "deepavali",
    "thiruvannamalai_deepam": "thiruvannamalai_karthigai_deepam",
    "christmas": "christmas",
}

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

KIND_ORDER = {"emblem": 0, "badge": 1, "illustration": 2}
TIER_ORDER = {
    "tier_1_badge": 0,
    "tier_2_observance": 1,
    "tier_3_festival": 2,
    "tier_4_label_badge": 3,
}

# Palette (print sheet)
NAVY = "#1B2A6B"
VERMILION = "#C4352A"
VERMILION_DEEP = "#8E1E16"
GREEN = "#085C34"
GOLD = "#F6C85A"
SAFFRON = "#E8A317"
PAPER = "#FBF4E6"
SURFACE = "#FFFDF8"
MAGENTA = "#A01462"
INK = "#1A1A1A"


def rename_id(icon_id: str) -> str:
    return TIER3_RENAME.get(icon_id, icon_id)


def asset_for(entry: dict) -> str | None:
    tier = entry["render_tier"]
    icon_id = entry["id"]
    if tier == "tier_1_badge":
        return f"tier1/{icon_id}.svg"
    if tier == "tier_2_observance":
        return f"tier2/{icon_id}.svg"
    if tier == "tier_3_festival":
        return f"tier3/{icon_id}.svg"
    return None


def sort_icons(entries: list[dict]) -> list[dict]:
    return sorted(
        entries,
        key=lambda item: (
            KIND_ORDER[item["kind"]],
            TIER_ORDER[item["render_tier"]],
        ),
    )


def build_catalog() -> list[dict]:
    raw = json.loads(CATALOG_SRC.read_text(encoding="utf-8"))
    mapped: dict[str, dict] = {}
    for old in raw["icons"]:
        new_id = rename_id(old["id"])
        entry = {
            "id": new_id,
            "kind": old["kind"],
            "render_tier": old["render_tier"],
            "tamil_label": old["tamil_label"],
            "english_label": old["english_label"],
            "asset": None,
            "visual_description": old.get("visual_description") or "",
        }
        if new_id == "deepavali":
            entry["tamil_label"] = "தீபாவளி"
        if new_id == "thiruvannamalai_karthigai_deepam":
            entry["tamil_label"] = "கார்த்திகை தீபம்"
        entry["asset"] = asset_for(entry)
        mapped[new_id] = entry

    if len(mapped) != 128:
        raise SystemExit(f"catalog id count broken: {len(mapped)}")
    tier3 = [
        item["id"] for item in mapped.values() if item["render_tier"] == "tier_3_festival"
    ]
    if sorted(tier3) != sorted(SPEC_TIER3):
        raise SystemExit(f"tier3 mismatch:\n{sorted(tier3)}\nvs\n{sorted(SPEC_TIER3)}")
    tier4 = [
        item for item in mapped.values() if item["render_tier"] == "tier_4_label_badge"
    ]
    tier4.sort(key=lambda item: item["id"])
    out = (
        [mapped[icon_id] for icon_id in SPEC_TIER1]
        + [mapped[icon_id] for icon_id in SPEC_TIER2]
        + [mapped[icon_id] for icon_id in SPEC_TIER3]
        + tier4
    )
    catalog = {
        "year": 2027,
        "icon_count": 128,
        "render_tier_counts": {
            "tier_1_badge": 12,
            "tier_2_observance": 5,
            "tier_3_festival": 31,
            "tier_4_label_badge": 80,
        },
        "icons": out,
    }
    CATALOG_SRC.write_text(
        json.dumps(catalog, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return out


def populate_days(catalog: list[dict]) -> None:
    by_id = {item["id"]: item for item in catalog}
    daily = json.loads(DAILY_SRC.read_text(encoding="utf-8"))
    hist: Counter[int] = Counter()
    used: set[str] = set()
    for day, payload in daily.items():
        path = DATA_2027 / f"{day}.json"
        doc = json.loads(path.read_text(encoding="utf-8"))
        icons = []
        for stub in payload.get("icons") or []:
            icon_id = rename_id(stub["id"])
            meta = by_id[icon_id]
            icons.append(
                {
                    "id": icon_id,
                    "kind": meta["kind"],
                    "render_tier": meta["render_tier"],
                    "tamil_label": meta["tamil_label"],
                    "english_label": meta["english_label"],
                }
            )
            used.add(icon_id)
        icons = sort_icons(icons)
        # Stable within same kind+tier: preserve prior relative order among equals
        # sort_icons is stable for equal keys only if we don't re-sort; Python sort is stable
        # but we rebuild from stub order after rename — re-apply stable group sort:
        indexed = list(enumerate(icons))
        indexed.sort(
            key=lambda pair: (
                KIND_ORDER[pair[1]["kind"]],
                TIER_ORDER[pair[1]["render_tier"]],
                pair[0],
            )
        )
        icons = [item for _, item in indexed]
        doc["icons"] = icons
        doc["banner_notes"] = list(payload.get("banner_notes") or [])
        path.write_text(
            json.dumps(doc, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        hist[len(icons)] += 1

    expected = {0: 94, 1: 139, 2: 89, 3: 29, 4: 11, 5: 3}
    if dict(hist) != expected:
        raise SystemExit(f"histogram mismatch: {dict(hist)} vs {expected}")
    if len(used) != 128:
        missing = sorted(set(by_id) - used)
        raise SystemExit(f"used {len(used)} icons; missing {missing[:20]}")
    DAILY_SRC.unlink()


def svg(body: str, size: int = 120) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}" '
        f'width="{size}" height="{size}" fill="none">'
        f"{body}</svg>\n"
    )


def write_svg(path: Path, body: str, size: int = 120) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(svg(body, size), encoding="utf-8")


def tier1_art() -> None:
    arts: dict[str, str] = {}
    # Ashoka-inspired lion capital (original geometric emblem)
    arts["govt_holiday_emblem"] = f"""
<circle cx="60" cy="60" r="54" fill="{PAPER}" stroke="{NAVY}" stroke-width="3"/>
<path d="M30 78h60M36 78c0-10 8-18 24-22 16 4 24 12 24 22" stroke="{NAVY}" stroke-width="2.5" fill="none"/>
<path d="M48 52c0-8 5-14 12-14s12 6 12 14c0 4-2 8-5 10h-14c-3-2-5-6-5-10z" fill="{NAVY}"/>
<path d="M38 56c-2-8 2-16 10-18M82 56c2-8-2-16-10-18" stroke="{NAVY}" stroke-width="2.5" fill="none"/>
<circle cx="60" cy="34" r="5" fill="{VERMILION}"/>
<path d="M52 86h16M56 86v8M64 86v8" stroke="{NAVY}" stroke-width="2"/>
"""
    # Tamil Nadu temple gopuram emblem
    arts["tamilnadu_day_emblem"] = f"""
<circle cx="60" cy="60" r="54" fill="{PAPER}" stroke="{NAVY}" stroke-width="3"/>
<path d="M40 88h40V70l-8-10h-24l-8 10z" fill="{NAVY}"/>
<path d="M48 60h24l-4-14h-16z" fill="{NAVY}"/>
<path d="M54 46h12l-3-12h-6z" fill="{VERMILION}"/>
<circle cx="60" cy="28" r="4" fill="{GOLD}"/>
<path d="M44 88v6M76 88v6M60 88v8" stroke="{GREEN}" stroke-width="2"/>
"""
    arts["karinaal_sun"] = f"""
<circle cx="60" cy="60" r="22" fill="{SAFFRON}" stroke="{VERMILION_DEEP}" stroke-width="2"/>
<g stroke="{SAFFRON}" stroke-width="4" stroke-linecap="round">
  <path d="M60 18v14M60 88v14M18 60h14M88 60h14"/>
  <path d="M30 30l10 10M80 80l10 10M80 30l-10 10M30 80l10-10"/>
</g>
<circle cx="60" cy="60" r="10" fill="{GOLD}"/>
"""
    arts["navami_triangle"] = f"""
<path d="M60 22 L98 92 H22 Z" fill="{NAVY}" stroke="{NAVY}" stroke-width="2" stroke-linejoin="round"/>
"""
    arts["ashtami_square"] = f"""
<rect x="28" y="28" width="64" height="64" rx="4" fill="{NAVY}"/>
"""
    arts["karthigai_star"] = f"""
<path d="M60 16 L68 48 L102 48 L74 68 L84 100 L60 80 L36 100 L46 68 L18 48 L52 48 Z"
  fill="{NAVY}" stroke="{NAVY}" stroke-linejoin="round"/>
"""
    arts["amavasai_disc"] = f"""
<circle cx="60" cy="60" r="36" fill="{INK}"/>
"""
    arts["pournami_circle"] = f"""
<circle cx="60" cy="60" r="36" fill="{PAPER}" stroke="{NAVY}" stroke-width="5"/>
"""
    arts["chandra_darisanam"] = f"""
<path d="M72 28a34 34 0 1 0 0 64 28 28 0 1 1 0-64z" fill="{NAVY}"/>
"""
    arts["pradosham_nandi"] = f"""
<ellipse cx="60" cy="78" rx="28" ry="14" fill="{NAVY}"/>
<path d="M40 70c0-22 10-40 20-40s20 18 20 40" fill="{NAVY}"/>
<path d="M52 36c-6-10-2-18 8-20 8 4 10 12 6 20" fill="{NAVY}"/>
<path d="M68 36c6-10 2-18-8-20-8 4-10 12-6 20" fill="{NAVY}"/>
<circle cx="54" cy="52" r="3" fill="{PAPER}"/>
<circle cx="66" cy="52" r="3" fill="{PAPER}"/>
"""
    arts["ekadashi_icon"] = f"""
<circle cx="60" cy="60" r="40" fill="{PAPER}" stroke="{NAVY}" stroke-width="4"/>
<path d="M60 28v64M36 48h48M40 72h40" stroke="{NAVY}" stroke-width="4" stroke-linecap="round"/>
<circle cx="60" cy="60" r="8" fill="{VERMILION}"/>
"""
    arts["thiruvonam_icon"] = f"""
<path d="M60 20c18 10 28 28 28 48 0 8-4 16-12 22H44c-8-6-12-14-12-22 0-20 10-38 28-48z"
  fill="{NAVY}"/>
<path d="M48 70c4 8 8 12 12 12s8-4 12-12" stroke="{GOLD}" stroke-width="3" fill="none"/>
<circle cx="60" cy="48" r="6" fill="{GOLD}"/>
"""
    for icon_id in SPEC_TIER1:
        write_svg(TIER1 / f"{icon_id}.svg", arts[icon_id], 120)


def tier2_art() -> None:
    arts: dict[str, str] = {}
    arts["suba_muhurtham"] = f"""
<rect x="8" y="8" width="104" height="104" rx="12" fill="{SURFACE}" stroke="{NAVY}" stroke-width="2"/>
<path d="M36 78c0-16 8-28 18-34 10 6 18 18 18 34" fill="{NAVY}"/>
<path d="M48 78c0-12 6-20 12-24 6 4 12 12 12 24" fill="{VERMILION}"/>
<path d="M42 50c8-4 14-4 22 0" stroke="{GOLD}" stroke-width="3" fill="none"/>
<path d="M50 44c6 2 10 2 16 0" stroke="{GOLD}" stroke-width="2" fill="none"/>
<circle cx="52" cy="58" r="2.5" fill="{PAPER}"/>
<circle cx="68" cy="58" r="2.5" fill="{PAPER}"/>
"""
    arts["sarva_ekadashi"] = f"""
<rect x="8" y="8" width="104" height="104" rx="12" fill="{SURFACE}" stroke="{NAVY}" stroke-width="2"/>
<path d="M30 92h60V70l-10-14H40L30 70z" fill="{NAVY}"/>
<path d="M42 56h36l-6-16H48z" fill="{NAVY}"/>
<path d="M52 40h16l-4-14h-8z" fill="{VERMILION}"/>
<circle cx="60" cy="22" r="5" fill="{GOLD}"/>
<path d="M48 92v8M72 92v8M60 92v10" stroke="{GREEN}" stroke-width="3"/>
"""
    arts["pradosham"] = f"""
<rect x="8" y="8" width="104" height="104" rx="12" fill="{SURFACE}" stroke="{NAVY}" stroke-width="2"/>
<ellipse cx="60" cy="88" rx="32" ry="12" fill="{NAVY}"/>
<path d="M38 80c2-28 14-48 22-48s20 20 22 48" fill="{NAVY}"/>
<path d="M50 40c-8-14-2-24 10-26 10 6 12 16 8 26" fill="{NAVY}"/>
<path d="M70 40c8-14 2-24-10-26-10 6-12 16-8 26" fill="{NAVY}"/>
<circle cx="52" cy="60" r="3.5" fill="{PAPER}"/>
<circle cx="68" cy="60" r="3.5" fill="{PAPER}"/>
<path d="M56 70h8" stroke="{GOLD}" stroke-width="2"/>
"""
    arts["chathurthi_viratham"] = f"""
<rect x="8" y="8" width="104" height="104" rx="12" fill="{SURFACE}" stroke="{NAVY}" stroke-width="2"/>
<path d="M34 92h52c2-20-4-36-14-44-4-18-20-26-26-10-12 6-18 24-12 54z" fill="{NAVY}"/>
<path d="M58 36c10-2 22 6 24 18" stroke="{NAVY}" stroke-width="8" stroke-linecap="round" fill="none"/>
<circle cx="52" cy="58" r="3" fill="{PAPER}"/>
<path d="M48 72h16c2 6 0 10-4 12h-8c-4-2-6-6-4-12z" fill="{GOLD}"/>
<path d="M40 48c-8-2-12 4-10 10" stroke="{GOLD}" stroke-width="3" fill="none"/>
"""
    arts["sashti_viratham"] = f"""
<rect x="8" y="8" width="104" height="104" rx="12" fill="{SURFACE}" stroke="{NAVY}" stroke-width="2"/>
<path d="M44 92h32c0-18-4-34-8-42-2-14-10-22-16-22s-14 8-16 22c-4 8-8 24-8 42z" fill="{NAVY}"/>
<path d="M60 28l4 18h-8z" fill="{VERMILION}"/>
<path d="M60 46v30" stroke="{GOLD}" stroke-width="3"/>
<path d="M60 58l14 8M60 66l12 10" stroke="{GOLD}" stroke-width="3" stroke-linecap="round"/>
<circle cx="54" cy="52" r="2.5" fill="{PAPER}"/>
<circle cx="66" cy="52" r="2.5" fill="{PAPER}"/>
"""
    for icon_id in SPEC_TIER2:
        write_svg(TIER2 / f"{icon_id}.svg", arts[icon_id], 120)


def festival_frame(inner: str) -> str:
    return (
        f'<rect x="6" y="6" width="108" height="108" rx="14" fill="{SURFACE}" '
        f'stroke="{NAVY}" stroke-width="2.5"/>{inner}'
    )


def tier3_art() -> None:
    arts: dict[str, str] = {}
    arts["bhogi"] = festival_frame(f"""
<path d="M40 88c4-24 12-40 20-48 8 8 16 24 20 48" fill="{VERMILION}"/>
<path d="M48 88c2-14 6-24 12-30 6 6 10 16 12 30" fill="{SAFFRON}"/>
<circle cx="60" cy="36" r="8" fill="{GOLD}"/>
<path d="M34 92h52" stroke="{NAVY}" stroke-width="4" stroke-linecap="round"/>
""")
    arts["thai_pongal"] = festival_frame(f"""
<path d="M36 78h48v14H36z" fill="{NAVY}"/>
<path d="M42 58h36c2 8 2 16 0 20H42c-2-4-2-12 0-20z" fill="{VERMILION}"/>
<path d="M54 42c0-10 12-10 12 0v16H54z" fill="{NAVY}"/>
<path d="M48 50h24" stroke="{GOLD}" stroke-width="4" stroke-linecap="round"/>
<circle cx="60" cy="34" r="6" fill="{SAFFRON}"/>
""")
    arts["maattu_pongal"] = festival_frame(f"""
<ellipse cx="60" cy="86" rx="30" ry="12" fill="{NAVY}"/>
<path d="M36 78c4-28 16-44 24-44s20 16 24 44" fill="{NAVY}"/>
<path d="M48 42c-10-12-4-22 8-24 10 4 14 14 10 24" fill="{NAVY}"/>
<path d="M72 42c10-12 4-22-8-24-10 4-14 14-10 24" fill="{NAVY}"/>
<path d="M50 70h20" stroke="{GOLD}" stroke-width="3"/>
<circle cx="52" cy="60" r="3" fill="{PAPER}"/>
<circle cx="68" cy="60" r="3" fill="{PAPER}"/>
""")
    arts["thiruvalluvar_day"] = festival_frame(f"""
<path d="M40 92c0-28 8-48 20-52 12 4 20 24 20 52" fill="{NAVY}"/>
<path d="M48 48c0-12 6-20 12-20s12 8 12 20c0 6-4 12-12 14-8-2-12-8-12-14z" fill="{NAVY}"/>
<path d="M44 70h32" stroke="{GOLD}" stroke-width="3"/>
<path d="M52 40h16" stroke="{VERMILION}" stroke-width="3"/>
""")
    arts["uzhavar_thirunal"] = festival_frame(f"""
<path d="M28 86h64l-8-28H36z" fill="{GREEN}"/>
<path d="M50 58h20v-18l-10-12-10 12z" fill="{NAVY}"/>
<path d="M40 86v10M80 86v10M60 58v28" stroke="{NAVY}" stroke-width="3"/>
<path d="M34 48c10-16 30-16 40 0" stroke="{SAFFRON}" stroke-width="3" fill="none"/>
""")
    arts["thaipusam"] = festival_frame(f"""
<path d="M44 92h32c0-20-4-36-8-44-2-14-8-20-12-20s-10 6-12 20c-4 8-8 24-8 44z" fill="{NAVY}"/>
<path d="M60 28v20" stroke="{GOLD}" stroke-width="4"/>
<path d="M48 36h24" stroke="{GOLD}" stroke-width="3"/>
<path d="M60 48l16 10M60 56l14 12" stroke="{VERMILION}" stroke-width="3" stroke-linecap="round"/>
<circle cx="54" cy="52" r="2.5" fill="{PAPER}"/>
<circle cx="66" cy="52" r="2.5" fill="{PAPER}"/>
""")
    arts["republic_day"] = festival_frame(f"""
<circle cx="60" cy="60" r="34" fill="{PAPER}" stroke="{NAVY}" stroke-width="3"/>
<circle cx="60" cy="60" r="22" fill="none" stroke="{SAFFRON}" stroke-width="3"/>
<circle cx="60" cy="60" r="8" fill="{NAVY}"/>
<g stroke="{NAVY}" stroke-width="2">
  <path d="M60 38v44M38 60h44M45 45l30 30M75 45l-30 30"/>
</g>
""")
    arts["maha_shivaratri"] = festival_frame(f"""
<path d="M60 24c16 12 24 28 24 48 0 14-10 28-24 34-14-6-24-20-24-34 0-20 8-36 24-48z" fill="{NAVY}"/>
<path d="M48 56c4 8 8 12 12 12s8-4 12-12" stroke="{GOLD}" stroke-width="3" fill="none"/>
<path d="M60 48v28" stroke="{PAPER}" stroke-width="3"/>
<circle cx="60" cy="42" r="5" fill="{VERMILION}"/>
""")
    arts["ramzan"] = festival_frame(f"""
<path d="M70 30a34 34 0 1 0 0 60 28 28 0 1 1 0-60z" fill="{NAVY}"/>
<path d="M78 34l4 10 10 2-8 7 2 10-8-5-8 5 2-10-8-7 10-2z" fill="{GOLD}"/>
""")
    arts["holi"] = festival_frame(f"""
<circle cx="44" cy="48" r="16" fill="{VERMILION}" fill-opacity="0.85"/>
<circle cx="72" cy="44" r="14" fill="{GREEN}" fill-opacity="0.85"/>
<circle cx="60" cy="70" r="18" fill="{MAGENTA}" fill-opacity="0.8"/>
<circle cx="78" cy="72" r="12" fill="{SAFFRON}" fill-opacity="0.9"/>
<circle cx="40" cy="74" r="10" fill="{NAVY}" fill-opacity="0.7"/>
""")
    arts["good_friday"] = festival_frame(f"""
<path d="M60 24v72" stroke="{NAVY}" stroke-width="8" stroke-linecap="round"/>
<path d="M38 48h44" stroke="{NAVY}" stroke-width="8" stroke-linecap="round"/>
<circle cx="60" cy="48" r="5" fill="{VERMILION}"/>
""")
    arts["easter"] = festival_frame(f"""
<ellipse cx="60" cy="64" rx="24" ry="30" fill="{PAPER}" stroke="{NAVY}" stroke-width="3"/>
<path d="M42 58c8-4 28-4 36 0M44 72c10 4 22 4 32 0" stroke="{VERMILION}" stroke-width="3" fill="none"/>
<path d="M60 34c8-12 22-10 22 2" stroke="{GREEN}" stroke-width="3" fill="none"/>
""")
    arts["ugadi"] = festival_frame(f"""
<path d="M36 88c8-28 16-48 24-56 8 8 16 28 24 56" fill="{GREEN}"/>
<path d="M48 88c4-16 8-28 12-34 4 6 8 18 12 34" fill="{SAFFRON}"/>
<circle cx="52" cy="50" r="5" fill="{VERMILION}"/>
<circle cx="70" cy="46" r="5" fill="{GOLD}"/>
<path d="M34 92h52" stroke="{NAVY}" stroke-width="4"/>
""")
    arts["ambedkar_birthday"] = festival_frame(f"""
<path d="M40 92c0-26 8-44 20-48 12 4 20 22 20 48" fill="{NAVY}"/>
<path d="M48 50c0-12 6-20 12-20s12 8 12 20-6 16-12 16-12-4-12-16z" fill="{NAVY}"/>
<path d="M42 70h36" stroke="{GOLD}" stroke-width="4"/>
<path d="M56 34h8v-8h-8z" fill="{VERMILION}"/>
""")
    arts["tamil_new_year"] = festival_frame(f"""
<path d="M30 88h60l-6-20H36z" fill="{NAVY}"/>
<path d="M40 68h40l-8-24H48z" fill="{VERMILION}"/>
<path d="M52 44h16l-4-16h-8z" fill="{GREEN}"/>
<circle cx="60" cy="22" r="6" fill="{GOLD}"/>
<path d="M44 88v10M76 88v10" stroke="{NAVY}" stroke-width="3"/>
""")
    arts["mahavir_jayanti"] = festival_frame(f"""
<path d="M40 92c0-28 8-48 20-52 12 4 20 24 20 52" fill="{NAVY}"/>
<path d="M48 48c0-12 6-18 12-18s12 6 12 18c0 6-4 12-12 14-8-2-12-8-12-14z" fill="{NAVY}"/>
<path d="M60 28c-8 0-12 6-8 12 4-2 8-2 12 0 4-6 0-12-4-12z" fill="{GOLD}"/>
<path d="M50 70h20" stroke="{SAFFRON}" stroke-width="3"/>
""")
    arts["may_day"] = festival_frame(f"""
<path d="M34 88h52v8H34z" fill="{NAVY}"/>
<path d="M44 88V48l16-20 16 20v40" fill="{GREEN}"/>
<path d="M52 70h16M52 78h16" stroke="{GOLD}" stroke-width="3"/>
<circle cx="60" cy="56" r="6" fill="{PAPER}"/>
""")
    arts["bakrid"] = festival_frame(f"""
<path d="M70 28a36 36 0 1 0 2 58 30 30 0 1 1-2-58z" fill="{NAVY}"/>
<path d="M34 88h28c0-10-4-20-10-26-4 4-10 12-10 26z" fill="{GREEN}"/>
<path d="M82 40l3 8 8 1-6 5 2 8-7-4-7 4 2-8-6-5 8-1z" fill="{GOLD}"/>
""")
    arts["muharram"] = festival_frame(f"""
<path d="M60 22v76" stroke="{NAVY}" stroke-width="6" stroke-linecap="round"/>
<path d="M40 40h40" stroke="{NAVY}" stroke-width="6" stroke-linecap="round"/>
<path d="M48 40c0 20 4 36 12 48 8-12 12-28 12-48" fill="none" stroke="{VERMILION}" stroke-width="3"/>
<circle cx="60" cy="40" r="5" fill="{GOLD}"/>
""")
    arts["independence_day"] = festival_frame(f"""
<rect x="28" y="34" width="64" height="16" fill="{SAFFRON}"/>
<rect x="28" y="50" width="64" height="16" fill="{PAPER}" stroke="{NAVY}" stroke-width="1"/>
<rect x="28" y="66" width="64" height="16" fill="{GREEN}"/>
<circle cx="60" cy="58" r="7" fill="none" stroke="{NAVY}" stroke-width="2"/>
""")
    arts["milad_un_nabi"] = festival_frame(f"""
<path d="M30 88h60V62l-12-16H42L30 62z" fill="{NAVY}"/>
<path d="M48 46h24l-6-14H54z" fill="{NAVY}"/>
<path d="M56 32h8l-2-10h-4z" fill="{GREEN}"/>
<path d="M78 34l3 8 8 1-6 5 2 8-7-4-7 4 2-8-6-5 8-1z" fill="{GOLD}"/>
""")
    arts["gokulashtami"] = festival_frame(f"""
<path d="M40 92c0-24 8-42 20-46 12 4 20 22 20 46" fill="{NAVY}"/>
<path d="M48 52c0-12 6-20 12-20s12 8 12 20-6 14-12 14-12-2-12-14z" fill="{NAVY}"/>
<path d="M44 40c-4-10 2-18 12-16M76 40c4-10-2-18-12-16" stroke="{NAVY}" stroke-width="4" fill="none"/>
<circle cx="54" cy="50" r="2.5" fill="{PAPER}"/>
<circle cx="66" cy="50" r="2.5" fill="{PAPER}"/>
<path d="M54 62h12" stroke="{GOLD}" stroke-width="2"/>
""")
    arts["vinayagar_chaturthi"] = festival_frame(f"""
<path d="M34 92h52c0-22-6-38-16-46-4-16-18-24-24-10-12 6-18 24-12 56z" fill="{NAVY}"/>
<path d="M58 34c12-2 24 8 26 20" stroke="{NAVY}" stroke-width="10" stroke-linecap="round" fill="none"/>
<path d="M40 48c-10-2-14 6-10 12" stroke="{GOLD}" stroke-width="4" fill="none"/>
<circle cx="52" cy="58" r="3" fill="{PAPER}"/>
<path d="M48 72h18c2 6 0 10-4 12h-10c-4-2-6-6-4-12z" fill="{GOLD}"/>
""")
    arts["onam"] = festival_frame(f"""
<path d="M28 78c16-4 48-4 64 0l-6 14H34z" fill="{GREEN}"/>
<path d="M36 78c12-20 36-20 48 0" fill="{SAFFRON}"/>
<path d="M44 70c8-12 24-12 32 0" fill="{VERMILION}"/>
<path d="M52 64c6-8 12-8 16 0" fill="{GOLD}"/>
<circle cx="60" cy="56" r="5" fill="{NAVY}"/>
""")
    arts["gandhi_jayanthi"] = festival_frame(f"""
<path d="M40 92c0-26 8-44 20-48 12 4 20 22 20 48" fill="{NAVY}"/>
<path d="M48 50c0-12 6-20 12-20s12 8 12 20-6 16-12 16-12-4-12-16z" fill="{NAVY}"/>
<path d="M44 42h32" stroke="{PAPER}" stroke-width="4"/>
<path d="M52 58h16" stroke="{GOLD}" stroke-width="2"/>
<circle cx="54" cy="50" r="2" fill="{PAPER}"/>
<circle cx="66" cy="50" r="2" fill="{PAPER}"/>
""")
    arts["ayudha_poojai"] = festival_frame(f"""
<path d="M40 88h40v8H40z" fill="{NAVY}"/>
<path d="M52 88V48l8-20 8 20v40" fill="{NAVY}"/>
<path d="M36 56h48" stroke="{GOLD}" stroke-width="5" stroke-linecap="round"/>
<path d="M44 64h32" stroke="{VERMILION}" stroke-width="4" stroke-linecap="round"/>
""")
    arts["saraswathi_poojai"] = festival_frame(f"""
<path d="M40 92c0-24 8-42 20-46 12 4 20 22 20 46" fill="{NAVY}"/>
<path d="M48 52c0-12 6-20 12-20s12 8 12 20-6 14-12 14-12-2-12-14z" fill="{NAVY}"/>
<path d="M36 70c8-6 16-6 24 0M60 70c8-6 16-6 24 0" stroke="{GOLD}" stroke-width="3" fill="none"/>
<path d="M56 40h8v-12h-8z" fill="{VERMILION}"/>
""")
    arts["vijayadashami"] = festival_frame(f"""
<path d="M34 92h52c-2-24-10-44-18-54-4-12-14-18-16-8-10 8-16 28-18 62z" fill="{NAVY}"/>
<path d="M60 30l6 16H54z" fill="{VERMILION}"/>
<path d="M48 54h24" stroke="{GOLD}" stroke-width="3"/>
<path d="M60 58v20" stroke="{SAFFRON}" stroke-width="4"/>
""")
    arts["deepavali"] = festival_frame(f"""
<path d="M42 86c4-22 10-36 18-44 8 8 14 22 18 44" fill="{SAFFRON}"/>
<path d="M50 86c2-12 6-22 10-28 4 6 8 16 10 28" fill="{VERMILION}"/>
<circle cx="60" cy="38" r="8" fill="{GOLD}"/>
<path d="M34 92h52" stroke="{NAVY}" stroke-width="4"/>
<path d="M28 50l8 4M92 50l-8 4M30 70l8 2M90 70l-8 2" stroke="{GOLD}" stroke-width="3" stroke-linecap="round"/>
""")
    arts["thiruvannamalai_karthigai_deepam"] = festival_frame(f"""
<path d="M28 88h64L60 36z" fill="{NAVY}"/>
<path d="M48 88c4-20 8-32 12-40 4 8 8 20 12 40" fill="{SAFFRON}"/>
<path d="M54 88c2-10 4-18 6-22 2 4 4 12 6 22" fill="{VERMILION}"/>
<circle cx="60" cy="30" r="7" fill="{GOLD}"/>
""")
    arts["christmas"] = festival_frame(f"""
<path d="M60 24l28 64H32z" fill="{GREEN}"/>
<path d="M60 40l18 40H42z" fill="{GREEN}"/>
<path d="M54 88h12v10H54z" fill="{VERMILION_DEEP}"/>
<circle cx="60" cy="28" r="5" fill="{GOLD}"/>
<circle cx="50" cy="58" r="3" fill="{VERMILION}"/>
<circle cx="70" cy="64" r="3" fill="{SAFFRON}"/>
""")
    missing = [icon_id for icon_id in SPEC_TIER3 if icon_id not in arts]
    if missing:
        raise SystemExit(f"missing festival art: {missing}")
    for icon_id in SPEC_TIER3:
        write_svg(TIER3 / f"{icon_id}.svg", arts[icon_id], 120)


def validate_svg_files() -> None:
    for folder, ids in ((TIER1, SPEC_TIER1), (TIER2, SPEC_TIER2), (TIER3, SPEC_TIER3)):
        for icon_id in ids:
            path = folder / f"{icon_id}.svg"
            text = path.read_text(encoding="utf-8")
            if not text.strip().startswith("<svg"):
                raise SystemExit(f"bad svg: {path}")
            if re.search(r"illus_", text):
                raise SystemExit(f"forbidden illus in {path}")


def main() -> None:
    catalog = build_catalog()
    populate_days(catalog)
    tier1_art()
    tier2_art()
    tier3_art()
    validate_svg_files()
    print("built catalog, 365 day icons, and 48 SVG assets")


if __name__ == "__main__":
    main()
