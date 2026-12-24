"""Trust pages, site footer, day-details HTML, and AdSense build hooks."""

from __future__ import annotations

import html
import os
import re
from datetime import date

from naalmani.monthly import clean_tithi, extract_nakshatra

GITHUB_REPO = "https://github.com/abindran/NaalMani"
GITHUB_ISSUES = "https://github.com/abindran/NaalMani/issues"
UYIL_URL = "https://uyil.org"
ADSENSE_PUB_RE = re.compile(r"^pub-[0-9]+$")
YOGAM_RE = re.compile(r"([\u0B80-\u0BFF]+)\s*யோகம்")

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


def _esc(value) -> str:
    if value is None:
        return ""
    return html.escape(str(value), quote=True)


def contact_email() -> str | None:
    """Return configured public contact email, or ``None`` when unset."""
    value = (os.environ.get("NAALMANI_CONTACT_EMAIL") or "").strip()
    return value or None


def adsense_pub_id() -> str | None:
    """Return a valid AdSense publisher id from the environment, or ``None``."""
    value = (os.environ.get("NAALMANI_ADSENSE_PUB_ID") or "").strip()
    if not value or not ADSENSE_PUB_RE.fullmatch(value):
        return None
    return value


def ads_txt_body(pub_id: str) -> str:
    """Return the single-line ``ads.txt`` body for ``pub_id``."""
    return f"google.com, {pub_id}, DIRECT, f08c47fec0942fa0\n"


def adsense_head_html(pub_id: str) -> str:
    """Return optional AdSense verification meta and loader script tags."""
    client = f"ca-{pub_id}"
    return (
        f'<meta name="google-adsense-account" content="{_esc(client)}">\n'
        f'<script async src="https://pagead2.googlesyndication.com/pagead/js/'
        f'adsbygoogle.js?client={_esc(client)}" crossorigin="anonymous"></script>\n'
    )


def ads_txt_headers() -> str:
    """Return Cloudflare ``_headers`` rules for ``/ads.txt``."""
    return (
        "/ads.txt\n"
        "  Content-Type: text/plain; charset=utf-8\n"
    )


def extract_yogam(summary) -> str | None:
    """Return the first ``… யோகம்`` token found in summary prose."""
    if isinstance(summary, str):
        lines = [summary]
    elif isinstance(summary, list):
        lines = [str(item) for item in summary if item]
    else:
        return None
    blob = " ".join(lines)
    match = YOGAM_RE.search(blob)
    if not match:
        return None
    return match.group(0).strip()


def site_footer_html() -> str:
    """Build the compact site footer shared by every HTML shell page."""
    return (
        '<footer class="site-footer" data-i18n-aria="footer.aria" '
        'aria-label="Site footer">'
        '<nav class="site-footer-nav">'
        '<a class="site-footer-link" href="/about/" data-i18n="footer.about">'
        "About</a>"
        '<a class="site-footer-link" href="/privacy/" data-i18n="footer.privacy">'
        "Privacy Policy</a>"
        '<a class="site-footer-link" href="/contact/" data-i18n="footer.contact">'
        "Contact</a>"
        f'<a class="site-footer-link" href="{_esc(UYIL_URL)}" rel="noopener" '
        'data-i18n="footer.uyil">Uyil</a>'
        f'<a class="site-footer-link" href="{_esc(GITHUB_REPO)}" rel="noopener" '
        'data-i18n="footer.github">GitHub</a>'
        "</nav>"
        "</footer>\n"
    )


def _detail_row(i18n_key: str, label_en: str, value: str) -> str:
    return (
        f'<div class="day-details-row">'
        f'<dt data-i18n="{_esc(i18n_key)}">{_esc(label_en)}</dt>'
        f"<dd>{_esc(value)}</dd>"
        f"</div>"
    )


def _pair_value(morning, evening) -> str | None:
    parts: list[str] = []
    if morning:
        parts.append(f"காலை {morning}")
    if evening:
        parts.append(f"மாலை {evening}")
    if not parts:
        return None
    return " · ".join(parts)


def day_details_html(document: dict) -> str:
    """Build visible indexable day-details markup from verified day JSON."""
    iso = document["date"]
    day = date.fromisoformat(iso)
    weekday = (document.get("weekday_ta") or "").strip()
    month_ta = (document.get("month_ta") or "").strip()
    tamil = document.get("tamil") or {}
    tamil_year = (tamil.get("year") or "").strip()
    tamil_month = (tamil.get("month") or "").strip()
    tamil_day = tamil.get("day")
    hijri = document.get("hijri") or {}
    hijri_month = (hijri.get("month") or "").strip() if isinstance(hijri, dict) else ""
    hijri_day = hijri.get("day") if isinstance(hijri, dict) else None
    strip = document.get("strip") or {}
    summary = document.get("summary") or []
    icons = document.get("icons") or []
    banner_notes = document.get("banner_notes") or []

    en_date = f"{day.day} {MONTHS_EN[day.month - 1]} {day.year}"
    tamil_bits = [part for part in (weekday, tamil_year, tamil_month) if part]
    if tamil_day is not None and str(tamil_day).strip() != "":
        if tamil_month:
            tamil_bits = [
                part for part in (weekday, tamil_year) if part
            ] + [f"{tamil_month} {tamil_day}"]
        else:
            tamil_bits.append(str(tamil_day))
    tamil_span = " · ".join(tamil_bits) if tamil_bits else iso

    festival_labels: list[str] = []
    for icon in icons:
        label = (icon.get("tamil_label") or "").strip()
        if label and label not in festival_labels:
            festival_labels.append(label)

    lede = (
        f'<p class="day-details-lede">'
        f'<span data-i18n="day.lede_prefix">NaalMani day sheet for</span> '
        f"{_esc(en_date)}"
        f' (<span data-i18n="day.lede_tamil">Tamil</span>: {_esc(tamil_span)}).'
    )
    if festival_labels:
        lede += (
            f' <span data-i18n="day.lede_observances">Observances include</span> '
            f"{_esc(' · '.join(festival_labels))}."
        )
    lede += "</p>"

    rows: list[str] = [
        _detail_row("day.label.gregorian", "Gregorian date", f"{iso} · {en_date}"),
    ]
    if weekday:
        rows.append(_detail_row("day.label.weekday", "Weekday", weekday))
    if month_ta:
        rows.append(_detail_row("day.label.month_ta", "Gregorian month (Tamil)", month_ta))
    if tamil_year:
        rows.append(_detail_row("day.label.tamil_year", "Tamil year", tamil_year))
    if tamil_month and tamil_day is not None:
        rows.append(
            _detail_row(
                "day.label.tamil_date",
                "Tamil date",
                f"{tamil_month} {tamil_day}",
            )
        )
    if hijri_month and hijri_day is not None:
        rows.append(
            _detail_row("day.label.hijri", "Hijri date", f"{hijri_month} {hijri_day}")
        )

    sunrise = (strip.get("sunrise") or "").strip()
    lagna = (strip.get("lagna") or "").strip()
    thithi = clean_tithi(strip.get("thithi"))
    nakshatra = extract_nakshatra(summary)
    yogam = extract_yogam(summary)
    if sunrise:
        rows.append(_detail_row("day.label.sunrise", "Sunrise", sunrise))
    if lagna:
        rows.append(_detail_row("day.label.lagna", "Lagna", lagna))
    if thithi:
        rows.append(_detail_row("day.label.thithi", "Thithi", thithi))
    if nakshatra:
        rows.append(_detail_row("day.label.nakshatram", "Nakshatram", nakshatra))
    if yogam:
        rows.append(_detail_row("day.label.yogam", "Yogam", yogam))

    karanam = document.get("karanam")
    if karanam:
        rows.append(_detail_row("day.label.karanam", "Karanam", str(karanam)))

    nalla = _pair_value(
        (document.get("nalla_neram") or {}).get("morning"),
        (document.get("nalla_neram") or {}).get("evening"),
    )
    if nalla:
        rows.append(_detail_row("day.label.nalla_neram", "Nalla Neram", nalla))

    gowri = _pair_value(
        (document.get("gowri_nalla_neram") or {}).get("morning"),
        (document.get("gowri_nalla_neram") or {}).get("evening"),
    )
    if gowri:
        rows.append(
            _detail_row("day.label.gowri_nalla_neram", "Gowri Nalla Neram", gowri)
        )

    for key, i18n_key, label in (
        ("raahu_kaalam", "day.label.raahu_kaalam", "Raahu Kaalam"),
        ("yemagandam", "day.label.yemagandam", "Yemagandam"),
        ("kuligai", "day.label.kuligai", "Kuligai"),
        ("soolam", "day.label.soolam", "Soolam"),
        ("parigaram", "day.label.parigaram", "Parigaram"),
        ("chandirashtamam", "day.label.chandirashtamam", "Chandirashtamam"),
    ):
        value = document.get(key)
        if value:
            rows.append(_detail_row(i18n_key, label, str(value)))

    note = (document.get("note") or "").strip()
    if note:
        rows.append(_detail_row("day.label.note", "Note", note))

    if festival_labels:
        rows.append(
            _detail_row(
                "day.label.festivals",
                "Festivals & observances",
                " · ".join(festival_labels),
            )
        )
    if banner_notes:
        rows.append(
            _detail_row(
                "day.label.banner_notes",
                "Muhurtham / banner notes",
                " · ".join(str(item) for item in banner_notes if item),
            )
        )

    summary_text = " ".join(str(item).strip() for item in summary if item)
    summary_block = ""
    if summary_text:
        summary_block = (
            f'<h3 class="day-details-subhead" data-i18n="day.summary_heading">'
            f"Panchangam notes</h3>"
            f'<p class="day-details-summary">{_esc(summary_text)}</p>'
        )

    quote = (document.get("quote") or "").strip()
    quote_block = ""
    if quote:
        quote_block = (
            f'<h3 class="day-details-subhead" data-i18n="day.quote_heading">'
            f"Quote</h3>"
            f'<p class="day-details-quote">{_esc(quote)}</p>'
        )

    return (
        f'<section class="day-details" aria-labelledby="day-details-heading">'
        f'<h2 id="day-details-heading" data-i18n="day.details_title">Day details</h2>'
        f"{lede}"
        f'<dl class="day-details-list">{"".join(rows)}</dl>'
        f"{summary_block}{quote_block}"
        f"</section>\n"
    )


def about_body_html() -> str:
    """Build the About page main body (English default + i18n keys)."""
    return (
        '<main class="trust-page" id="main-content" data-trust="about">'
        '<h1 data-i18n="about.title">About NaalMani</h1>'
        '<p data-i18n="about.p1">'
        "NaalMani is an open Sivakasi-style Tamil daily tear-off calendar for 2027. "
        "It publishes print-quality daily and monthly sheets so families can read "
        "panchangam, festivals, and auspicious timings the way a traditional Tamil "
        "wall calendar presents them."
        "</p>"
        '<p data-i18n="about.p2">'
        "A Sivakasi-style Tamil daily tear-off calendar is a ruled day sheet with "
        "oversized Gregorian numerals, Tamil year and solar month, thithi and "
        "nakshatram notes, Nalla Neram and Raahu Kaalam boxes, and festival marks — "
        "meant to be read at a glance and torn off day by day."
        "</p>"
        '<p data-i18n="about.p3">'
        "For 2027, NaalMani ships one daily WebP sheet for every civil day, twelve "
        "monthly wall sheets, a printable twelve-month PDF, and deterministic "
        ".ics calendar feeds for government holidays, festivals, Subha Muhurtham, "
        "and all events."
        "</p>"
        '<p data-i18n="about.p4">'
        "Each day is stored as verified JSON under data/2027/ with fields such as "
        "Tamil date, summary prose, strip timings, Nalla Neram, Gowri Nalla Neram, "
        "Raahu Kaalam, Yemagandam, Kuligai, icons for holidays and festivals, and "
        "optional banner notes. Sheets and feeds are generated from that dataset. "
        "Verification means the committed day files match the repository tests and "
        "chart-audit checks for 2027 — field presence, icon catalog labels, and "
        "deterministic rebuilds — not a live scrape on each page view."
        "</p>"
        '<p data-i18n="about.p5">'
        "NaalMani is open source under the AGPL-3.0-only license. The project lives "
        "on GitHub and is published for the Uyil community."
        "</p>"
        '<ul class="trust-links">'
        f'<li><a href="{_esc(UYIL_URL)}" rel="noopener" data-i18n="about.link_uyil">'
        "Uyil</a></li>"
        f'<li><a href="{_esc(GITHUB_REPO)}" rel="noopener" '
        'data-i18n="about.link_github">GitHub repository</a></li>'
        "</ul>"
        "</main>\n"
    )


def privacy_body_html() -> str:
    """Build the Privacy Policy page main body (English default + i18n keys)."""
    return (
        '<main class="trust-page" id="main-content" data-trust="privacy">'
        '<h1 data-i18n="privacy.title">Privacy Policy</h1>'
        '<p class="trust-meta" data-i18n="privacy.effective">'
        "Effective / updated: December 2026"
        "</p>"
        '<p data-i18n="privacy.p1">'
        "This Privacy Policy explains how NaalMani (https://naalmani.uyil.org) "
        "handles information when you visit the site."
        "</p>"
        '<h2 data-i18n="privacy.ads_heading">Advertising cookies</h2>'
        '<p data-i18n="privacy.p2">'
        "Third-party vendors, including Google, use cookies to serve ads based on "
        "a user's prior visits to this website or other websites."
        "</p>"
        '<p data-i18n="privacy.p3">'
        "Google's use of advertising cookies enables it and its partners to serve "
        "ads based on visits to this site and/or other sites on the Internet."
        "</p>"
        '<p data-i18n="privacy.p4">'
        "You can opt out of personalized advertising through Google Ads Settings "
        "and industry opt-out tools. Learn how Google uses information from sites "
        "or apps that use its services."
        "</p>"
        '<ul class="trust-links">'
        '<li><a href="https://myadcenter.google.com/" rel="noopener" '
        'data-i18n="privacy.link_ads_settings">Google Ads Settings</a></li>'
        '<li><a href="https://adssettings.google.com/" rel="noopener" '
        'data-i18n="privacy.link_ads_settings_alt">'
        "Google Ads Settings (alternate)</a></li>"
        '<li><a href="https://www.aboutads.info/" rel="noopener" '
        'data-i18n="privacy.link_aboutads">AboutAds.info opt-out</a></li>'
        '<li><a href="https://policies.google.com/technologies/partner-sites" '
        'rel="noopener" data-i18n="privacy.link_partner_sites">'
        "How Google uses information from sites or apps that use our services"
        "</a></li>"
        "</ul>"
        '<h2 data-i18n="privacy.local_heading">Local browser storage</h2>'
        '<p data-i18n="privacy.p5">'
        "NaalMani does not create user accounts, does not offer sign-ups, and does "
        "not collect personal data directly. The site may store your language "
        "choice in localStorage under the key naalmani.lang when you use the "
        "EN | தமிழ் toggle. If you install the Progressive Web App, a service "
        "worker may cache pages and static assets on your device for offline use."
        "</p>"
        '<p data-i18n="privacy.p6">'
        "Questions about this policy can be sent through the Contact page."
        "</p>"
        '<p><a href="/contact/" data-i18n="privacy.link_contact">Contact</a></p>'
        "</main>\n"
    )


def contact_body_html() -> str:
    """Build the Contact page main body (English default + i18n keys)."""
    email = contact_email()
    email_block = ""
    if email:
        email_block = (
            f'<p data-i18n="contact.email_blurb">'
            f"You can also reach the maintainer by email."
            f"</p>"
            f'<p><a href="mailto:{_esc(email)}" data-i18n-aria="contact.email_aria" '
            f'aria-label="Email the maintainer">{_esc(email)}</a></p>'
        )
    return (
        '<main class="trust-page" id="main-content" data-trust="contact">'
        '<h1 data-i18n="contact.title">Contact</h1>'
        '<p data-i18n="contact.p1">'
        "Use GitHub Issues for data corrections, calendar bugs, feature requests, "
        "and sponsorship or advertising inquiries about NaalMani."
        "</p>"
        '<ul class="trust-links">'
        f'<li><a href="{_esc(GITHUB_ISSUES)}" rel="noopener" '
        'data-i18n="contact.link_issues">GitHub Issues</a></li>'
        f'<li><a href="{_esc(GITHUB_REPO)}" rel="noopener" '
        'data-i18n="contact.link_repo">GitHub repository</a></li>'
        f'<li><a href="{_esc(UYIL_URL)}" rel="noopener" '
        'data-i18n="contact.link_uyil">Uyil</a></li>'
        "</ul>"
        f"{email_block}"
        '<p data-i18n="contact.p2">'
        "Prefer GitHub Issues so corrections stay public and searchable. A public "
        "email appears here only when the site owner has configured one."
        "</p>"
        "</main>\n"
    )


__all__ = [
    "GITHUB_ISSUES",
    "GITHUB_REPO",
    "UYIL_URL",
    "about_body_html",
    "ads_txt_body",
    "ads_txt_headers",
    "adsense_head_html",
    "adsense_pub_id",
    "contact_body_html",
    "contact_email",
    "day_details_html",
    "extract_yogam",
    "privacy_body_html",
    "site_footer_html",
]
