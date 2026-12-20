"""Render a sheet document to HTML and a high-resolution PNG.

Tamil text is shaped by Chrome/Chromium with Noto Sans Tamil, so vowel
signs and ligatures stay intact. The layout is fixed at the reference
sheet's 1446 by 1068 proportions and screenshotted with a device scale
so the PNG is crisp.
"""

from __future__ import annotations

import hashlib
import html
import json
import math
import os
import random
import shutil
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path

from naalmani.sheet import CHART_CELLS, RASIS

_TOKEN_GROUPS = (
    ("color", "--color-"),
    ("fontFamily", "--font-"),
    ("fontSize", "--size-"),
    ("spacing", "--space-"),
    ("radius", "--radius-"),
)

_KIND_ORDER = {"emblem": 0, "badge": 1, "illustration": 2}
_TIER_ORDER = {
    "tier_1_badge": 0,
    "tier_2_observance": 1,
    "tier_3_festival": 2,
    "tier_4_label_badge": 3,
}
_TIER1 = "tier_1_badge"
_TIER_ART = ("tier_2_observance", "tier_3_festival")
_TIER4 = "tier_4_label_badge"

_FONT_NAMES = (
    "NotoSansTamil-Regular.ttf",
    "NotoSansTamil-Bold.ttf",
    "NotoSansDisplay-Bold.ttf",
    "NotoSans-Regular.ttf",
)

_FONT_ROOTS = (
    Path("/usr/share/fonts/truetype/noto"),
    Path("/usr/share/fonts/noto"),
    Path("/usr/local/share/fonts/noto"),
)


class RenderError(Exception):
    """The sheet could not be drawn."""


def find_chrome() -> str | None:
    """Return a Chrome or Chromium binary.

    Prefer a real executable over a wrapper. Some wrappers force a debugging
    port and then never exit after ``--screenshot``.
    """
    override = os.environ.get("NAALMANI_CHROME")
    if override:
        return override
    for candidate in (
        "/usr/bin/google-chrome-stable",
        "/usr/bin/google-chrome",
        "/usr/bin/chromium",
        "/usr/bin/chromium-browser",
    ):
        path = Path(candidate)
        if path.is_file() and os.access(path, os.X_OK):
            return str(path)
    for name in ("google-chrome-stable", "google-chrome", "chromium", "chromium-browser"):
        found = shutil.which(name)
        if found:
            return found
    return None


def design_tokens_path() -> Path:
    """Return ``SDD/design/tokens/sheet.json`` from the repo or ``NAALMANI_TOKENS``."""
    override = os.environ.get("NAALMANI_TOKENS")
    if override:
        return Path(override)
    here = Path(__file__).resolve()
    for parent in here.parents:
        candidate = parent / "SDD" / "design" / "tokens" / "sheet.json"
        if candidate.is_file():
            return candidate
    raise RenderError("Could not find SDD/design/tokens/sheet.json.")


def load_tokens() -> dict:
    """Load the sheet design tokens."""
    path = design_tokens_path()
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise RenderError(f"Could not read design tokens: {exc}") from exc


def token_css(tokens: dict | None = None) -> str:
    """Turn design tokens into CSS custom properties."""
    data = load_tokens() if tokens is None else tokens
    lines = [":root {"]
    for group, prefix in _TOKEN_GROUPS:
        values = data.get(group) or {}
        for name, value in values.items():
            lines.append(f"  {prefix}{name}: {value};")
    lines.append("}")
    return "\n".join(lines) + "\n"


def _px(value: str) -> int:
    text = str(value).strip().removesuffix("px")
    return int(float(text))


def sheet_pixel_size(tokens: dict | None = None) -> tuple[int, int]:
    """Return the sheet width and height in CSS pixels."""
    data = load_tokens() if tokens is None else tokens
    spacing = data["spacing"]
    return _px(spacing["sheetWidth"]), _px(spacing["sheetHeight"])


def resolve_fonts() -> dict[str, Path]:
    """Return the Tamil and Latin font files the sheet embeds."""
    roots: list[Path] = []
    override = os.environ.get("NAALMANI_FONT_DIR")
    if override:
        roots.append(Path(override))
    roots.extend(_FONT_ROOTS)
    found: dict[str, Path] = {}
    missing: list[str] = []
    for name in _FONT_NAMES:
        for root in roots:
            candidate = root / name
            if candidate.is_file():
                found[name] = candidate
                break
        else:
            missing.append(name)
    if missing:
        raise RenderError(
            "Missing Tamil/Latin fonts: "
            + ", ".join(missing)
            + ". Install Noto Sans Tamil, Noto Sans, and Noto Sans Display, "
            "or set NAALMANI_FONT_DIR to the directory that holds them."
        )
    return found


_FONT_FACE = """
@font-face {
  font-family: "Noto Sans Tamil";
  src: url("NotoSansTamil-Regular.ttf") format("truetype");
  font-weight: 400;
  font-style: normal;
  font-display: block;
}
@font-face {
  font-family: "Noto Sans Tamil";
  src: url("NotoSansTamil-Bold.ttf") format("truetype");
  font-weight: 700;
  font-style: normal;
  font-display: block;
}
@font-face {
  font-family: "Noto Sans Display";
  src: url("NotoSansDisplay-Bold.ttf") format("truetype");
  font-weight: 700;
  font-style: normal;
  font-display: block;
}
@font-face {
  font-family: "Noto Sans";
  src: url("NotoSans-Regular.ttf") format("truetype");
  font-weight: 400;
  font-style: normal;
  font-display: block;
}
"""


def icons_root() -> Path:
    """Return ``data/icons`` from the repo or ``NAALMANI_ICONS``."""
    override = os.environ.get("NAALMANI_ICONS")
    if override:
        return Path(override)
    here = Path(__file__).resolve()
    for parent in here.parents:
        candidate = parent / "data" / "icons"
        if candidate.is_dir():
            return candidate
    raise RenderError("Could not find data/icons.")


def build_html(sheet: dict) -> str:
    """Build the sheet document. Colors and sizes come from the design tokens."""
    css = (
        token_css()
        + _FONT_FACE
        + (Path(__file__).with_name("sheet.css")).read_text(encoding="utf-8")
    )
    year, month, day = _date_parts(sheet.get("date"))
    tamil = sheet.get("tamil") or {}
    hijri = sheet.get("hijri") or {}
    strip = sheet.get("strip") or {}
    gowri = sheet.get("gowri_nalla_neram") or {}
    nalla = sheet.get("nalla_neram") or {}
    palan = sheet.get("rasi_palan") or {}
    chart = sheet.get("rasi_chart") or {}
    tamil_year = tamil.get("year")
    if tamil_year and not str(tamil_year).startswith("ஸ்ரீ"):
        tamil_year = f"ஸ்ரீ {tamil_year}"

    rows = []
    for key, label in RASIS:
        prediction = palan.get(label) or palan.get(key) or ""
        rows.append(
            "<div class=\"rasi-row\">"
            f"<span class=\"name\">{_esc(label)}</span>"
            f"<span class=\"palan\">{_esc(prediction)}</span>"
            "</div>"
        )
    cells = []
    for key, column, row in CHART_CELLS:
        cells.append(
            f'<div class="cell" style="grid-column:{column};grid-row:{row}">'
            f"{_br(chart.get(key))}</div>"
        )
    summary = sheet.get("summary") or []
    if isinstance(summary, str):
        summary_html = _br(summary)
    else:
        summary_html = "<br>".join(_esc(line) for line in summary if line)
    datehead = _datehead_html(sheet, year, month, day)

    return f"""<!DOCTYPE html>
<html lang="ta">
<head>
<meta charset="utf-8">
<style>
{css}
</style>
</head>
<body>
<script>
document.fonts.ready.then(function () {{
  document.documentElement.setAttribute("data-fonts", "ready");
}});
</script>
<article class="sheet" data-date="{_esc(sheet.get("date"))}" data-from="{_esc(sheet.get("data_from"))}">
  {datehead}
  <p class="quote">{_esc(sheet.get("quote"))}</p>
  <div class="frame">
    <section class="main">
      <div class="info">
        <div class="tamil-date">
          <div class="year">{_esc(tamil_year)}</div>
          <div class="month">{_esc(tamil.get("month"))}</div>
          <div class="day">{_esc(tamil.get("day"))}</div>
        </div>
        <div class="eng">
          <div class="month">{_esc(sheet.get("month_ta"))}</div>
          <div class="weekday">{_esc(sheet.get("weekday_ta"))}</div>
        </div>
        <div class="hijri">
          <div class="month">{_esc(hijri.get("month"))}</div>
          <div class="day">{_esc(hijri.get("day"))}</div>
        </div>
      </div>
      <div class="summary">{summary_html}</div>
      <div class="strip">
        <span>{_esc(strip.get("sunrise"))}</span>
        <span class="mid">{_esc(strip.get("lagna"))}</span>
        <span>{_esc(strip.get("thithi"))}</span>
      </div>
      <div class="lower">
        <div class="ygowri">
          <div class="ytitle t-red">கௌரி நல்ல நேரம்</div>
          <div class="trow"><span class="k">காலை:</span><span class="v">{_esc(gowri.get("morning"))}</span></div>
          <div class="trow"><span class="k">மாலை:</span><span class="v">{_esc(gowri.get("evening"))}</span></div>
        </div>
        <div class="ynalla">
          <div class="ytitle t-green">நல்ல நேரம்</div>
          <div class="trow"><span class="k">காலை:</span><span class="v">{_esc(nalla.get("morning"))}</span></div>
          <div class="trow"><span class="k">மாலை:</span><span class="v">{_esc(nalla.get("evening"))}</span></div>
        </div>
        <div class="soolam">
          <div class="pair"><span>சூலம்</span><span>{_esc(sheet.get("soolam"))}</span></div>
          <div class="pair"><span>பரிகாரம்</span><span>{_esc(sheet.get("parigaram"))}</span></div>
          <div class="pair"><span>கரணம்</span><span>{_esc(sheet.get("karanam"))}</span></div>
        </div>
        <div class="chart">
          {"".join(cells)}
          <div class="center"></div>
        </div>
        <div class="raahu">
          <div class="rrow"><span class="k">இராகு</span><span class="v">{_esc(sheet.get("raahu_kaalam"))}</span></div>
          <div class="rrow"><span class="k">குளி</span><span class="v">{_esc(sheet.get("kuligai"))}</span></div>
          <div class="rrow"><span class="k">எம</span><span class="v">{_esc(sheet.get("yemagandam"))}</span></div>
        </div>
        <div class="note">{_br(sheet.get("note"))}</div>
      </div>
    </section>
    <aside class="side">
      <div class="side-title">இராசி பலன்</div>
      {"".join(rows)}
      <div class="chandira">
        <div class="h">சந்திராஷ்டமம்</div>
        <div class="v">{_br(sheet.get("chandirashtamam"))}</div>
      </div>
    </aside>
  </div>
</article>
</body>
</html>
"""


def render_png(sheet: dict, output: str | Path, *, scale: float = 2) -> Path:
    """Capture the sheet as a PNG at ``scale`` device pixels."""
    width, height = sheet_pixel_size()
    destination = Path(output)
    destination.parent.mkdir(parents=True, exist_ok=True)
    chrome = find_chrome()
    if not chrome:
        raise RenderError(
            "Chrome or Chromium is required to render the sheet. "
            "Install google-chrome or chromium, or set NAALMANI_CHROME."
        )
    fonts = resolve_fonts()
    scale_text = str(int(scale)) if float(scale).is_integer() else str(scale)
    with tempfile.TemporaryDirectory(prefix="naalmani-") as tmp:
        folder = Path(tmp)
        for name, source in fonts.items():
            (folder / name).symlink_to(source)
        html_path = folder / "sheet.html"
        html_path.write_text(build_html(sheet), encoding="utf-8")
        screenshot = folder / "sheet.png"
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
                last_detail = "Chrome timed out while rendering the sheet."
                if screenshot.is_file() and screenshot.stat().st_size >= 1000:
                    break
                continue
            if screenshot.is_file() and screenshot.stat().st_size >= 1000:
                break
            last_detail = (stderr or stdout or "").strip() or "no output"
        else:
            tail = last_detail[-1200:] if last_detail else "no output"
            raise RenderError(f"Chrome could not render the sheet: {tail}")
        shutil.copyfile(screenshot, destination)
    return destination


def _date_parts(value) -> tuple[str, str, str]:
    text = str(value or "")
    parts = text.split("-")
    if len(parts) != 3 or not all(part.isdigit() for part in parts):
        raise RenderError(f"Sheet date must be YYYY-MM-DD, got {value!r}.")
    year, month, day = parts
    return year, str(int(month)), str(int(day))


def _esc(value) -> str:
    if value is None:
        return ""
    return html.escape(str(value), quote=True)


def _br(value) -> str:
    if value is None:
        return ""
    return "<br>".join(_esc(line) for line in str(value).split("\n"))


def _normalize_icons(raw) -> list[dict]:
    if not raw:
        return []
    icons = [dict(item) for item in raw if isinstance(item, dict) and item.get("id")]
    icons.sort(
        key=lambda item: (
            _KIND_ORDER.get(str(item.get("kind")), 9),
            _TIER_ORDER.get(str(item.get("render_tier")), 9),
        )
    )
    return icons


def _normalize_banner_notes(raw) -> list[str]:
    if not raw:
        return []
    return [str(note) for note in raw if str(note).strip()]


@dataclass(frozen=True)
class ScatterBox:
    """Axis-aligned box placed on the classic banner canvas."""

    kind: str
    x: float
    y: float
    w: float
    h: float
    density: str
    art_size: float = 0.0
    item: dict | None = None
    note: str | None = None


def _datehead_html(sheet: dict, year: str, month: str, day: str) -> str:
    icons = _normalize_icons(sheet.get("icons"))
    notes = _normalize_banner_notes(sheet.get("banner_notes"))
    full_digits = (
        f'<span class="digits day">{_esc(day)}</span>'
        f'<span class="hy">-</span>'
        f'<span class="digits month">{_esc(month)}</span>'
        f'<span class="hy">-</span>'
        f'<span class="digits year">{_esc(year)}</span>'
    )
    if not icons and not notes:
        return f'<header class="datehead">{full_digits}</header>'

    iso = str(sheet.get("date") or "")
    layout = scatter_banner_layout(iso, icons, notes, day=str(day), month=str(month))
    dm = (
        f'<span class="digits day">{_esc(day)}</span>'
        f'<span class="hy">-</span>'
        f'<span class="digits month">{_esc(month)}</span>'
    )
    year_stack = "".join(
        f'<span class="digits year">{_esc(ch)}</span>' for ch in str(year)
    )
    count = len(icons)
    density = layout["density"]
    banner = _banner_scatter_html(layout)
    mode = "has-icons" if icons else "has-banner"
    return (
        f'<header class="datehead {mode} icon-count-{count} density-{density}">'
        f'<div class="date-block date-dm">{dm}</div>'
        f"{banner}"
        f'<div class="year-stack" aria-label="{_esc(year)}">{year_stack}</div>'
        f"</header>"
    )


def scatter_banner_layout(
    iso: str,
    icons: list[dict],
    notes: list[str],
    *,
    day: str,
    month: str,
    day_digits: int | None = None,
) -> dict:
    """Place icons and notes with tiered editorial pockets (deterministic)."""
    del day_digits  # kept for call-site compatibility; width uses day/month glyphs
    tokens = load_tokens()
    spacing = tokens["spacing"]
    sizes = tokens["fontSize"]
    canvas_h = float(_px(spacing["iconCanvasHeight"]))
    canvas_w = _canvas_width(day, month, tokens)
    pad = float(_px(spacing["iconScatterPad"]))
    gap = float(_px(spacing.get("iconItemClearance", spacing["iconScatterGap"])))
    pair = float(_px(spacing.get("iconPairGap", spacing["xs"])))
    density = "dense" if len(icons) >= 4 else "roomy" if len(icons) <= 2 else "mid"
    rng = _iso_rng(iso)

    tier1 = [item for item in icons if item.get("render_tier") == _TIER1]
    tier2 = [item for item in icons if item.get("render_tier") == "tier_2_observance"]
    tier3 = [item for item in icons if item.get("render_tier") == "tier_3_festival"]
    tier4 = [item for item in icons if item.get("render_tier") == _TIER4]
    hero_field = tier3 + tier2
    multi_hero = len(tier3) >= 2 and len(str(day)) >= 2

    boxes: list[ScatterBox] = []
    has_heroes = bool(hero_field)
    left_share = 0.36 if len(tier1) >= 3 else 0.28
    left_end = canvas_w * (left_share if has_heroes and tier1 else 0.0)
    right_start = canvas_w * 0.58

    if tier1 and has_heroes:
        boxes.extend(
            _place_pocket(
                rng,
                items=tier1,
                x0=pad,
                x1=max(pad + 110.0, left_end),
                y0=pad,
                y1=canvas_h - pad,
                gap=gap,
                pair=pair,
                tokens=tokens,
                density=density,
                multi_hero=multi_hero,
                mode="stack",
                existing=boxes,
            )
        )
    elif tier1:
        # Badge-only days: span the open canvas so 1–2 marks do not huddle
        # in a corner and leave a dead gulf before the year.
        span = 0.72 if len(tier1) <= 2 else 0.55
        boxes.extend(
            _place_pocket(
                rng,
                items=tier1,
                x0=pad,
                x1=canvas_w * span,
                y0=pad,
                y1=canvas_h - pad,
                gap=gap,
                pair=pair,
                tokens=tokens,
                density=density,
                multi_hero=multi_hero,
                mode="balance",
                existing=boxes,
            )
        )

    center_x0 = left_end + pad if (tier1 and has_heroes) else pad
    # Heroes claim the broad central-right field first; pills/notes fill gaps after.
    center_x1 = canvas_w - pad
    if hero_field:
        boxes.extend(
            _place_pocket(
                rng,
                items=hero_field,
                x0=center_x0,
                x1=max(center_x0 + 140.0, center_x1),
                y0=pad,
                y1=canvas_h - pad - (48.0 if notes and len(icons) >= 4 else 0.0),
                gap=gap,
                pair=pair,
                tokens=tokens,
                density=density,
                multi_hero=multi_hero,
                mode="hero",
                existing=boxes,
            )
        )

    right_items = list(tier4)
    if right_items:
        boxes.extend(
            _place_pocket(
                rng,
                items=right_items,
                x0=max(right_start, canvas_w * 0.52),
                x1=canvas_w - pad,
                y0=pad,
                y1=canvas_h - pad,
                gap=gap,
                pair=pair,
                tokens=tokens,
                density=density,
                multi_hero=multi_hero,
                mode="pills",
                existing=boxes,
            )
        )

    if notes:
        note_text = _stack_banner_note(notes[0] if len(notes) == 1 else " ".join(notes))
        note_w = min(
            float(_px(spacing.get("iconNoteMax", "220px"))),
            canvas_w * 0.38,
        )
        font = float(str(sizes.get("iconCaptionNote", "14px")).removesuffix("px"))
        lines = note_text.count("\n") + 1
        note_h = lines * font * 1.25 + 8.0
        if len(icons) >= 4:
            prefer_x = (canvas_w - note_w) / 2
            prefer_y = canvas_h - pad - note_h
        else:
            prefer_x = min(
                canvas_w - pad - note_w,
                max(right_start, canvas_w - pad - note_w),
            )
            prefer_y = pad + 18.0
        note_box = _try_pocket_place(
            rng,
            width=note_w,
            height=note_h,
            art=0.0,
            x0=pad,
            x1=canvas_w - pad,
            y0=pad,
            y1=canvas_h - pad,
            prefer_x=prefer_x,
            prefer_y=prefer_y,
            gap=gap,
            density=density,
            item={"id": "__banner_note__", "render_tier": _TIER4},
            existing=boxes,
            kind="note",
            note=note_text,
        )
        if note_box is not None:
            boxes.append(note_box)
        else:
            boxes.append(
                ScatterBox(
                    kind="note",
                    x=_round1(max(pad, prefer_x)),
                    y=_round1(max(pad, prefer_y)),
                    w=_round1(note_w),
                    h=_round1(note_h),
                    density=density,
                    note=note_text,
                )
            )

    placed_ids = {
        (box.item or {}).get("id") for box in boxes if box.kind == "icon" and box.item
    }
    leftovers = [item for item in icons if item.get("id") not in placed_ids]
    if leftovers:
        boxes.extend(
            _place_pocket(
                rng,
                items=leftovers,
                x0=pad,
                x1=canvas_w - pad,
                y0=pad,
                y1=canvas_h - pad,
                gap=max(10.0, gap - 4.0),
                pair=pair,
                tokens=tokens,
                density=density,
                multi_hero=multi_hero,
                mode="balance",
                existing=boxes,
                allow_shrink=True,
            )
        )

    return {
        "canvas_w": canvas_w,
        "canvas_h": canvas_h,
        "density": density,
        "boxes": boxes,
    }


def _canvas_width(day: str, month: str, tokens: dict) -> float:
    spacing = tokens["spacing"]
    sizes = tokens["fontSize"]
    # Optical advance for Display Bold lining numerals (tighter than 0.62
    # so the artwork canvas starts immediately after the real DD-M width).
    advance = float(spacing.get("digitAdvance", "0.55"))
    date_size = float(_px(sizes["date"]))
    hyphen = float(_px(sizes["hyphen"])) * 0.38 + 2 * float(_px(spacing["xs"]))
    dm = (
        len(str(day)) * date_size * advance
        + hyphen
        + len(str(month)) * date_size * advance
    )
    sheet_inner = float(_px(spacing["sheetWidth"])) - 2 * float(_px(spacing["sheetPadX"]))
    year_w = float(_px(spacing["yearStack"]))
    clearance = float(_px(spacing["iconClearance"]))
    breath = float(_px(spacing.get("iconCanvasBreath", "20px")))
    # One breath after DD-M and one before the year stack.
    available = sheet_inner - dm - year_w - 2 * clearance - 2 * breath
    lo = float(_px(spacing["iconBannerMin"]))
    hi = float(_px(spacing["iconBannerMax"]))
    return _round1(max(lo, min(hi, available)))


def _iso_rng(iso: str) -> random.Random:
    digest = hashlib.sha256(str(iso).encode("utf-8")).hexdigest()
    return random.Random(int(digest[:16], 16))


def _round1(value: float) -> float:
    return round(float(value), 1)


def _art_size_for(item: dict, tokens: dict, *, multi_hero: bool) -> float:
    spacing = tokens["spacing"]
    tier = str(item.get("render_tier") or "")
    if tier == _TIER1:
        return float(_px(spacing["iconBadgeMax"]))
    if tier == "tier_2_observance":
        return float(_px(spacing["iconObservanceMax"]))
    if tier == "tier_3_festival":
        key = "iconHeroDense" if multi_hero else "iconHeroMax"
        return float(_px(spacing[key]))
    return 0.0


def _estimate_icon_box(
    item: dict, tokens: dict, *, multi_hero: bool, pair: float
) -> tuple[float, float, float]:
    spacing = tokens["spacing"]
    sizes = tokens["fontSize"]
    tier = str(item.get("render_tier") or "")
    label = str(item.get("tamil_label") or "")
    if tier == _TIER4:
        max_w = float(_px(spacing["iconPillMax"]))
        font = float(str(sizes.get("iconCaptionPill", "13px")).removesuffix("px"))
        text_w, text_h = _estimate_text(label, max_w - 24.0, font=font, max_lines=2)
        width = min(max_w, max(110.0, text_w + 24.0))
        return _round1(width), _round1(text_h + 10.0), 0.0
    art = _art_size_for(item, tokens, multi_hero=multi_hero)
    if tier == _TIER1:
        font = float(str(sizes.get("iconCaptionBadge", "12px")).removesuffix("px"))
        max_w = max(art + 24.0, 96.0)
    elif tier == "tier_2_observance":
        font = float(str(sizes.get("iconCaptionObservance", "13px")).removesuffix("px"))
        max_w = art + 36.0
    else:
        font = float(str(sizes.get("iconCaptionHero", "15px")).removesuffix("px"))
        max_w = art + 40.0
    text_w, text_h = _estimate_text(label, max_w, font=font, max_lines=3)
    return _round1(max(art, text_w)), _round1(art + pair + text_h), art


def _estimate_text(
    label: str, max_w: float, *, font: float, max_lines: int
) -> tuple[float, float]:
    if not label:
        return 40.0, font * 1.2
    char_w = font * 0.88
    lines = max(1, min(max_lines, math.ceil((len(label) * char_w) / max(1.0, max_w))))
    width = min(max_w, max(char_w * 4, len(label) * char_w / lines))
    height = lines * font * 1.2
    return width, height


def _stack_banner_note(text: str) -> str:
    words = str(text).split()
    if len(words) <= 2:
        return text
    lines: list[str] = []
    current = words[0]
    for word in words[1:]:
        trial = f"{current} {word}"
        if len(trial) <= 14:
            current = trial
        else:
            lines.append(current)
            current = word
    lines.append(current)
    return "\n".join(lines[:4])


def _boxes_overlap(a: ScatterBox, b: ScatterBox, gap: float) -> bool:
    return not (
        a.x + a.w + gap <= b.x
        or b.x + b.w + gap <= a.x
        or a.y + a.h + gap <= b.y
        or b.y + b.h + gap <= a.y
    )


def _place_pocket(
    rng: random.Random,
    *,
    items: list[dict],
    x0: float,
    x1: float,
    y0: float,
    y1: float,
    gap: float,
    pair: float,
    tokens: dict,
    density: str,
    multi_hero: bool,
    mode: str,
    existing: list[ScatterBox],
    allow_shrink: bool = False,
) -> list[ScatterBox]:
    if not items or x1 - x0 < 40 or y1 - y0 < 40:
        return []
    placed: list[ScatterBox] = []
    n = len(items)
    for index, item in enumerate(items):
        width, height, art = _estimate_icon_box(
            item, tokens, multi_hero=multi_hero, pair=pair
        )
        width = min(width, max(40.0, x1 - x0))
        height = min(height, max(40.0, y1 - y0))
        if mode == "stack":
            if n >= 3:
                col = index % 2
                row = index // 2
                prefer_x = x0 + col * min(width * 0.72, max(28.0, (x1 - x0 - width) * 0.55))
                prefer_y = y0 + row * (height + gap)
            else:
                prefer_x = x0 + index * 14.0
                prefer_y = y0 + index * (height + gap)
        elif mode == "hero":
            span = max(0.0, x1 - x0 - width)
            prefer_x = x0 + (0.18 + 0.55 * index / max(1, n - 1 if n > 1 else 1)) * span
            prefer_y = y0 + (0.05 + 0.34 * (index % 3)) * max(0.0, y1 - y0 - height)
        elif mode == "pills":
            prefer_x = x0 + max(0.0, (x1 - x0 - width) * (0.15 + 0.25 * (index % 2)))
            prefer_y = y0 + (0.28 + 0.28 * index) * max(0.0, y1 - y0 - height)
        else:
            prefer_x = x0 + (index + 0.45) / max(1, n) * max(0.0, x1 - x0 - width)
            prefer_y = y0 + (0.12 + 0.38 * (index % 2)) * max(0.0, y1 - y0 - height)
        box = _try_pocket_place(
            rng,
            width=width,
            height=height,
            art=art,
            x0=x0,
            x1=x1,
            y0=y0,
            y1=y1,
            prefer_x=prefer_x,
            prefer_y=prefer_y,
            gap=gap,
            density=density,
            item=item,
            existing=existing + placed,
            jitter=4.0 if mode == "stack" else 14.0,
        )
        if box is None and allow_shrink:
            box = _try_pocket_place(
                rng,
                width=max(40.0, width * 0.86),
                height=max(40.0, height * 0.86),
                art=art * 0.86 if art else 0.0,
                x0=x0,
                x1=x1,
                y0=y0,
                y1=y1,
                prefer_x=prefer_x,
                prefer_y=prefer_y,
                gap=max(8.0, gap - 4.0),
                density=density,
                item=item,
                existing=existing + placed,
                jitter=22.0,
            )
        if box is not None:
            placed.append(box)
    return placed


def _try_pocket_place(
    rng: random.Random,
    *,
    width: float,
    height: float,
    art: float,
    x0: float,
    x1: float,
    y0: float,
    y1: float,
    prefer_x: float,
    prefer_y: float,
    gap: float,
    density: str,
    item: dict,
    existing: list[ScatterBox],
    jitter: float = 16.0,
    kind: str = "icon",
    note: str | None = None,
) -> ScatterBox | None:
    x_lo, x_hi = x0, max(x0, x1 - width)
    y_lo, y_hi = y0, max(y0, y1 - height)
    for attempt in range(120):
        if attempt < 40:
            x = prefer_x + rng.uniform(-jitter, jitter)
            y = prefer_y + rng.uniform(-jitter * 0.85, jitter * 0.85)
        else:
            x = rng.uniform(x_lo, x_hi) if x_hi > x_lo else x_lo
            y = rng.uniform(y_lo, y_hi) if y_hi > y_lo else y_lo
        x = min(max(x_lo, x), x_hi)
        y = min(max(y_lo, y), y_hi)
        candidate = ScatterBox(
            kind=kind,
            x=_round1(x),
            y=_round1(y),
            w=_round1(width),
            h=_round1(height),
            density=density,
            art_size=art,
            item=item if kind == "icon" else None,
            note=note,
        )
        if any(_boxes_overlap(candidate, other, gap) for other in existing):
            continue
        return candidate
    step = max(8.0, min(width, height) * 0.35)
    y = y_lo
    while y <= y_hi + 0.05:
        x = x_lo
        while x <= x_hi + 0.05:
            candidate = ScatterBox(
                kind=kind,
                x=_round1(x),
                y=_round1(y),
                w=_round1(width),
                h=_round1(height),
                density=density,
                art_size=art,
                item=item if kind == "icon" else None,
                note=note,
            )
            if not any(_boxes_overlap(candidate, other, gap) for other in existing):
                return candidate
            x += step
        y += step
    return None


def _banner_scatter_html(layout: dict) -> str:
    canvas_w = layout["canvas_w"]
    canvas_h = layout["canvas_h"]
    parts: list[str] = []
    for box in layout["boxes"]:
        if box.kind == "note":
            blocks = "".join(
                f'<div class="banner-note">{_esc(line)}</div>'
                for line in str(box.note or "").split("\n")
                if line
            )
            parts.append(
                f'<div class="banner-notes with-icons scatter" '
                f'style="left:{box.x}px;top:{box.y}px;width:{box.w}px;'
                f'max-width:{box.w}px">'
                f"{blocks}</div>"
            )
            continue
        parts.append(_icon_html(box.item or {}, box.density, box=box))
    return (
        f'<div class="icon-banner scatter" '
        f'style="width:{canvas_w}px;height:{canvas_h}px">'
        f"{''.join(parts)}</div>"
    )


def _icon_html(item: dict, density: str, *, box: ScatterBox | None = None) -> str:
    tier = str(item.get("render_tier") or "")
    label = _esc(item.get("tamil_label"))
    title = _esc(item.get("english_label"))
    style = ""
    scatter_class = ""
    tier_class = "tier1"
    if tier == _TIER4:
        tier_class = "tier4"
    elif tier == "tier_2_observance":
        tier_class = "tier2"
    elif tier == "tier_3_festival":
        tier_class = "tier3"
    if box is not None:
        art = box.art_size or 0.0
        art_css = f";--art-size:{int(round(art))}px" if art else ""
        style = (
            f' style="left:{box.x}px;top:{box.y}px;width:{box.w}px{art_css}"'
        )
        scatter_class = " scatter"
    if tier == _TIER4:
        return (
            f'<div class="icon-item {tier_class}{scatter_class}" title="{title}"{style}>'
            f'<div class="icon-pill">{label}</div>'
            f"</div>"
        )
    art = _svg_markup(item)
    return (
        f'<div class="icon-item {tier_class} density-{density}{scatter_class}" '
        f'title="{title}"{style}>'
        f'<div class="icon-art">{art}</div>'
        f'<div class="icon-caption">{label}</div>'
        f"</div>"
    )


def _svg_markup(item: dict) -> str:
    asset = item.get("asset")
    if not asset:
        catalog = _catalog_by_id()
        meta = catalog.get(str(item.get("id")))
        asset = (meta or {}).get("asset")
    if not asset:
        return ""
    path = icons_root() / str(asset)
    if not path.is_file():
        raise RenderError(f"Missing icon asset: {path}")
    text = path.read_text(encoding="utf-8").strip()
    if text.startswith("<?xml"):
        text = text.split("?>", 1)[-1].strip()
    return text


_CATALOG_CACHE: dict[str, dict] | None = None


def _catalog_by_id() -> dict[str, dict]:
    global _CATALOG_CACHE
    if _CATALOG_CACHE is not None:
        return _CATALOG_CACHE
    path = icons_root() / "icon_catalog_2027.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    _CATALOG_CACHE = {item["id"]: item for item in data.get("icons") or []}
    return _CATALOG_CACHE
