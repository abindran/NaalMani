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

from naalmani.directories import (
    extract_holiday_entries,
    extract_muhurtham_entries,
    holidays_body_html,
    muhurtham_body_html,
)
from naalmani.ics_feeds import headers_file, write_feeds
from naalmani.monthly import clean_tithi, extract_nakshatra
from naalmani.pwa import (
    THEME_COLOR,
    offline_body_html,
    pwa_headers,
    write_pwa_assets,
)
from naalmani.render import load_tokens, render_png, sheet_pixel_size
from naalmani.scrape import MONTHS_TA
from naalmani.search_index import SEARCH_INDEX_HREF, write_search_index
from naalmani.sheet import document_to_sheet

SITE_ORIGIN = "https://naalmani.uyil.org"
YEAR = 2027
FIRST = date(YEAR, 1, 1)
LAST = date(YEAR, 12, 31)
IMAGE_EXT = "webp"
IMAGE_QUALITY = 82
RENDER_SCALE = 2
RENDER_WORKERS = 2
OG_SITE_NAME = "நாள்மணி · NaalMani"
OG_LOCALE = "ta_IN"
OG_TYPE = "website"
TWITTER_CARD = "summary_large_image"
DAILY_SHEET_SIZE = (1446, 748)
MONTHLY_SHEET_SIZE = (1800, 1272)
MONTHS_EN = (
    "January",
    "February",
    "March",
    "April",
    "May",
    "June",
    "July",
    "August",
    "September",
    "October",
    "November",
    "December",
)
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
    compact = (data.get("breakpoint") or {})["compact"]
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

.skip-link {{
  position: absolute;
  left: var(--space-webPad);
  top: var(--space-webPad);
  z-index: var(--z-skip);
  padding: var(--space-webSkipPadY) var(--space-webSkipPadX);
  border-radius: var(--radius-webSm);
  background: var(--color-marigold);
  color: var(--color-vermilionDeep);
  font-size: var(--size-webToast);
  font-weight: 700;
  text-decoration: none;
  transform: translateY(calc(var(--space-webNavMin) * -2));
}}

.skip-link:focus {{
  transform: translateY(0);
}}

.page {{
  width: min(var(--space-webFull), var(--space-webMax));
  margin: 0 auto;
  padding: var(--space-webPad);
}}

.site-header-bar {{
  display: flex;
  flex-direction: column;
  align-items: stretch;
  gap: var(--space-webHeaderGap);
  margin: 0 0 var(--space-webGap);
  padding: var(--space-webHeaderPadY) var(--space-webHeaderPadX);
}}

.header-top {{
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: var(--space-webHeaderGap);
  min-height: var(--space-webNavMin);
}}

.site-brand {{
  display: inline-flex;
  align-items: center;
  min-height: var(--space-webNavMin);
  padding: var(--space-webHeaderLinkPadY) var(--space-webHeaderLinkPadX);
  color: var(--color-primary);
  font-family: var(--font-tamil), var(--font-latin), var(--font-generic);
  font-size: var(--size-webBrand);
  font-weight: 700;
  text-decoration: none;
  white-space: nowrap;
}}

.site-brand:focus-visible {{
  outline: var(--space-webLine) solid var(--color-templeGreen);
  outline-offset: var(--space-webGapSm);
}}

.site-header {{
  display: flex;
  flex-wrap: nowrap;
  align-items: stretch;
  gap: var(--space-webHeaderGap);
  overflow-x: auto;
  overflow-y: hidden;
  white-space: nowrap;
  scrollbar-width: none;
  -webkit-overflow-scrolling: touch;
}}

.site-header::-webkit-scrollbar {{
  display: none;
}}

.site-header-link {{
  display: inline-flex;
  align-items: center;
  justify-content: center;
  flex: 0 0 auto;
  min-height: var(--space-webNavMin);
  padding: var(--space-webHeaderLinkPadY) var(--space-webHeaderLinkPadX);
  border: var(--space-webLine) solid var(--color-primary);
  border-radius: var(--radius-webPill);
  background: var(--color-surface);
  color: var(--color-primary);
  font-family: var(--font-tamil), var(--font-latin), var(--font-generic);
  font-size: var(--size-webHeader);
  font-weight: 700;
  text-decoration: none;
  white-space: nowrap;
}}

.site-header-link.is-active {{
  color: var(--color-templeGreen);
  border-color: var(--color-templeGreen);
  background: var(--color-paper);
}}

.site-header-link:focus-visible {{
  outline: var(--space-webLine) solid var(--color-templeGreen);
  outline-offset: var(--space-webGapSm);
}}

.lang-toggle {{
  display: inline-flex;
  align-self: center;
  flex-shrink: 0;
  border: var(--space-webLine) solid var(--color-primary);
  border-radius: var(--radius-webSm);
  overflow: hidden;
  background: var(--color-surface);
}}

.lang-toggle-btn {{
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-height: var(--space-webNavMin);
  padding: var(--space-webHeaderLinkPadY) var(--space-webHeaderLinkPadX);
  border: 0;
  border-right: var(--space-webLine) solid var(--color-primary);
  background: var(--color-surface);
  color: var(--color-primary);
  font-family: var(--font-tamil), var(--font-latin), var(--font-generic);
  font-size: var(--size-webHeader);
  font-weight: 700;
  cursor: pointer;
  white-space: nowrap;
}}

.lang-toggle-btn:last-child {{
  border-right: 0;
}}

.lang-toggle-btn[aria-pressed="true"] {{
  color: var(--color-templeGreen);
  background: var(--color-paper);
}}

.lang-toggle-btn:focus-visible {{
  outline: var(--space-webLine) solid var(--color-templeGreen);
  outline-offset: calc(var(--space-webGapSm) * -1);
  z-index: 1;
}}

.header-tools {{
  display: flex;
  flex-wrap: nowrap;
  align-items: center;
  justify-content: flex-end;
  gap: var(--space-webHeaderGap);
}}

.install-app-btn {{
  display: none;
  align-items: center;
  justify-content: center;
  min-height: var(--space-webNavMin);
  padding: var(--space-webActionPadY) var(--space-webActionPadX);
  border: var(--space-webLine) solid var(--color-primary);
  border-radius: var(--radius-webSm);
  background: var(--color-surface);
  color: var(--color-primary);
  font-family: var(--font-tamil), var(--font-latin), var(--font-generic);
  font-size: var(--size-webAction);
  font-weight: 700;
  cursor: pointer;
  white-space: nowrap;
}}

.install-app-btn.is-visible {{
  display: inline-flex;
}}

.install-app-btn:focus-visible {{
  outline: var(--space-webLine) solid var(--color-templeGreen);
  outline-offset: var(--space-webGapSm);
}}

.offline-page {{
  width: min(var(--space-webFull), var(--space-webMax));
  margin: 0 auto;
  padding: var(--space-webPadLg);
  background: var(--color-paper);
  color: var(--color-primary);
  border-top: var(--space-webFrameLine) solid var(--color-vermilion);
}}

.offline-page h1 {{
  margin: 0 0 var(--space-webGap);
  font-size: var(--size-webDirTitle);
}}

.offline-page p {{
  margin: 0 0 var(--space-webDirGap);
}}

.offline-links {{
  list-style: none;
  margin: 0;
  padding: 0;
  display: flex;
  flex-wrap: wrap;
  gap: var(--space-webActionGap);
}}

.offline-links a {{
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-height: var(--space-webNavMin);
  padding: var(--space-webActionPadY) var(--space-webActionPadX);
  border: var(--space-webLine) solid var(--color-primary);
  border-radius: var(--radius-webSm);
  background: var(--color-surface);
  color: var(--color-templeGreen);
  text-decoration: none;
}}

.view-toggle {{
  display: none;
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

.sheet-actions {{
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: var(--space-webActionGap);
  margin: 0 0 var(--space-webGap);
}}

.sheet-action {{
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-height: var(--space-webNavMin);
  padding: var(--space-webActionPadY) var(--space-webActionPadX);
  border: var(--space-webLine) solid var(--color-primary);
  border-left: var(--space-webFrameLine) solid var(--color-vermilion);
  border-radius: var(--radius-webSm);
  background: var(--color-surface);
  color: var(--color-primary);
  font-family: var(--font-tamil), var(--font-latin), var(--font-generic);
  font-size: var(--size-webAction);
  font-weight: 700;
  text-decoration: none;
  cursor: pointer;
}}

.sheet-action:focus-visible {{
  outline: var(--space-webLine) solid var(--color-templeGreen);
  outline-offset: var(--space-webGapSm);
}}

.sheet-action-pdf {{
  border-left-color: var(--color-vermilion);
}}

.pdf-download-cta {{
  display: flex;
  justify-content: center;
  margin: 0 0 var(--space-webDirGap);
}}

.feeds-drawer {{
  margin: 0 0 var(--space-webDirGap);
  padding: var(--space-webActionPadY) var(--space-webActionPadX);
  border: var(--space-webLine) solid var(--color-primary);
  border-left: var(--space-webFrameLine) solid var(--color-vermilion);
  border-radius: var(--radius-webSm);
  background: var(--color-surface);
}}

.feeds-drawer-summary {{
  display: flex;
  align-items: center;
  min-height: var(--space-webNavMin);
  cursor: pointer;
  color: var(--color-primary);
  font-family: var(--font-tamil), var(--font-latin), var(--font-generic);
  font-size: var(--size-webAction);
  font-weight: 700;
  list-style: none;
}}

.feeds-drawer-summary::-webkit-details-marker {{
  display: none;
}}

.feeds-cta {{
  display: flex;
  flex-direction: column;
  gap: var(--space-webGapSm);
  margin: var(--space-webGapSm) 0 0;
  padding: 0;
  border: 0;
  background: transparent;
}}

.feeds-cta h2 {{
  margin: 0;
  color: var(--color-primary);
  font-family: var(--font-tamil), var(--font-latin), var(--font-generic);
  font-size: var(--size-webAction);
  font-weight: 700;
}}

.feeds-cta p {{
  margin: 0;
  color: var(--color-mutedInk);
  font-family: var(--font-tamil), var(--font-latin), var(--font-generic);
  font-size: var(--size-webCue);
  font-weight: 700;
}}

.feeds-list {{
  list-style: none;
  margin: 0;
  padding: 0;
  display: flex;
  flex-direction: column;
  gap: var(--space-webGapSm);
}}

.feeds-item {{
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: var(--space-webGapSm);
}}

.feeds-name {{
  color: var(--color-primary);
  font-family: var(--font-tamil), var(--font-latin), var(--font-generic);
  font-size: var(--size-webFilter);
  font-weight: 700;
}}

.feeds-actions {{
  display: flex;
  flex-wrap: wrap;
  gap: var(--space-webGapSm);
}}

.feeds-action {{
  min-height: var(--space-webNavMin);
}}

.share-toast {{
  display: none;
  position: fixed;
  left: 50%;
  bottom: var(--space-webPad);
  z-index: var(--z-toast);
  transform: translateX(-50%);
  padding: var(--space-webToastPadY) var(--space-webToastPadX);
  border-radius: var(--radius-webSm);
  background: var(--color-marigold);
  color: var(--color-vermilionDeep);
  font-size: var(--size-webToast);
}}

.share-toast.is-visible {{
  display: block;
}}

.dir-page {{
  width: min(var(--space-webFull), var(--space-webMax));
  margin: 0 auto;
  padding: var(--space-webPad);
}}

.dir-page h1 {{
  margin: 0 0 var(--space-webDirGap);
  font-size: var(--size-webDirTitle);
  text-align: center;
}}

.dir-page h2 {{
  margin: var(--space-webDirGap) 0 var(--space-webGapSm);
  font-size: var(--size-webTitle);
  color: var(--color-templeGreen);
}}

.dir-filters {{
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: var(--space-webFilterGap);
  margin: 0 0 var(--space-webDirGap);
}}

.dir-filter {{
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-height: var(--space-webNavMin);
  padding: var(--space-webFilterPadY) var(--space-webFilterPadX);
  border: var(--space-webLine) solid var(--color-primary);
  border-radius: var(--radius-webPill);
  background: var(--color-surface);
  color: var(--color-primary);
  font-family: var(--font-tamil), var(--font-latin), var(--font-generic);
  font-size: var(--size-webFilter);
  font-weight: 700;
  cursor: pointer;
}}

.dir-filter.is-active {{
  color: var(--color-templeGreen);
  border-color: var(--color-templeGreen);
  background: var(--color-paper);
}}

.dir-search {{
  display: grid;
  gap: var(--space-webGapSm);
  margin: 0 0 var(--space-webDirGap);
}}

.dir-search-input,
.search-input,
input[type="search"] {{
  width: var(--space-webFull);
  min-height: var(--space-webNavMin);
  padding: var(--space-webFilterPadY) var(--space-webFilterPadX);
  border: var(--space-webLine) solid var(--color-primary);
  border-radius: var(--radius-webSm);
  background: var(--color-surface);
  color: var(--color-primary);
  font-family: var(--font-tamil), var(--font-latin), var(--font-generic);
  font-size: var(--size-webSearchInput);
}}

.dir-search-empty,
.search-empty,
.search-status,
.search-count {{
  margin: 0;
  color: var(--color-vermilionDeep);
  font-size: var(--size-webDirMeta);
}}

.search-count {{
  color: var(--color-primary);
  text-align: center;
}}

.dir-month-block.is-hidden {{
  display: none;
}}

.search-page {{
  max-width: var(--space-webMax);
  margin: var(--space-webPadLg) auto;
  padding: var(--space-webPadLg);
}}

.search-page h1 {{
  margin: 0 0 var(--space-webGapSm);
  font-size: var(--size-webDirTitle);
  color: var(--color-primary);
  text-align: center;
}}

.search-page .search-blurb {{
  margin: 0 0 var(--space-webDirGap);
  text-align: center;
  color: var(--color-primary);
  font-size: var(--size-webDirMeta);
}}

.search-results {{
  display: grid;
  gap: var(--space-webDirEntryGap);
  margin-top: var(--space-webDirGap);
}}

.search-result {{
  display: grid;
  gap: var(--space-webGapSm);
  padding: var(--space-webDirEntryGap);
  border-bottom: var(--space-webHair) solid var(--color-hairline);
  color: var(--color-primary);
  text-decoration: none;
}}

.search-result:hover {{
  color: var(--color-templeGreen);
}}

.search-result-title {{
  font-size: var(--size-webTitle);
  font-weight: 700;
}}

.search-result-meta,
.search-result-details {{
  font-size: var(--size-webDirMeta);
}}

.dir-list {{
  list-style: none;
  margin: 0;
  padding: 0;
  display: grid;
  gap: var(--space-webDirEntryGap);
}}

.dir-entry {{
  display: grid;
  grid-template-columns: auto 1fr auto;
  gap: var(--space-webGapSm);
  align-items: center;
  min-height: var(--space-webDirEntryMin);
  padding: var(--space-webDirEntryGap);
  border-bottom: var(--space-webHair) solid var(--color-hairline);
  font-size: var(--size-webDirMeta);
}}

.dir-entry.is-hidden {{
  display: none;
}}

.dir-date,
.dir-month {{
  display: inline-flex;
  align-items: center;
  min-height: var(--space-webDirEntryMin);
  color: var(--color-primary);
  text-decoration: none;
}}

.dir-date:hover,
.dir-month:hover {{
  color: var(--color-templeGreen);
}}

.dir-label {{
  color: var(--color-primary);
}}

.monthly-landing {{
  max-width: var(--space-webMax);
  margin: var(--space-webPadLg) auto;
  padding: var(--space-webPadLg);
  text-align: center;
}}

.monthly-landing-list {{
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(var(--space-webChart), 1fr));
  gap: var(--space-webGapSm);
  list-style: none;
  margin: var(--space-webGap) 0 0;
  padding: 0;
}}

.monthly-landing-list a {{
  display: inline-flex;
  justify-content: center;
  align-items: center;
  min-height: var(--space-webNavMin);
  padding: var(--space-webGapSm);
  border: var(--space-webLine) solid var(--color-primary);
  border-radius: var(--radius-webSm);
  background: var(--color-surface);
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

.sheet-zoom-cue {{
  display: flex;
  justify-content: center;
  margin: 0 0 var(--space-webGapSm);
}}

.sheet-zoom-btn {{
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-height: var(--space-webNavMin);
  padding: var(--space-webActionPadY) var(--space-webActionPadX);
  border: var(--space-webLine) solid var(--color-primary);
  border-radius: var(--radius-webSm);
  background: var(--color-surface);
  color: var(--color-primary);
  font-family: var(--font-tamil), var(--font-latin), var(--font-generic);
  font-size: var(--size-webAction);
  font-weight: 700;
  cursor: pointer;
}}

.sheet-zoom-btn:focus-visible {{
  outline: var(--space-webLine) solid var(--color-templeGreen);
  outline-offset: var(--space-webGapSm);
}}

.sheet-frame {{
  margin: 0;
  max-width: var(--space-webFull);
  padding: var(--space-webFramePad);
  border: var(--space-webFrameLine) solid var(--color-primary);
  border-radius: var(--radius-webFrame);
  background: var(--color-paper);
  overflow: hidden;
  cursor: zoom-in;
}}

.sheet-image {{
  display: block;
  width: var(--space-webFull);
  max-width: var(--space-webFull);
  height: auto;
  border-radius: var(--radius-none);
  background: var(--color-paper);
}}

.sheet-lightbox {{
  position: fixed;
  inset: 0;
  z-index: var(--z-lightbox);
  display: none;
  flex-direction: column;
  gap: var(--space-webGapSm);
  padding: var(--space-webLightboxPad);
  background: var(--color-page);
}}

.sheet-lightbox.is-open {{
  display: flex;
}}

.sheet-lightbox-backdrop {{
  position: absolute;
  inset: 0;
  background: var(--color-primary);
  opacity: 0.18;
}}

.sheet-lightbox-toolbar {{
  position: relative;
  z-index: 1;
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: var(--space-webGapSm);
}}

.sheet-lightbox-zooms {{
  display: flex;
  flex-wrap: wrap;
  gap: var(--space-webGapSm);
}}

.sheet-lightbox-close,
.sheet-lightbox-zoom {{
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-width: var(--space-webNavMin);
  min-height: var(--space-webNavMin);
  padding: var(--space-webActionPadY) var(--space-webActionPadX);
  border: var(--space-webLine) solid var(--color-primary);
  border-radius: var(--radius-webSm);
  background: var(--color-surface);
  color: var(--color-primary);
  font-family: var(--font-tamil), var(--font-latin), var(--font-generic);
  font-size: var(--size-webAction);
  font-weight: 700;
  cursor: pointer;
}}

.sheet-lightbox-zoom.is-active {{
  color: var(--color-templeGreen);
  border-color: var(--color-templeGreen);
  background: var(--color-paper);
}}

.sheet-lightbox-scroller {{
  position: relative;
  z-index: 1;
  flex: 1 1 auto;
  overflow: auto;
  -webkit-overflow-scrolling: touch;
  border: var(--space-webLine) solid var(--color-primary);
  border-radius: var(--radius-webSm);
  background: var(--color-paper);
}}

.sheet-lightbox-image {{
  display: block;
  width: var(--space-webFull);
  max-width: none;
  height: auto;
  transform-origin: top left;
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

@media (min-width: {compact}) {{
  .view-toggle {{
    display: flex;
  }}
}}

@media (min-width: {desktop}) {{
  .page,
  .dir-page {{
    padding: var(--space-webPadLg);
  }}

  .sheet-frame {{
    padding: var(--space-webFramePadLg);
  }}

  .site-header-bar {{
    flex-direction: row;
    flex-wrap: nowrap;
    align-items: center;
    justify-content: center;
  }}

  .header-top {{
    flex: 0 0 auto;
  }}

  .site-header {{
    display: flex;
    flex-wrap: nowrap;
    overflow-x: visible;
  }}

  .site-header-link {{
    flex: 0 0 auto;
    border-radius: var(--radius-webSm);
  }}

  .lang-toggle {{
    align-self: center;
  }}

  .header-tools {{
    align-self: center;
  }}
}}

@media print {{
  .skip-link,
  .site-header-bar,
  .site-header,
  .lang-toggle,
  .header-tools,
  .install-app-btn,
  .view-toggle,
  .nav,
  .sheet-actions,
  .sheet-zoom-cue,
  .sheet-lightbox,
  .pdf-download-cta,
  .feeds-drawer,
  .feeds-cta,
  .fallback-cue,
  .dir-filters,
  .share-toast,
  .root-card,
  .not-found,
  .monthly-landing,
  .offline-page {{
    display: none !important;
  }}

  body {{
    background: var(--color-page);
  }}

  .page {{
    width: var(--space-webFull);
    max-width: none;
    margin: 0;
    padding: 0;
  }}

  .sheet-frame {{
    max-width: none;
    margin: 0 auto;
    padding: 0;
    border: 0;
    border-radius: var(--radius-none);
    background: transparent;
    overflow: visible;
  }}

  .sheet-image {{
    width: var(--space-webFull);
    max-width: var(--space-webFull);
    height: auto;
    page-break-inside: avoid;
  }}

  .page[data-print="portrait"] .sheet-image {{
    max-height: var(--space-webViewport);
    object-fit: contain;
  }}

  .page[data-print="landscape"] .sheet-image {{
    max-height: var(--space-webViewport);
    object-fit: contain;
  }}
}}

@page {{
  margin: var(--space-webPad);
}}

@page portrait-sheet {{
  size: A4 portrait;
}}

@page landscape-sheet {{
  size: A4 landscape;
}}

.page[data-print="portrait"] {{
  page: portrait-sheet;
}}

.page[data-print="landscape"] {{
  page: landscape-sheet;
}}
"""


def site_js() -> str:
    """Build the shared day/month page script."""
    return """(function () {
  var I18N = {
    en: {
      "nav.aria": "Main navigation",
      "nav.daily": "Daily",
      "nav.monthly": "Monthly",
      "nav.holidays": "Holidays",
      "nav.muhurtham": "Muhurtham",
      "nav.search": "Search",
      "brand.name": "NaalMani",
      "skip.main": "Skip to main content",
      "zoom.cue": "Tap sheet to zoom",
      "zoom.open": "Zoom",
      "zoom.dialog_aria": "Zoomed calendar sheet",
      "zoom.close_aria": "Close zoomed sheet",
      "zoom.level_1": "1x",
      "zoom.level_175": "1.75x",
      "zoom.level_25": "2.5x",
      "lang.aria": "Language",
      "view.aria": "View",
      "view.daily": "Daily",
      "view.monthly": "Monthly",
      "action.download": "Download",
      "action.print": "Print",
      "action.share": "Share",
      "action.pdf": "Download 2027 PDF (12 Months)",
      "toast.link_copied": "Link copied",
      "nav.prev": "Prev",
      "nav.next": "Next",
      "aria.prev_day": "Previous day",
      "aria.next_day": "Next day",
      "aria.prev_month": "Previous month",
      "aria.next_month": "Next month",
      "aria.day_nav": "Day navigation",
      "aria.month_nav": "Month navigation",
      "label.date": "Date",
      "label.month": "Month",
      "fallback.cue": "Local date is outside 2027 · Showing the nearest day",
      "root.title": "NaalMani",
      "root.subtitle": "2027 Tamil calendar",
      "root.open": "Open",
      "root.noscript": "2027-01-01 day page",
      "notfound.title": "Day not found",
      "notfound.body": "This address is not in the 2027 calendar.",
      "notfound.home": "Home",
      "monthly.landing_title": "Monthly sheets · 2027",
      "monthly.landing_redirect": "Sending you to your month…",
      "monthly.landing_noscript": "Without JavaScript, pick a month:",
      "dir.holidays_title": "Holidays & Festivals · 2027",
      "dir.muhurtham_title": "Subha Muhurtham & Observances · 2027",
      "dir.filter_aria": "Category",
      "dir.filter.all": "All",
      "dir.filter.govt": "Government Holidays",
      "dir.filter.festival": "Festivals",
      "dir.filter.suba_muhurtham": "Subha Muhurtham",
      "dir.filter.amavasai": "Amavasai",
      "dir.filter.pournami": "Pournami",
      "dir.filter.pradosham": "Pradosham",
      "dir.filter.ekadash": "Ekadasi",
      "dir.filter.sashti": "Sashti",
      "dir.filter.chathurthi": "Chathurthi",
      "dir.filter.karthigai": "Karthigai",
      "dir.search_label": "Search",
      "dir.search_aria": "Search observances",
      "dir.search_placeholder_holidays": "Search holidays or festivals…",
      "dir.search_placeholder_muhurtham": "Search month or date…",
      "dir.search_empty": "No matching observances.",
      "search.title": "Search · 2027",
      "search.blurb": "Find holidays, festivals, and Subha Muhurtham dates.",
      "search.label": "Search",
      "search.aria": "Search the 2027 calendar",
      "search.placeholder": "Search festivals, dates, muhurtham…",
      "search.empty": "No matching dates.",
      "search.loading": "Loading search index…",
      "search.results": "{n} results",
      "search.category.holiday": "Holiday",
      "search.category.festival": "Festival",
      "search.category.muhurtham": "Muhurtham",
      "feeds.drawer": "Subscribe to Calendar (.ics)",
      "feeds.title": "Calendar feeds (.ics)",
      "feeds.blurb": "Subscribe in Apple Calendar, Google Calendar, or Outlook.",
      "feeds.all": "All events",
      "feeds.holidays": "Government Holidays",
      "feeds.festivals": "Festivals & Observances",
      "feeds.muhurtham": "Subha Muhurtham",
      "feeds.subscribe": "Subscribe (.ics)",
      "feeds.download": "Download .ics",
      "feeds.copy": "Copy URL",
      "feeds.subscribe_aria": "Subscribe to calendar feed",
      "feeds.download_aria": "Download calendar feed",
      "feeds.copy_aria": "Copy calendar feed URL",
      "month.01": "January 2027",
      "month.02": "February 2027",
      "month.03": "March 2027",
      "month.04": "April 2027",
      "month.05": "May 2027",
      "month.06": "June 2027",
      "month.07": "July 2027",
      "month.08": "August 2027",
      "month.09": "September 2027",
      "month.10": "October 2027",
      "month.11": "November 2027",
      "month.12": "December 2027",
      "install.app": "Install App",
      "install.app_aria": "Install NaalMani app",
      "offline.title": "You are offline",
      "offline.body": "This page is not in your cache. Open a cached view below, or reconnect and try again.",
      "offline.link_today": "Today",
      "offline.link_monthly": "Monthly",
      "offline.link_holidays": "Holidays",
      "offline.link_muhurtham": "Muhurtham",
      "offline.link_search": "Search"
    },
    ta: {
      "nav.aria": "முதன்மை வழிசெலுத்தல்",
      "nav.daily": "தினசரி",
      "nav.monthly": "மாதாந்திரம்",
      "nav.holidays": "விடுமுறைகள்",
      "nav.muhurtham": "முகூர்த்தம்",
      "nav.search": "தேடல்",
      "brand.name": "நாள்மணி",
      "skip.main": "முதன்மை உள்ளடக்கத்திற்குச் செல்",
      "zoom.cue": "பெரிதாக்க தாளைத் தட்டவும்",
      "zoom.open": "பெரிதாக்கு",
      "zoom.dialog_aria": "பெரிதாக்கப்பட்ட நாட்காட்டித் தாள்",
      "zoom.close_aria": "பெரிதாக்கலை மூடு",
      "zoom.level_1": "1x",
      "zoom.level_175": "1.75x",
      "zoom.level_25": "2.5x",
      "lang.aria": "மொழி",
      "view.aria": "காட்சி",
      "view.daily": "தினசரி",
      "view.monthly": "மாதாந்திரம்",
      "action.download": "பதிவிறக்கு",
      "action.print": "அச்சிடு",
      "action.share": "பகிர்",
      "action.pdf": "2027 PDF பதிவிறக்கு (12 மாதங்கள்)",
      "toast.link_copied": "இணைப்பு நகலெடுக்கப்பட்டது",
      "nav.prev": "முன்",
      "nav.next": "பின்",
      "aria.prev_day": "முந்தைய நாள்",
      "aria.next_day": "அடுத்த நாள்",
      "aria.prev_month": "முந்தைய மாதம்",
      "aria.next_month": "அடுத்த மாதம்",
      "aria.day_nav": "நாள் வழிசெலுத்தல்",
      "aria.month_nav": "மாத வழிசெலுத்தல்",
      "label.date": "தேதி",
      "label.month": "மாதம்",
      "fallback.cue": "உள்ளூர் தேதி 2027-க்கு வெளியே உள்ளது · அருகிலுள்ள நாள் காட்டப்படுகிறது",
      "root.title": "நாள்மணி",
      "root.subtitle": "2027 தமிழ் நாட்காட்டி",
      "root.open": "தொடங்க",
      "root.noscript": "2027-01-01 நாள் பக்கம்",
      "notfound.title": "நாள் கிடைக்கவில்லை",
      "notfound.body": "2027 நாட்காட்டியில் இந்த முகவரி இல்லை.",
      "notfound.home": "முகப்பு",
      "monthly.landing_title": "மாதாந்திர தாள்கள் · 2027",
      "monthly.landing_redirect": "உங்கள் மாதத்திற்கு அனுப்பப்படுகிறது…",
      "monthly.landing_noscript": "JavaScript இல்லாமல் ஒரு மாதத்தைத் தேர்ந்தெடுக்கவும்:",
      "dir.holidays_title": "விடுமுறைகள் & பண்டிகைகள் · 2027",
      "dir.muhurtham_title": "சுபமுகூர்த்தம் & விரதங்கள் · 2027",
      "dir.filter_aria": "வகை",
      "dir.filter.all": "அனைத்தும்",
      "dir.filter.govt": "அரசு விடுமுறை",
      "dir.filter.festival": "பண்டிகைகள்",
      "dir.filter.suba_muhurtham": "சுபமுகூர்த்தம்",
      "dir.filter.amavasai": "அமாவாசை",
      "dir.filter.pournami": "பௌர்ணமி",
      "dir.filter.pradosham": "பிரதோஷம்",
      "dir.filter.ekadash": "ஏகாதசி",
      "dir.filter.sashti": "சஷ்டி",
      "dir.filter.chathurthi": "சதுர்த்தி",
      "dir.filter.karthigai": "கார்த்திகை",
      "dir.search_label": "தேடல்",
      "dir.search_aria": "விரதங்களைத் தேடு",
      "dir.search_placeholder_holidays": "விடுமுறை அல்லது பண்டிகை தேடு…",
      "dir.search_placeholder_muhurtham": "மாதம் அல்லது தேதி தேடு…",
      "dir.search_empty": "பொருத்தமான விரதங்கள் இல்லை.",
      "search.title": "தேடல் · 2027",
      "search.blurb": "விடுமுறைகள், பண்டிகைகள் மற்றும் சுபமுகூர்த்த நாட்களைக் கண்டறியவும்.",
      "search.label": "தேடல்",
      "search.aria": "2027 நாட்காட்டியைத் தேடு",
      "search.placeholder": "பண்டிகை, தேதி, முகூர்த்தம் தேடு…",
      "search.empty": "பொருத்தமான தேதிகள் இல்லை.",
      "search.loading": "தேடல் அட்டவணை ஏற்றப்படுகிறது…",
      "search.results": "{n} முடிவுகள்",
      "search.category.holiday": "விடுமுறை",
      "search.category.festival": "பண்டிகை",
      "search.category.muhurtham": "முகூர்த்தம்",
      "feeds.drawer": "நாட்காட்டி சந்தா (.ics)",
      "feeds.title": "நாட்காட்டி ஊட்டங்கள் (.ics)",
      "feeds.blurb": "Apple Calendar, Google Calendar அல்லது Outlook-இல் சந்தா செய்யவும்.",
      "feeds.all": "அனைத்து நிகழ்வுகள்",
      "feeds.holidays": "அரசு விடுமுறை",
      "feeds.festivals": "பண்டிகைகள் & விரதங்கள்",
      "feeds.muhurtham": "சுபமுகூர்த்தம்",
      "feeds.subscribe": "சந்தா (.ics)",
      "feeds.download": ".ics பதிவிறக்கு",
      "feeds.copy": "URL நகலெடு",
      "feeds.subscribe_aria": "நாட்காட்டி ஊட்டத்திற்கு சந்தா",
      "feeds.download_aria": "நாட்காட்டி ஊட்டத்தைப் பதிவிறக்கு",
      "feeds.copy_aria": "நாட்காட்டி ஊட்ட URL-ஐ நகலெடு",
      "month.01": "ஜனவரி 2027",
      "month.02": "பிப்ரவரி 2027",
      "month.03": "மார்ச் 2027",
      "month.04": "ஏப்ரல் 2027",
      "month.05": "மே 2027",
      "month.06": "ஜூன் 2027",
      "month.07": "ஜூலை 2027",
      "month.08": "ஆகஸ்ட் 2027",
      "month.09": "செப்டம்பர் 2027",
      "month.10": "அக்டோபர் 2027",
      "month.11": "நவம்பர் 2027",
      "month.12": "டிசம்பர் 2027",
      "install.app": "நிறுவு",
      "install.app_aria": "நாள்மணி செயலியை நிறுவு",
      "offline.title": "நீங்கள் ஆஃப்லைனில் உள்ளீர்கள்",
      "offline.body": "இந்தப் பக்கம் தற்காலிக சேமிப்பில் இல்லை. கீழுள்ள சேமிக்கப்பட்ட காட்சியைத் திறக்கவும், அல்லது இணைப்பை மீண்டும் முயலவும்.",
      "offline.link_today": "இன்று",
      "offline.link_monthly": "மாதாந்திரம்",
      "offline.link_holidays": "விடுமுறைகள்",
      "offline.link_muhurtham": "முகூர்த்தம்",
      "offline.link_search": "தேடல்"
    }
  };

  var LANG_KEY = "naalmani.lang";
  var params = new URLSearchParams(window.location.search);

  function normalizeLang(value) {
    return value === "ta" || value === "en" ? value : null;
  }

  function resolveLang() {
    var fromQuery = normalizeLang(params.get("lang"));
    if (fromQuery) return fromQuery;
    try {
      var stored = normalizeLang(window.localStorage.getItem(LANG_KEY));
      if (stored) return stored;
    } catch (err) {}
    return "en";
  }

  function persistLang(lang) {
    try {
      window.localStorage.setItem(LANG_KEY, lang);
    } catch (err) {}
  }

  function applyLang(lang, persist) {
    var next = normalizeLang(lang) || "en";
    var dict = I18N[next] || I18N.en;
    document.documentElement.lang = next;
    document.querySelectorAll("[data-i18n]").forEach(function (el) {
      var key = el.getAttribute("data-i18n");
      if (key && Object.prototype.hasOwnProperty.call(dict, key)) {
        el.textContent = dict[key];
      }
    });
    document.querySelectorAll("[data-i18n-aria]").forEach(function (el) {
      var key = el.getAttribute("data-i18n-aria");
      if (key && Object.prototype.hasOwnProperty.call(dict, key)) {
        el.setAttribute("aria-label", dict[key]);
      }
    });
    document.querySelectorAll("[data-i18n-title]").forEach(function (el) {
      var key = el.getAttribute("data-i18n-title");
      if (key && Object.prototype.hasOwnProperty.call(dict, key)) {
        el.setAttribute("title", dict[key]);
      }
    });
    document.querySelectorAll("[data-i18n-placeholder]").forEach(function (el) {
      var key = el.getAttribute("data-i18n-placeholder");
      if (key && Object.prototype.hasOwnProperty.call(dict, key)) {
        el.setAttribute("placeholder", dict[key]);
      }
    });
    document.querySelectorAll("[data-lang]").forEach(function (btn) {
      var pressed = btn.getAttribute("data-lang") === next;
      btn.setAttribute("aria-pressed", pressed ? "true" : "false");
    });
    if (persist) {
      persistLang(next);
    }
    return next;
  }

  var queryLang = normalizeLang(params.get("lang"));
  applyLang(resolveLang(), !queryLang);

  document.querySelectorAll("[data-lang]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      applyLang(btn.getAttribute("data-lang"), true);
    });
  });

  var page = document.querySelector("[data-page]");
  var cue = document.querySelector("[data-fallback-cue]");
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
    var iso = page.getAttribute("data-date") || "";
    var download = document.querySelector("[data-sheet-download]");
    if (download && iso) {
      download.setAttribute("href", "/images/" + iso + ".webp");
      download.setAttribute("download", "naalmani-" + iso + ".webp");
    }
    page.setAttribute("data-print", "portrait");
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
    var download = document.querySelector("[data-sheet-download]");
    if (download) {
      download.setAttribute("href", "/monthly/" + month + ".webp");
      download.setAttribute("download", "naalmani-" + month + ".webp");
    }
    if (page) page.setAttribute("data-print", "landscape");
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
    var initialView = page ? page.getAttribute("data-view") : "";
    if (initialView === "monthly") {
      setView("monthly", page.getAttribute("data-month"));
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

  var printBtn = document.querySelector("[data-sheet-print]");
  if (printBtn) {
    printBtn.addEventListener("click", function (event) {
      event.preventDefault();
      window.print();
    });
  }

  function showShareToast() {
    var toast = document.querySelector("[data-share-toast]");
    if (!toast) return;
    toast.classList.add("is-visible");
    window.setTimeout(function () {
      toast.classList.remove("is-visible");
    }, 1800);
  }

  function copyText(url) {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      return navigator.clipboard.writeText(url).then(showShareToast);
    }
    return new Promise(function (resolve, reject) {
      var input = document.createElement("input");
      input.value = url;
      document.body.appendChild(input);
      input.select();
      try {
        document.execCommand("copy");
        showShareToast();
        resolve();
      } catch (err) {
        reject(err);
      } finally {
        document.body.removeChild(input);
      }
    });
  }

  function copyPageLink() {
    return copyText(window.location.href);
  }

  var shareBtn = document.querySelector("[data-sheet-share]");
  if (shareBtn) {
    shareBtn.addEventListener("click", function (event) {
      event.preventDefault();
      var title = document.title || "நாள்மணி";
      var url = window.location.href;
      if (navigator.share) {
        navigator.share({ title: title, url: url }).catch(function () {
          copyPageLink();
        });
      } else {
        copyPageLink();
      }
    });
  }

  document.querySelectorAll("[data-ics-copy]").forEach(function (btn) {
    btn.addEventListener("click", function (event) {
      event.preventDefault();
      var feedUrl = btn.getAttribute("data-ics-url") || "";
      if (feedUrl) {
        copyText(feedUrl);
      }
    });
  });

  function normalizeSearchQuery(value) {
    return (value || "").trim();
  }

  function haystackMatches(haystack, query) {
    if (!query) return true;
    if (haystack.indexOf(query) !== -1) return true;
    return haystack.toLowerCase().indexOf(query.toLowerCase()) !== -1;
  }

  function entryMatchesQuery(entry, query) {
    if (!query) return true;
    var haystack = entry.getAttribute("data-search") || "";
    return haystackMatches(haystack, query);
  }

  function applyDirectoryFilters() {
    var dirPage = document.querySelector("[data-dir]");
    if (!dirPage) return;
    var active = document.querySelector("[data-dir-filter].is-active");
    var kind = (active && active.getAttribute("data-dir-filter")) || "all";
    var input = document.querySelector("[data-dir-search]");
    var query = normalizeSearchQuery(input && input.value);
    var visible = 0;
    document.querySelectorAll(".dir-entry").forEach(function (entry) {
      var entryKind = entry.getAttribute("data-kind") || "";
      var kindOk = kind === "all" || entryKind === kind;
      var queryOk = entryMatchesQuery(entry, query);
      var show = kindOk && queryOk;
      entry.classList.toggle("is-hidden", !show);
      if (show) visible += 1;
    });
    document.querySelectorAll(".dir-month-block").forEach(function (block) {
      var any = false;
      block.querySelectorAll(".dir-entry").forEach(function (entry) {
        if (!entry.classList.contains("is-hidden")) any = true;
      });
      block.classList.toggle("is-hidden", !any);
    });
    var empty = document.querySelector("[data-dir-search-empty]");
    if (empty) {
      empty.hidden = visible !== 0;
    }
  }

  document.querySelectorAll("[data-dir-filter]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      document.querySelectorAll("[data-dir-filter]").forEach(function (other) {
        other.classList.toggle("is-active", other === btn);
      });
      applyDirectoryFilters();
    });
  });

  var dirSearch = document.querySelector("[data-dir-search]");
  if (dirSearch) {
    dirSearch.addEventListener("input", applyDirectoryFilters);
  }

  function categoryLabel(category, dict) {
    var key = "search.category." + category;
    if (dict && Object.prototype.hasOwnProperty.call(dict, key)) {
      return dict[key];
    }
    return category;
  }

  function formatSearchDate(entry, lang, dict) {
    var iso = entry.iso || "";
    if (lang === "ta" && /^\\d{4}-\\d{2}-\\d{2}$/.test(iso)) {
      var parts = iso.split("-");
      var monthKey = "month." + parts[1];
      var monthLabel = (dict[monthKey] || "").replace(/\\s*2027\\s*$/, "").trim();
      if (monthLabel) {
        return String(Number(parts[2])) + " " + monthLabel + " " + parts[0];
      }
    }
    return entry.date_en || iso || "";
  }

  function renderSearchResults(entries, query, mount, emptyEl, countEl, dict) {
    if (!mount) return;
    mount.innerHTML = "";
    var needle = normalizeSearchQuery(query);
    var matches = [];
    var lang = document.documentElement.lang || "en";
    entries.forEach(function (entry) {
      var haystack = (entry.keywords || []).join(" ");
      var ok = !needle ||
        haystackMatches(haystack, needle) ||
        haystackMatches(entry.title_ta || "", needle) ||
        haystackMatches(entry.date_en || "", needle) ||
        haystackMatches(entry.iso || "", needle);
      if (ok) matches.push(entry);
    });
    if (emptyEl) emptyEl.hidden = matches.length !== 0;
    if (countEl) {
      var template = (dict && dict["search.results"]) || "{n} results";
      countEl.hidden = false;
      countEl.textContent = template.replace("{n}", String(matches.length));
    }
    matches.forEach(function (entry) {
      var card = document.createElement("a");
      card.className = "search-result";
      var href = entry.href || "";
      if (!/^\\/\\d{4}-\\d{2}-\\d{2}\\/$/.test(href)) {
        href = entry.iso && /^\\d{4}-\\d{2}-\\d{2}$/.test(entry.iso)
          ? ("/" + entry.iso + "/")
          : "/";
      }
      card.href = href;
      var title = document.createElement("span");
      title.className = "search-result-title";
      title.textContent = entry.title_ta || "";
      var meta = document.createElement("span");
      meta.className = "search-result-meta";
      meta.textContent = formatSearchDate(entry, lang, dict) +
        " · " + categoryLabel(entry.category || "", dict);
      card.appendChild(title);
      card.appendChild(meta);
      if (entry.details) {
        var details = document.createElement("span");
        details.className = "search-result-details";
        details.textContent = entry.details;
        card.appendChild(details);
      }
      mount.appendChild(card);
    });
  }

  var searchPage = document.querySelector("[data-search-page]");
  if (searchPage) {
    var searchInput = searchPage.querySelector("[data-site-search]");
    var searchResults = searchPage.querySelector("[data-search-results]");
    var searchEmpty = searchPage.querySelector("[data-search-empty]");
    var searchStatus = searchPage.querySelector("[data-search-status]");
    var searchCount = searchPage.querySelector("[data-search-count]");
    var searchIndex = null;
    function currentDict() {
      var lang = document.documentElement.lang || "en";
      return I18N[lang] || I18N.en;
    }
    function runSiteSearch() {
      if (!searchIndex) return;
      renderSearchResults(
        searchIndex,
        searchInput ? searchInput.value : "",
        searchResults,
        searchEmpty,
        searchCount,
        currentDict()
      );
    }
    fetch(""" + json.dumps(SEARCH_INDEX_HREF) + """)
      .then(function (response) { return response.json(); })
      .then(function (data) {
        searchIndex = Array.isArray(data) ? data : [];
        if (searchStatus) searchStatus.hidden = true;
        runSiteSearch();
      })
      .catch(function () {
        searchIndex = [];
        if (searchStatus) searchStatus.hidden = true;
        runSiteSearch();
      });
    if (searchInput) {
      searchInput.addEventListener("input", runSiteSearch);
    }
    document.querySelectorAll("[data-lang]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        window.setTimeout(runSiteSearch, 0);
      });
    });
  }

  document.querySelectorAll("[data-feeds-drawer]").forEach(function (drawer) {
    if (window.matchMedia("(min-width: 48rem)").matches) {
      drawer.setAttribute("open", "");
    }
  });

  var lightbox = document.querySelector("[data-sheet-lightbox]");
  var lightboxImage = lightbox && lightbox.querySelector("[data-sheet-lightbox-image]");
  var lightboxScroller = lightbox && lightbox.querySelector("[data-sheet-lightbox-scroller]");
  var lightboxTrigger = null;
  var lightboxZoom = 1;

  function setLightboxZoom(level) {
    lightboxZoom = level;
    if (lightboxImage) {
      lightboxImage.style.width = (level * 100) + "%";
    }
    document.querySelectorAll("[data-zoom-level]").forEach(function (btn) {
      var value = Number(btn.getAttribute("data-zoom-level"));
      btn.classList.toggle("is-active", value === level);
    });
  }

  function lightboxFocusables() {
    if (!lightbox) return [];
    return Array.prototype.slice.call(
      lightbox.querySelectorAll(
        "button:not([disabled]), [href], input, select, textarea, [tabindex]:not([tabindex='-1'])"
      )
    ).filter(function (el) {
      return !el.hasAttribute("hidden") && el.offsetParent !== null;
    });
  }

  function openLightbox() {
    if (!lightbox || !page) return;
    var source = page.querySelector("[data-sheet-image]");
    if (!source || !lightboxImage) return;
    lightboxTrigger = document.activeElement;
    lightboxImage.setAttribute("src", source.getAttribute("src") || "");
    lightboxImage.setAttribute("alt", source.getAttribute("alt") || "");
    lightbox.classList.add("is-open");
    lightbox.removeAttribute("hidden");
    document.body.style.overflow = "hidden";
    setLightboxZoom(1);
    if (lightboxScroller) {
      lightboxScroller.scrollLeft = 0;
      lightboxScroller.scrollTop = 0;
    }
    var closeBtn = lightbox.querySelector("[data-sheet-lightbox-close]");
    if (closeBtn) closeBtn.focus();
  }

  function closeLightbox() {
    if (!lightbox || !lightbox.classList.contains("is-open")) return;
    lightbox.classList.remove("is-open");
    lightbox.setAttribute("hidden", "");
    document.body.style.overflow = "";
    if (lightboxTrigger && typeof lightboxTrigger.focus === "function") {
      lightboxTrigger.focus();
    }
    lightboxTrigger = null;
  }

  if (lightbox) {
    document.querySelectorAll("[data-sheet-zoom], [data-sheet-zoom-open]").forEach(function (el) {
      el.addEventListener("click", function (event) {
        event.preventDefault();
        openLightbox();
      });
      el.addEventListener("keydown", function (event) {
        if (event.key === "Enter" || event.key === " ") {
          event.preventDefault();
          openLightbox();
        }
      });
    });
    var closeControl = lightbox.querySelector("[data-sheet-lightbox-close]");
    if (closeControl) {
      closeControl.addEventListener("click", closeLightbox);
    }
    var backdrop = lightbox.querySelector("[data-sheet-lightbox-backdrop]");
    if (backdrop) {
      backdrop.addEventListener("click", closeLightbox);
    }
    document.querySelectorAll("[data-zoom-level]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        setLightboxZoom(Number(btn.getAttribute("data-zoom-level")) || 1);
      });
    });
    lightbox.addEventListener("keydown", function (event) {
      if (event.key !== "Tab" || !lightbox.classList.contains("is-open")) return;
      var nodes = lightboxFocusables();
      if (!nodes.length) return;
      var first = nodes[0];
      var last = nodes[nodes.length - 1];
      if (event.shiftKey && document.activeElement === first) {
        event.preventDefault();
        last.focus();
      } else if (!event.shiftKey && document.activeElement === last) {
        event.preventDefault();
        first.focus();
      }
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
    if (event.key === "Escape") {
      closeLightbox();
      return;
    }
    if (focusInField() || !page || (lightbox && lightbox.classList.contains("is-open"))) return;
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

  var deferredInstall = null;
  var installBtn = document.querySelector("[data-install-app]");
  window.addEventListener("beforeinstallprompt", function (event) {
    event.preventDefault();
    deferredInstall = event;
    if (installBtn) {
      installBtn.classList.add("is-visible");
    }
  });
  if (installBtn) {
    installBtn.addEventListener("click", function () {
      if (!deferredInstall) return;
      var promptEvent = deferredInstall;
      deferredInstall = null;
      installBtn.classList.remove("is-visible");
      promptEvent.prompt();
    });
  }
  window.addEventListener("appinstalled", function () {
    deferredInstall = null;
    if (installBtn) {
      installBtn.classList.remove("is-visible");
    }
  });

  if ("serviceWorker" in navigator) {
    window.addEventListener("load", function () {
      navigator.serviceWorker.register("/sw.js").catch(function () {});
    });
  }
})();
"""


def skip_link_html() -> str:
    """Build the visually-hidden-until-focused skip link."""
    return (
        '<a class="skip-link" href="#main-content" data-i18n="skip.main">'
        "Skip to main content</a>\n"
    )


def lang_toggle_html() -> str:
    """Build the EN | தமிழ் segmented language control."""
    return (
        '<div class="lang-toggle" role="group" data-i18n-aria="lang.aria" '
        'aria-label="Language">'
        '<button type="button" class="lang-toggle-btn" data-lang="en" '
        'aria-pressed="true">EN</button>'
        '<button type="button" class="lang-toggle-btn" data-lang="ta" '
        'aria-pressed="false">தமிழ்</button>'
        "</div>"
    )


def install_app_button_html() -> str:
    """Build the hidden Install App control (revealed by beforeinstallprompt)."""
    return (
        '<button type="button" class="install-app-btn" data-install-app '
        'data-i18n="install.app" data-i18n-aria="install.app_aria" '
        'aria-label="Install NaalMani app">Install App</button>'
    )


def site_header_html(
    *,
    active: str,
    daily_href: str,
    monthly_href: str,
) -> str:
    """Build the site header nav with language toggle."""

    def link(section: str, href: str, label: str, i18n_key: str) -> str:
        classes = "site-header-link is-active" if section == active else "site-header-link"
        return (
            f'<a class="{classes}" data-site-nav="{_esc(section)}" '
            f'data-i18n="{_esc(i18n_key)}" href="{_esc(href)}">{_esc(label)}</a>'
        )

    return (
        '<div class="site-header-bar">'
        '<div class="header-top">'
        '<a class="site-brand" href="/" data-i18n="brand.name">NaalMani</a>'
        '<div class="header-tools">'
        f"{lang_toggle_html()}"
        f"{install_app_button_html()}"
        "</div>"
        "</div>"
        '<nav class="site-header" data-i18n-aria="nav.aria" aria-label="Main navigation">'
        f'{link("daily", daily_href, "Daily", "nav.daily")}'
        f'{link("monthly", monthly_href, "Monthly", "nav.monthly")}'
        f'{link("holidays", "/holidays/", "Holidays", "nav.holidays")}'
        f'{link("muhurtham", "/muhurtham/", "Muhurtham", "nav.muhurtham")}'
        f'{link("search", "/search/", "Search", "nav.search")}'
        "</nav>"
        "</div>"
    )


def sheet_lightbox_html() -> str:
    """Build the accessible fullscreen sheet lightbox dialog."""
    return """  <div class="sheet-zoom-cue">
    <button type="button" class="sheet-zoom-btn" data-sheet-zoom
      data-i18n="zoom.cue">Tap sheet to zoom</button>
  </div>
  <div class="sheet-lightbox" data-sheet-lightbox hidden role="dialog" aria-modal="true"
    data-i18n-aria="zoom.dialog_aria" aria-label="Zoomed calendar sheet">
    <div class="sheet-lightbox-backdrop" data-sheet-lightbox-backdrop></div>
    <div class="sheet-lightbox-toolbar">
      <div class="sheet-lightbox-zooms">
        <button type="button" class="sheet-lightbox-zoom is-active" data-zoom-level="1"
          data-i18n="zoom.level_1">1x</button>
        <button type="button" class="sheet-lightbox-zoom" data-zoom-level="1.75"
          data-i18n="zoom.level_175">1.75x</button>
        <button type="button" class="sheet-lightbox-zoom" data-zoom-level="2.5"
          data-i18n="zoom.level_25">2.5x</button>
      </div>
      <button type="button" class="sheet-lightbox-close" data-sheet-lightbox-close
        data-i18n-aria="zoom.close_aria" aria-label="Close zoomed sheet">&times;</button>
    </div>
    <div class="sheet-lightbox-scroller" data-sheet-lightbox-scroller>
      <img class="sheet-lightbox-image" data-sheet-lightbox-image alt="" decoding="async">
    </div>
  </div>
"""


PDF_HREF = "/downloads/naalmani-2027-monthly.pdf"
PDF_DOWNLOAD_NAME = "naalmani-2027-monthly.pdf"
PDF_LABEL = "Download 2027 PDF (12 Months)"


def pdf_download_anchor(*, class_name: str = "sheet-action sheet-action-pdf") -> str:
    """Build the committed 2027 monthly PDF download anchor."""
    return (
        f'<a class="{_esc(class_name)}" data-pdf-download data-i18n="action.pdf" '
        f'href="{_esc(PDF_HREF)}" download="{_esc(PDF_DOWNLOAD_NAME)}">'
        f"{_esc(PDF_LABEL)}</a>"
    )


def pdf_download_cta_html() -> str:
    """Build a banner CTA for the twelve-month PDF download."""
    return (
        f'  <div class="pdf-download-cta">'
        f"{pdf_download_anchor(class_name='sheet-action sheet-action-pdf')}"
        f"</div>\n"
    )


FEED_CATALOG = (
    (
        "all",
        "naalmani-2027-all.ics",
        "All events",
        "feeds.all",
    ),
    (
        "holidays",
        "naalmani-2027-holidays.ics",
        "Government Holidays",
        "feeds.holidays",
    ),
    (
        "festivals",
        "naalmani-2027-festivals.ics",
        "Festivals & Observances",
        "feeds.festivals",
    ),
    (
        "muhurtham",
        "naalmani-2027-muhurtham.ics",
        "Subha Muhurtham",
        "feeds.muhurtham",
    ),
)


def _feed_item_html(filename: str, label_en: str, i18n_key: str) -> str:
    path = f"/feeds/{filename}"
    https_url = f"{SITE_ORIGIN}{path}"
    webcal_url = f"webcal://naalmani.uyil.org{path}"
    return (
        f'<li class="feeds-item">'
        f'<span class="feeds-name" data-i18n="{_esc(i18n_key)}">{_esc(label_en)}</span>'
        f'<span class="feeds-actions">'
        f'<a class="sheet-action feeds-action" data-i18n="feeds.subscribe" '
        f'data-i18n-aria="feeds.subscribe_aria" aria-label="Subscribe to calendar feed" '
        f'href="{_esc(webcal_url)}">Subscribe (.ics)</a>'
        f'<a class="sheet-action feeds-action" data-i18n="feeds.download" '
        f'data-i18n-aria="feeds.download_aria" aria-label="Download calendar feed" '
        f'href="{_esc(path)}" download="{_esc(filename)}">Download .ics</a>'
        f'<button type="button" class="sheet-action feeds-action" data-ics-copy '
        f'data-ics-url="{_esc(https_url)}" data-i18n="feeds.copy" '
        f'data-i18n-aria="feeds.copy_aria" aria-label="Copy calendar feed URL">'
        f"Copy URL</button>"
        f"</span>"
        f"</li>"
    )


def feeds_cta_html(*, keys: tuple[str, ...]) -> str:
    """Build Subscribe / Download / Copy controls for selected ICS feeds."""
    wanted = set(keys)
    items = "".join(
        _feed_item_html(filename, label_en, i18n_key)
        for key, filename, label_en, i18n_key in FEED_CATALOG
        if key in wanted
    )
    return (
        f'<details class="feeds-drawer" data-feeds-drawer>'
        f'<summary class="feeds-drawer-summary" data-i18n="feeds.drawer">'
        f"Subscribe to Calendar (.ics)</summary>"
        f'<div class="feeds-cta" data-feeds-cta>'
        f'<h2 data-i18n="feeds.title">Calendar feeds (.ics)</h2>'
        f'<p data-i18n="feeds.blurb">Subscribe in Apple Calendar, Google Calendar, or Outlook.</p>'
        f'<ul class="feeds-list">{items}</ul>'
        f'<div class="share-toast" data-share-toast data-i18n="toast.link_copied" '
        f'role="status" aria-live="polite">Link copied</div>'
        f"</div>"
        f"</details>\n"
    )


def sheet_actions_html(*, href: str, download_name: str, include_pdf: bool = False) -> str:
    """Build Download / Print / Share controls for a sheet page."""
    pdf_control = f"\n    {pdf_download_anchor()}" if include_pdf else ""
    return f"""  <div class="sheet-actions">
    <a class="sheet-action" data-sheet-download data-i18n="action.download"
      href="{_esc(href)}" download="{_esc(download_name)}">Download</a>
    <button type="button" class="sheet-action" data-sheet-print
      data-i18n="action.print">Print</button>
    <button type="button" class="sheet-action" data-sheet-share
      data-i18n="action.share">Share</button>{pdf_control}
  </div>
  <div class="share-toast" data-share-toast data-i18n="toast.link_copied"
    role="status" aria-live="polite">Link copied</div>
"""


def absolute_image_url(path: str) -> str:
    """Return an absolute site URL for a public image path."""
    if path.startswith("http://") or path.startswith("https://"):
        return path
    if not path.startswith("/"):
        path = f"/{path}"
    return f"{SITE_ORIGIN}{path}"


def day_alt_text(document: dict) -> str:
    """Build bilingual alt text for the sheet image."""
    iso = document["date"]
    weekday = document.get("weekday_ta") or ""
    month = document.get("month_ta") or ""
    parts = [part for part in (weekday, month, iso) if part]
    label = " ".join(parts) if parts else iso
    return f"நாள்மணி நாட்காட்டி — {label} / NaalMani daily calendar sheet for {iso}"


def day_title(document: dict) -> str:
    """Build a bilingual HTML title for a daily page."""
    iso = document["date"]
    weekday = document.get("weekday_ta") or ""
    tamil = document.get("tamil") or {}
    tamil_month = tamil.get("month") or ""
    tamil_day = tamil.get("day")
    tamil_part = ""
    if tamil_month and tamil_day is not None:
        tamil_part = f" · {tamil_month} {tamil_day}"
    weekday_part = f" · {weekday}" if weekday else ""
    return f"நாள்மணி — {iso}{weekday_part}{tamil_part} · NaalMani"


def day_description(document: dict) -> str:
    """Build a concise bilingual meta description for a daily page."""
    iso = document["date"]
    weekday = document.get("weekday_ta") or ""
    tamil = document.get("tamil") or {}
    tamil_month = tamil.get("month") or ""
    tamil_day = tamil.get("day")
    tithi = clean_tithi((document.get("strip") or {}).get("thithi"))
    nakshatra = extract_nakshatra(document.get("summary") or [])
    labels: list[str] = []
    for icon in document.get("icons") or []:
        label = (icon.get("tamil_label") or "").strip()
        if label and label not in labels:
            labels.append(label)
    parts: list[str] = [f"நாள்மணி · {iso}"]
    if weekday:
        parts.append(weekday)
    if tamil_month and tamil_day is not None:
        parts.append(f"{tamil_month} {tamil_day}")
    if tithi:
        parts.append(f"திதி: {tithi}")
    if nakshatra:
        parts.append(nakshatra)
    if labels:
        parts.append(" · ".join(labels[:4]))
    tamil_side = " · ".join(parts)
    return f"{tamil_side} / NaalMani Tamil daily calendar for {iso}"


def month_title(month_key: str) -> str:
    """Build a bilingual HTML title for a monthly page."""
    month = int(month_key.split("-")[1])
    en = MONTHS_EN[month - 1]
    ta = MONTHS_TA[month - 1]
    return f"நாள்மணி — {ta} {YEAR} · {en} {YEAR} · NaalMani"


def month_festival_labels(documents: list[dict], month_key: str) -> list[str]:
    """Return unique Tamil festival/holiday labels for one Gregorian month."""
    labels: list[str] = []
    for document in documents:
        if not str(document.get("date", "")).startswith(month_key):
            continue
        for icon in document.get("icons") or []:
            icon_id = icon.get("id") or ""
            tier = icon.get("render_tier")
            if icon_id != "govt_holiday_emblem" and tier != "tier_3_festival":
                continue
            label = (icon.get("tamil_label") or "").strip()
            if icon_id == "govt_holiday_emblem":
                label = label or "அரசு விடுமுறை"
            if label and label not in labels:
                labels.append(label)
    return labels


def month_description(month_key: str, documents: list[dict] | None = None) -> str:
    """Build a bilingual meta description for a monthly page."""
    month = int(month_key.split("-")[1])
    en = MONTHS_EN[month - 1]
    ta = MONTHS_TA[month - 1]
    labels = month_festival_labels(documents or [], month_key)
    festival_part = ""
    if labels:
        festival_part = f" · {' · '.join(labels[:6])}"
    return (
        f"நாள்மணி மாதாந்திர தாள் · {ta} {YEAR}{festival_part} / "
        f"NaalMani monthly Tamil calendar for {en} {YEAR}"
    )


def website_json_ld() -> str:
    """Return minified JSON-LD for the root WebSite entity."""
    payload = {
        "@context": "https://schema.org",
        "@type": "WebSite",
        "name": "நாள்மணி · NaalMani",
        "url": f"{SITE_ORIGIN}/",
        "inLanguage": "ta",
        "description": "Tamil daily and monthly calendar sheets for 2027",
    }
    return json.dumps(payload, ensure_ascii=False, separators=(",", ":"))


def shell_head(
    *,
    title: str,
    canonical: str,
    description: str,
    image_url: str,
    image_width: int,
    image_height: int,
    image_alt: str,
    extra_head: str = "",
    json_ld: str | None = None,
) -> str:
    """Shared HTML head for shell pages with Open Graph and Twitter tags."""
    image = absolute_image_url(image_url)
    json_block = ""
    if json_ld:
        json_block = (
            f'<script type="application/ld+json">{json_ld}</script>\n'
        )
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{_esc(title)}</title>
<link rel="canonical" href="{_esc(canonical)}">
<meta name="description" content="{_esc(description)}">
<meta property="og:type" content="{OG_TYPE}">
<meta property="og:site_name" content="{_esc(OG_SITE_NAME)}">
<meta property="og:locale" content="{OG_LOCALE}">
<meta property="og:url" content="{_esc(canonical)}">
<meta property="og:title" content="{_esc(title)}">
<meta property="og:description" content="{_esc(description)}">
<meta property="og:image" content="{_esc(image)}">
<meta property="og:image:type" content="image/webp">
<meta property="og:image:width" content="{image_width}">
<meta property="og:image:height" content="{image_height}">
<meta property="og:image:alt" content="{_esc(image_alt)}">
<meta name="twitter:card" content="{TWITTER_CARD}">
<meta name="twitter:title" content="{_esc(title)}">
<meta name="twitter:description" content="{_esc(description)}">
<meta name="twitter:image" content="{_esc(image)}">
{json_block}<meta name="theme-color" content="{THEME_COLOR}">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="NaalMani">
<link rel="icon" href="/assets/icons/icon-192.png" type="image/png">
<link rel="manifest" href="/manifest.webmanifest">
<link rel="apple-touch-icon" href="/assets/icons/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="{GOOGLE_FONTS_HREF}" rel="stylesheet">
<link rel="stylesheet" href="/assets/site.css">
{extra_head}</head>
"""


def root_html() -> str:
    """Build root ``index.html`` with local-date redirect."""
    header = site_header_html(active="daily", daily_href="/", monthly_href="/monthly/")
    title = "நாள்மணி · NaalMani"
    description = (
        "நாள்மணி 2027 தமிழ் தினசரி நாட்காட்டி / "
        "NaalMani Tamil daily calendar sheets for 2027"
    )
    redirect_script = """<script>
(function () {
  var now = new Date();
  var y = now.getFullYear();
  var m = String(now.getMonth() + 1).padStart(2, "0");
  var d = String(now.getDate()).padStart(2, "0");
  var iso = y + "-" + m + "-" + d;
  var target = iso;
  var fallback = false;
  if (iso < "2027-01-01") {
    target = "2027-01-01";
    fallback = true;
  } else if (iso > "2027-12-31") {
    target = "2027-12-31";
    fallback = true;
  }
  var params = new URLSearchParams(window.location.search);
  var lang = params.get("lang");
  var query = [];
  if (fallback) {
    query.push("fallback=1");
  }
  if (lang === "en" || lang === "ta") {
    query.push("lang=" + lang);
  }
  var url = "/" + target + "/";
  if (query.length) {
    url += "?" + query.join("&");
  }
  window.location.replace(url);
})();
</script>
"""
    head = shell_head(
        title=title,
        canonical=f"{SITE_ORIGIN}/",
        description=description,
        image_url=image_href("2027-01-01"),
        image_width=DAILY_SHEET_SIZE[0],
        image_height=DAILY_SHEET_SIZE[1],
        image_alt="நாள்மணி நாட்காட்டி — 2027-01-01 / NaalMani daily calendar sheet",
        extra_head=redirect_script,
        json_ld=website_json_ld(),
    )
    return f"""{head}
<body>
{skip_link_html()}{header}
<main class="root-card" id="main-content">
  <h1 data-i18n="root.title">NaalMani</h1>
  <p data-i18n="root.subtitle">2027 Tamil calendar</p>
  <noscript>
    <p><a href="/2027-01-01/" data-i18n="root.noscript">2027-01-01 day page</a></p>
  </noscript>
  <p><a href="/2027-01-01/" data-i18n="root.open">Open</a></p>
{feeds_cta_html(keys=("all", "holidays", "festivals", "muhurtham"))}</main>
<script src="/assets/site.js"></script>
</body>
</html>
"""


def not_found_html() -> str:
    """Build ``404.html``."""
    header = site_header_html(active="daily", daily_href="/", monthly_href="/monthly/")
    return f"""{shell_head(
        title="NaalMani — Not found",
        canonical=f"{SITE_ORIGIN}/",
        description="Page not found",
        image_url=image_href("2027-01-01"),
        image_width=DAILY_SHEET_SIZE[0],
        image_height=DAILY_SHEET_SIZE[1],
        image_alt="நாள்மணி நாட்காட்டி — 2027-01-01 / NaalMani daily calendar sheet",
    )}
<body>
{skip_link_html()}{header}
<main class="not-found" id="main-content">
  <h1 data-i18n="notfound.title">Day not found</h1>
  <p data-i18n="notfound.body">This address is not in the 2027 calendar.</p>
  <p><a href="/" data-i18n="notfound.home">Home</a></p>
</main>
<script src="/assets/site.js"></script>
</body>
</html>
"""


def offline_html() -> str:
    """Build ``web/offline/index.html``."""
    header = site_header_html(active="", daily_href="/", monthly_href="/monthly/")
    return f"""{shell_head(
        title="NaalMani — Offline",
        canonical=f"{SITE_ORIGIN}/offline/",
        description="Offline fallback for NaalMani",
        image_url=image_href("2027-01-01"),
        image_width=DAILY_SHEET_SIZE[0],
        image_height=DAILY_SHEET_SIZE[1],
        image_alt="நாள்மணி நாட்காட்டி — 2027-01-01 / NaalMani daily calendar sheet",
    )}
<body>
{skip_link_html()}{header}
{offline_body_html()}<script src="/assets/site.js"></script>
</body>
</html>
"""


def web_headers() -> str:
    """Combine ICS feed and PWA Cloudflare ``_headers`` rules."""
    return headers_file().rstrip("\n") + "\n" + pwa_headers()


def monthly_landing_html() -> str:
    """Build ``web/monthly/index.html`` redirect landing."""
    header = site_header_html(active="monthly", daily_href="/", monthly_href="/monthly/")
    links = "".join(
        f'<li><a href="/monthly/{key}/">{key}</a></li>' for key in month_keys()
    )
    title = "நாள்மணி — மாதாந்திரம் 2027 · NaalMani"
    description = (
        "நாள்மணி 2027 மாதாந்திர தாள்கள் / "
        "NaalMani Tamil monthly calendar index for 2027"
    )
    redirect = """<meta http-equiv="refresh" content="2; url=/monthly/2027-01/">
<script>
(function () {
  var now = new Date();
  var y = now.getFullYear();
  var m = String(now.getMonth() + 1).padStart(2, "0");
  var iso = y + "-" + m + "-" + String(now.getDate()).padStart(2, "0");
  var target = "2027-01";
  if (iso >= "2027-01-01" && iso <= "2027-12-31") {
    target = "2027-" + m;
  }
  window.location.replace("/monthly/" + target + "/");
})();
</script>
"""
    head = shell_head(
        title=title,
        canonical=f"{SITE_ORIGIN}/monthly/",
        description=description,
        image_url=monthly_image_href("2027-01"),
        image_width=MONTHLY_SHEET_SIZE[0],
        image_height=MONTHLY_SHEET_SIZE[1],
        image_alt="நாள்மணி மாதாந்திர தாள் — 2027-01",
        extra_head=redirect,
    )
    return f"""{head}
<body>
{skip_link_html()}{header}
<main class="monthly-landing" id="main-content">
  <h1 data-i18n="monthly.landing_title">Monthly sheets · 2027</h1>
  <p data-i18n="monthly.landing_redirect">Sending you to your month…</p>
{pdf_download_cta_html()}  <noscript>
    <p data-i18n="monthly.landing_noscript">Without JavaScript, pick a month:</p>
  </noscript>
  <ul class="monthly-landing-list">
    {links}
  </ul>
</main>
<script src="/assets/site.js"></script>
</body>
</html>
"""


def directory_page_html(
    *,
    title: str,
    canonical_path: str,
    description: str,
    active: str,
    body: str,
    image_url: str | None = None,
    image_width: int | None = None,
    image_height: int | None = None,
    image_alt: str | None = None,
) -> str:
    """Wrap directory body HTML in the site shell."""
    header = site_header_html(active=active, daily_href="/", monthly_href="/monthly/")
    canonical = f"{SITE_ORIGIN}{canonical_path}"
    og_image = image_url or monthly_image_href("2027-01")
    width = image_width if image_width is not None else MONTHLY_SHEET_SIZE[0]
    height = image_height if image_height is not None else MONTHLY_SHEET_SIZE[1]
    alt = image_alt or "நாள்மணி மாதாந்திர தாள் — 2027-01"
    return f"""{shell_head(
        title=title,
        canonical=canonical,
        description=description,
        image_url=og_image,
        image_width=width,
        image_height=height,
        image_alt=alt,
    )}
<body>
{skip_link_html()}{header}
{body}
<script src="/assets/site.js"></script>
</body>
</html>
"""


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
    documents: list[dict] | None = None,
) -> str:
    """Build a static monthly page that can toggle back to Daily view."""
    year_s, month_s = month_key.split("-")
    first_iso = f"{year_s}-{month_s}-01"
    canonical = f"{SITE_ORIGIN}/monthly/{month_key}/"
    src = _esc(monthly_image_href(month_key))
    alt_text = f"நாள்மணி மாதாந்திர தாள் — {month_key}"
    alt = _esc(alt_text)
    options = "".join(
        f'<option value="{key}"{" selected" if key == month_key else ""}>{key}</option>'
        for key in month_keys()
    )
    header = site_header_html(
        active="monthly",
        daily_href=f"/{first_iso}/",
        monthly_href=f"/monthly/{month_key}/",
    )
    actions = sheet_actions_html(
        href=monthly_image_href(month_key),
        download_name=f"naalmani-{month_key}.webp",
        include_pdf=True,
    )
    head = shell_head(
        title=month_title(month_key),
        canonical=canonical,
        description=month_description(month_key, documents),
        image_url=monthly_image_href(month_key),
        image_width=monthly_width,
        image_height=monthly_height,
        image_alt=alt_text,
    )
    return f"""{head}
<body>
{skip_link_html()}{header}
<div
  class="page"
  id="main-content"
  data-page
  data-view="monthly"
  data-print="landscape"
  data-date="{_esc(first_iso)}"
  data-month="{_esc(month_key)}"
  data-daily-src="{_esc(image_href(first_iso))}"
  data-daily-width="{daily_width}"
  data-daily-height="{daily_height}"
  data-daily-alt="{_esc(f"நாள்மணி நாட்காட்டி — {first_iso}")}"
  data-monthly-width="{monthly_width}"
  data-monthly-height="{monthly_height}"
>
  <div class="view-toggle" role="tablist" data-i18n-aria="view.aria" aria-label="View">
    <a class="view-toggle-btn" data-view-btn="daily" data-i18n="view.daily"
      href="/{_esc(first_iso)}/">Daily</a>
    <button type="button" class="view-toggle-btn is-active" data-view-btn="monthly"
      data-i18n="view.monthly">Monthly</button>
  </div>
  <nav class="nav nav-monthly" data-i18n-aria="aria.month_nav" aria-label="Month navigation">
    <a class="nav-link nav-prev" data-month-prev data-i18n="nav.prev"
      data-i18n-aria="aria.prev_month" aria-label="Previous month" href="#">Prev</a>
    <div class="nav-date">
      <label class="visually-hidden" for="month-picker-{_esc(month_key)}"
        data-i18n="label.month">Month</label>
      <select class="date-picker" id="month-picker-{_esc(month_key)}" data-month-picker>
        {options}
      </select>
    </div>
    <a class="nav-link nav-next" data-month-next data-i18n="nav.next"
      data-i18n-aria="aria.next_month" aria-label="Next month" href="#">Next</a>
  </nav>
{actions}{sheet_lightbox_html()}  <figure class="sheet-frame" data-sheet-zoom-open tabindex="0" role="button"
    data-i18n-aria="zoom.open" aria-label="Zoom">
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
            f'<a class="nav-link nav-prev" data-nav-prev data-i18n="nav.prev" '
            f'data-i18n-aria="aria.prev_day" aria-label="Previous day" '
            f'href="{prev_href}">Prev</a>'
        )
    else:
        prev_html = (
            '<span class="nav-disabled nav-prev" data-i18n="nav.prev" '
            'data-i18n-aria="aria.prev_day" aria-label="Previous day" '
            'aria-disabled="true">Prev</span>'
        )
    if next_href:
        next_html = (
            f'<a class="nav-link nav-next" data-nav-next data-i18n="nav.next" '
            f'data-i18n-aria="aria.next_day" aria-label="Next day" '
            f'href="{next_href}">Next</a>'
        )
    else:
        next_html = (
            '<span class="nav-disabled nav-next" data-i18n="nav.next" '
            'data-i18n-aria="aria.next_day" aria-label="Next day" '
            'aria-disabled="true">Next</span>'
        )

    canonical = f"{SITE_ORIGIN}/{iso}/"
    alt = _esc(day_alt_text(document))
    src = _esc(image_href(iso))
    options = "".join(
        f'<option value="{key}"{" selected" if key == month_key else ""}>{key}</option>'
        for key in month_keys()
    )
    header = site_header_html(
        active="daily",
        daily_href=f"/{iso}/",
        monthly_href=f"/monthly/{month_key}/",
    )
    actions = sheet_actions_html(
        href=image_href(iso),
        download_name=f"naalmani-{iso}.webp",
    )
    head = shell_head(
        title=day_title(document),
        canonical=canonical,
        description=day_description(document),
        image_url=image_href(iso),
        image_width=width,
        image_height=height,
        image_alt=day_alt_text(document),
    )
    return f"""{head}
<body>
{skip_link_html()}{header}
<div
  class="page"
  id="main-content"
  data-page
  data-view="daily"
  data-print="portrait"
  data-date="{_esc(iso)}"
  data-month="{_esc(month_key)}"
  data-daily-src="{src}"
  data-daily-width="{width}"
  data-daily-height="{height}"
  data-daily-alt="{alt}"
  data-monthly-width="{monthly_width}"
  data-monthly-height="{monthly_height}"
>
  <div class="view-toggle" role="tablist" data-i18n-aria="view.aria" aria-label="View">
    <button type="button" class="view-toggle-btn is-active" data-view-btn="daily"
      data-i18n="view.daily">Daily</button>
    <button type="button" class="view-toggle-btn" data-view-btn="monthly"
      data-i18n="view.monthly">Monthly</button>
  </div>
  <nav class="nav nav-daily" data-i18n-aria="aria.day_nav" aria-label="Day navigation">
    {prev_html}
    <div class="nav-date">
      <label class="visually-hidden" for="day-picker" data-i18n="label.date">Date</label>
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
  <nav class="nav nav-monthly" data-i18n-aria="aria.month_nav" aria-label="Month navigation">
    <a class="nav-link nav-prev" data-month-prev data-i18n="nav.prev"
      data-i18n-aria="aria.prev_month" aria-label="Previous month" href="#">Prev</a>
    <div class="nav-date">
      <label class="visually-hidden" for="month-picker" data-i18n="label.month">Month</label>
      <select class="date-picker" id="month-picker" data-month-picker>
        {options}
      </select>
    </div>
    <a class="nav-link nav-next" data-month-next data-i18n="nav.next"
      data-i18n-aria="aria.next_month" aria-label="Next month" href="#">Next</a>
  </nav>
{actions}  <p class="fallback-cue" data-fallback-cue data-i18n="fallback.cue">
    Local date is outside 2027 · Showing the nearest day
  </p>
{sheet_lightbox_html()}  <figure class="sheet-frame" data-sheet-zoom-open tabindex="0" role="button"
    data-i18n-aria="zoom.open" aria-label="Zoom">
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


def search_body_html() -> str:
    """Render the site-wide search page body (English default)."""
    return (
        f'<main class="search-page" id="main-content" data-search-page>'
        f'<h1 data-i18n="search.title">Search · {YEAR}</h1>'
        f'<p class="search-blurb" data-i18n="search.blurb">'
        f"Find holidays, festivals, and Subha Muhurtham dates."
        f"</p>"
        f'<label class="visually-hidden" for="site-search-input" '
        f'data-i18n="search.label">Search</label>'
        f'<input type="search" id="site-search-input" class="search-input" '
        f'data-site-search autocomplete="off" spellcheck="false" '
        f'data-i18n-aria="search.aria" aria-label="Search the 2027 calendar" '
        f'data-i18n-placeholder="search.placeholder" '
        f'placeholder="Search festivals, dates, muhurtham…">'
        f'<p class="search-status" data-search-status data-i18n="search.loading">'
        f"Loading search index…"
        f"</p>"
        f'<p class="search-count" data-search-count hidden role="status" '
        f'aria-live="polite"></p>'
        f'<p class="search-empty" data-search-empty hidden data-i18n="search.empty">'
        f"No matching dates."
        f"</p>"
        f'<div class="search-results" data-search-results></div>'
        f"</main>\n"
    )


def search_html() -> str:
    """Build the dedicated `/search/` page."""
    header = site_header_html(active="search", daily_href="/", monthly_href="/monthly/")
    head = shell_head(
        title=f"நாள்மணி — தேடல் {YEAR} · NaalMani Search",
        canonical=f"{SITE_ORIGIN}/search/",
        description=(
            "நாள்மணி · 2027 விடுமுறைகள், பண்டிகைகள், முகூர்த்தம் தேடல் / "
            "Search 2027 holidays, festivals, and muhurtham dates"
        ),
        image_url=monthly_image_href("2027-01"),
        image_width=MONTHLY_SHEET_SIZE[0],
        image_height=MONTHLY_SHEET_SIZE[1],
        image_alt="நாள்மணி மாதாந்திர தாள் — 2027-01",
    )
    return f"""{head}
<body>
{skip_link_html()}{header}
{search_body_html()}
<script src="/assets/site.js"></script>
</body>
</html>
"""


def sitemap_xml() -> str:
    """Build a deterministic sitemap for every canonical HTML URL."""
    entries: list[tuple[str, str, str]] = [
        (f"{SITE_ORIGIN}/", "weekly", "1.0"),
        (f"{SITE_ORIGIN}/monthly/", "weekly", "0.8"),
        (f"{SITE_ORIGIN}/holidays/", "weekly", "0.8"),
        (f"{SITE_ORIGIN}/muhurtham/", "weekly", "0.8"),
        (f"{SITE_ORIGIN}/search/", "weekly", "0.8"),
    ]
    for month_key in month_keys():
        entries.append((f"{SITE_ORIGIN}/monthly/{month_key}/", "monthly", "0.7"))
    for day in day_dates():
        entries.append((f"{SITE_ORIGIN}/{day.isoformat()}/", "monthly", "0.6"))
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
    ]
    for loc, changefreq, priority in entries:
        lines.extend(
            [
                "  <url>",
                f"    <loc>{_esc(loc)}</loc>",
                f"    <changefreq>{changefreq}</changefreq>",
                f"    <priority>{priority}</priority>",
                "  </url>",
            ]
        )
    lines.append("</urlset>")
    lines.append("")
    return "\n".join(lines)


def robots_txt() -> str:
    """Build deterministic robots.txt pointing at the sitemap."""
    return (
        "User-agent: *\n"
        "Allow: /\n"
        f"Sitemap: {SITE_ORIGIN}/sitemap.xml\n"
    )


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
            for child in destination.iterdir():
                if child.name == "downloads":
                    continue
                if child.is_dir():
                    shutil.rmtree(child)
                else:
                    child.unlink()
        else:
            for child in destination.iterdir():
                if child.name in {"images", "monthly", "downloads"}:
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
    (destination / "downloads").mkdir(parents=True, exist_ok=True)

    tokens = load_tokens()
    width, height = sheet_pixel_size(tokens)
    monthly_width, monthly_height = monthly_pixel_size(tokens)
    (assets / "site.css").write_text(site_css(tokens), encoding="utf-8", newline="\n")
    (assets / "site.js").write_text(site_js(), encoding="utf-8", newline="\n")
    (destination / "index.html").write_text(root_html(), encoding="utf-8", newline="\n")
    (destination / "404.html").write_text(not_found_html(), encoding="utf-8", newline="\n")
    (monthly / "index.html").write_text(
        monthly_landing_html(), encoding="utf-8", newline="\n"
    )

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
                documents=documents,
            ),
            encoding="utf-8",
            newline="\n",
        )

    holidays_dir = destination / "holidays"
    holidays_dir.mkdir(parents=True, exist_ok=True)
    holiday_entries = extract_holiday_entries(documents)
    (holidays_dir / "index.html").write_text(
        directory_page_html(
            title=f"நாள்மணி — விடுமுறைகள் {YEAR} · NaalMani",
            canonical_path="/holidays/",
            description=(
                f"நாள்மணி · 2027 அரசு விடுமுறைகள் மற்றும் பண்டிகைகள் / "
                f"Tamil Nadu holidays and festivals {YEAR}"
            ),
            active="holidays",
            body=holidays_body_html(
                holiday_entries,
                pdf_cta=pdf_download_cta_html(),
                feeds_cta=feeds_cta_html(keys=("all", "holidays", "festivals")),
            ),
            image_url=monthly_image_href("2027-01"),
            image_width=monthly_width,
            image_height=monthly_height,
            image_alt="நாள்மணி மாதாந்திர தாள் — 2027-01",
        ),
        encoding="utf-8",
        newline="\n",
    )

    muhurtham_dir = destination / "muhurtham"
    muhurtham_dir.mkdir(parents=True, exist_ok=True)
    muhurtham_entries = extract_muhurtham_entries(documents)
    (muhurtham_dir / "index.html").write_text(
        directory_page_html(
            title=f"நாள்மணி — முகூர்த்தம் {YEAR} · NaalMani",
            canonical_path="/muhurtham/",
            description=(
                f"நாள்மணி · 2027 சுபமுகூர்த்தம் மற்றும் விரத நாட்கள் / "
                f"Subha muhurtham and viratham dates {YEAR}"
            ),
            active="muhurtham",
            body=muhurtham_body_html(
                muhurtham_entries,
                pdf_cta=pdf_download_cta_html(),
                feeds_cta=feeds_cta_html(keys=("all", "muhurtham")),
            ),
            image_url=monthly_image_href("2027-01"),
            image_width=monthly_width,
            image_height=monthly_height,
            image_alt="நாள்மணி மாதாந்திர தாள் — 2027-01",
        ),
        encoding="utf-8",
        newline="\n",
    )

    write_feeds(destination, documents)
    write_search_index(destination, documents)
    write_pwa_assets(destination)
    offline_dir = destination / "offline"
    offline_dir.mkdir(parents=True, exist_ok=True)
    (offline_dir / "index.html").write_text(
        offline_html(), encoding="utf-8", newline="\n"
    )
    search_dir = destination / "search"
    search_dir.mkdir(parents=True, exist_ok=True)
    (search_dir / "index.html").write_text(
        search_html(), encoding="utf-8", newline="\n"
    )
    (destination / "_headers").write_text(web_headers(), encoding="utf-8", newline="\n")
    (destination / "sitemap.xml").write_text(sitemap_xml(), encoding="utf-8", newline="\n")
    (destination / "robots.txt").write_text(robots_txt(), encoding="utf-8", newline="\n")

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
