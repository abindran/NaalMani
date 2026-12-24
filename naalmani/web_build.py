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
from naalmani.site_i18n import site_i18n_catalog
from naalmani.trust import (
    about_body_html,
    ads_txt_body,
    ads_txt_headers,
    adsense_head_html,
    adsense_pub_id,
    contact_body_html,
    day_details_html,
    privacy_body_html,
    site_footer_html,
)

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


.site-footer {{
  margin: var(--space-webGap) 0 0;
  padding: var(--space-webFooterPadY) var(--space-webFooterPadX);
  border-top: var(--space-webHair) solid var(--color-hairline);
  background: var(--color-paper);
}}

.site-footer-nav {{
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: var(--space-webFooterGap);
  max-width: var(--space-webMax);
  margin: 0 auto;
}}

.site-footer-link {{
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-height: var(--space-webFooterLinkMin);
  padding: var(--space-webHeaderLinkPadY) var(--space-webHeaderLinkPadX);
  border-radius: var(--radius-webSm);
  color: var(--color-primary);
  text-decoration: none;
  white-space: nowrap;
}}

.site-footer-link:focus,
.site-footer-link:hover {{
  color: var(--color-templeGreen);
}}

.day-details {{
  margin: var(--space-webDetailsGap) 0 0;
  padding: var(--space-webDetailsPadY) var(--space-webDetailsPadX);
  border: var(--space-webLine) solid var(--color-primary);
  border-radius: var(--radius-web);
  background: var(--color-paper);
}}

.day-details h2,
.day-details-subhead {{
  margin: 0 0 var(--space-webGapSm);
  color: var(--color-primary);
  font-size: var(--size-webTitle);
}}

.day-details-lede,
.day-details-summary,
.day-details-quote {{
  margin: 0 0 var(--space-webDetailsGap);
  color: var(--color-primary);
  font-size: var(--size-webBody);
  line-height: var(--space-webLineBody);
}}

.day-details-list {{
  display: grid;
  gap: var(--space-webGapSm);
  margin: 0 0 var(--space-webDetailsGap);
}}

.day-details-row {{
  display: grid;
  grid-template-columns: minmax(8rem, 12rem) 1fr;
  gap: var(--space-webGapSm);
}}

.day-details-row dt {{
  margin: 0;
  color: var(--color-vermilionDeep);
  font-size: var(--size-webLabel);
}}

.day-details-row dd {{
  margin: 0;
  color: var(--color-primary);
  font-size: var(--size-webBody);
  overflow-wrap: anywhere;
}}

.trust-page {{
  max-width: var(--space-webMax);
  margin: 0 auto;
  padding: var(--space-webPad);
}}

.trust-page h1 {{
  margin: 0 0 var(--space-webGap);
  padding-bottom: var(--space-webGapSm);
  border-bottom: var(--space-webLine) solid var(--color-vermilion);
  color: var(--color-primary);
  font-size: var(--size-webDirTitle);
}}

.trust-page h2 {{
  margin: var(--space-webDirGap) 0 var(--space-webGapSm);
  color: var(--color-primary);
  font-size: var(--size-webTitle);
}}

.trust-page p,
.trust-meta {{
  margin: 0 0 var(--space-webGap);
  color: var(--color-primary);
  font-size: var(--size-webBody);
  line-height: var(--space-webLineBody);
}}

.trust-links {{
  margin: 0 0 var(--space-webDirGap);
  padding-left: var(--space-webPad);
}}

.trust-links a {{
  color: var(--color-templeGreen);
}}

.page-intro,
.dir-intro,
.search-intro,
.monthly-intro {{
  margin: 0 0 var(--space-webGap);
  color: var(--color-mutedInk);
  font-size: var(--size-webBody);
  line-height: var(--space-webLineBody);
}}

@media (max-width: {compact}) {{
  .day-details-row {{
    grid-template-columns: 1fr;
  }}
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
  .offline-page,
  .site-footer,
  .day-details,
  .trust-page,
  .page-intro,
  .dir-intro,
  .search-intro,
  .monthly-intro {{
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
    catalog = site_i18n_catalog()
    en_lines = json.dumps(catalog["en"], ensure_ascii=False, indent=2).splitlines()
    ta_lines = json.dumps(catalog["ta"], ensure_ascii=False, indent=2).splitlines()
    en_body = "\n".join("      " + line.strip() for line in en_lines[1:-1])
    ta_body = "\n".join("      " + line.strip() for line in ta_lines[1:-1])
    i18n_block = (
        "{\n    en: {\n"
        + en_body
        + "\n    },\n    ta: {\n"
        + ta_body
        + "\n    }\n  }"
    )
    return (
        "(function () {\n  var I18N = "
        + i18n_block
        + ";\n\n"
        + '  var LANG_KEY = "naalmani.lang";\n  var params = new URLSearchParams(window.location.search);\n\n  function normalizeLang(value) {\n    return value === "ta" || value === "en" ? value : null;\n  }\n\n  function resolveLang() {\n    var fromQuery = normalizeLang(params.get("lang"));\n    if (fromQuery) return fromQuery;\n    try {\n      var stored = normalizeLang(window.localStorage.getItem(LANG_KEY));\n      if (stored) return stored;\n    } catch (err) {}\n    return "en";\n  }\n\n  function persistLang(lang) {\n    try {\n      window.localStorage.setItem(LANG_KEY, lang);\n    } catch (err) {}\n  }\n\n  function applyLang(lang, persist) {\n    var next = normalizeLang(lang) || "en";\n    var dict = I18N[next] || I18N.en;\n    document.documentElement.lang = next;\n    document.querySelectorAll("[data-i18n]").forEach(function (el) {\n      var key = el.getAttribute("data-i18n");\n      if (key && Object.prototype.hasOwnProperty.call(dict, key)) {\n        el.textContent = dict[key];\n      }\n    });\n    document.querySelectorAll("[data-i18n-aria]").forEach(function (el) {\n      var key = el.getAttribute("data-i18n-aria");\n      if (key && Object.prototype.hasOwnProperty.call(dict, key)) {\n        el.setAttribute("aria-label", dict[key]);\n      }\n    });\n    document.querySelectorAll("[data-i18n-title]").forEach(function (el) {\n      var key = el.getAttribute("data-i18n-title");\n      if (key && Object.prototype.hasOwnProperty.call(dict, key)) {\n        el.setAttribute("title", dict[key]);\n      }\n    });\n    document.querySelectorAll("[data-i18n-placeholder]").forEach(function (el) {\n      var key = el.getAttribute("data-i18n-placeholder");\n      if (key && Object.prototype.hasOwnProperty.call(dict, key)) {\n        el.setAttribute("placeholder", dict[key]);\n      }\n    });\n    document.querySelectorAll("[data-lang]").forEach(function (btn) {\n      var pressed = btn.getAttribute("data-lang") === next;\n      btn.setAttribute("aria-pressed", pressed ? "true" : "false");\n    });\n    if (persist) {\n      persistLang(next);\n    }\n    return next;\n  }\n\n  var queryLang = normalizeLang(params.get("lang"));\n  applyLang(resolveLang(), !queryLang);\n\n  document.querySelectorAll("[data-lang]").forEach(function (btn) {\n    btn.addEventListener("click", function () {\n      applyLang(btn.getAttribute("data-lang"), true);\n    });\n  });\n\n  var page = document.querySelector("[data-page]");\n  var cue = document.querySelector("[data-fallback-cue]");\n  if (cue && params.get("fallback") === "1") {\n    cue.classList.add("is-visible");\n  }\n\n  var MONTHS = [\n    "2027-01","2027-02","2027-03","2027-04","2027-05","2027-06",\n    "2027-07","2027-08","2027-09","2027-10","2027-11","2027-12"\n  ];\n\n  function monthFromDate(iso) {\n    return iso && iso.length >= 7 ? iso.slice(0, 7) : "2027-01";\n  }\n\n  function setDailyImage() {\n    if (!page) return;\n    var img = page.querySelector("[data-sheet-image]");\n    if (!img) return;\n    img.setAttribute("src", page.getAttribute("data-daily-src") || "");\n    img.setAttribute("width", page.getAttribute("data-daily-width") || "");\n    img.setAttribute("height", page.getAttribute("data-daily-height") || "");\n    img.setAttribute("alt", page.getAttribute("data-daily-alt") || "");\n    var iso = page.getAttribute("data-date") || "";\n    var download = document.querySelector("[data-sheet-download]");\n    if (download && iso) {\n      download.setAttribute("href", "/images/" + iso + ".webp");\n      download.setAttribute("download", "naalmani-" + iso + ".webp");\n    }\n    page.setAttribute("data-print", "portrait");\n  }\n\n  function setMonthlyImage(month) {\n    if (!page) return;\n    var img = page.querySelector("[data-sheet-image]");\n    if (!img) return;\n    img.setAttribute("src", "/monthly/" + month + ".webp");\n    img.setAttribute("width", page.getAttribute("data-monthly-width") || "");\n    img.setAttribute("height", page.getAttribute("data-monthly-height") || "");\n    img.setAttribute("alt", "நாள்மணி மாதாந்திர தாள் — " + month);\n  }\n\n  function syncMonthControls(month) {\n    var picker = document.querySelector("[data-month-picker]");\n    if (picker) picker.value = month;\n    var idx = MONTHS.indexOf(month);\n    var prev = document.querySelector("[data-month-prev]");\n    var next = document.querySelector("[data-month-next]");\n    if (prev) {\n      if (idx > 0) {\n        prev.setAttribute("href", "#monthly/" + MONTHS[idx - 1]);\n        prev.removeAttribute("aria-disabled");\n        prev.classList.remove("nav-disabled");\n        prev.classList.add("nav-link");\n      } else {\n        prev.removeAttribute("href");\n        prev.setAttribute("aria-disabled", "true");\n        prev.classList.add("nav-disabled");\n        prev.classList.remove("nav-link");\n      }\n    }\n    if (next) {\n      if (idx >= 0 && idx < MONTHS.length - 1) {\n        next.setAttribute("href", "#monthly/" + MONTHS[idx + 1]);\n        next.removeAttribute("aria-disabled");\n        next.classList.remove("nav-disabled");\n        next.classList.add("nav-link");\n      } else {\n        next.removeAttribute("href");\n        next.setAttribute("aria-disabled", "true");\n        next.classList.add("nav-disabled");\n        next.classList.remove("nav-link");\n      }\n    }\n    var download = document.querySelector("[data-sheet-download]");\n    if (download) {\n      download.setAttribute("href", "/monthly/" + month + ".webp");\n      download.setAttribute("download", "naalmani-" + month + ".webp");\n    }\n    if (page) page.setAttribute("data-print", "landscape");\n  }\n\n  function setView(view, month) {\n    if (!page) return;\n    var nextView = view === "monthly" ? "monthly" : "daily";\n    var nextMonth = month || page.getAttribute("data-month") || monthFromDate(page.getAttribute("data-date"));\n    if (MONTHS.indexOf(nextMonth) < 0) nextMonth = "2027-01";\n    page.setAttribute("data-view", nextView);\n    page.setAttribute("data-month", nextMonth);\n    var dailyBtn = document.querySelector(\'[data-view-btn="daily"]\');\n    var monthlyBtn = document.querySelector(\'[data-view-btn="monthly"]\');\n    if (dailyBtn) dailyBtn.classList.toggle("is-active", nextView === "daily");\n    if (monthlyBtn) monthlyBtn.classList.toggle("is-active", nextView === "monthly");\n    if (nextView === "monthly") {\n      setMonthlyImage(nextMonth);\n      syncMonthControls(nextMonth);\n    } else {\n      setDailyImage();\n    }\n  }\n\n  function applyLocation() {\n    var hash = window.location.hash || "";\n    var match = hash.match(/^#monthly\\\\/(2027-(?:0[1-9]|1[0-2]))$/);\n    if (match) {\n      setView("monthly", match[1]);\n      return;\n    }\n    if (params.get("view") === "monthly") {\n      var qMonth = params.get("month") || monthFromDate(page && page.getAttribute("data-date"));\n      setView("monthly", qMonth);\n      return;\n    }\n    var initialView = page ? page.getAttribute("data-view") : "";\n    if (initialView === "monthly") {\n      setView("monthly", page.getAttribute("data-month"));\n      return;\n    }\n    setView("daily");\n  }\n\n  document.querySelectorAll("[data-view-btn]").forEach(function (btn) {\n    btn.addEventListener("click", function (event) {\n      event.preventDefault();\n      var view = btn.getAttribute("data-view-btn");\n      if (view === "monthly") {\n        var month = page.getAttribute("data-month") || monthFromDate(page.getAttribute("data-date"));\n        history.replaceState(null, "", "#monthly/" + month);\n        setView("monthly", month);\n      } else {\n        history.replaceState(null, "", window.location.pathname + window.location.search);\n        setView("daily");\n      }\n    });\n  });\n\n  var picker = document.querySelector("[data-date-picker]");\n  if (picker) {\n    picker.addEventListener("change", function () {\n      var value = picker.value;\n      if (!value) return;\n      if (value < picker.min || value > picker.max) return;\n      window.location.href = "/" + value + "/";\n    });\n  }\n\n  var monthPicker = document.querySelector("[data-month-picker]");\n  if (monthPicker) {\n    monthPicker.addEventListener("change", function () {\n      var value = monthPicker.value;\n      if (MONTHS.indexOf(value) < 0) return;\n      history.replaceState(null, "", "#monthly/" + value);\n      setView("monthly", value);\n    });\n  }\n\n  document.querySelectorAll("[data-month-prev], [data-month-next]").forEach(function (link) {\n    link.addEventListener("click", function (event) {\n      var href = link.getAttribute("href") || "";\n      var match = href.match(/^#monthly\\\\/(2027-(?:0[1-9]|1[0-2]))$/);\n      if (!match) return;\n      event.preventDefault();\n      history.replaceState(null, "", href);\n      setView("monthly", match[1]);\n    });\n  });\n\n  var printBtn = document.querySelector("[data-sheet-print]");\n  if (printBtn) {\n    printBtn.addEventListener("click", function (event) {\n      event.preventDefault();\n      window.print();\n    });\n  }\n\n  function showShareToast() {\n    var toast = document.querySelector("[data-share-toast]");\n    if (!toast) return;\n    toast.classList.add("is-visible");\n    window.setTimeout(function () {\n      toast.classList.remove("is-visible");\n    }, 1800);\n  }\n\n  function copyText(url) {\n    if (navigator.clipboard && navigator.clipboard.writeText) {\n      return navigator.clipboard.writeText(url).then(showShareToast);\n    }\n    return new Promise(function (resolve, reject) {\n      var input = document.createElement("input");\n      input.value = url;\n      document.body.appendChild(input);\n      input.select();\n      try {\n        document.execCommand("copy");\n        showShareToast();\n        resolve();\n      } catch (err) {\n        reject(err);\n      } finally {\n        document.body.removeChild(input);\n      }\n    });\n  }\n\n  function copyPageLink() {\n    return copyText(window.location.href);\n  }\n\n  var shareBtn = document.querySelector("[data-sheet-share]");\n  if (shareBtn) {\n    shareBtn.addEventListener("click", function (event) {\n      event.preventDefault();\n      var title = document.title || "நாள்மணி";\n      var url = window.location.href;\n      if (navigator.share) {\n        navigator.share({ title: title, url: url }).catch(function () {\n          copyPageLink();\n        });\n      } else {\n        copyPageLink();\n      }\n    });\n  }\n\n  document.querySelectorAll("[data-ics-copy]").forEach(function (btn) {\n    btn.addEventListener("click", function (event) {\n      event.preventDefault();\n      var feedUrl = btn.getAttribute("data-ics-url") || "";\n      if (feedUrl) {\n        copyText(feedUrl);\n      }\n    });\n  });\n\n  function normalizeSearchQuery(value) {\n    return (value || "").trim();\n  }\n\n  function haystackMatches(haystack, query) {\n    if (!query) return true;\n    if (haystack.indexOf(query) !== -1) return true;\n    return haystack.toLowerCase().indexOf(query.toLowerCase()) !== -1;\n  }\n\n  function entryMatchesQuery(entry, query) {\n    if (!query) return true;\n    var haystack = entry.getAttribute("data-search") || "";\n    return haystackMatches(haystack, query);\n  }\n\n  function applyDirectoryFilters() {\n    var dirPage = document.querySelector("[data-dir]");\n    if (!dirPage) return;\n    var active = document.querySelector("[data-dir-filter].is-active");\n    var kind = (active && active.getAttribute("data-dir-filter")) || "all";\n    var input = document.querySelector("[data-dir-search]");\n    var query = normalizeSearchQuery(input && input.value);\n    var visible = 0;\n    document.querySelectorAll(".dir-entry").forEach(function (entry) {\n      var entryKind = entry.getAttribute("data-kind") || "";\n      var kindOk = kind === "all" || entryKind === kind;\n      var queryOk = entryMatchesQuery(entry, query);\n      var show = kindOk && queryOk;\n      entry.classList.toggle("is-hidden", !show);\n      if (show) visible += 1;\n    });\n    document.querySelectorAll(".dir-month-block").forEach(function (block) {\n      var any = false;\n      block.querySelectorAll(".dir-entry").forEach(function (entry) {\n        if (!entry.classList.contains("is-hidden")) any = true;\n      });\n      block.classList.toggle("is-hidden", !any);\n    });\n    var empty = document.querySelector("[data-dir-search-empty]");\n    if (empty) {\n      empty.hidden = visible !== 0;\n    }\n  }\n\n  document.querySelectorAll("[data-dir-filter]").forEach(function (btn) {\n    btn.addEventListener("click", function () {\n      document.querySelectorAll("[data-dir-filter]").forEach(function (other) {\n        other.classList.toggle("is-active", other === btn);\n      });\n      applyDirectoryFilters();\n    });\n  });\n\n  var dirSearch = document.querySelector("[data-dir-search]");\n  if (dirSearch) {\n    dirSearch.addEventListener("input", applyDirectoryFilters);\n  }\n\n  function categoryLabel(category, dict) {\n    var key = "search.category." + category;\n    if (dict && Object.prototype.hasOwnProperty.call(dict, key)) {\n      return dict[key];\n    }\n    return category;\n  }\n\n  function formatSearchDate(entry, lang, dict) {\n    var iso = entry.iso || "";\n    if (lang === "ta" && /^\\\\d{4}-\\\\d{2}-\\\\d{2}$/.test(iso)) {\n      var parts = iso.split("-");\n      var monthKey = "month." + parts[1];\n      var monthLabel = (dict[monthKey] || "").replace(/\\\\s*2027\\\\s*$/, "").trim();\n      if (monthLabel) {\n        return String(Number(parts[2])) + " " + monthLabel + " " + parts[0];\n      }\n    }\n    return entry.date_en || iso || "";\n  }\n\n  function renderSearchResults(entries, query, mount, emptyEl, countEl, dict) {\n    if (!mount) return;\n    mount.innerHTML = "";\n    var needle = normalizeSearchQuery(query);\n    var matches = [];\n    var lang = document.documentElement.lang || "en";\n    entries.forEach(function (entry) {\n      var haystack = (entry.keywords || []).join(" ");\n      var ok = !needle ||\n        haystackMatches(haystack, needle) ||\n        haystackMatches(entry.title_ta || "", needle) ||\n        haystackMatches(entry.date_en || "", needle) ||\n        haystackMatches(entry.iso || "", needle);\n      if (ok) matches.push(entry);\n    });\n    if (emptyEl) emptyEl.hidden = matches.length !== 0;\n    if (countEl) {\n      var template = (dict && dict["search.results"]) || "{n} results";\n      countEl.hidden = false;\n      countEl.textContent = template.replace("{n}", String(matches.length));\n    }\n    matches.forEach(function (entry) {\n      var card = document.createElement("a");\n      card.className = "search-result";\n      var href = entry.href || "";\n      if (!/^\\\\/\\\\d{4}-\\\\d{2}-\\\\d{2}\\\\/$/.test(href)) {\n        href = entry.iso && /^\\\\d{4}-\\\\d{2}-\\\\d{2}$/.test(entry.iso)\n          ? ("/" + entry.iso + "/")\n          : "/";\n      }\n      card.href = href;\n      var title = document.createElement("span");\n      title.className = "search-result-title";\n      title.textContent = entry.title_ta || "";\n      var meta = document.createElement("span");\n      meta.className = "search-result-meta";\n      meta.textContent = formatSearchDate(entry, lang, dict) +\n        " · " + categoryLabel(entry.category || "", dict);\n      card.appendChild(title);\n      card.appendChild(meta);\n      if (entry.details) {\n        var details = document.createElement("span");\n        details.className = "search-result-details";\n        details.textContent = entry.details;\n        card.appendChild(details);\n      }\n      mount.appendChild(card);\n    });\n  }\n\n  var searchPage = document.querySelector("[data-search-page]");\n  if (searchPage) {\n    var searchInput = searchPage.querySelector("[data-site-search]");\n    var searchResults = searchPage.querySelector("[data-search-results]");\n    var searchEmpty = searchPage.querySelector("[data-search-empty]");\n    var searchStatus = searchPage.querySelector("[data-search-status]");\n    var searchCount = searchPage.querySelector("[data-search-count]");\n    var searchIndex = null;\n    function currentDict() {\n      var lang = document.documentElement.lang || "en";\n      return I18N[lang] || I18N.en;\n    }\n    function runSiteSearch() {\n      if (!searchIndex) return;\n      renderSearchResults(\n        searchIndex,\n        searchInput ? searchInput.value : "",\n        searchResults,\n        searchEmpty,\n        searchCount,\n        currentDict()\n      );\n    }\n    ' + 'fetch(' + json.dumps(SEARCH_INDEX_HREF) + ')' + '\n      .then(function (response) { return response.json(); })\n      .then(function (data) {\n        searchIndex = Array.isArray(data) ? data : [];\n        if (searchStatus) searchStatus.hidden = true;\n        runSiteSearch();\n      })\n      .catch(function () {\n        searchIndex = [];\n        if (searchStatus) searchStatus.hidden = true;\n        runSiteSearch();\n      });\n    if (searchInput) {\n      searchInput.addEventListener("input", runSiteSearch);\n    }\n    document.querySelectorAll("[data-lang]").forEach(function (btn) {\n      btn.addEventListener("click", function () {\n        window.setTimeout(runSiteSearch, 0);\n      });\n    });\n  }\n\n  document.querySelectorAll("[data-feeds-drawer]").forEach(function (drawer) {\n    if (window.matchMedia("(min-width: 48rem)").matches) {\n      drawer.setAttribute("open", "");\n    }\n  });\n\n  var lightbox = document.querySelector("[data-sheet-lightbox]");\n  var lightboxImage = lightbox && lightbox.querySelector("[data-sheet-lightbox-image]");\n  var lightboxScroller = lightbox && lightbox.querySelector("[data-sheet-lightbox-scroller]");\n  var lightboxTrigger = null;\n  var lightboxZoom = 1;\n\n  function setLightboxZoom(level) {\n    lightboxZoom = level;\n    if (lightboxImage) {\n      lightboxImage.style.width = (level * 100) + "%";\n    }\n    document.querySelectorAll("[data-zoom-level]").forEach(function (btn) {\n      var value = Number(btn.getAttribute("data-zoom-level"));\n      btn.classList.toggle("is-active", value === level);\n    });\n  }\n\n  function lightboxFocusables() {\n    if (!lightbox) return [];\n    return Array.prototype.slice.call(\n      lightbox.querySelectorAll(\n        "button:not([disabled]), [href], input, select, textarea, [tabindex]:not([tabindex=\'-1\'])"\n      )\n    ).filter(function (el) {\n      return !el.hasAttribute("hidden") && el.offsetParent !== null;\n    });\n  }\n\n  function openLightbox() {\n    if (!lightbox || !page) return;\n    var source = page.querySelector("[data-sheet-image]");\n    if (!source || !lightboxImage) return;\n    lightboxTrigger = document.activeElement;\n    lightboxImage.setAttribute("src", source.getAttribute("src") || "");\n    lightboxImage.setAttribute("alt", source.getAttribute("alt") || "");\n    lightbox.classList.add("is-open");\n    lightbox.removeAttribute("hidden");\n    document.body.style.overflow = "hidden";\n    setLightboxZoom(1);\n    if (lightboxScroller) {\n      lightboxScroller.scrollLeft = 0;\n      lightboxScroller.scrollTop = 0;\n    }\n    var closeBtn = lightbox.querySelector("[data-sheet-lightbox-close]");\n    if (closeBtn) closeBtn.focus();\n  }\n\n  function closeLightbox() {\n    if (!lightbox || !lightbox.classList.contains("is-open")) return;\n    lightbox.classList.remove("is-open");\n    lightbox.setAttribute("hidden", "");\n    document.body.style.overflow = "";\n    if (lightboxTrigger && typeof lightboxTrigger.focus === "function") {\n      lightboxTrigger.focus();\n    }\n    lightboxTrigger = null;\n  }\n\n  if (lightbox) {\n    document.querySelectorAll("[data-sheet-zoom], [data-sheet-zoom-open]").forEach(function (el) {\n      el.addEventListener("click", function (event) {\n        event.preventDefault();\n        openLightbox();\n      });\n      el.addEventListener("keydown", function (event) {\n        if (event.key === "Enter" || event.key === " ") {\n          event.preventDefault();\n          openLightbox();\n        }\n      });\n    });\n    var closeControl = lightbox.querySelector("[data-sheet-lightbox-close]");\n    if (closeControl) {\n      closeControl.addEventListener("click", closeLightbox);\n    }\n    var backdrop = lightbox.querySelector("[data-sheet-lightbox-backdrop]");\n    if (backdrop) {\n      backdrop.addEventListener("click", closeLightbox);\n    }\n    document.querySelectorAll("[data-zoom-level]").forEach(function (btn) {\n      btn.addEventListener("click", function () {\n        setLightboxZoom(Number(btn.getAttribute("data-zoom-level")) || 1);\n      });\n    });\n    lightbox.addEventListener("keydown", function (event) {\n      if (event.key !== "Tab" || !lightbox.classList.contains("is-open")) return;\n      var nodes = lightboxFocusables();\n      if (!nodes.length) return;\n      var first = nodes[0];\n      var last = nodes[nodes.length - 1];\n      if (event.shiftKey && document.activeElement === first) {\n        event.preventDefault();\n        last.focus();\n      } else if (!event.shiftKey && document.activeElement === last) {\n        event.preventDefault();\n        first.focus();\n      }\n    });\n  }\n\n  function navTo(selector) {\n    var link = document.querySelector(selector);\n    if (link && link.getAttribute("href")) {\n      window.location.href = link.getAttribute("href");\n    }\n  }\n\n  function focusInField() {\n    var tag = (document.activeElement && document.activeElement.tagName) || "";\n    return tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT";\n  }\n\n  document.addEventListener("keydown", function (event) {\n    if (event.key === "Escape") {\n      closeLightbox();\n      return;\n    }\n    if (focusInField() || !page || (lightbox && lightbox.classList.contains("is-open"))) return;\n    var view = page.getAttribute("data-view");\n    if (event.key === "ArrowLeft") {\n      if (view === "monthly") navTo("[data-month-prev]");\n      else navTo("[data-nav-prev]");\n    }\n    if (event.key === "ArrowRight") {\n      if (view === "monthly") navTo("[data-month-next]");\n      else navTo("[data-nav-next]");\n    }\n  });\n\n  var touchStartX = null;\n  var touchStartY = null;\n  document.addEventListener(\n    "touchstart",\n    function (event) {\n      if (focusInField() || !event.changedTouches || !event.changedTouches.length) {\n        touchStartX = null;\n        touchStartY = null;\n        return;\n      }\n      touchStartX = event.changedTouches[0].clientX;\n      touchStartY = event.changedTouches[0].clientY;\n    },\n    { passive: true }\n  );\n  document.addEventListener(\n    "touchend",\n    function (event) {\n      if (touchStartX === null || touchStartY === null || focusInField() || !page) return;\n      if (!event.changedTouches || !event.changedTouches.length) return;\n      var dx = event.changedTouches[0].clientX - touchStartX;\n      var dy = event.changedTouches[0].clientY - touchStartY;\n      touchStartX = null;\n      touchStartY = null;\n      if (Math.abs(dx) < 56 || Math.abs(dx) < Math.abs(dy) * 1.5) return;\n      var view = page.getAttribute("data-view");\n      if (dx > 0) {\n        if (view === "monthly") navTo("[data-month-prev]");\n        else navTo("[data-nav-prev]");\n      } else {\n        if (view === "monthly") navTo("[data-month-next]");\n        else navTo("[data-nav-next]");\n      }\n    },\n    { passive: true }\n  );\n\n  window.addEventListener("hashchange", applyLocation);\n  applyLocation();\n\n  var deferredInstall = null;\n  var installBtn = document.querySelector("[data-install-app]");\n  window.addEventListener("beforeinstallprompt", function (event) {\n    event.preventDefault();\n    deferredInstall = event;\n    if (installBtn) {\n      installBtn.classList.add("is-visible");\n    }\n  });\n  if (installBtn) {\n    installBtn.addEventListener("click", function () {\n      if (!deferredInstall) return;\n      var promptEvent = deferredInstall;\n      deferredInstall = null;\n      installBtn.classList.remove("is-visible");\n      promptEvent.prompt();\n    });\n  }\n  window.addEventListener("appinstalled", function () {\n    deferredInstall = null;\n    if (installBtn) {\n      installBtn.classList.remove("is-visible");\n    }\n  });\n\n  if ("serviceWorker" in navigator) {\n    window.addEventListener("load", function () {\n      navigator.serviceWorker.register("/sw.js").catch(function () {});\n    });\n  }\n})();\n'
    )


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
    pub_id = adsense_pub_id()
    adsense_block = adsense_head_html(pub_id) if pub_id else ""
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
{json_block}{adsense_block}<meta name="theme-color" content="{THEME_COLOR}">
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
{site_footer_html()}<script src="/assets/site.js"></script>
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
{site_footer_html()}<script src="/assets/site.js"></script>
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
{offline_body_html()}{site_footer_html()}<script src="/assets/site.js"></script>
</body>
</html>
"""


def web_headers() -> str:
    """Combine ICS feed, PWA, and ads.txt Cloudflare ``_headers`` rules."""
    return (
        headers_file().rstrip("\n")
        + "\n"
        + pwa_headers().rstrip("\n")
        + "\n"
        + ads_txt_headers()
    )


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
  <p class="monthly-intro" data-i18n="monthly.intro">Browse the twelve 2027 monthly wall sheets. Pick a month to open the printable Sivakasi-style grid, download the WebP, or fetch the full-year PDF.</p>
  <p data-i18n="monthly.landing_redirect">Sending you to your month…</p>
{pdf_download_cta_html()}  <noscript>
    <p data-i18n="monthly.landing_noscript">Without JavaScript, pick a month:</p>
  </noscript>
  <ul class="monthly-landing-list">
    {links}
  </ul>
</main>
{site_footer_html()}<script src="/assets/site.js"></script>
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
{site_footer_html()}<script src="/assets/site.js"></script>
</body>
</html>
"""


def trust_page_html(
    *,
    title: str,
    canonical_path: str,
    description: str,
    body: str,
) -> str:
    """Wrap a trust-page body in the shared site shell."""
    header = site_header_html(active="", daily_href="/", monthly_href="/monthly/")
    return f"""{shell_head(
        title=title,
        canonical=f"{SITE_ORIGIN}{canonical_path}",
        description=description,
        image_url=monthly_image_href("2027-01"),
        image_width=MONTHLY_SHEET_SIZE[0],
        image_height=MONTHLY_SHEET_SIZE[1],
        image_alt="நாள்மணி மாதாந்திர தாள் — 2027-01",
    )}
<body>
{skip_link_html()}{header}
{body}
{site_footer_html()}<script src="/assets/site.js"></script>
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
  <p class="monthly-intro" data-i18n="monthly.month_intro">This monthly sheet shows the Sun–Sat grid for the selected month with festival marks and a footer digest. Use Previous / Next or the month picker to move around 2027.</p>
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
{site_footer_html()}<script src="/assets/site.js"></script>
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
{day_details_html(document)}</div>
{site_footer_html()}<script src="/assets/site.js"></script>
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
        f'<p class="search-intro" data-i18n="search.intro">'
        f"Search across 2027 holidays, festivals, and Subha Muhurtham dates. "
        f"Type a Tamil name, English keyword, or date fragment to jump straight "
        f"to a day sheet."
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
{site_footer_html()}<script src="/assets/site.js"></script>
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
        (f"{SITE_ORIGIN}/about/", "weekly", "0.8"),
        (f"{SITE_ORIGIN}/privacy/", "weekly", "0.8"),
        (f"{SITE_ORIGIN}/contact/", "weekly", "0.8"),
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

    about_dir = destination / "about"
    about_dir.mkdir(parents=True, exist_ok=True)
    (about_dir / "index.html").write_text(
        trust_page_html(
            title="நாள்மணி — எங்களைப் பற்றி · About NaalMani",
            canonical_path="/about/",
            description=(
                "நாள்மணி · சிவகாசி பாணி 2027 தமிழ் நாட்காட்டி பற்றி / "
                "About the NaalMani Sivakasi-style Tamil calendar for 2027"
            ),
            body=about_body_html(),
        ),
        encoding="utf-8",
        newline="\n",
    )
    privacy_dir = destination / "privacy"
    privacy_dir.mkdir(parents=True, exist_ok=True)
    (privacy_dir / "index.html").write_text(
        trust_page_html(
            title="நாள்மணி — தனியுரிமைக் கொள்கை · Privacy Policy",
            canonical_path="/privacy/",
            description=(
                "நாள்மணி தனியுரிமைக் கொள்கை / "
                "NaalMani Privacy Policy for advertising cookies and local storage"
            ),
            body=privacy_body_html(),
        ),
        encoding="utf-8",
        newline="\n",
    )
    contact_dir = destination / "contact"
    contact_dir.mkdir(parents=True, exist_ok=True)
    (contact_dir / "index.html").write_text(
        trust_page_html(
            title="நாள்மணி — தொடர்பு · Contact",
            canonical_path="/contact/",
            description=(
                "நாள்மணி தொடர்பு / "
                "Contact NaalMani via GitHub Issues for corrections and inquiries"
            ),
            body=contact_body_html(),
        ),
        encoding="utf-8",
        newline="\n",
    )

    ads_path = destination / "ads.txt"
    pub_id = adsense_pub_id()
    if pub_id:
        ads_path.write_text(ads_txt_body(pub_id), encoding="utf-8", newline="\n")
    elif ads_path.exists():
        ads_path.unlink()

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
