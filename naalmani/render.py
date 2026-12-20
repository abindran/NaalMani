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
        process = subprocess.Popen(
            command,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        try:
            stdout, stderr = process.communicate(timeout=45)
        except subprocess.TimeoutExpired as exc:
            process.kill()
            stdout, stderr = process.communicate()
            if not screenshot.is_file():
                raise RenderError("Chrome timed out while rendering the sheet.") from exc
        if not screenshot.is_file() or screenshot.stat().st_size < 1000:
            detail = (stderr or stdout or "").strip()
            tail = detail[-1200:] if detail else "no output"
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
    layout = scatter_banner_layout(iso, icons, notes, day_digits=len(str(day)))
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
    day_digits: int,
) -> dict:
    """Place icons and notes on the open canvas (deterministic per ISO date)."""
    tokens = load_tokens()
    spacing = tokens["spacing"]
    canvas_h = float(_px(spacing["iconCanvasHeight"]))
    canvas_w = float(
        _px(spacing["iconBannerMax"] if day_digits <= 1 else spacing["iconBannerMin"])
    )
    gap = float(_px(spacing["iconScatterGap"]))
    pad = float(_px(spacing["iconScatterPad"]))
    density = "dense" if len(icons) >= 4 else "roomy" if len(icons) <= 2 else "mid"
    rng = _iso_rng(iso)

    reserved: list[ScatterBox] = []
    usable_bottom = canvas_h - pad
    if notes:
        note_h = 34.0 * max(1, len(notes))
        note_w = min(canvas_w - 2 * pad, max(300.0, canvas_w * 0.72))
        note_x = _round1(pad + rng.random() * max(0.0, canvas_w - 2 * pad - note_w))
        note_y = _round1(canvas_h - pad - note_h)
        reserved.append(
            ScatterBox(
                kind="note",
                x=note_x,
                y=note_y,
                w=_round1(note_w),
                h=_round1(note_h),
                density=density,
                note="\n".join(notes),
            )
        )
        usable_bottom = note_y - gap

    sized: list[tuple[dict, float, float]] = []
    for item in icons:
        width, height = _estimate_icon_box(item, density, tokens)
        sized.append((item, width, height))
    sized.sort(key=lambda row: row[1] * row[2], reverse=True)

    boxes: list[ScatterBox] = []
    for index, (item, width, height) in enumerate(sized):
        box = _place_box(
            rng,
            width=width,
            height=height,
            canvas_w=canvas_w,
            usable_bottom=usable_bottom,
            pad=pad,
            gap=gap,
            existing=boxes + reserved,
            band_index=index,
            band_count=max(3, len(icons)),
            density=density,
            item=item,
        )
        boxes.append(box)

    return {
        "canvas_w": canvas_w,
        "canvas_h": canvas_h,
        "density": density,
        "boxes": boxes + reserved,
    }


def _iso_rng(iso: str) -> random.Random:
    digest = hashlib.sha256(str(iso).encode("utf-8")).hexdigest()
    return random.Random(int(digest[:16], 16))


def _round1(value: float) -> float:
    return round(float(value), 1)


def _estimate_icon_box(item: dict, density: str, tokens: dict) -> tuple[float, float]:
    spacing = tokens["spacing"]
    tier = str(item.get("render_tier") or "")
    label = str(item.get("tamil_label") or "")
    if tier == _TIER1:
        art = float(_px(spacing["iconBadgeMin"]))
        max_w = float(_px(spacing["iconBadgeMax"])) + 2 * float(_px(spacing["xl"]))
        text_w, text_h = _estimate_text(label, max_w, font=16.0, max_lines=3)
        return _round1(max(art, text_w)), _round1(art + 4.0 + text_h)
    if tier == _TIER4:
        max_w = float(_px(spacing["iconPillMax"]))
        text_w, text_h = _estimate_text(label, max_w - 16.0, font=17.0, max_lines=2)
        width = min(max_w, max(120.0, text_w + 16.0))
        return _round1(width), _round1(text_h + 12.0)
    if density == "roomy":
        art = float(_px(spacing["iconIllustMax"]))
    elif density == "dense":
        art = float(_px(spacing["iconIllustDense"]))
    else:
        art = float(_px(spacing["iconIllustMin"]))
    max_w = art + float(_px(spacing["xl"]))
    text_w, text_h = _estimate_text(label, max_w, font=17.0, max_lines=3)
    return _round1(max(art, text_w)), _round1(art + 4.0 + text_h)


def _estimate_text(
    label: str, max_w: float, *, font: float, max_lines: int
) -> tuple[float, float]:
    if not label:
        return 40.0, font * 1.2
    char_w = font * 0.9
    lines = max(1, min(max_lines, math.ceil((len(label) * char_w) / max(1.0, max_w))))
    width = min(max_w, max(char_w * 4, len(label) * char_w / lines))
    height = lines * font * 1.2
    return width, height


def _boxes_overlap(a: ScatterBox, b: ScatterBox, gap: float) -> bool:
    return not (
        a.x + a.w + gap <= b.x
        or b.x + b.w + gap <= a.x
        or a.y + a.h + gap <= b.y
        or b.y + b.h + gap <= a.y
    )


def _place_box(
    rng: random.Random,
    *,
    width: float,
    height: float,
    canvas_w: float,
    usable_bottom: float,
    pad: float,
    gap: float,
    existing: list[ScatterBox],
    band_index: int,
    band_count: int,
    density: str,
    item: dict,
) -> ScatterBox:
    scale = 1.0
    while scale >= 0.62:
        w = _round1(width * scale)
        h = _round1(height * scale)
        found = _try_place(
            rng,
            width=w,
            height=h,
            canvas_w=canvas_w,
            usable_bottom=usable_bottom,
            pad=pad,
            gap=gap,
            existing=existing,
            band_index=band_index,
            band_count=band_count,
            density=density,
            item=item,
        )
        if found is not None:
            return found
        scale -= 0.08
    return _forced_slot_place(
        width=_round1(width * 0.62),
        height=_round1(height * 0.62),
        canvas_w=canvas_w,
        usable_bottom=usable_bottom,
        pad=pad,
        gap=gap,
        existing=existing,
        density=density,
        item=item,
        band_index=band_index,
    )


def _try_place(
    rng: random.Random,
    *,
    width: float,
    height: float,
    canvas_w: float,
    usable_bottom: float,
    pad: float,
    gap: float,
    existing: list[ScatterBox],
    band_index: int,
    band_count: int,
    density: str,
    item: dict,
) -> ScatterBox | None:
    if usable_bottom - pad < height:
        return None
    usable_h = usable_bottom - pad
    bands = max(3, band_count)
    band = band_index % bands
    band_span = usable_h / bands
    band_top = pad + band * band_span
    band_bot = pad + (band + 1) * band_span
    x_hi = max(pad, canvas_w - pad - width)

    y_room = max(0.0, usable_bottom - pad - height)
    x_room = max(0.0, canvas_w - 2 * pad - width)
    prefer_y = pad + (
        y_room * (band_index / max(1, band_count - 1)) if band_count > 1 else y_room * 0.35
    )
    prefer_x = pad + (
        x_room * ((band_index * 2 + 1) % max(1, band_count) / max(1, band_count))
        if band_count > 1
        else x_room * 0.4
    )

    for attempt in range(140):
        if attempt < 40:
            jitter_y = min(28.0, max(6.0, y_room * 0.25))
            jitter_x = min(36.0, max(8.0, x_room * 0.2))
            y = prefer_y + rng.uniform(-jitter_y, jitter_y)
            y = min(max(pad, y), max(pad, usable_bottom - height))
            x = prefer_x + rng.uniform(-jitter_x, jitter_x)
            x = min(max(pad, x), max(pad, canvas_w - pad - width))
        elif attempt < 90:
            y_lo = band_top
            y_hi = max(y_lo, min(band_bot, usable_bottom) - height)
            if y_hi < y_lo:
                y_hi = y_lo
            x = pad if x_hi <= pad else rng.uniform(pad, x_hi)
            y = y_lo if y_hi <= y_lo else rng.uniform(y_lo, y_hi)
        else:
            y_lo = pad
            y_hi = max(pad, usable_bottom - height)
            if y_hi < y_lo:
                y_hi = y_lo
            x = pad if x_hi <= pad else rng.uniform(pad, x_hi)
            y = y_lo if y_hi <= y_lo else rng.uniform(y_lo, y_hi)
        candidate = ScatterBox(
            kind="icon",
            x=_round1(x),
            y=_round1(y),
            w=width,
            h=height,
            density=density,
            item=item,
        )
        if candidate.y + candidate.h > usable_bottom + 0.05:
            continue
        if any(_boxes_overlap(candidate, other, gap) for other in existing):
            continue
        return candidate

    step_x = max(8.0, width * 0.35)
    step_y = max(8.0, height * 0.35)
    y = pad
    while y + height <= usable_bottom + 0.05:
        x = pad
        while x + width <= canvas_w - pad + 0.05:
            candidate = ScatterBox(
                kind="icon",
                x=_round1(x),
                y=_round1(y),
                w=width,
                h=height,
                density=density,
                item=item,
            )
            if not any(_boxes_overlap(candidate, other, gap) for other in existing):
                return candidate
            x += step_x
        y += step_y
    return None


def _forced_slot_place(
    *,
    width: float,
    height: float,
    canvas_w: float,
    usable_bottom: float,
    pad: float,
    gap: float,
    existing: list[ScatterBox],
    density: str,
    item: dict,
    band_index: int,
) -> ScatterBox:
    cols = max(2, min(5, int((canvas_w - 2 * pad) // max(width, 1.0))))
    col_w = (canvas_w - 2 * pad) / cols
    for row in range(8):
        for col in range(cols):
            x = pad + col * col_w + max(0.0, (col_w - width) * ((band_index + col) % 3) / 4)
            y = pad + row * (height + gap)
            if y + height > usable_bottom + 0.05:
                continue
            x = min(max(pad, x), max(pad, canvas_w - pad - width))
            candidate = ScatterBox(
                kind="icon",
                x=_round1(x),
                y=_round1(y),
                w=width,
                h=height,
                density=density,
                item=item,
            )
            if not any(_boxes_overlap(candidate, other, gap) for other in existing):
                return candidate
    tiny_w = min(width, max(48.0, (canvas_w - 2 * pad) / 5))
    tiny_h = min(height, max(40.0, (usable_bottom - pad) / 5))
    y = pad
    while y + tiny_h <= usable_bottom + 0.05:
        x = pad
        while x + tiny_w <= canvas_w - pad + 0.05:
            candidate = ScatterBox(
                kind="icon",
                x=_round1(x),
                y=_round1(y),
                w=_round1(tiny_w),
                h=_round1(tiny_h),
                density=density,
                item=item,
            )
            if not any(_boxes_overlap(candidate, other, gap) for other in existing):
                return candidate
            x += tiny_w + gap
        y += tiny_h + gap
    raise RenderError(f"Could not place icon {item.get('id')!r} on banner canvas")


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
            place = "with-icons"
            parts.append(
                f'<div class="banner-notes {place} scatter" '
                f'style="left:{box.x}px;top:{box.y}px;width:{box.w}px">'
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
    if box is not None:
        style = f' style="left:{box.x}px;top:{box.y}px;width:{box.w}px"'
        scatter_class = " scatter"
    if tier == _TIER1:
        art = _svg_markup(item)
        return (
            f'<div class="icon-item tier1{scatter_class}" title="{title}"{style}>'
            f'<div class="icon-art">{art}</div>'
            f'<div class="icon-caption">{label}</div>'
            f"</div>"
        )
    if tier == _TIER4:
        return (
            f'<div class="icon-item tier4{scatter_class}" title="{title}"{style}>'
            f'<div class="icon-pill">{label}</div>'
            f"</div>"
        )
    art = _svg_markup(item)
    return (
        f'<div class="icon-item tier23 density-{density}{scatter_class}" '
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
