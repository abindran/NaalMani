"""Generate the committed static web site from ``data/2027``."""

from __future__ import annotations

import argparse
import html
import json
import shutil
import tempfile
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import date, timedelta
from pathlib import Path

from PIL import Image

from naalmani.render import load_tokens, render_png, sheet_pixel_size
from naalmani.sheet import document_to_sheet

SITE_ORIGIN = "https://naalmani.uyil.org"
YEAR = 2027
FIRST = date(YEAR, 1, 1)
LAST = date(YEAR, 12, 31)
IMAGE_EXT = "webp"
IMAGE_QUALITY = 82
RENDER_SCALE = 2
RENDER_WORKERS = 2
GOOGLE_FONTS_HREF = (
    "https://fonts.googleapis.com/css2"
    "?family=Noto+Sans+Tamil:wght@700"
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


def image_href(iso: str) -> str:
    """Return the public path for a day sheet image."""
    return f"/images/{iso}.{IMAGE_EXT}"


def image_path(destination: Path, iso: str) -> Path:
    """Return the committed filesystem path for a day sheet image."""
    return destination / "images" / f"{iso}.{IMAGE_EXT}"


def _esc(value) -> str:
    if value is None:
        return ""
    return html.escape(str(value), quote=True)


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
  background: var(--color-page);
}}

body {{
  margin: 0;
  min-height: var(--space-webViewport);
  background: var(--color-page);
  color: var(--color-primary);
  font-family: var(--font-tamil), var(--font-latin), var(--font-generic);
  font-size: var(--size-webBody);
  font-weight: 700;
  line-height: var(--space-webLineBody);
  text-rendering: optimizeLegibility;
  overflow-x: hidden;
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

.view-toggle {{
  display: flex;
  justify-content: center;
  gap: var(--space-webGapSm);
  margin: 0 0 var(--space-webGap);
}}

.view-toggle-btn {{
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-height: var(--space-webNavMin);
  padding: var(--space-webGapSm) var(--space-webPad);
  border: var(--space-webLine) solid var(--color-primary);
  border-radius: var(--radius-webSm);
  background: var(--color-surface);
  color: var(--color-primary);
  font-family: var(--font-tamil), var(--font-latin), var(--font-generic);
  font-size: var(--size-webNav);
  font-weight: 700;
  text-decoration: none;
  cursor: pointer;
}}

.view-toggle-btn.is-active {{
  color: var(--color-templeGreen);
  border-color: var(--color-templeGreen);
  background: var(--color-paper);
}}

.view-toggle-btn:focus-visible {{
  outline: var(--space-webLine) solid var(--color-templeGreen);
  outline-offset: var(--space-webGapSm);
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
  background: var(--color-page);
}}

.page[data-view="monthly"] .nav-daily,
.page[data-view="daily"] .nav-monthly,
.page[data-view="monthly"] .fallback-cue {{
  display: none;
}}

.page[data-view="daily"] .nav-monthly {{
  display: none;
}}

.page[data-view="monthly"] .nav-monthly {{
  display: grid;
}}

.month-actions {{
  display: none;
  justify-content: center;
  gap: var(--space-webGapSm);
  margin: 0 0 var(--space-webGap);
}}

.page[data-view="monthly"] .month-actions {{
  display: flex;
}}

.month-action {{
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-height: var(--space-webNavMin);
  padding: var(--space-webGapSm) var(--space-webPad);
  border: var(--space-webLine) solid var(--color-primary);
  border-radius: var(--radius-webSm);
  background: var(--color-surface);
  color: var(--color-primary);
  font-family: var(--font-tamil), var(--font-latin), var(--font-generic);
  font-size: var(--size-webNav);
  font-weight: 700;
  text-decoration: none;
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

.sheet-frame {{
  margin: 0;
  max-width: var(--space-webFull);
  padding: var(--space-webFramePad);
  border: var(--space-webFrameLine) solid var(--color-primary);
  border-radius: var(--radius-webFrame);
  background: var(--color-paper);
  overflow: hidden;
}}

.sheet-image {{
  display: block;
  width: var(--space-webFull);
  max-width: var(--space-webFull);
  height: auto;
  border-radius: var(--radius-none);
  background: var(--color-paper);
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

  .sheet-frame {{
    padding: var(--space-webFramePadLg);
  }}
}}
"""


def site_js() -> str:
    """Build the shared day/month page script."""
    return """(function () {
  var page = document.querySelector("[data-page]");
  var cue = document.querySelector("[data-fallback-cue]");
  var params = new URLSearchParams(window.location.search);
  if (cue && params.get("fallback") === "1") {
    cue.classList.add("is-visible");
  }

  var MONTHS = [
    "2027-01","2027-02","2027-03","2027-04","2027-05","2027-06",
    "2027-07","2027-08","2027-09","2027-10","2027-11","2027-12"
  ];

  function monthFromDate(iso) {
    return iso && iso.length >= 7 ? iso.slice(0, 7) : "2027-01";
  }

  function setDailyImage() {
    if (!page) return;
    var img = page.querySelector("[data-sheet-image]");
    if (!img) return;
    img.setAttribute("src", page.getAttribute("data-daily-src") || "");
    img.setAttribute("width", page.getAttribute("data-daily-width") || "");
    img.setAttribute("height", page.getAttribute("data-daily-height") || "");
    img.setAttribute("alt", page.getAttribute("data-daily-alt") || "");
  }

  function setMonthlyImage(month) {
    if (!page) return;
    var img = page.querySelector("[data-sheet-image]");
    if (!img) return;
    img.setAttribute("src", "/monthly/" + month + ".webp");
    img.setAttribute("width", page.getAttribute("data-monthly-width") || "");
    img.setAttribute("height", page.getAttribute("data-monthly-height") || "");
    img.setAttribute("alt", "நாள்மணி மாதாந்திர தாள் — " + month);
  }

  function syncMonthControls(month) {
    var picker = document.querySelector("[data-month-picker]");
    if (picker) picker.value = month;
    var idx = MONTHS.indexOf(month);
    var prev = document.querySelector("[data-month-prev]");
    var next = document.querySelector("[data-month-next]");
    if (prev) {
      if (idx > 0) {
        prev.setAttribute("href", "#monthly/" + MONTHS[idx - 1]);
        prev.removeAttribute("aria-disabled");
        prev.classList.remove("nav-disabled");
        prev.classList.add("nav-link");
      } else {
        prev.removeAttribute("href");
        prev.setAttribute("aria-disabled", "true");
        prev.classList.add("nav-disabled");
        prev.classList.remove("nav-link");
      }
    }
    if (next) {
      if (idx >= 0 && idx < MONTHS.length - 1) {
        next.setAttribute("href", "#monthly/" + MONTHS[idx + 1]);
        next.removeAttribute("aria-disabled");
        next.classList.remove("nav-disabled");
        next.classList.add("nav-link");
      } else {
        next.removeAttribute("href");
        next.setAttribute("aria-disabled", "true");
        next.classList.add("nav-disabled");
        next.classList.remove("nav-link");
      }
    }
    var download = document.querySelector("[data-month-download]");
    if (download) download.setAttribute("href", "/monthly/" + month + ".webp");
  }

  function setView(view, month) {
    if (!page) return;
    var nextView = view === "monthly" ? "monthly" : "daily";
    var nextMonth = month || page.getAttribute("data-month") || monthFromDate(page.getAttribute("data-date"));
    if (MONTHS.indexOf(nextMonth) < 0) nextMonth = "2027-01";
    page.setAttribute("data-view", nextView);
    page.setAttribute("data-month", nextMonth);
    var dailyBtn = document.querySelector('[data-view-btn="daily"]');
    var monthlyBtn = document.querySelector('[data-view-btn="monthly"]');
    if (dailyBtn) dailyBtn.classList.toggle("is-active", nextView === "daily");
    if (monthlyBtn) monthlyBtn.classList.toggle("is-active", nextView === "monthly");
    if (nextView === "monthly") {
      setMonthlyImage(nextMonth);
      syncMonthControls(nextMonth);
    } else {
      setDailyImage();
    }
  }

  function applyLocation() {
    var hash = window.location.hash || "";
    var match = hash.match(/^#monthly\\/(2027-(?:0[1-9]|1[0-2]))$/);
    if (match) {
      setView("monthly", match[1]);
      return;
    }
    if (params.get("view") === "monthly") {
      var qMonth = params.get("month") || monthFromDate(page && page.getAttribute("data-date"));
      setView("monthly", qMonth);
      return;
    }
    setView("daily");
  }

  document.querySelectorAll("[data-view-btn]").forEach(function (btn) {
    btn.addEventListener("click", function (event) {
      event.preventDefault();
      var view = btn.getAttribute("data-view-btn");
      if (view === "monthly") {
        var month = page.getAttribute("data-month") || monthFromDate(page.getAttribute("data-date"));
        history.replaceState(null, "", "#monthly/" + month);
        setView("monthly", month);
      } else {
        history.replaceState(null, "", window.location.pathname + window.location.search);
        setView("daily");
      }
    });
  });

  var picker = document.querySelector("[data-date-picker]");
  if (picker) {
    picker.addEventListener("change", function () {
      var value = picker.value;
      if (!value) return;
      if (value < picker.min || value > picker.max) return;
      window.location.href = "/" + value + "/";
    });
  }

  var monthPicker = document.querySelector("[data-month-picker]");
  if (monthPicker) {
    monthPicker.addEventListener("change", function () {
      var value = monthPicker.value;
      if (MONTHS.indexOf(value) < 0) return;
      history.replaceState(null, "", "#monthly/" + value);
      setView("monthly", value);
    });
  }

  document.querySelectorAll("[data-month-prev], [data-month-next]").forEach(function (link) {
    link.addEventListener("click", function (event) {
      var href = link.getAttribute("href") || "";
      var match = href.match(/^#monthly\\/(2027-(?:0[1-9]|1[0-2]))$/);
      if (!match) return;
      event.preventDefault();
      history.replaceState(null, "", href);
      setView("monthly", match[1]);
    });
  });

  var printBtn = document.querySelector("[data-month-print]");
  if (printBtn) {
    printBtn.addEventListener("click", function (event) {
      event.preventDefault();
      window.print();
    });
  }

  function navTo(selector) {
    var link = document.querySelector(selector);
    if (link && link.getAttribute("href")) {
      window.location.href = link.getAttribute("href");
    }
  }

  function focusInField() {
    var tag = (document.activeElement && document.activeElement.tagName) || "";
    return tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT";
  }

  document.addEventListener("keydown", function (event) {
    if (focusInField() || !page) return;
    var view = page.getAttribute("data-view");
    if (event.key === "ArrowLeft") {
      if (view === "monthly") navTo("[data-month-prev]");
      else navTo("[data-nav-prev]");
    }
    if (event.key === "ArrowRight") {
      if (view === "monthly") navTo("[data-month-next]");
      else navTo("[data-nav-next]");
    }
  });

  var touchStartX = null;
  var touchStartY = null;
  document.addEventListener(
    "touchstart",
    function (event) {
      if (focusInField() || !event.changedTouches || !event.changedTouches.length) {
        touchStartX = null;
        touchStartY = null;
        return;
      }
      touchStartX = event.changedTouches[0].clientX;
      touchStartY = event.changedTouches[0].clientY;
    },
    { passive: true }
  );
  document.addEventListener(
    "touchend",
    function (event) {
      if (touchStartX === null || touchStartY === null || focusInField() || !page) return;
      if (!event.changedTouches || !event.changedTouches.length) return;
      var dx = event.changedTouches[0].clientX - touchStartX;
      var dy = event.changedTouches[0].clientY - touchStartY;
      touchStartX = null;
      touchStartY = null;
      if (Math.abs(dx) < 56 || Math.abs(dx) < Math.abs(dy) * 1.5) return;
      var view = page.getAttribute("data-view");
      if (dx > 0) {
        if (view === "monthly") navTo("[data-month-prev]");
        else navTo("[data-nav-prev]");
      } else {
        if (view === "monthly") navTo("[data-month-next]");
        else navTo("[data-nav-next]");
      }
    },
    { passive: true }
  );

  window.addEventListener("hashchange", applyLocation);
  applyLocation();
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


def day_alt_text(document: dict) -> str:
    """Build bilingual alt text for the sheet image."""
    iso = document["date"]
    weekday = document.get("weekday_ta") or ""
    month = document.get("month_ta") or ""
    parts = [part for part in (weekday, month, iso) if part]
    label = " ".join(parts) if parts else iso
    return f"நாள்மணி நாட்காட்டி — {label} / NaalMani daily calendar sheet for {iso}"


def month_keys() -> list[str]:
    """Return ``2027-01`` … ``2027-12``."""
    return [f"{YEAR}-{month:02d}" for month in range(1, 13)]


def monthly_image_href(month_key: str) -> str:
    """Return the public path for a monthly sheet image."""
    return f"/monthly/{month_key}.{IMAGE_EXT}"


def month_html(
    month_key: str,
    *,
    daily_width: int,
    daily_height: int,
    monthly_width: int,
    monthly_height: int,
) -> str:
    """Build a static monthly page that can toggle back to Daily view."""
    year_s, month_s = month_key.split("-")
    first_iso = f"{year_s}-{month_s}-01"
    canonical = f"{SITE_ORIGIN}/monthly/{month_key}/"
    src = _esc(monthly_image_href(month_key))
    alt = _esc(f"நாள்மணி மாதாந்திர தாள் — {month_key}")
    options = "".join(
        f'<option value="{key}"{" selected" if key == month_key else ""}>{key}</option>'
        for key in month_keys()
    )
    return f"""<!DOCTYPE html>
<html lang="ta">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>நாள்மணி — {_esc(month_key)}</title>
<link rel="canonical" href="{canonical}">
<meta name="description" content="Tamil monthly calendar {_esc(month_key)}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="{GOOGLE_FONTS_HREF}" rel="stylesheet">
<link rel="stylesheet" href="/assets/site.css">
</head>
<body>
<div
  class="page"
  data-page
  data-view="monthly"
  data-date="{_esc(first_iso)}"
  data-month="{_esc(month_key)}"
  data-daily-src="{_esc(image_href(first_iso))}"
  data-daily-width="{daily_width}"
  data-daily-height="{daily_height}"
  data-daily-alt="{_esc(f"நாள்மணி நாட்காட்டி — {first_iso}")}"
  data-monthly-width="{monthly_width}"
  data-monthly-height="{monthly_height}"
>
  <div class="view-toggle" role="tablist" aria-label="காட்சி">
    <a class="view-toggle-btn" data-view-btn="daily" href="/{_esc(first_iso)}/">தினசரி</a>
    <button type="button" class="view-toggle-btn is-active" data-view-btn="monthly">மாதாந்திரம்</button>
  </div>
  <nav class="nav nav-monthly" aria-label="மாத வழிசெலுத்தல்">
    <a class="nav-link nav-prev" data-month-prev href="#">முன்</a>
    <div class="nav-date">
      <label class="visually-hidden" for="month-picker-{_esc(month_key)}">மாதம்</label>
      <select class="date-picker" id="month-picker-{_esc(month_key)}" data-month-picker>
        {options}
      </select>
    </div>
    <a class="nav-link nav-next" data-month-next href="#">பின்</a>
  </nav>
  <div class="month-actions">
    <a class="month-action" data-month-download href="{src}" download>பதிவிறக்கம்</a>
    <button type="button" class="month-action" data-month-print>அச்சிடு</button>
  </div>
  <figure class="sheet-frame">
    <img
      class="sheet-image"
      data-sheet-image
      src="{src}"
      width="{monthly_width}"
      height="{monthly_height}"
      alt="{alt}"
      decoding="async"
    >
  </figure>
</div>
<script src="/assets/site.js"></script>
</body>
</html>
"""


def day_html(
    document: dict,
    *,
    width: int,
    height: int,
    monthly_width: int,
    monthly_height: int,
) -> str:
    """Build one day page that displays the pre-rendered sheet image."""
    iso = document["date"]
    day = parse_iso(iso)
    month_key = iso[:7]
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
    alt = _esc(day_alt_text(document))
    src = _esc(image_href(iso))
    options = "".join(
        f'<option value="{key}"{" selected" if key == month_key else ""}>{key}</option>'
        for key in month_keys()
    )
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
<div
  class="page"
  data-page
  data-view="daily"
  data-date="{_esc(iso)}"
  data-month="{_esc(month_key)}"
  data-daily-src="{src}"
  data-daily-width="{width}"
  data-daily-height="{height}"
  data-daily-alt="{alt}"
  data-monthly-width="{monthly_width}"
  data-monthly-height="{monthly_height}"
>
  <div class="view-toggle" role="tablist" aria-label="காட்சி">
    <button type="button" class="view-toggle-btn is-active" data-view-btn="daily">தினசரி</button>
    <button type="button" class="view-toggle-btn" data-view-btn="monthly">மாதாந்திரம்</button>
  </div>
  <nav class="nav nav-daily" aria-label="நாள் வழிசெலுத்தல்">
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
  <nav class="nav nav-monthly" aria-label="மாத வழிசெலுத்தல்">
    <a class="nav-link nav-prev" data-month-prev href="#">முன்</a>
    <div class="nav-date">
      <label class="visually-hidden" for="month-picker">மாதம்</label>
      <select class="date-picker" id="month-picker" data-month-picker>
        {options}
      </select>
    </div>
    <a class="nav-link nav-next" data-month-next href="#">பின்</a>
  </nav>
  <div class="month-actions">
    <a class="month-action" data-month-download href="{_esc(monthly_image_href(month_key))}" download>பதிவிறக்கம்</a>
    <button type="button" class="month-action" data-month-print>அச்சிடு</button>
  </div>
  <p class="fallback-cue" data-fallback-cue>
    உள்ளூர் தேதி 2027-க்கு வெளியே உள்ளது · அருகிலுள்ள நாள் காட்டப்படுகிறது
  </p>
  <figure class="sheet-frame">
    <img
      class="sheet-image"
      data-sheet-image
      src="{src}"
      width="{width}"
      height="{height}"
      alt="{alt}"
      decoding="async"
    >
  </figure>
</div>
<script src="/assets/site.js"></script>
</body>
</html>
"""


def encode_sheet_webp(png_path: Path, webp_path: Path, *, width: int, height: int) -> None:
    """Downsample a Chrome PNG capture to the sheet size and write WebP."""
    with Image.open(png_path) as image:
        rgb = image.convert("RGB")
        if rgb.size != (width, height):
            rgb = rgb.resize((width, height), Image.Resampling.LANCZOS)
        webp_path.parent.mkdir(parents=True, exist_ok=True)
        rgb.save(webp_path, "WEBP", quality=IMAGE_QUALITY, method=6)


def render_day_image(document: dict, destination: Path, *, width: int, height: int) -> Path:
    """Render one day sheet JSON to a committed WebP and return its path."""
    iso = document["date"]
    target = image_path(destination, iso)
    with tempfile.TemporaryDirectory(prefix=f"naalmani-web-{iso}-") as tmp:
        png_path = Path(tmp) / f"{iso}.png"
        render_png(document_to_sheet(document), png_path, scale=RENDER_SCALE)
        encode_sheet_webp(png_path, target, width=width, height=height)
    return target


def build_web(
    root: Path | None = None,
    *,
    clean: bool = True,
    render_images: bool = True,
    workers: int = RENDER_WORKERS,
) -> Path:
    """Generate the static site under ``web/`` and return that path."""
    from naalmani.monthly import monthly_pixel_size

    base = root or repo_root()
    source = data_dir(base)
    destination = web_dir(base)
    if not source.is_dir():
        raise FileNotFoundError(f"Missing dataset directory: {source}")

    if clean and destination.exists():
        if render_images:
            shutil.rmtree(destination)
        else:
            for child in destination.iterdir():
                if child.name in {"images", "monthly"}:
                    continue
                if child.is_dir():
                    shutil.rmtree(child)
                else:
                    child.unlink()
    assets = destination / "assets"
    assets.mkdir(parents=True, exist_ok=True)
    images = destination / "images"
    images.mkdir(parents=True, exist_ok=True)
    monthly = destination / "monthly"
    monthly.mkdir(parents=True, exist_ok=True)

    tokens = load_tokens()
    width, height = sheet_pixel_size(tokens)
    monthly_width, monthly_height = monthly_pixel_size(tokens)
    (assets / "site.css").write_text(site_css(tokens), encoding="utf-8", newline="\n")
    (assets / "site.js").write_text(site_js(), encoding="utf-8", newline="\n")
    (destination / "index.html").write_text(root_html(), encoding="utf-8", newline="\n")
    (destination / "404.html").write_text(not_found_html(), encoding="utf-8", newline="\n")

    documents: list[dict] = []
    for day in day_dates():
        path = source / f"{day.isoformat()}.json"
        document = json.loads(path.read_text(encoding="utf-8"))
        if document.get("date") != day.isoformat():
            raise ValueError(f"{path} date field does not match file name")
        documents.append(document)
        day_dir = destination / day.isoformat()
        day_dir.mkdir(parents=True, exist_ok=True)
        (day_dir / "index.html").write_text(
            day_html(
                document,
                width=width,
                height=height,
                monthly_width=monthly_width,
                monthly_height=monthly_height,
            ),
            encoding="utf-8",
            newline="\n",
        )

    for month_key in month_keys():
        month_dir = monthly / month_key
        month_dir.mkdir(parents=True, exist_ok=True)
        (month_dir / "index.html").write_text(
            month_html(
                month_key,
                daily_width=width,
                daily_height=height,
                monthly_width=monthly_width,
                monthly_height=monthly_height,
            ),
            encoding="utf-8",
            newline="\n",
        )

    if render_images:
        worker_count = max(1, workers)
        total = len(documents)
        done = 0
        if worker_count == 1:
            for document in documents:
                render_day_image(document, destination, width=width, height=height)
                done += 1
                if done == 1 or done == total or done % 25 == 0:
                    print(f"sheet images {done}/{total}", flush=True)
        else:
            with ThreadPoolExecutor(max_workers=worker_count) as pool:
                futures = [
                    pool.submit(
                        render_day_image,
                        document,
                        destination,
                        width=width,
                        height=height,
                    )
                    for document in documents
                ]
                for future in as_completed(futures):
                    future.result()
                    done += 1
                    if done == 1 or done == total or done % 25 == 0:
                        print(f"sheet images {done}/{total}", flush=True)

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
    parser.add_argument(
        "--skip-images",
        action="store_true",
        help="Write HTML and assets only (no Chrome sheet captures).",
    )
    parser.add_argument(
        "--workers",
        type=int,
        default=RENDER_WORKERS,
        help="Parallel Chrome workers for sheet images.",
    )
    args = parser.parse_args(argv)
    path = build_web(
        args.root,
        render_images=not args.skip_images,
        workers=args.workers,
    )
    print(path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
