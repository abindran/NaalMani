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
    logos = len(icons) + len(notes)
    if logos == 0:
        return f'<header class="datehead">{full_digits}</header>'

    iso = str(sheet.get("date") or "")
    if logos == 1:
        return _single_logo_datehead_html(
            iso,
            icons,
            notes,
            day=str(day),
            month=str(month),
            year=str(year),
            full_digits=full_digits,
        )

    return _multi_logo_datehead_html(
        iso,
        icons,
        notes,
        day=str(day),
        month=str(month),
        year=str(year),
        full_digits=full_digits,
    )


def _hyphen_optical_width(tokens: dict) -> float:
    spacing = tokens["spacing"]
    sizes = tokens["fontSize"]
    return float(_px(sizes["hyphen"])) * 0.38 + 2 * float(_px(spacing["xs"]))


def _date_numeral_width(day: str, month: str, year: str, tokens: dict) -> float:
    """Optical width of a horizontal D-M-YYYY numeral run."""
    spacing = tokens["spacing"]
    sizes = tokens["fontSize"]
    advance = float(spacing.get("digitAdvance", "0.55"))
    date_size = float(_px(sizes["date"]))
    hyphen = _hyphen_optical_width(tokens)
    return (
        len(str(day)) * date_size * advance
        + hyphen
        + len(str(month)) * date_size * advance
        + hyphen
        + len(str(year)) * date_size * advance
    )


def _single_note_box(note: str, tokens: dict, *, density: str) -> ScatterBox:
    spacing = tokens["spacing"]
    sizes = tokens["fontSize"]
    note_text = _stack_banner_note(note)
    note_key = {
        "roomy": "iconCaptionNoteRoomy",
        "mid": "iconCaptionNoteMid",
        "dense": "iconCaptionNoteDense",
    }[density]
    font = float(
        str(sizes.get(note_key, sizes.get("iconCaptionNote", "20px"))).removesuffix(
            "px"
        )
    )
    lines = note_text.split("\n")
    longest = max((len(line) for line in lines), default=8)
    note_w = min(
        float(_px(spacing.get("iconNoteMax", "260px"))),
        max(150.0, longest * font * 0.72 + 16.0),
    )
    note_h = len(lines) * font * 1.25 + 10.0
    return ScatterBox(
        kind="note",
        x=0.0,
        y=0.0,
        w=_round1(note_w),
        h=_round1(note_h),
        density=density,
        art_size=0.0,
        note=note_text,
    )


def single_logo_layout(
    iso: str,
    icons: list[dict],
    notes: list[str],
    *,
    day: str,
    month: str,
    year: str,
) -> dict:
    """Place one mark beside horizontal D-M-YYYY (deterministic sizes)."""
    del iso  # reserved for future micro-offsets; sizes are deterministic
    if len(icons) + len(notes) != 1:
        raise RenderError("single_logo_layout requires exactly one logo")
    tokens = load_tokens()
    spacing = tokens["spacing"]
    sizes = tokens["fontSize"]
    density = "roomy"
    pair = float(_px(spacing.get("iconPairGap", spacing["xs"])))
    gap = float(_px(spacing["iconSingleGap"]))
    scale_min = float(str(spacing["iconSingleScaleMin"]))
    sheet_inner = float(_px(spacing["sheetWidth"])) - 2 * float(
        _px(spacing["sheetPadX"])
    )
    date_w = _date_numeral_width(day, month, year, tokens)
    date_h = float(_px(sizes["date"]))

    if icons:
        width, height, art = _estimate_icon_box(
            icons[0],
            tokens,
            density=density,
            multi_hero=False,
            pair=pair,
        )
        mark = ScatterBox(
            kind="icon",
            x=0.0,
            y=0.0,
            w=_round1(width),
            h=_round1(height),
            density=density,
            art_size=art,
            item=icons[0],
        )
    else:
        mark = _single_note_box(notes[0], tokens, density=density)

    natural = date_w + gap + mark.w
    scale = 1.0 if natural <= sheet_inner else max(scale_min, sheet_inner / natural)
    date_w_s = _round1(date_w * scale)
    date_h_s = _round1(date_h * scale)
    gap_s = _round1(gap * scale)
    mark_w_s = _round1(mark.w * scale)
    mark_h_s = _round1(mark.h * scale)
    art_s = _round1(mark.art_size * scale) if mark.art_size else 0.0
    mark_x = _round1(date_w_s + gap_s)
    mark_y = _round1(max(0.0, (date_h_s - mark_h_s) / 2.0))
    date_y = _round1(max(0.0, (mark_h_s - date_h_s) / 2.0))
    scaled_mark = ScatterBox(
        kind=mark.kind,
        x=mark_x,
        y=mark_y,
        w=mark_w_s,
        h=mark_h_s,
        density=density,
        art_size=art_s,
        item=mark.item,
        note=mark.note,
    )
    date_box = ScatterBox(
        kind="date",
        x=0.0,
        y=date_y,
        w=date_w_s,
        h=date_h_s,
        density=density,
    )
    return {
        "scale": _round1(scale),
        "gap": gap_s,
        "density": density,
        "date_box": date_box,
        "mark": scaled_mark,
        "mark_natural": mark,
        "content_w": _round1(date_w_s + gap_s + mark_w_s),
        "content_h": _round1(max(date_h_s, mark_h_s)),
    }


def _single_logo_datehead_html(
    iso: str,
    icons: list[dict],
    notes: list[str],
    *,
    day: str,
    month: str,
    year: str,
    full_digits: str,
) -> str:
    layout = single_logo_layout(
        iso, icons, notes, day=day, month=month, year=year
    )
    natural = layout["mark_natural"]
    density = layout["density"]
    scale = layout["scale"]
    mark_html = _single_mark_html(natural, density)
    mode = "has-icons" if icons else "has-banner"
    return (
        f'<header class="datehead single-logo {mode} icon-count-{len(icons)} '
        f'density-{density}" style="--datehead-scale:{scale}">'
        f'<div class="date-block date-full">{full_digits}</div>'
        f'<div class="icon-banner single" '
        f'style="width:calc({natural.w}px * var(--datehead-scale));'
        f'height:calc({natural.h}px * var(--datehead-scale))">'
        f"{mark_html}</div>"
        f"</header>"
    )


def _single_mark_html(box: ScatterBox, density: str) -> str:
    if box.kind == "note":
        blocks = "".join(
            f'<div class="banner-note">{_esc(line)}</div>'
            for line in str(box.note or "").split("\n")
            if line
        )
        return (
            f'<div class="banner-notes single" '
            f'style="width:calc({box.w}px * var(--datehead-scale))">'
            f"{blocks}</div>"
        )
    return _icon_html(box.item or {}, density, box=box, single=True)


def _datehead_fit_scale(natural: float, sheet_inner: float, scale_min: float) -> float:
    """Return a CSS scale that keeps natural width inside the sheet."""
    if natural <= sheet_inner + 1e-9:
        return 1.0
    raw = sheet_inner / natural
    floored = math.floor(raw * 100.0 + 1e-9) / 100.0
    if floored + 1e-9 >= scale_min:
        return round(floored, 2)
    return round(max(scale_min, raw), 2)


def multi_logo_horizontal_layout(
    iso: str,
    icons: list[dict],
    notes: list[str],
    *,
    day: str,
    month: str,
    year: str,
) -> dict:
    """Place 2+ marks beside horizontal D-M-YYYY in a content-sized cluster."""
    if len(icons) + len(notes) < 2:
        raise RenderError("multi_logo_horizontal_layout requires 2+ logos")
    tokens = load_tokens()
    spacing = tokens["spacing"]
    sizes = tokens["fontSize"]
    gap = float(_px(spacing["iconSingleGap"]))
    scale_min = float(str(spacing["iconMultiScaleMin"]))
    sheet_inner = float(_px(spacing["sheetWidth"])) - 2 * float(
        _px(spacing["sheetPadX"])
    )
    date_w = _date_numeral_width(day, month, year, tokens)
    date_h = float(_px(sizes["date"]))

    packed = _pack_multi_logo_cluster(
        iso,
        icons,
        notes,
        day=day,
        month=month,
        max_width=sheet_inner,
    )
    cluster_w = float(packed["canvas_w"])
    natural = date_w + gap + cluster_w
    scale = _datehead_fit_scale(natural, sheet_inner, scale_min)

    if natural * scale > sheet_inner + 0.55 or scale + 1e-9 < scale_min:
        target_cluster = max(120.0, sheet_inner / scale_min - date_w - gap)
        packed = _pack_multi_logo_cluster(
            iso,
            icons,
            notes,
            day=day,
            month=month,
            max_width=target_cluster,
        )
        cluster_w = float(packed["canvas_w"])
        natural = date_w + gap + cluster_w
        scale = _datehead_fit_scale(natural, sheet_inner, scale_min)
        if natural * scale_min > sheet_inner + 0.55:
            target_cluster = max(80.0, sheet_inner / scale_min - date_w - gap)
            packed = _pack_multi_logo_cluster(
                iso,
                icons,
                notes,
                day=day,
                month=month,
                max_width=target_cluster,
            )
            cluster_w = float(packed["canvas_w"])
            natural = date_w + gap + cluster_w
            scale = _datehead_fit_scale(natural, sheet_inner, scale_min)

    date_w_s = _round1(date_w * scale)
    date_h_s = _round1(date_h * scale)
    gap_s = _round1(gap * scale)
    cluster_w_s = _round1(cluster_w * scale)
    cluster_h = float(packed["canvas_h"])
    cluster_h_s = _round1(cluster_h * scale)
    date_y = _round1(max(0.0, (cluster_h_s - date_h_s) / 2.0))
    cluster_y = _round1(max(0.0, (date_h_s - cluster_h_s) / 2.0))
    date_box = ScatterBox(
        kind="date",
        x=0.0,
        y=date_y,
        w=date_w_s,
        h=date_h_s,
        density=packed["density"],
    )
    cluster_box = ScatterBox(
        kind="cluster",
        x=_round1(date_w_s + gap_s),
        y=cluster_y,
        w=cluster_w_s,
        h=cluster_h_s,
        density=packed["density"],
    )
    return {
        "scale": scale,
        "gap": gap_s,
        "density": packed["density"],
        "date_box": date_box,
        "cluster_box": cluster_box,
        "boxes": packed["boxes"],
        "canvas_w": packed["canvas_w"],
        "canvas_h": packed["canvas_h"],
        "content_w": _round1(date_w_s + gap_s + cluster_w_s),
        "content_h": _round1(max(date_h_s, cluster_h_s)),
    }


def _pack_multi_logo_cluster(
    iso: str,
    icons: list[dict],
    notes: list[str],
    *,
    day: str,
    month: str,
    max_width: float,
) -> dict:
    """Pack multi-logo marks in a height-filling 2-row / stacked cluster."""
    del day, month, iso
    tokens = load_tokens()
    spacing = tokens["spacing"]
    sizes = tokens["fontSize"]
    canvas_h = float(_px(spacing["iconCanvasHeight"]))
    pad = float(_px(spacing["iconScatterPad"]))
    gap = float(_px(spacing["iconItemClearance"]))
    pair = float(_px(spacing["iconPairGap"]))
    density = (
        "roomy" if len(icons) <= 2 else "dense" if len(icons) >= 5 else "mid"
    )
    multi_hero = (
        sum(1 for item in icons if item.get("render_tier") == "tier_3_festival") >= 2
    )
    logo_count = len(icons) + len(notes)

    def _icon_box(item: dict) -> ScatterBox:
        width, height, art = _estimate_icon_box(
            item,
            tokens,
            density=density,
            multi_hero=multi_hero,
            pair=pair,
        )
        return ScatterBox(
            kind="icon",
            x=0.0,
            y=0.0,
            w=_round1(width),
            h=_round1(height),
            density=density,
            art_size=art,
            item=item,
        )

    def _note_box() -> ScatterBox:
        note_text = _stack_banner_note(notes[0] if len(notes) == 1 else " ".join(notes))
        note_key = {
            "roomy": "iconCaptionNoteRoomy",
            "mid": "iconCaptionNoteMid",
            "dense": "iconCaptionNoteDense",
        }[density]
        font = float(str(sizes[note_key]).removesuffix("px"))
        lines = note_text.split("\n")
        longest = max((len(line) for line in lines), default=8)
        note_w = min(
            float(_px(spacing["iconNoteMax"])),
            max(150.0, longest * font * 0.72 + 16.0),
        )
        note_h = len(lines) * font * 1.25 + 10.0
        return ScatterBox(
            kind="note",
            x=0.0,
            y=0.0,
            w=_round1(note_w),
            h=_round1(note_h),
            density=density,
            art_size=0.0,
            note=note_text,
        )

    art_boxes = [
        _icon_box(item)
        for item in icons
        if item.get("render_tier") != _TIER4
    ]
    pill_boxes = [
        _icon_box(item)
        for item in icons
        if item.get("render_tier") == _TIER4
    ]
    if notes:
        pill_boxes.insert(0, _note_box())
    if len(pill_boxes) >= 2:
        pill_boxes = _normalize_pill_stack(pill_boxes, tokens, density=density)

    if logo_count == 2:
        stack = art_boxes + pill_boxes
        boxes, canvas_w = _stack_column_fill_height(
            stack, canvas_h=canvas_h, pad=pad, gap=gap, max_width=max_width
        )
    else:
        boxes, canvas_w = _two_row_cluster_layout(
            art_boxes,
            pill_boxes,
            canvas_h=canvas_h,
            pad=pad,
            gap=gap,
            max_width=max_width,
        )

    if canvas_w > max_width + 0.55 and max_width >= 80.0:
        shrink = max_width / canvas_w
        boxes = [
            ScatterBox(
                kind=box.kind,
                x=_round1(box.x * shrink),
                y=box.y,
                w=_round1(
                    max(
                        float(_px(spacing["iconPillMin"]))
                        if box.kind == "note"
                        or (box.item or {}).get("render_tier") == _TIER4
                        else 40.0,
                        box.w * shrink,
                    )
                ),
                h=box.h,
                density=box.density,
                art_size=box.art_size,
                item=box.item,
                note=box.note,
            )
            for box in boxes
        ]
        if boxes:
            canvas_w = _round1(max(box.x + box.w for box in boxes) + pad)

    return {
        "canvas_w": _round1(min(canvas_w, max(40.0, max_width))),
        "canvas_h": canvas_h,
        "density": density,
        "boxes": boxes,
    }


def _stack_column_fill_height(
    stack: list[ScatterBox],
    *,
    canvas_h: float,
    pad: float,
    gap: float,
    max_width: float,
) -> tuple[list[ScatterBox], float]:
    """Stack marks in one column and distribute them across canvas height."""
    if not stack:
        return [], pad * 2
    col_w = min(max(box.w for box in stack), max(40.0, max_width - 2 * pad))
    heights = [float(box.h) for box in stack]
    gap_space = gap * max(0, len(stack) - 1)
    total_h = sum(heights) + gap_space
    avail = max(40.0, canvas_h - 2 * pad)
    if total_h > avail + 1e-9 and len(stack) > 1:
        shrink = max(0.65, (avail - gap_space) / max(1.0, sum(heights)))
        heights = [max(28.0, h * shrink) for h in heights]
        total_h = sum(heights) + gap_space
    if total_h > avail + 1e-9 and len(stack) > 1:
        shrink = avail / total_h
        heights = [max(24.0, h * shrink) for h in heights]
        total_h = sum(heights) + gap_space
    elif total_h + 1e-9 < avail and len(stack) >= 1:
        grow = (avail - gap_space) / max(1.0, sum(heights))
        heights = [h * grow for h in heights]
        total_h = sum(heights) + gap_space
    y = pad
    out: list[ScatterBox] = []
    for box, height in zip(stack, heights, strict=True):
        fill_col = box.kind == "note" or (box.item or {}).get("render_tier") == _TIER4
        out_w = col_w if fill_col else min(col_w, box.w)
        y_i = _round1(y)
        h_i = _round1(height)
        if y_i + h_i > canvas_h - pad:
            h_i = _round1(max(24.0, canvas_h - pad - y_i))
        out.append(
            ScatterBox(
                kind=box.kind,
                x=_round1(pad),
                y=y_i,
                w=_round1(out_w),
                h=h_i,
                density=box.density,
                art_size=box.art_size,
                item=box.item,
                note=box.note,
            )
        )
        y = y_i + h_i + gap
    return out, _round1(pad + col_w + pad)


def _two_row_cluster_layout(
    art_boxes: list[ScatterBox],
    pill_boxes: list[ScatterBox],
    *,
    canvas_h: float,
    pad: float,
    gap: float,
    max_width: float,
) -> tuple[list[ScatterBox], float]:
    """Place art marks in a 2-row grid with an optional stacked pill column."""
    avail_h = max(40.0, canvas_h - 2 * pad)
    if not art_boxes:
        grid = _place_two_row_grid(
            pill_boxes,
            x0=pad,
            y0=pad,
            avail_w=max(40.0, max_width - 2 * pad),
            avail_h=avail_h,
            gap=gap,
        )
        if not grid:
            return [], pad * 2
        return grid, _round1(max(box.x + box.w for box in grid) + pad)

    right_w = 0.0
    right_boxes: list[ScatterBox] = []
    if pill_boxes:
        right_w = min(
            max(box.w for box in pill_boxes),
            max(40.0, max_width * 0.42),
        )
        heights = [float(box.h) for box in pill_boxes]
        gap_space = gap * max(0, len(pill_boxes) - 1)
        total_h = sum(heights) + gap_space
        if total_h > avail_h + 1e-9 and len(pill_boxes) > 1:
            shrink = max(0.65, (avail_h - gap_space) / max(1.0, sum(heights)))
            heights = [max(28.0, h * shrink) for h in heights]
            total_h = sum(heights) + gap_space
        elif total_h + 1e-9 < avail_h and len(pill_boxes) >= 1:
            # Grow pills to span the datehead so cream under badges is covered.
            grow = (avail_h - gap_space) / max(1.0, sum(heights))
            heights = [h * grow for h in heights]
            total_h = sum(heights) + gap_space
        y = pad
        for box, height in zip(pill_boxes, heights, strict=True):
            y_i = _round1(y)
            h_i = _round1(height)
            if y_i + h_i > canvas_h - pad:
                h_i = _round1(max(24.0, canvas_h - pad - y_i))
            right_boxes.append(
                ScatterBox(
                    kind=box.kind,
                    x=0.0,
                    y=y_i,
                    w=_round1(right_w),
                    h=h_i,
                    density=box.density,
                    art_size=box.art_size,
                    item=box.item,
                    note=box.note,
                )
            )
            y = y_i + h_i + gap

    left_budget = max(
        80.0,
        max_width - 2 * pad - (right_w + gap if right_boxes else 0.0),
    )
    grid_boxes = _place_two_row_grid(
        art_boxes,
        x0=pad,
        y0=pad,
        avail_w=left_budget,
        avail_h=avail_h,
        gap=gap,
    )
    left_right = (
        max((box.x + box.w for box in grid_boxes), default=pad)
        if grid_boxes
        else pad
    )
    right_x = _round1(left_right + (gap if grid_boxes and right_boxes else 0.0))
    placed_right = [
        ScatterBox(
            kind=box.kind,
            x=right_x,
            y=box.y,
            w=box.w,
            h=box.h,
            density=box.density,
            art_size=box.art_size,
            item=box.item,
            note=box.note,
        )
        for box in right_boxes
    ]
    boxes = grid_boxes + placed_right
    if not boxes:
        return [], pad * 2
    canvas_w = _round1(max(box.x + box.w for box in boxes) + pad)
    return boxes, canvas_w


def _place_two_row_grid(
    items: list[ScatterBox],
    *,
    x0: float,
    y0: float,
    avail_w: float,
    avail_h: float,
    gap: float,
) -> list[ScatterBox]:
    """Pack items into two balanced left-aligned rows inside the bounds."""
    if not items:
        return []
    n = len(items)
    if n == 1:
        box = items[0]
        h_i = _round1(min(box.h, avail_h))
        return [
            ScatterBox(
                kind=box.kind,
                x=_round1(x0),
                y=_round1(y0 + max(0.0, (avail_h - h_i) * 0.5)),
                w=_round1(min(box.w, avail_w)),
                h=h_i,
                density=box.density,
                art_size=box.art_size,
                item=box.item,
                note=box.note,
            )
        ]

    top_count = math.ceil(n / 2)
    rows = [items[:top_count], items[top_count:]]
    row_heights = [max(box.h for box in row) if row else 0.0 for row in rows]
    live = [h for h in row_heights if h > 0]
    gap_space = gap * max(0, len(live) - 1)
    total_h = sum(row_heights) + gap_space
    if total_h > avail_h + 1e-9 and total_h > 0:
        shrink = max(0.65, avail_h / total_h)
        row_heights = [h * shrink for h in row_heights]
        live = [h for h in row_heights if h > 0]
        gap_space = gap * max(0, len(live) - 1)
        total_h = sum(row_heights) + gap_space
    elif total_h + 1e-9 < avail_h and sum(row_heights) > 0:
        # Stretch both rows so the grid covers the full datehead height.
        grow = (avail_h - gap_space) / max(1.0, sum(row_heights))
        row_heights = [h * grow for h in row_heights]
        total_h = sum(row_heights) + gap_space
    y = y0
    out: list[ScatterBox] = []
    for row, row_h in zip(rows, row_heights, strict=True):
        if not row:
            continue
        widths = [box.w for box in row]
        row_w = sum(widths) + gap * max(0, len(row) - 1)
        if row_w > avail_w + 1e-9 and row_w > 0:
            scale = max(0.65, avail_w / row_w)
            widths = [max(40.0, w * scale) for w in widths]
        x = x0
        y_i = _round1(y)
        h_row = _round1(row_h)
        if y_i + h_row > y0 + avail_h:
            h_row = _round1(max(24.0, y0 + avail_h - y_i))
        for box, width in zip(row, widths, strict=True):
            # Fill the row cell height so art marks cover empty cream.
            h_i = h_row
            out.append(
                ScatterBox(
                    kind=box.kind,
                    x=_round1(x),
                    y=y_i,
                    w=_round1(width),
                    h=h_i,
                    density=box.density,
                    art_size=box.art_size,
                    item=box.item,
                    note=box.note,
                )
            )
            x += width + gap
        y = y_i + h_row + gap
    return out



def _multi_logo_datehead_html(
    iso: str,
    icons: list[dict],
    notes: list[str],
    *,
    day: str,
    month: str,
    year: str,
    full_digits: str,
) -> str:
    layout = multi_logo_horizontal_layout(
        iso, icons, notes, day=day, month=month, year=year
    )
    density = layout["density"]
    scale = layout["scale"]
    banner = _banner_scatter_html(layout)
    mode = "has-icons" if icons else "has-banner"
    return (
        f'<header class="datehead multi-logo {mode} icon-count-{len(icons)} '
        f'density-{density}" style="--datehead-scale:{scale}">'
        f'<div class="date-block date-full">{full_digits}</div>'
        f"{banner}"
        f"</header>"
    )



def _layout_units_ltr(
    units: list[list[ScatterBox]],
    *,
    tokens: dict,
    canvas_w: float,
    canvas_h: float,
    pad: float,
    min_gap: float,
    rng: random.Random,
    compact: bool = False,
) -> list[ScatterBox]:
    """Spring-distribute units across ~90% of the canvas width."""
    if not units:
        return []
    spacing = tokens["spacing"]
    if compact:
        span_lo = pad
        span_hi = max(pad + 40.0, canvas_w - pad)
    else:
        span_lo = max(pad, canvas_w * 0.04)
        span_hi = min(canvas_w - pad, canvas_w * 0.96)
    span = max(40.0, span_hi - span_lo)
    n = len(units)
    clearance = max(min_gap, 14.0)

    # Working copies so we can grow/shrink widths to kill cream gulfs.
    work: list[list[ScatterBox]] = [[box for box in unit] for unit in units]

    def _unit_width(unit: list[ScatterBox]) -> float:
        if not unit:
            return 0.0
        max_w = max(box.w for box in unit)
        # 3+ badge pockets render as a 2-column grid.
        if len(unit) >= 3 and all(
            (box.item or {}).get("render_tier") == _TIER1 for box in unit
        ):
            # Two full columns plus clearance between them.
            return _round1(max_w * 2 + clearance)
        return max_w

    def _widths() -> list[float]:
        return [_unit_width(unit) for unit in work]

    widths = _widths()
    total_w = sum(widths)

    # If still too wide for clearance gaps, shrink notes/pills first —
    # never downscale festival/observance artwork below token size.
    need = total_w + clearance * max(0, n - 1)
    if need > span and total_w > 0:
        overflow = need - span
        for i, unit in enumerate(work):
            if overflow <= 0.5:
                break
            new_unit = []
            for box in unit:
                shrinkable = box.kind == "note" or (
                    box.item or {}
                ).get("render_tier") == _TIER4
                pill_floor = float(_px(spacing.get("iconPillMin", "210px")))
                floor = pill_floor if shrinkable else 120.0
                if shrinkable and box.w > floor:
                    cut = min(overflow, box.w - floor)
                    overflow -= cut
                    new_unit.append(
                        ScatterBox(
                            kind=box.kind,
                            x=box.x,
                            y=box.y,
                            w=_round1(box.w - cut),
                            h=box.h,
                            density=box.density,
                            art_size=box.art_size,
                            item=box.item,
                            note=box.note,
                        )
                    )
                else:
                    new_unit.append(box)
            work[i] = new_unit
        widths = _widths()
        total_w = sum(widths)
        need = total_w + clearance * max(0, n - 1)
        if need > span and total_w > 0:
            # Last resort: trim box widths until clearance gaps fit.
            # Keep art_size intact so heroes stay at token scale; never
            # squeeze pills below iconPillMin (causes 4-line wraps).
            target = max(40.0, span - clearance * max(0, n - 1))
            scale = min(1.0, target / total_w) if total_w else 1.0
            scale = max(0.82, scale)
            pill_floor = float(_px(spacing.get("iconPillMin", "210px")))

            def _floor_for(box: ScatterBox) -> float:
                if box.kind == "note" or (box.item or {}).get("render_tier") == _TIER4:
                    return pill_floor
                return 40.0

            work = [
                [
                    ScatterBox(
                        kind=box.kind,
                        x=box.x,
                        y=box.y,
                        w=_round1(max(_floor_for(box), box.w * scale)),
                        h=box.h,
                        density=box.density,
                        art_size=box.art_size,
                        item=box.item,
                        note=box.note,
                    )
                    for box in unit
                ]
                for unit in work
            ]
            widths = _widths()
            total_w = sum(widths)

    if n == 1:
        unit_w = widths[0]
        x = span_lo + max(0.0, (span - unit_w) * (0.0 if compact else 0.28))
        return _place_unit_column(
            work[0],
            x=x,
            unit_w=unit_w,
            canvas_w=canvas_w,
            canvas_h=canvas_h,
            pad=pad,
            rng=rng,
            index=0,
            stack_gap=clearance,
        )

    if compact or n != 2:
        inner_free = max(0.0, span - total_w)
        gap = clearance if compact else max(clearance, inner_free / (n - 1))
        used = total_w + gap * (n - 1)
        if used > span + 0.05:
            gap = clearance
        x0 = span_lo
        if (not compact) and total_w + gap * (n - 1) < span:
            # Center the packed row inside the span (still edge-tight).
            x0 = span_lo + max(0.0, (span - (total_w + gap * (n - 1))) * 0.5)
        xs = []
        cursor = x0
        for width in widths:
            xs.append(cursor)
            cursor += width + gap
    else:
        xs = [span_lo, span_hi - widths[1]]
        if xs[1] < xs[0] + widths[0] + clearance:
            xs[1] = xs[0] + widths[0] + clearance

    placed: list[ScatterBox] = []
    for index, (unit, x, unit_w) in enumerate(zip(work, xs, widths, strict=True)):
        placed.extend(
            _place_unit_column(
                unit,
                x=x,
                unit_w=unit_w,
                canvas_w=canvas_w,
                canvas_h=canvas_h,
                pad=pad,
                rng=rng,
                index=index,
                stack_gap=clearance,
            )
        )
    return placed


def _place_unit_column(
    unit: list[ScatterBox],
    *,
    x: float,
    unit_w: float,
    canvas_w: float,
    canvas_h: float,
    pad: float,
    rng: random.Random,
    index: int,
    stack_gap: float,
) -> list[ScatterBox]:
    """Stack a unit with editorial stagger; 3+ badges use a 2-column grid."""
    if not unit:
        return []
    # Notes/pills and short stacks stay single-column; busy badge pockets
    # use two columns so they fit the banner height.
    use_grid = len(unit) >= 3 and all(
        (box.item or {}).get("render_tier") == _TIER1 for box in unit
    )
    if use_grid:
        return _place_badge_grid(
            unit,
            x=x,
            unit_w=unit_w,
            canvas_w=canvas_w,
            canvas_h=canvas_h,
            pad=pad,
            rng=rng,
            stack_gap=stack_gap,
        )

    col_w = max(unit_w, max(box.w for box in unit))
    # Keep the LTR slot. If the column is too wide for the remaining
    # canvas, shrink the column — never slide `x` left into the prior unit.
    x = max(pad, x)
    col_w = min(col_w, max(40.0, canvas_w - pad - x))
    # Stacked pills need ≥12px visual clearance between boxes.
    has_pills = any(
        (box.item or {}).get("render_tier") == _TIER4 for box in unit
    )
    gap = max(stack_gap, 12.0) if has_pills and len(unit) > 1 else stack_gap
    heights = [box.h for box in unit]
    total_h = sum(heights) + gap * max(0, len(unit) - 1)
    avail_h = max(40.0, canvas_h - 2 * pad)
    if total_h > avail_h and len(unit) > 1:
        # Keep ≥12px gaps; shrink box heights so the stack fits the banner.
        gap_space = gap * (len(unit) - 1)
        scale = max(0.72, (avail_h - gap_space) / max(1.0, sum(heights)))
        heights = [max(28.0, h * scale) for h in heights]
        total_h = sum(heights) + gap_space
    rhythm = (0.02, 0.12, 0.06, 0.18, 0.08)
    y_bias = rhythm[index % len(rhythm)] + rng.uniform(0.0, 0.03)
    y0 = pad + y_bias * max(0.0, canvas_h - 2 * pad - total_h)
    y0 = min(max(pad, y0), max(pad, canvas_h - pad - total_h))

    out: list[ScatterBox] = []
    y = y0
    for box, height in zip(unit, heights, strict=True):
        # Notes/pills fill the shared column and left-align so centering
        # cannot eat the clearance gap to the previous LTR unit.
        fill_col = box.kind == "note" or (
            (box.item or {}).get("render_tier") == _TIER4
        )
        out_w = col_w if fill_col else box.w
        out_w = min(out_w, max(40.0, canvas_w - 2 * pad))
        bx = x if fill_col else x + max(0.0, (col_w - out_w) * 0.5)
        bx = min(max(pad, bx), max(pad, canvas_w - pad - out_w))
        by = min(max(pad, y), max(pad, canvas_h - pad - height))
        # Never clamp a later box upward into the previous one.
        if out and by < out[-1].y + out[-1].h + gap:
            by = out[-1].y + out[-1].h + gap
            if by + height > canvas_h - pad:
                height = max(28.0, canvas_h - pad - by)
        out.append(
            ScatterBox(
                kind=box.kind,
                x=_round1(bx),
                y=_round1(by),
                w=_round1(out_w),
                h=_round1(height),
                density=box.density,
                art_size=box.art_size,
                item=box.item,
                note=box.note,
            )
        )
        y = by + height + gap
    return out


def _place_badge_grid(
    unit: list[ScatterBox],
    *,
    x: float,
    unit_w: float,
    canvas_w: float,
    canvas_h: float,
    pad: float,
    rng: random.Random,
    stack_gap: float,
) -> list[ScatterBox]:
    """Two-column badge pocket near DD-M."""
    max_w = max(box.w for box in unit)
    rows = (len(unit) + 1) // 2
    row_h = max(box.h for box in unit)
    total_h = rows * row_h + stack_gap * max(0, rows - 1)
    grid_w = max(unit_w, max_w * 2 + stack_gap)
    x = min(max(pad, x), max(pad, canvas_w - pad - min(grid_w, canvas_w - 2 * pad)))
    y_bias = 0.02 + rng.uniform(0.0, 0.04)
    y0 = pad + y_bias * max(0.0, canvas_h - 2 * pad - total_h)
    y0 = min(max(pad, y0), max(pad, canvas_h - pad - total_h))
    # Pitch must clear the widest badge by stack_gap so same-row cells
    # never collide (float-safe).
    tight_pitch = max_w + stack_gap

    out: list[ScatterBox] = []
    for i, box in enumerate(unit):
        col = i % 2
        row = i // 2
        bx = x + col * tight_pitch
        by = y0 + row * (row_h + stack_gap)
        bx = min(max(pad, bx), max(pad, canvas_w - pad - box.w))
        by = min(max(pad, by), max(pad, canvas_h - pad - box.h))
        out.append(
            ScatterBox(
                kind=box.kind,
                x=_round1(bx),
                y=_round1(by),
                w=box.w,
                h=box.h,
                density=box.density,
                art_size=box.art_size,
                item=box.item,
                note=box.note,
            )
        )
    return out



def _iso_rng(iso: str) -> random.Random:
    digest = hashlib.sha256(str(iso).encode("utf-8")).hexdigest()
    return random.Random(int(digest[:16], 16))


def _round1(value: float) -> float:
    return round(float(value), 1)


def _art_size_for(
    item: dict, tokens: dict, *, density: str, multi_hero: bool
) -> float:
    spacing = tokens["spacing"]
    tier = str(item.get("render_tier") or "")
    suffix = {"roomy": "Roomy", "mid": "Mid", "dense": "Dense"}[density]
    if tier == _TIER1:
        return float(_px(spacing[f"iconBadge{suffix}"]))
    if tier == "tier_2_observance":
        return float(_px(spacing[f"iconObservance{suffix}"]))
    if tier == "tier_3_festival":
        size = float(_px(spacing[f"iconHero{suffix}"]))
        if multi_hero and density != "dense":
            size = min(size, float(_px(spacing["iconHeroDense"])))
        return size
    return 0.0


def _caption_font(tier: str, density: str, sizes: dict) -> float:
    suffix = {"roomy": "Roomy", "mid": "Mid", "dense": "Dense"}[density]
    if tier == _TIER1:
        key = f"iconCaptionBadge{suffix}"
        fallback = "iconCaptionBadge"
    elif tier == "tier_2_observance":
        key = f"iconCaptionObservance{suffix}"
        fallback = "iconCaptionObservance"
    elif tier == _TIER4:
        key = f"iconCaptionPill{suffix}"
        fallback = "iconCaptionPill"
    else:
        key = f"iconCaptionHero{suffix}"
        fallback = "iconCaptionHero"
    return float(str(sizes.get(key, sizes.get(fallback, "16px"))).removesuffix("px"))


def _estimate_icon_box(
    item: dict,
    tokens: dict,
    *,
    density: str,
    multi_hero: bool,
    pair: float,
) -> tuple[float, float, float]:
    sizes = tokens["fontSize"]
    tier = str(item.get("render_tier") or "")
    label = str(item.get("tamil_label") or "")
    if tier == _TIER4:
        return (*_estimate_pill_box(label, tokens, density=density), 0.0)
    art = _art_size_for(item, tokens, density=density, multi_hero=multi_hero)
    font = _caption_font(tier, density, sizes)
    if tier == _TIER1:
        max_w = max(art + 28.0, 110.0)
    elif tier == "tier_2_observance":
        max_w = art + 44.0
    else:
        max_w = art + 48.0
    text_w, text_h = _estimate_text(label, max_w, font=font, max_lines=3)
    return _round1(max(art, text_w)), _round1(art + pair + text_h), art


def _estimate_text(
    label: str, max_w: float, *, font: float, max_lines: int
) -> tuple[float, float]:
    if not label:
        return 40.0, font * 1.2
    # Tamil Display glyphs run wider than Latin lining averages.
    char_w = font * 1.05
    lines = max(1, min(max_lines, math.ceil((len(label) * char_w) / max(1.0, max_w))))
    width = min(max_w, max(char_w * 4, len(label) * char_w / lines))
    height = lines * font * 1.25
    return width, height


def _tamil_char_w(font: float) -> float:
    # Optical advance for Noto Sans Tamil Bold inside pill padding.
    return font * 0.72


def _wrap_pill_lines(label: str, text_max: float, font: float) -> list[str]:
    """Word-wrap Tamil pill labels; prefer at most two balanced lines."""
    words = [part for part in str(label).split() if part]
    if not words:
        return [""]
    char_w = _tamil_char_w(font)

    def _fits(text: str) -> bool:
        return len(text) * char_w <= text_max + 0.05

    # Prefer a clean 1–2 line split (never mid-word).
    if len(words) >= 2:
        for split_at in range(1, len(words)):
            left = " ".join(words[:split_at])
            right = " ".join(words[split_at:])
            if _fits(left) and _fits(right):
                return [left, right]
        if _fits(" ".join(words)):
            return [" ".join(words)]

    lines: list[str] = []
    current = words[0]
    for word in words[1:]:
        trial = f"{current} {word}"
        if _fits(trial):
            current = trial
        else:
            lines.append(current)
            current = word
    lines.append(current)
    return lines


def _estimate_pill_box(
    label: str, tokens: dict, *, density: str
) -> tuple[float, float]:
    """Width/height so long Tamil pills wrap to at most two lines."""
    spacing = tokens["spacing"]
    sizes = tokens["fontSize"]
    max_w = float(_px(spacing["iconPillMax"]))
    min_w = float(_px(spacing.get("iconPillMin", "210px")))
    font = _caption_font(_TIER4, density, sizes)
    pad_x = float(
        _px(spacing.get(f"iconPillPadX{density.title()}", spacing["iconPillPadX"]))
    )
    pad_y = float(
        _px(spacing.get(f"iconPillPadY{density.title()}", spacing["iconPillPadY"]))
    )
    border = float(_px(spacing.get("iconPillBorder", "2px")))
    char_w = _tamil_char_w(font)
    words = [part for part in str(label).split() if part] or [""]
    longest = max(len(word) for word in words)
    # Prefer a wide pill so labels land on 1–2 lines, never a skinny 4-line stack.
    needed = max(longest * char_w, (len(label) * char_w) / 2.0) + 2 * pad_x
    width = min(max_w, max(min_w, needed))
    text_max = max(40.0, width - 2 * pad_x)
    lines = _wrap_pill_lines(label, text_max, font)
    # Widen until the wrap is ≤2 lines (or we hit max).
    while len(lines) > 2 and width < max_w - 0.5:
        width = min(max_w, width + 16.0)
        text_max = max(40.0, width - 2 * pad_x)
        lines = _wrap_pill_lines(label, text_max, font)
    line_count = max(1, min(2, len(lines))) if len(lines) <= 2 else len(lines)
    # Conservative height: use actual wrap count (capped awareness) + padding/border.
    height = (
        max(line_count, len(lines)) * font * 1.25 + 2 * pad_y + 2 * border + 4.0
    )
    return _round1(width), _round1(height)


def _normalize_pill_stack(
    stack: list[ScatterBox], tokens: dict, *, density: str
) -> list[ScatterBox]:
    """Share one generous width across stacked pills; recompute heights."""
    if len(stack) < 2:
        return stack
    pills = [
        box
        for box in stack
        if box.kind == "icon"
        and (box.item or {}).get("render_tier") == _TIER4
    ]
    if len(pills) < 2:
        return stack
    shared_w = max(box.w for box in pills)
    shared_w = max(
        shared_w, float(_px(tokens["spacing"].get("iconPillMin", "210px")))
    )
    shared_w = min(shared_w, float(_px(tokens["spacing"]["iconPillMax"])))
    out: list[ScatterBox] = []
    for box in stack:
        if box.kind == "icon" and (box.item or {}).get("render_tier") == _TIER4:
            label = str((box.item or {}).get("tamil_label") or "")
            # Force shared column width; height from wrap at that width.
            font = _caption_font(_TIER4, density, tokens["fontSize"])
            pad_x = float(
                _px(
                    tokens["spacing"].get(
                        f"iconPillPadX{density.title()}",
                        tokens["spacing"]["iconPillPadX"],
                    )
                )
            )
            pad_y = float(
                _px(
                    tokens["spacing"].get(
                        f"iconPillPadY{density.title()}",
                        tokens["spacing"]["iconPillPadY"],
                    )
                )
            )
            border = float(_px(tokens["spacing"].get("iconPillBorder", "2px")))
            lines = _wrap_pill_lines(label, max(40.0, shared_w - 2 * pad_x), font)
            height = len(lines) * font * 1.25 + 2 * pad_y + 2 * border + 4.0
            out.append(
                ScatterBox(
                    kind=box.kind,
                    x=box.x,
                    y=box.y,
                    w=_round1(shared_w),
                    h=_round1(height),
                    density=box.density,
                    art_size=box.art_size,
                    item=box.item,
                    note=box.note,
                )
            )
        else:
            out.append(box)
    return out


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
    # Epsilon absorbs float noise from 1-decimal layout rounding.
    eps = 0.05
    return not (
        a.x + a.w + gap <= b.x + eps
        or b.x + b.w + gap <= a.x + eps
        or a.y + a.h + gap <= b.y + eps
        or b.y + b.h + gap <= a.y + eps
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
            item,
            tokens,
            density=density,
            multi_hero=multi_hero,
            pair=pair,
        )
        width = min(width, max(40.0, x1 - x0))
        height = min(height, max(40.0, y1 - y0))
        if mode == "stack":
            if n >= 3:
                col = index % 2
                row = index // 2
                col_pitch = min(max(width + gap, 70.0), max(70.0, x1 - x0 - width))
                row_pitch = height + gap
                prefer_x = x0 + col * col_pitch
                prefer_y = y0 + row * row_pitch
            else:
                prefer_x = x0 + index * 14.0
                prefer_y = y0 + index * (height + gap)
        elif mode == "hero":
            span = max(0.0, x1 - x0 - width)
            if n == 1:
                prefer_x = x0 + 0.52 * span
            else:
                prefer_x = x0 + (0.04 + 0.88 * index / (n - 1)) * span
            prefer_y = y0 + (0.04 + 0.32 * (index % 3)) * max(0.0, y1 - y0 - height)
        elif mode == "pills":
            prefer_x = x0 + max(0.0, (x1 - x0 - width) * (0.08 + 0.35 * (index % 2)))
            prefer_y = y0 + (0.18 + 0.32 * index) * max(0.0, y1 - y0 - height)
        else:
            span = max(0.0, x1 - x0 - width)
            if n == 1:
                prefer_x = x0 + 0.38 * span
                prefer_y = y0 + 0.18 * max(0.0, y1 - y0 - height)
            elif n == 2:
                prefer_x = x0 + (0.04 + 0.78 * index) * span
                prefer_y = y0 + (0.10 + 0.40 * index) * max(0.0, y1 - y0 - height)
            else:
                prefer_x = x0 + (index + 0.35) / n * span
                prefer_y = y0 + (0.10 + 0.36 * (index % 2)) * max(0.0, y1 - y0 - height)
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
                f'style="left:calc({box.x}px * var(--datehead-scale));'
                f'top:calc({box.y}px * var(--datehead-scale));'
                f'width:calc({box.w}px * var(--datehead-scale));'
                f'max-width:calc({box.w}px * var(--datehead-scale))">'
                f"{blocks}</div>"
            )
            continue
        parts.append(
            _icon_html(
                box.item or {},
                box.density,
                box=box,
                canvas_w=canvas_w,
                scaled=True,
            )
        )
    return (
        f'<div class="icon-banner scatter multi" '
        f'style="width:calc({canvas_w}px * var(--datehead-scale));'
        f'height:calc({canvas_h}px * var(--datehead-scale))">'
        f"{''.join(parts)}</div>"
    )


def _box_pct(box: ScatterBox, canvas_w: float) -> tuple[float, float]:
    if canvas_w <= 0:
        return 0.0, 0.0
    return _round1(100.0 * box.x / canvas_w), _round1(100.0 * box.w / canvas_w)


def _icon_html(
    item: dict,
    density: str,
    *,
    box: ScatterBox | None = None,
    canvas_w: float | None = None,
    single: bool = False,
    scaled: bool = False,
) -> str:
    tier = str(item.get("render_tier") or "")
    label = _esc(item.get("tamil_label"))
    title = _esc(item.get("english_label"))
    style = ""
    place_class = ""
    tier_class = "tier1"
    if tier == _TIER4:
        tier_class = "tier4"
    elif tier == "tier_2_observance":
        tier_class = "tier2"
    elif tier == "tier_3_festival":
        tier_class = "tier3"
    if box is not None:
        art = box.art_size or 0.0
        if single:
            art_css = (
                f";--art-size:calc({int(round(art))}px * var(--datehead-scale))"
                if art
                else ""
            )
            style = (
                f' style="width:calc({box.w}px * var(--datehead-scale)){art_css}"'
            )
            place_class = " single"
        elif scaled:
            art_css = (
                f";--art-size:calc({int(round(art))}px * var(--datehead-scale))"
                if art
                else ""
            )
            style = (
                f' style="left:calc({box.x}px * var(--datehead-scale));'
                f'top:calc({box.y}px * var(--datehead-scale));'
                f'width:calc({box.w}px * var(--datehead-scale)){art_css}"'
            )
            place_class = " scatter"
        elif canvas_w and canvas_w > 0:
            art_css = f";--art-size:{int(round(art))}px" if art else ""
            left, width = _box_pct(box, canvas_w)
            style = (
                f' style="left:{left}%;top:{box.y}px;width:{width}%{art_css}"'
            )
            place_class = " scatter"
        else:
            art_css = f";--art-size:{int(round(art))}px" if art else ""
            style = (
                f' style="left:{box.x}px;top:{box.y}px;width:{box.w}px{art_css}"'
            )
            place_class = " scatter"
    if tier == _TIER4:
        return (
            f'<div class="icon-item {tier_class}{place_class}" title="{title}"{style}>'
            f'<div class="icon-pill">{label}</div>'
            f"</div>"
        )
    art = _svg_markup(item)
    return (
        f'<div class="icon-item {tier_class} density-{density}{place_class}" '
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
