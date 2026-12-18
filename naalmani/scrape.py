"""Fetch and parse a tamildailycalendar.com daily page.

The site's daily form is GET (``day``, ``month``, ``year``, ``Submit``).
A POST of the same fields returns the same document. The embedded sheet
image follows the requested date. The HTML panchangam table does not: it
is the server's current date, including for yesterday/tomorrow navigation.
"""

from __future__ import annotations

import re
import urllib.error
import urllib.parse
import urllib.request
from datetime import UTC, date, datetime
from html.parser import HTMLParser

SITE = "https://www.tamildailycalendar.com"
PAGE = "tamil_daily_calendar.php"
USER_AGENT = "NaalMani/0.1 (Tamil daily calendar research)"

_TAMIL_LABELS: tuple[tuple[str, str], ...] = (
    ("சந்திராஷ்டமம்", "chandirashtamam"),
    ("கௌரி நல்ல நேரம்", "gowri_nalla_neram"),
    ("சுபகாரியம்", "subakariyam"),
    ("நட்சத்திரம்", "star"),
    ("ஸ்ரார்த திதி", "sraardha_thithi"),
    ("சூரிய உதயம்", "sunrise"),
    ("நல்ல நேரம்", "nalla_neram"),
    ("இராகு காலம்", "raahu_kaalam"),
    ("எமகண்டம்", "yemagandam"),
    ("பரிகாரம்", "parigaram"),
    ("குளிகை", "kuligai"),
    ("லக்னம்", "lagnam"),
    ("சூலம்", "soolam"),
    ("இன்று", "today"),
    ("திதி", "thithi"),
    ("நாள்", "naal"),
    ("தேதி", "tamil_date"),
)

_TIME_FIELDS = {"nalla_neram", "gowri_nalla_neram"}
_BILINGUAL_FIELDS = {"soolam", "parigaram"}

_HEADING = re.compile(r"(\d{1,2})\s+([A-Za-z]+)\s+(\d{4})(?:\s+([A-Za-z]+))?")
_MONTHS_EN = (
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
_WEEKDAYS_EN = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")
_MONTHS = {name: index for index, name in enumerate(_MONTHS_EN, start=1)}

WEEKDAYS_TA = (
    "திங்கள்",
    "செவ்வாய்",
    "புதன்",
    "வியாழன்",
    "வெள்ளி",
    "சனி",
    "ஞாயிறு",
)
MONTHS_TA = (
    "ஜனவரி",
    "பிப்ரவரி",
    "மார்ச்",
    "ஏப்ரல்",
    "மே",
    "ஜூன்",
    "ஜூலை",
    "ஆகஸ்ட்",
    "செப்டம்பர்",
    "அக்டோபர்",
    "நவம்பர்",
    "டிசம்பர்",
)

NOT_IN_HTML = (
    "quote",
    "hijri",
    "planetary_longitudes",
    "yoga",
    "festivals",
    "karanam",
    "rasi_chart",
    "rasi_palan",
)

LIMITATIONS = (
    "The daily page form uses GET with fields day, month, year, and Submit. "
    "POST of the same fields returns the same document.",
    "The HTML panchangam table is the server's current date. It does not follow "
    "day, month, year, selectedday, or previous/next navigation. It matches the "
    "requested date only when that date is the server's today.",
    "The tear-off sheet image does follow the requested date. Its path is "
    "{year}/{day}{month:02d}{year}.jpg, for example 2027/1012027.jpg for "
    "1 January 2027.",
    "Fetching that image without a Referer from tamildailycalendar.com "
    "redirects to NoHotLinking.jpg.",
    "The HTML table has no daily quote, Hijri date, planetary longitudes, yoga, "
    "festival lines, karanam, rasi chart, or twelve rasi palan lines. Those "
    "appear only inside the sheet image, when they appear at all.",
    "The daywise and monthwise pages are galleries of those images, not text "
    "tables. The rasi palan page is a set of images and is not parameterized "
    "by the requested date.",
    "Gregorian weekday and the Tamil name of the English month are derived "
    "from the civil date. The Tamil solar day, month, and year come only from "
    "the HTML table.",
)


class ScrapeError(Exception):
    """The daily page could not be fetched or read."""


def image_path(day: date) -> str:
    """Sheet JPEG path. Day is not zero-padded; month is."""
    return f"{day.year}/{day.day}{day.month:02d}{day.year}.jpg"


def page_url(day: date) -> str:
    """Daily page URL. The form is GET with day, month, year, and Submit."""
    query = urllib.parse.urlencode(
        [
            ("day", str(day.day)),
            ("month", f"{day.month:02d}"),
            ("year", str(day.year)),
            ("Submit", "Submit"),
        ]
    )
    return f"{SITE}/{PAGE}?{query}"


def image_url(day: date) -> str:
    """Absolute URL of the tear-off sheet JPEG."""
    return f"{SITE}/{image_path(day)}"


def civil_labels(day: date) -> dict[str, str]:
    """Weekday and English month names derived from the civil date.

    ``month_ta`` is the Tamil spelling of the Gregorian month, not the solar month.
    """
    return {
        "weekday_en": _WEEKDAYS_EN[day.weekday()],
        "weekday_ta": WEEKDAYS_TA[day.weekday()],
        "month_en": _MONTHS_EN[day.month - 1],
        "month_ta": MONTHS_TA[day.month - 1],
    }


def fetch_html(day: date, timeout: float = 30) -> str:
    """GET the daily page for ``day``."""
    request = urllib.request.Request(
        page_url(day),
        headers={"User-Agent": USER_AGENT},
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            raw = response.read()
            charset = response.headers.get_content_charset() or "utf-8"
    except urllib.error.URLError as exc:
        raise ScrapeError(f"Could not fetch {page_url(day)}: {exc}") from exc
    return raw.decode(charset, errors="replace")


def probe_sheet_image(day: date, timeout: float = 30) -> dict:
    """GET the sheet JPEG with the site's own page as Referer.

    A request without that Referer is redirected to NoHotLinking.jpg.
    """
    url = image_url(day)
    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": USER_AGENT,
            "Referer": f"{SITE}/{PAGE}",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            head = response.read(3)
            final_url = response.geturl()
            content_type = response.headers.get("Content-Type", "")
            length = response.headers.get("Content-Length")
    except urllib.error.URLError as exc:
        return {"url": url, "available": False, "error": str(exc)}
    available = (
        "image" in content_type.lower()
        and "NoHotLinking" not in final_url
        and head.startswith(b"\xff\xd8")
    )
    return {
        "url": url,
        "available": available,
        "content_type": content_type,
        "final_url": final_url,
        "content_length": int(length) if length and length.isdigit() else None,
    }


def parse_page(html: str, requested: date, fetched_at: str | None = None) -> dict:
    """Parse a daily page into scrape JSON for ``requested``."""
    parser = _PageParser()
    parser.feed(html)
    parser.close()

    table = _find_panchangam_table(parser.tables)
    heading = None
    fields: dict = {}
    if table is not None:
        heading, fields = _extract_table(table)

    matches = bool(heading) and heading["date"] == requested.isoformat()
    expected = image_path(requested)
    page_images = [
        src
        for src in parser.images
        if re.search(r"\d{4}/\d+\.jpg$", src.split("?", 1)[0])
    ]
    found = any(src.split("?", 1)[0].endswith(expected) for src in page_images)
    labels = civil_labels(requested)
    server_today = None
    if heading or fields:
        server_today = {
            "heading": heading["heading"] if heading else None,
            "date": heading["date"] if heading else None,
            "weekday_en": heading["weekday_en"] if heading else None,
            "matches_requested_date": matches,
            "fields": fields,
        }

    return {
        "source": {
            "site": SITE,
            "page": PAGE,
            "page_url": page_url(requested),
            "http_method": "GET",
            "form_fields": ["day", "month", "year", "Submit"],
            "fetched_at": fetched_at or datetime.now(UTC).isoformat(timespec="seconds"),
        },
        "requested": {
            "date": requested.isoformat(),
            "day": requested.day,
            "month": requested.month,
            "year": requested.year,
            **labels,
            "derived": ["weekday_en", "weekday_ta", "month_en", "month_ta"],
        },
        "sheet_image": {
            "url": image_url(requested),
            "path": expected,
            "pattern": "{year}/{day}{month:02d}{year}.jpg",
            "found_on_page": found,
            "page_images": page_images,
        },
        "panchangam": fields if matches else None,
        "server_today": server_today,
        "coverage": {
            "html_table_follows_requested_date": matches,
            "sheet_image_follows_requested_date": found,
            "fields_present_in_html_table": sorted(fields),
            "fields_not_in_html": list(NOT_IN_HTML),
            "derived_from_gregorian_date": [
                "weekday_en",
                "weekday_ta",
                "month_en",
                "month_ta",
            ],
        },
        "limitations": list(LIMITATIONS),
    }


def scrape(day: date, *, check_image: bool = False, timeout: float = 30) -> dict:
    """Fetch ``day`` and parse it. Optionally probe the sheet JPEG."""
    html = fetch_html(day, timeout=timeout)
    fetched_at = datetime.now(UTC).isoformat(timespec="seconds")
    document = parse_page(html, day, fetched_at=fetched_at)
    if check_image:
        document["sheet_image"]["probe"] = probe_sheet_image(day, timeout=timeout)
    return document


def match_label(cell: str) -> str | None:
    """Map a table label to a field name. Longer Tamil labels match first."""
    first = cell.split("\n", 1)[0].strip()
    if not first:
        return None
    for tamil, key in _TAMIL_LABELS:
        if first == tamil or first.startswith(tamil + " "):
            return key
    return None


def _find_panchangam_table(tables: list[list[list[str]]]) -> list[list[str]] | None:
    for table in tables:
        for row in table:
            if row and match_label(row[0]) == "nalla_neram":
                return table
    return None


def _extract_table(table: list[list[str]]) -> tuple[dict | None, dict]:
    heading = None
    fields: dict = {}
    for row in table:
        if not row:
            continue
        label = match_label(row[0])
        if label and len(row) >= 2 and label not in fields:
            fields[label] = _build_field(label, row[1])
            continue
        if heading is None:
            for cell in row:
                parsed = _parse_heading(cell)
                if parsed:
                    heading = parsed
                    break
    return heading, fields


def _parse_heading(text: str) -> dict | None:
    match = _HEADING.search(text)
    if not match:
        return None
    month = _MONTHS.get(match.group(2))
    if not month:
        return None
    try:
        found = date(int(match.group(3)), month, int(match.group(1)))
    except ValueError:
        return None
    return {
        "heading": match.group(0),
        "date": found.isoformat(),
        "weekday_en": match.group(4),
    }


def _build_field(key: str, raw: str) -> dict:
    lines = _lines(raw)
    field: dict = {"text": "\n".join(lines), "lines": lines}
    if key == "tamil_date":
        if lines:
            match = re.match(r"(\d+)\s*[-–]\s*(.+?)\s*[-–]\s*(.+)$", lines[0])
            if match:
                field["day"] = int(match.group(1))
                field["month"] = match.group(2).strip()
                field["year"] = match.group(3).strip()
        if len(lines) >= 2:
            field["weekday_ta"] = lines[1]
    elif key in _TIME_FIELDS:
        morning, evening = _split_times(lines)
        field["morning"] = morning
        field["evening"] = evening
    elif key in _BILINGUAL_FIELDS:
        if (
            len(lines) >= 2
            and re.search(r"[A-Za-z]", lines[-1])
            and not re.search(r"[A-Za-z]", lines[0])
        ):
            field["ta"] = "\n".join(lines[:-1])
            field["en"] = lines[-1]
        elif lines:
            field["ta"] = lines[0]
    return field


def _split_times(lines: list[str]) -> tuple[str | None, str | None]:
    morning = evening = None
    cleaned: list[str] = []
    for line in lines:
        short = re.sub(r"\s*(கா|மா)\s*/\s*(AM|PM)\s*$", "", line, flags=re.I).strip()
        cleaned.append(short)
        if re.search(r"கா\s*/\s*AM|காலை", line):
            morning = short
        elif re.search(r"மா\s*/\s*PM|மாலை", line):
            evening = short
    if morning is None and cleaned:
        morning = cleaned[0]
    if evening is None and len(cleaned) > 1:
        evening = cleaned[1]
    return morning, evening


def _lines(text: str) -> list[str]:
    text = text.replace("\xa0", " ").replace("\r", "")
    lines = [re.sub(r"[ \t]+", " ", line).strip() for line in text.split("\n")]
    return [line for line in lines if line]


def _clean_cell(text: str) -> str:
    return "\n".join(_lines(text))


class _PageParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.images: list[str] = []
        self.tables: list[list[list[str]]] = []
        self._tables: list[list[list[str]]] = []
        self._cells: list[list[str]] = []
        self._skip = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        tag = tag.lower()
        if self._skip:
            if tag in ("script", "style"):
                self._skip += 1
            return
        if tag in ("script", "style"):
            self._skip += 1
            return
        attributes = {key.lower(): value or "" for key, value in attrs}
        if tag == "img" and attributes.get("src"):
            self.images.append(attributes["src"])
        elif tag == "table":
            self._tables.append([])
        elif tag == "tr" and self._tables:
            self._tables[-1].append([])
        elif tag in ("td", "th") and self._tables and self._tables[-1]:
            self._cells.append([])
        elif tag == "br" and self._cells:
            self._cells[-1].append("\n")

    def handle_endtag(self, tag: str) -> None:
        tag = tag.lower()
        if tag in ("script", "style"):
            if self._skip:
                self._skip -= 1
            return
        if self._skip:
            return
        if tag in ("td", "th") and self._cells:
            text = _clean_cell("".join(self._cells.pop()))
            if self._tables and self._tables[-1]:
                self._tables[-1][-1].append(text)
        elif tag == "table" and self._tables:
            self.tables.append(self._tables.pop())

    def handle_data(self, data: str) -> None:
        if self._skip or not self._cells:
            return
        self._cells[-1].append(data)
