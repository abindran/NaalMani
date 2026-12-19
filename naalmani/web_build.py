"""Generate the committed static web site from ``data/2027``."""

from __future__ import annotations

import argparse
import html
import json
import shutil
from datetime import date, timedelta
from pathlib import Path

from naalmani.render import load_tokens
from naalmani.sheet import CHART_CELLS, RASIS

SITE_ORIGIN = "https://naalmani.uyil.org"
YEAR = 2027
FIRST = date(YEAR, 1, 1)
LAST = date(YEAR, 12, 31)
GOOGLE_FONTS_HREF = (
    "https://fonts.googleapis.com/css2"
    "?family=Noto+Sans+Display:wght@700"
    "&family=Noto+Sans+Tamil:wght@700"
    "&family=Noto+Sans:wght@400;700"
    "&display=swap"
)


def repo_root() -> Path:
    """Return the repository root that holds ``data/2027``."""
    here = Path(__file__).resolve()
    for parent in here.parents:
        if (parent / "data" / "2027").is_dir():
            return parent
    raise FileNotFoundError("Could not find data/2027 from the package path.")


def data_dir(root: Path | None = None) -> Path:
    """Return ``data/2027``."""
    return (root or repo_root()) / "data" / "2027"


def web_dir(root: Path | None = None) -> Path:
    """Return the committed static site directory ``web``."""
    return (root or repo_root()) / "web"


def parse_iso(value: str) -> date:
    """Parse ``YYYY-MM-DD`` into a date."""
    return date.fromisoformat(value)


def clamp_local_date(local: date) -> tuple[str, bool]:
    """Return the day page id and whether a fallback cue is required."""
    if local < FIRST:
        return FIRST.isoformat(), True
    if local > LAST:
        return LAST.isoformat(), True
    return local.isoformat(), False


def neighbor_href(day: date, delta: int) -> str | None:
    """Return ``/YYYY-MM-DD/`` for an in-year neighbor, else ``None``."""
    target = day + timedelta(days=delta)
    if target.year != YEAR:
        return None
    return f"/{target.isoformat()}/"


def day_dates() -> list[date]:
    """Return every civil day in 2027."""
    days: list[date] = []
    cursor = FIRST
    while cursor <= LAST:
        days.append(cursor)
        cursor += timedelta(days=1)
    return days


def _esc(value) -> str:
    if value is None:
        return ""
    return html.escape(str(value), quote=True)


def _br(value) -> str:
    if value is None:
        return ""
    text = str(value)
    return "<br>".join(_esc(part) for part in text.split("\n"))


def _date_parts(iso: str) -> tuple[str, str, str]:
    year, month, day = iso.split("-")
    return str(int(day)), str(int(month)), year


def token_custom_properties(tokens: dict | None = None) -> str:
    """Emit ``:root`` custom properties for every token group."""
    data = load_tokens() if tokens is None else tokens
    groups = (
        ("color", "--color-"),
        ("fontFamily", "--font-"),
        ("fontSize", "--size-"),
        ("spacing", "--space-"),
        ("radius", "--radius-"),
        ("breakpoint", "--breakpoint-"),
        ("zIndex", "--z-"),
    )
    lines = [":root {"]
    for group, prefix in groups:
        values = data.get(group) or {}
        for name, value in values.items():
            lines.append(f"  {prefix}{name}: {value};")
    lines.append("}")
    return "\n".join(lines) + "\n"


def site_css(tokens: dict | None = None) -> str:
    """Build ``site.css`` from design tokens only."""
    data = load_tokens() if tokens is None else tokens
    desktop = (data.get("breakpoint") or {})["desktop"]
    root = token_custom_properties(data)
    return f"""{root}
* {{
  box-sizing: border-box;
}}

html {{
  background: var(--color-paper);
}}

body {{
  margin: 0;
  min-height: var(--space-webViewport);
  background: var(--color-paper);
  color: var(--color-primary);
  font-family: var(--font-tamil), var(--font-latin), var(--font-generic);
  font-size: var(--size-webBody);
  font-weight: 700;
  line-height: var(--space-webLineBody);
  text-rendering: optimizeLegibility;
}}

a {{
  color: var(--color-primary);
}}

.visually-hidden {{
  position: absolute;
  width: var(--space-webHair);
  height: var(--space-webHair);
  padding: 0;
  margin: calc(var(--space-webHair) * -1);
  overflow: hidden;
  clip: rect(0, 0, 0, 0);
  white-space: nowrap;
  border: 0;
}}

.page {{
  width: min(var(--space-webFull), var(--space-webMax));
  margin: 0 auto;
  padding: var(--space-webPad);
}}

.nav {{
  position: sticky;
  top: 0;
  z-index: var(--z-nav);
  display: grid;
  grid-template-columns: 1fr auto 1fr;
  gap: var(--space-webGapSm);
  align-items: center;
  padding: var(--space-webGapSm) 0 var(--space-webGap);
  background: var(--color-paper);
}}

.nav-link,
.nav-disabled {{
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-height: var(--space-webNavMin);
  min-width: var(--space-webNavMin);
  padding: var(--space-webGapSm) var(--space-webPad);
  border: var(--space-webLine) solid var(--color-primary);
  border-radius: var(--radius-webSm);
  background: var(--color-surface);
  font-family: var(--font-tamil), var(--font-latin), var(--font-generic);
  font-size: var(--size-webNav);
  font-weight: 700;
  text-decoration: none;
}}

.nav-link {{
  color: var(--color-primary);
}}

.nav-link:focus-visible,
.date-picker:focus-visible {{
  outline: var(--space-webLine) solid var(--color-templeGreen);
  outline-offset: var(--space-webGapSm);
}}

.nav-prev {{
  justify-self: start;
}}

.nav-next {{
  justify-self: end;
}}

.nav-disabled {{
  color: var(--color-hairline);
  border-color: var(--color-hairline);
  background: var(--color-paper);
}}

.nav-date {{
  display: flex;
  justify-content: center;
}}

.date-picker {{
  min-height: var(--space-webNavMin);
  padding: var(--space-webGapSm) var(--space-webGap);
  border: var(--space-webLine) solid var(--color-primary);
  border-radius: var(--radius-webSm);
  background: var(--color-surface);
  color: var(--color-primary);
  font-family: var(--font-latin), var(--font-generic);
  font-size: var(--size-webNav);
  font-weight: 700;
}}

.fallback-cue {{
  display: none;
  margin: 0 0 var(--space-webGap);
  padding: var(--space-webGap);
  border-radius: var(--radius-webSm);
  background: var(--color-marigold);
  color: var(--color-vermilionDeep);
  font-size: var(--size-webCue);
  text-align: center;
}}

.fallback-cue.is-visible {{
  display: block;
}}

.sheet {{
  display: flex;
  flex-direction: column;
  gap: var(--space-webGap);
  padding: var(--space-webPad);
  border: var(--space-webLine) solid var(--color-primary);
  border-radius: var(--radius-web) var(--radius-web) var(--radius-sheetBottom) var(--radius-sheetBottom);
  background: var(--color-surface);
}}

.datehead {{
  display: flex;
  align-items: baseline;
  justify-content: center;
  gap: var(--space-webGapSm);
  flex-wrap: wrap;
}}

.digits,
.hy {{
  font-family: var(--font-display), var(--font-latin), var(--font-generic);
  font-weight: 700;
  line-height: var(--space-webLineDate);
  letter-spacing: var(--space-trackDate);
}}

.digits {{
  font-size: var(--size-webDateMobile);
}}

.hy {{
  font-size: var(--size-webHyphen);
  color: var(--color-hyphen);
}}

.digits.day {{ color: var(--color-vermilion); }}
.digits.month {{ color: var(--color-templeGreen); }}
.digits.year {{ color: var(--color-primary); }}

.quote {{
  margin: 0;
  min-height: var(--space-webGap);
  text-align: center;
  font-size: var(--size-webQuote);
  color: var(--color-primary);
}}

.info {{
  display: grid;
  grid-template-columns: 1fr;
  gap: var(--space-webGapSm);
}}

.panel {{
  padding: var(--space-webGap);
  border: var(--space-webHair) solid var(--color-primary);
  background: var(--color-surface);
}}

.tamil-date .year,
.tamil-date .month {{
  color: var(--color-templeGreen);
  font-size: var(--size-webLabel);
}}

.tamil-date .day {{
  color: var(--color-magenta);
  font-size: var(--size-webTitle);
}}

.eng .month {{
  display: inline-block;
  padding: var(--space-webGapSm) var(--space-webGap);
  background: var(--color-marigold);
  color: var(--color-vermilionDeep);
}}

.eng .weekday {{
  margin-top: var(--space-webGapSm);
  color: var(--color-primary);
}}

.hijri .month {{
  color: var(--color-magenta);
}}

.hijri .day {{
  color: var(--color-templeGreen);
  font-size: var(--size-webTitle);
}}

.summary,
.note {{
  padding: var(--space-webGap);
  border: var(--space-webHair) solid var(--color-primary);
  color: var(--color-primary);
  font-size: var(--size-webBody);
}}

.note {{
  text-align: center;
}}

.strip {{
  display: grid;
  gap: var(--space-webGapSm);
  padding: var(--space-webGap);
  border: var(--space-webHair) solid var(--color-primary);
  color: var(--color-vermilionDeep);
  font-size: var(--size-webLabel);
  font-variant-numeric: tabular-nums;
}}

.neram-grid {{
  display: grid;
  gap: var(--space-webGap);
}}

.neram {{
  padding: var(--space-webGap);
  background: var(--color-marigold);
}}

.neram .title-red {{
  color: var(--color-vermilionDeep);
  font-size: var(--size-webTitle);
}}

.neram .title-green {{
  color: var(--color-templeGreen);
  font-size: var(--size-webTitle);
}}

.trow,
.pair,
.rrow,
.rasi-row {{
  display: grid;
  grid-template-columns: minmax(var(--space-labelMin), auto) 1fr;
  gap: var(--space-webGapSm);
  align-items: baseline;
}}

.trow .k,
.pair span:first-child,
.rrow .k {{
  color: var(--color-vermilionDeep);
}}

.trow .v,
.rrow .v,
.pair span:last-child {{
  color: var(--color-primary);
  font-variant-numeric: tabular-nums;
}}

.soolam,
.raahu {{
  display: grid;
  gap: var(--space-webGapSm);
  padding: var(--space-webGap);
  border: var(--space-webHair) solid var(--color-primary);
  background: var(--color-surface);
}}

.chart {{
  width: min(var(--space-webFull), var(--space-webChart));
  margin: 0 auto;
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  grid-template-rows: repeat(4, 1fr);
  aspect-ratio: 1 / 1;
  border: var(--space-webLine) solid var(--color-primary);
  background: var(--color-surface);
}}

.chart .cell,
.chart .center {{
  border: var(--space-webHair) solid var(--color-primary);
  display: flex;
  align-items: center;
  justify-content: center;
  text-align: center;
  padding: var(--space-webGapSm);
  color: var(--color-vermilion);
  font-size: var(--size-webChart);
  white-space: pre-line;
}}

.chart .center {{
  grid-column: 2 / span 2;
  grid-row: 2 / span 2;
  background: var(--color-paper);
}}

.side-title {{
  padding: var(--space-webGap);
  background: var(--color-primary);
  color: var(--color-onPrimary);
  font-size: var(--size-webTitle);
  text-align: center;
}}

.rasi-list {{
  border: var(--space-webHair) solid var(--color-primary);
  background: var(--color-surface);
}}

.rasi-row {{
  padding: var(--space-webGapSm) var(--space-webGap);
  border-bottom: var(--space-webHair) solid var(--color-hairline);
  font-size: var(--size-webSide);
}}

.rasi-row:last-child {{
  border-bottom: none;
}}

.rasi-row .name {{
  color: var(--color-vermilion);
}}

.rasi-row .palan {{
  color: var(--color-primary);
}}

.chandira {{
  padding: var(--space-webGap);
  background: var(--color-marigold);
}}

.chandira .h {{
  color: var(--color-vermilionDeep);
  font-size: var(--size-webTitle);
}}

.chandira .v {{
  margin-top: var(--space-webGapSm);
  color: var(--color-templeGreen);
  font-size: var(--size-webSide);
}}

.root-card,
.not-found {{
  max-width: var(--space-webMax);
  margin: var(--space-webPadLg) auto;
  padding: var(--space-webPadLg);
  border: var(--space-webLine) solid var(--color-primary);
  border-radius: var(--radius-web);
  background: var(--color-surface);
  text-align: center;
}}

.root-card a,
.not-found a {{
  color: var(--color-templeGreen);
}}

@media (min-width: {desktop}) {{
  .page {{
    padding: var(--space-webPadLg);
  }}

  .digits {{
    font-size: var(--size-webDate);
  }}

  .info {{
    grid-template-columns: repeat(3, 1fr);
  }}

  .neram-grid {{
    grid-template-columns: 1fr 1fr;
  }}

  .strip {{
    grid-template-columns: 1fr 1.4fr 1fr;
    align-items: center;
  }}

  .lower-grid {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: var(--space-webGap);
  }}
}}
"""


def site_js() -> str:
    """Build the shared day-page script."""
    return """(function () {
  var cue = document.querySelector("[data-fallback-cue]");
  if (cue) {
    var params = new URLSearchParams(window.location.search);
    if (params.get("fallback") === "1") {
      cue.classList.add("is-visible");
    }
  }

  var picker = document.querySelector("[data-date-picker]");
  if (picker) {
    picker.addEventListener("change", function () {
      var value = picker.value;
      if (!value) {
        return;
      }
      if (value < picker.min || value > picker.max) {
        return;
      }
      window.location.href = "/" + value + "/";
    });
  }

  document.addEventListener("keydown", function (event) {
    var tag = (event.target && event.target.tagName) || "";
    if (tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT") {
      return;
    }
    if (event.key === "ArrowLeft") {
      var prev = document.querySelector("[data-nav-prev]");
      if (prev && prev.getAttribute("href")) {
        window.location.href = prev.getAttribute("href");
      }
    }
    if (event.key === "ArrowRight") {
      var next = document.querySelector("[data-nav-next]");
      if (next && next.getAttribute("href")) {
        window.location.href = next.getAttribute("href");
      }
    }
  });
})();
"""


def root_html() -> str:
    """Build root ``index.html`` with local-date redirect."""
    return f"""<!DOCTYPE html>
<html lang="ta">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>நாள்மணி</title>
<link rel="canonical" href="{SITE_ORIGIN}/">
<meta name="description" content="Tamil daily calendar for 2027">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="{GOOGLE_FONTS_HREF}" rel="stylesheet">
<link rel="stylesheet" href="/assets/site.css">
<script>
(function () {{
  var now = new Date();
  var y = now.getFullYear();
  var m = String(now.getMonth() + 1).padStart(2, "0");
  var d = String(now.getDate()).padStart(2, "0");
  var iso = y + "-" + m + "-" + d;
  var target = iso;
  var fallback = false;
  if (iso < "2027-01-01") {{
    target = "2027-01-01";
    fallback = true;
  }} else if (iso > "2027-12-31") {{
    target = "2027-12-31";
    fallback = true;
  }}
  var url = "/" + target + "/";
  if (fallback) {{
    url += "?fallback=1";
  }}
  window.location.replace(url);
}})();
</script>
</head>
<body>
<main class="root-card">
  <h1>நாள்மணி</h1>
  <p>2027 தமிழ் நாட்காட்டி</p>
  <noscript>
    <p><a href="/2027-01-01/">2027-01-01 நாள் பக்கம்</a></p>
  </noscript>
  <p><a href="/2027-01-01/">தொடங்க / Open</a></p>
</main>
</body>
</html>
"""


def not_found_html() -> str:
    """Build ``404.html``."""
    return f"""<!DOCTYPE html>
<html lang="ta">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>நாள்மணி — கிடைக்கவில்லை</title>
<link rel="canonical" href="{SITE_ORIGIN}/">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="{GOOGLE_FONTS_HREF}" rel="stylesheet">
<link rel="stylesheet" href="/assets/site.css">
</head>
<body>
<main class="not-found">
  <h1>நாள் கிடைக்கவில்லை</h1>
  <p>2027 நாட்காட்டியில் இந்த முகவரி இல்லை.</p>
  <p><a href="/">முகப்பு</a></p>
</main>
</body>
</html>
"""


def day_html(document: dict) -> str:
    """Build one day page from a sheet JSON document."""
    iso = document["date"]
    day = parse_iso(iso)
    day_n, month_n, year_n = _date_parts(iso)
    tamil = document.get("tamil") or {}
    hijri = document.get("hijri") or {}
    strip = document.get("strip") or {}
    gowri = document.get("gowri_nalla_neram") or {}
    nalla = document.get("nalla_neram") or {}
    palan = document.get("rasi_palan") or {}
    chart = document.get("rasi_chart") or {}
    tamil_year = tamil.get("year")
    if tamil_year and not str(tamil_year).startswith("ஸ்ரீ"):
        tamil_year = f"ஸ்ரீ {tamil_year}"

    summary = document.get("summary") or []
    if isinstance(summary, str):
        summary_html = _br(summary)
    else:
        summary_html = "<br>".join(_esc(line) for line in summary if line)

    rows = []
    for key, label in RASIS:
        prediction = palan.get(label) or palan.get(key) or ""
        rows.append(
            '<div class="rasi-row">'
            f'<span class="name">{_esc(label)}</span>'
            f'<span class="palan">{_esc(prediction)}</span>'
            "</div>"
        )

    cells = []
    for key, column, row in CHART_CELLS:
        cells.append(
            f'<div class="cell" style="grid-column:{column};grid-row:{row}">'
            f"{_br(chart.get(key))}</div>"
        )

    prev_href = neighbor_href(day, -1)
    next_href = neighbor_href(day, 1)
    if prev_href:
        prev_html = (
            f'<a class="nav-link nav-prev" data-nav-prev href="{prev_href}">முன்</a>'
        )
    else:
        prev_html = '<span class="nav-disabled nav-prev" aria-disabled="true">முன்</span>'
    if next_href:
        next_html = (
            f'<a class="nav-link nav-next" data-nav-next href="{next_href}">பின்</a>'
        )
    else:
        next_html = '<span class="nav-disabled nav-next" aria-disabled="true">பின்</span>'

    canonical = f"{SITE_ORIGIN}/{iso}/"
    return f"""<!DOCTYPE html>
<html lang="ta">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>நாள்மணி — {_esc(iso)}</title>
<link rel="canonical" href="{canonical}">
<meta name="description" content="Tamil daily calendar {_esc(iso)}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="{GOOGLE_FONTS_HREF}" rel="stylesheet">
<link rel="stylesheet" href="/assets/site.css">
</head>
<body>
<div class="page" data-date="{_esc(iso)}">
  <nav class="nav" aria-label="நாள் வழிசெலுத்தல்">
    {prev_html}
    <div class="nav-date">
      <label class="visually-hidden" for="day-picker">தேதி</label>
      <input
        class="date-picker"
        id="day-picker"
        type="date"
        data-date-picker
        min="2027-01-01"
        max="2027-12-31"
        value="{_esc(iso)}"
      >
    </div>
    {next_html}
  </nav>
  <p class="fallback-cue" data-fallback-cue>
    உள்ளூர் தேதி 2027-க்கு வெளியே உள்ளது · அருகிலுள்ள நாள் காட்டப்படுகிறது
  </p>
  <article class="sheet">
    <header class="datehead">
      <span class="digits day">{_esc(day_n)}</span>
      <span class="hy">-</span>
      <span class="digits month">{_esc(month_n)}</span>
      <span class="hy">-</span>
      <span class="digits year">{_esc(year_n)}</span>
    </header>
    <p class="quote">{_esc(document.get("quote"))}</p>
    <div class="info">
      <div class="panel tamil-date">
        <div class="year">{_esc(tamil_year)}</div>
        <div class="month">{_esc(tamil.get("month"))}</div>
        <div class="day">{_esc(tamil.get("day"))}</div>
      </div>
      <div class="panel eng">
        <div class="month">{_esc(document.get("month_ta"))}</div>
        <div class="weekday">{_esc(document.get("weekday_ta"))}</div>
      </div>
      <div class="panel hijri">
        <div class="month">{_esc(hijri.get("month"))}</div>
        <div class="day">{_esc(hijri.get("day"))}</div>
      </div>
    </div>
    <div class="summary">{summary_html}</div>
    <div class="strip">
      <span>{_esc(strip.get("sunrise"))}</span>
      <span>{_esc(strip.get("lagna"))}</span>
      <span>{_esc(strip.get("thithi"))}</span>
    </div>
    <div class="neram-grid">
      <div class="neram">
        <div class="title-red">கௌரி நல்ல நேரம்</div>
        <div class="trow"><span class="k">காலை:</span><span class="v">{_esc(gowri.get("morning"))}</span></div>
        <div class="trow"><span class="k">மாலை:</span><span class="v">{_esc(gowri.get("evening"))}</span></div>
      </div>
      <div class="neram">
        <div class="title-green">நல்ல நேரம்</div>
        <div class="trow"><span class="k">காலை:</span><span class="v">{_esc(nalla.get("morning"))}</span></div>
        <div class="trow"><span class="k">மாலை:</span><span class="v">{_esc(nalla.get("evening"))}</span></div>
      </div>
    </div>
    <div class="lower-grid">
      <div class="soolam">
        <div class="pair"><span>சூலம்</span><span>{_esc(document.get("soolam"))}</span></div>
        <div class="pair"><span>பரிகாரம்</span><span>{_esc(document.get("parigaram"))}</span></div>
        <div class="pair"><span>கரணம்</span><span>{_esc(document.get("karanam"))}</span></div>
      </div>
      <div class="raahu">
        <div class="rrow"><span class="k">இராகு</span><span class="v">{_esc(document.get("raahu_kaalam"))}</span></div>
        <div class="rrow"><span class="k">குளி</span><span class="v">{_esc(document.get("kuligai"))}</span></div>
        <div class="rrow"><span class="k">எம</span><span class="v">{_esc(document.get("yemagandam"))}</span></div>
      </div>
    </div>
    <div class="note">{_br(document.get("note"))}</div>
    <div class="chart">
      {"".join(cells)}
      <div class="center"></div>
    </div>
    <div class="side-title">இராசி பலன்</div>
    <div class="rasi-list">
      {"".join(rows)}
    </div>
    <div class="chandira">
      <div class="h">சந்திராஷ்டமம்</div>
      <div class="v">{_br(document.get("chandirashtamam"))}</div>
    </div>
  </article>
</div>
<script src="/assets/site.js"></script>
</body>
</html>
"""


def build_web(root: Path | None = None, *, clean: bool = True) -> Path:
    """Generate the static site under ``web/`` and return that path."""
    base = root or repo_root()
    source = data_dir(base)
    destination = web_dir(base)
    if not source.is_dir():
        raise FileNotFoundError(f"Missing dataset directory: {source}")

    if clean and destination.exists():
        shutil.rmtree(destination)
    assets = destination / "assets"
    assets.mkdir(parents=True, exist_ok=True)

    tokens = load_tokens()
    (assets / "site.css").write_text(site_css(tokens), encoding="utf-8", newline="\n")
    (assets / "site.js").write_text(site_js(), encoding="utf-8", newline="\n")
    (destination / "index.html").write_text(root_html(), encoding="utf-8", newline="\n")
    (destination / "404.html").write_text(not_found_html(), encoding="utf-8", newline="\n")

    for day in day_dates():
        path = source / f"{day.isoformat()}.json"
        document = json.loads(path.read_text(encoding="utf-8"))
        if document.get("date") != day.isoformat():
            raise ValueError(f"{path} date field does not match file name")
        day_dir = destination / day.isoformat()
        day_dir.mkdir(parents=True, exist_ok=True)
        (day_dir / "index.html").write_text(day_html(document), encoding="utf-8", newline="\n")

    return destination


def main(argv: list[str] | None = None) -> int:
    """CLI entry for ``python -m naalmani.web_build``."""
    parser = argparse.ArgumentParser(description="Build the NaalMani static web site.")
    parser.add_argument(
        "--root",
        type=Path,
        default=None,
        help="Repository root (default: auto-detect).",
    )
    args = parser.parse_args(argv)
    path = build_web(args.root)
    print(path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
