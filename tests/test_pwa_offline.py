"""Tests for installable PWA manifest, service worker, and offline support."""

from __future__ import annotations

import json
import re
import tempfile
import unittest
from pathlib import Path

from PIL import Image

from naalmani.pwa import (
    BACKGROUND_COLOR,
    CACHE_NAME,
    PRECACHE_URLS,
    THEME_COLOR,
    manifest_document,
    manifest_json,
    offline_body_html,
    pwa_headers,
    service_worker_js,
)
from naalmani.web_build import (
    build_web,
    day_dates,
    offline_html,
    root_html,
    site_js,
    web_headers,
)
from tests.tags import publish

ROOT = Path(__file__).resolve().parents[1]
DATA_2027 = ROOT / "data" / "2027"
WEB = ROOT / "web"


def _parse_i18n(js: str) -> dict[str, dict[str, str]]:
    match = re.search(
        r"var I18N = \{\s*en:\s*(\{.*?\}),\s*ta:\s*(\{.*?\})\s*\};",
        js,
        flags=re.DOTALL,
    )
    assert match, "I18N dictionary block not found in site.js"
    return {
        "en": json.loads(match.group(1)),
        "ta": json.loads(match.group(2)),
    }


class PwaOfflineTests(unittest.TestCase):
    """REQ-PWA coverage."""


def manifest_and_icons(self):
    manifest_path = WEB / "manifest.webmanifest"
    self.assertTrue(manifest_path.is_file())
    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    self.assertEqual(data, manifest_document())
    self.assertEqual(data["short_name"], "NaalMani")
    self.assertIn("NaalMani", data["name"])
    self.assertEqual(data["start_url"], "/")
    self.assertEqual(data["scope"], "/")
    self.assertEqual(data["display"], "standalone")
    self.assertEqual(data["background_color"], BACKGROUND_COLOR)
    self.assertEqual(data["theme_color"], THEME_COLOR)
    self.assertTrue(data["icons"])
    self.assertEqual(
        {item["url"] for item in data["shortcuts"]},
        {"/", "/monthly/", "/holidays/", "/muhurtham/", "/search/"},
    )
    expected = {
        "icon-192.png": 192,
        "icon-512.png": 512,
        "icon-maskable-512.png": 512,
        "apple-touch-icon.png": 180,
    }
    icons_dir = WEB / "assets" / "icons"
    for name, size in expected.items():
        path = icons_dir / name
        self.assertTrue(path.is_file(), name)
        with Image.open(path) as image:
            self.assertEqual(image.size, (size, size), name)
            self.assertEqual(image.format, "PNG", name)
    for icon in data["icons"]:
        rel = icon["src"].lstrip("/")
        self.assertTrue((WEB / rel).is_file(), icon["src"])
    self.assertIn('"short_name": "NaalMani"', manifest_json())


def service_worker_contract(self):
    sw_path = WEB / "sw.js"
    self.assertTrue(sw_path.is_file())
    text = sw_path.read_text(encoding="utf-8")
    self.assertEqual(text, service_worker_js())
    self.assertIn(CACHE_NAME, text)
    self.assertIn('addEventListener("install"', text)
    self.assertIn('addEventListener("activate"', text)
    self.assertIn('addEventListener("fetch"', text)
    self.assertIn("/offline/", text)
    self.assertIn("naalmani-", text)
    self.assertIn("caches.delete", text)
    self.assertIn('request.mode === "navigate"', text)
    self.assertIn("fetch(request).then(function (response)", text)
    self.assertIn("response && response.ok", text)
    self.assertIn("caches.match(request).then(function (cached)", text)
    self.assertIn('caches.match("/offline/")', text)
    self.assertIn("isStaticAsset", text)
    self.assertIn("url.origin !== self.location.origin", text)
    self.assertRegex(
        text,
        re.compile(r"cached\s*\|\|\s*network", re.M),
    )
    for url in PRECACHE_URLS:
        self.assertIn(json.dumps(url), text)
    self.assertNotIn("/downloads/naalmani-2027-monthly.pdf", text)
    self.assertNotIn("/images/", text)
    self.assertNotRegex(text, r"images/\*\.webp|/images/\$\{")


def offline_page_and_registration(self):
    offline_path = WEB / "offline" / "index.html"
    self.assertTrue(offline_path.is_file())
    html = offline_path.read_text(encoding="utf-8")
    self.assertEqual(html, offline_html())
    self.assertIn('lang="en"', html)
    self.assertIn("You are offline", html)
    self.assertIn('href="/"', html)
    self.assertIn('href="/monthly/"', html)
    self.assertIn('href="/holidays/"', html)
    self.assertIn('href="/muhurtham/"', html)
    self.assertIn('data-i18n="offline.title"', html)
    self.assertIn('data-i18n="offline.link_today"', html)
    self.assertIn("lang-toggle", html)
    self.assertIn('rel="manifest"', html)
    self.assertNotIn("is-active", html)
    body = offline_body_html()
    self.assertIn("You are offline", body)
    js = site_js()
    dicts = _parse_i18n(js)
    offline_keys = set(re.findall(r'data-i18n(?:-aria|-title|-placeholder)?="([^"]+)"', html))
    offline_keys |= set(re.findall(r'data-i18n(?:-aria|-title|-placeholder)?="([^"]+)"', body))
    for key in offline_keys:
        self.assertIn(key, dicts["en"], key)
        self.assertIn(key, dicts["ta"], key)
    self.assertIn('"serviceWorker" in navigator', js)
    self.assertIn('register("/sw.js")', js)
    self.assertIn("beforeinstallprompt", js)
    self.assertIn("data-install-app", root_html())
    self.assertIn('data-i18n="install.app"', root_html())
    self.assertIn('"install.app"', js)
    self.assertIn('"நிறுவு"', js)
    self.assertIn('"offline.title"', js)
    self.assertIn('"நீங்கள் ஆஃப்லைனில் உள்ளீர்கள்"', js)


def html_head_pwa_tags(self):
    samples = [
        WEB / "index.html",
        WEB / "2027-01-01" / "index.html",
        WEB / "monthly" / "index.html",
        WEB / "monthly" / "2027-01" / "index.html",
        WEB / "holidays" / "index.html",
        WEB / "muhurtham" / "index.html",
        WEB / "offline" / "index.html",
        WEB / "404.html",
    ]
    for path in samples:
        text = path.read_text(encoding="utf-8")
        self.assertIn('rel="manifest" href="/manifest.webmanifest"', text, path.name)
        self.assertIn(
            'rel="apple-touch-icon" href="/assets/icons/apple-touch-icon.png"',
            text,
            path.name,
        )
        self.assertIn(f'name="theme-color" content="{THEME_COLOR}"', text, path.name)
        self.assertIn(
            'name="apple-mobile-web-app-capable" content="yes"',
            text,
            path.name,
        )
        self.assertIn(
            'name="apple-mobile-web-app-title" content="NaalMani"',
            text,
            path.name,
        )


def headers_and_deploy_smoke(self):
    headers = (WEB / "_headers").read_text(encoding="utf-8")
    self.assertEqual(headers, web_headers())
    self.assertIn("/feeds/*.ics", headers)
    self.assertIn("Content-Type: text/calendar; charset=utf-8", headers)
    self.assertIn("Cache-Control: public, max-age=3600", headers)
    self.assertIn("/sw.js", headers)
    self.assertIn("Cache-Control: no-cache", headers)
    self.assertIn("/manifest.webmanifest", headers)
    self.assertIn(
        "Content-Type: application/manifest+json; charset=utf-8",
        headers,
    )
    self.assertIn("/sw.js", pwa_headers())
    deploy = (ROOT / ".github" / "workflows" / "deploy.yml").read_text(encoding="utf-8")
    self.assertIn("https://naalmani.uyil.org/manifest.webmanifest", deploy)
    self.assertIn("https://naalmani.uyil.org/sw.js", deploy)
    from naalmani.web_build import site_css

    css = site_css()
    self.assertIn(".install-app-btn {", css)
    self.assertIn("display: none;", css)
    self.assertIn(".install-app-btn.is-visible", css)
    root = root_html()
    self.assertIn("data-install-app", root)
    self.assertNotIn("is-visible", root)
    js = site_js()
    self.assertIn("beforeinstallprompt", js)
    self.assertIn('classList.add("is-visible")', js)


def design_docs_and_html_rebuild(self):
    design = (ROOT / "SDD" / "design" / "DESIGN.md").read_text(encoding="utf-8")
    shell = (ROOT / "SDD" / "design" / "layouts" / "web-shell.md").read_text(
        encoding="utf-8"
    )
    tech = (ROOT / "SDD" / "project" / "tech-stack.md").read_text(encoding="utf-8")
    self.assertIn("Progressive Web App", design)
    self.assertIn("web-install-control", design)
    self.assertIn("web-offline-page", design)
    self.assertIn("/offline/", shell)
    self.assertIn("manifest.webmanifest", shell)
    self.assertIn("sw.js", tech)
    self.assertIn("PWA icon", tech)

    webp_paths = sorted((WEB / "images").glob("*.webp"))[:3]
    monthly = sorted((WEB / "monthly").glob("*.webp"))[:1]
    pdf = WEB / "downloads" / "naalmani-2027-monthly.pdf"
    before = {str(path): path.read_bytes() for path in [*webp_paths, *monthly, pdf]}
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        data = root / "data" / "2027"
        data.mkdir(parents=True)
        for day in day_dates():
            src = DATA_2027 / f"{day.isoformat()}.json"
            (data / src.name).write_bytes(src.read_bytes())
        design_tokens = root / "SDD" / "design" / "tokens"
        design_tokens.mkdir(parents=True)
        (design_tokens / "sheet.json").write_text(
            (ROOT / "SDD" / "design" / "tokens" / "sheet.json").read_text(
                encoding="utf-8"
            ),
            encoding="utf-8",
        )
        web = root / "web"
        web.mkdir()
        (web / "images").mkdir()
        (web / "monthly").mkdir()
        (web / "downloads").mkdir()
        for path, payload in before.items():
            rel = Path(path).relative_to(WEB)
            target = web / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(payload)
        build_web(root, clean=True, render_images=False)
        self.assertTrue((web / "manifest.webmanifest").is_file())
        self.assertTrue((web / "sw.js").is_file())
        self.assertTrue((web / "offline" / "index.html").is_file())
        self.assertTrue((web / "assets" / "icons" / "icon-192.png").is_file())
        self.assertIn("/sw.js", (web / "_headers").read_text(encoding="utf-8"))
        for path, payload in before.items():
            rel = Path(path).relative_to(WEB)
            self.assertEqual((web / rel).read_bytes(), payload, rel)


publish(PwaOfflineTests, "REQ-PWA-001", manifest_and_icons)
publish(PwaOfflineTests, "REQ-PWA-003", service_worker_contract)
publish(PwaOfflineTests, "REQ-PWA-004", offline_page_and_registration)
publish(PwaOfflineTests, "REQ-PWA-002", html_head_pwa_tags)
publish(PwaOfflineTests, "REQ-PWA-005", headers_and_deploy_smoke)
publish(PwaOfflineTests, "REQ-PWA-006", design_docs_and_html_rebuild)


if __name__ == "__main__":
    unittest.main()
