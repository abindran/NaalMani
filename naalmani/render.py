"""Render a sheet document to HTML and a high-resolution PNG.

Tamil text is shaped by Chrome/Chromium with Noto Sans Tamil, so vowel
signs and ligatures stay intact. The layout is fixed at the reference
sheet's 1446 by 1068 proportions and screenshotted with a device scale
so the PNG is crisp.
"""

from __future__ import annotations

import html
import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

from naalmani.sheet import CHART_CELLS, RASIS

_TOKEN_GROUPS = (
    ("color", "--color-"),
    ("fontFamily", "--font-"),
    ("fontSize", "--size-"),
    ("spacing", "--space-"),
    ("radius", "--radius-"),
)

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
  <header class="datehead">
    <span class="digits day">{_esc(day)}</span>
    <span class="hy">-</span>
    <span class="digits month">{_esc(month)}</span>
    <span class="hy">-</span>
    <span class="digits year">{_esc(year)}</span>
  </header>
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
