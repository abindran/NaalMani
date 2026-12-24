"""Deterministic Progressive Web App assets for the static site."""

from __future__ import annotations

import json
from pathlib import Path

from PIL import Image, ImageDraw

THEME_COLOR = "#C4352A"
BACKGROUND_COLOR = "#FBF4E6"
PRIMARY = "#1B2A6B"
VERMILION = "#C4352A"
MARIGOLD = "#F6C85A"
PAPER = "#FBF4E6"
SURFACE = "#FFFDF8"
CACHE_NAME = "naalmani-v1-016"

PRECACHE_URLS = (
    "/",
    "/monthly/",
    "/holidays/",
    "/muhurtham/",
    "/search/",
    "/about/",
    "/privacy/",
    "/contact/",
    "/offline/",
    "/assets/site.css",
    "/assets/site.js",
    "/assets/search-index-2027.json",
    "/manifest.webmanifest",
    "/assets/icons/icon-192.png",
)

def _hex_rgb(value: str) -> tuple[int, int, int]:
    color = value.removeprefix("#")
    return int(color[0:2], 16), int(color[2:4], 16), int(color[4:6], 16)


def render_icon(size: int, *, maskable: bool = False) -> Image.Image:
    """Draw a Sivakasi geometric calendar motif at ``size`` pixels."""
    image = Image.new("RGB", (size, size), _hex_rgb(PAPER if maskable else BACKGROUND_COLOR))
    draw = ImageDraw.Draw(image)
    inset = int(round(size * 0.18)) if maskable else int(round(size * 0.08))
    outer = [inset, inset, size - inset - 1, size - inset - 1]
    radius = max(6, size // 14)
    frame_width = max(2, size // 64)
    draw.rounded_rectangle(
        outer,
        radius=radius,
        fill=_hex_rgb(SURFACE),
        outline=_hex_rgb(PRIMARY),
        width=frame_width,
    )
    header_bottom = inset + int(round((size - 2 * inset) * 0.28))
    draw.rounded_rectangle(
        [inset, inset, size - inset - 1, header_bottom],
        radius=radius,
        fill=_hex_rgb(VERMILION),
        outline=_hex_rgb(VERMILION),
        width=1,
    )
    draw.rectangle(
        [inset, header_bottom - radius, size - inset - 1, header_bottom],
        fill=_hex_rgb(VERMILION),
    )
    body_top = header_bottom + max(2, size // 48)
    body_pad = max(4, size // 32)
    body = [
        inset + body_pad,
        body_top,
        size - inset - 1 - body_pad,
        size - inset - 1 - body_pad,
    ]
    cols, rows = 3, 3
    gap = max(2, size // 48)
    cell_w = (body[2] - body[0] - gap * (cols - 1)) // cols
    cell_h = (body[3] - body[1] - gap * (rows - 1)) // rows
    for row in range(rows):
        for col in range(cols):
            x0 = body[0] + col * (cell_w + gap)
            y0 = body[1] + row * (cell_h + gap)
            fill = MARIGOLD if (row, col) == (1, 1) else PRIMARY if (row + col) % 2 == 0 else PAPER
            draw.rounded_rectangle(
                [x0, y0, x0 + cell_w - 1, y0 + cell_h - 1],
                radius=max(2, size // 64),
                fill=_hex_rgb(fill),
                outline=_hex_rgb(PRIMARY),
                width=max(1, size // 128),
            )
    ring = max(2, size // 28)
    cx = (outer[0] + outer[2]) // 2
    cy = (inset + header_bottom) // 2
    draw.ellipse([cx - ring * 3, cy - ring, cx - ring, cy + ring], fill=_hex_rgb(MARIGOLD))
    draw.ellipse([cx + ring, cy - ring, cx + ring * 3, cy + ring], fill=_hex_rgb(MARIGOLD))
    return image


def write_icons(destination: Path) -> Path:
    """Write all PWA icon PNGs under ``destination/assets/icons``."""
    icons_dir = destination / "assets" / "icons"
    icons_dir.mkdir(parents=True, exist_ok=True)
    for name, size, maskable in (
        ("icon-192.png", 192, False),
        ("icon-512.png", 512, False),
        ("icon-maskable-512.png", 512, True),
        ("apple-touch-icon.png", 180, False),
    ):
        render_icon(size, maskable=maskable).save(icons_dir / name, format="PNG", optimize=True)
    return icons_dir


def manifest_document() -> dict:
    """Return the Web App Manifest object."""
    return {
        "name": "நாள்மணி · NaalMani",
        "short_name": "NaalMani",
        "description": "Tamil daily and monthly calendar sheets for 2027",
        "start_url": "/",
        "scope": "/",
        "display": "standalone",
        "background_color": BACKGROUND_COLOR,
        "theme_color": THEME_COLOR,
        "lang": "en",
        "dir": "ltr",
        "icons": [
            {
                "src": "/assets/icons/icon-192.png",
                "sizes": "192x192",
                "type": "image/png",
                "purpose": "any",
            },
            {
                "src": "/assets/icons/icon-512.png",
                "sizes": "512x512",
                "type": "image/png",
                "purpose": "any",
            },
            {
                "src": "/assets/icons/icon-maskable-512.png",
                "sizes": "512x512",
                "type": "image/png",
                "purpose": "maskable",
            },
        ],
        "shortcuts": [
            {
                "name": "Today",
                "short_name": "Today",
                "url": "/",
                "description": "Open today's daily sheet",
            },
            {
                "name": "Monthly",
                "short_name": "Monthly",
                "url": "/monthly/",
                "description": "Open monthly sheets",
            },
            {
                "name": "Holidays",
                "short_name": "Holidays",
                "url": "/holidays/",
                "description": "Open holidays and festivals",
            },
            {
                "name": "Muhurtham",
                "short_name": "Muhurtham",
                "url": "/muhurtham/",
                "description": "Open Subha Muhurtham dates",
            },
            {
                "name": "Search",
                "short_name": "Search",
                "url": "/search/",
                "description": "Search festivals, holidays, and muhurtham",
            },
        ],
    }


def manifest_json() -> str:
    """Serialize the Web App Manifest as deterministic JSON."""
    return json.dumps(manifest_document(), ensure_ascii=False, indent=2) + "\n"


def service_worker_js() -> str:
    """Return the dependency-free service worker source."""
    precache = ",\n  ".join(json.dumps(url) for url in PRECACHE_URLS)
    return f"""var CACHE_NAME = {json.dumps(CACHE_NAME)};
var PRECACHE = [
  {precache}
];

self.addEventListener("install", function (event) {{
  event.waitUntil(
    caches.open(CACHE_NAME).then(function (cache) {{
      return cache.addAll(PRECACHE);
    }}).then(function () {{
      return self.skipWaiting();
    }})
  );
}});

self.addEventListener("activate", function (event) {{
  event.waitUntil(
    caches.keys().then(function (keys) {{
      return Promise.all(
        keys.map(function (key) {{
          if (key.indexOf("naalmani-") === 0 && key !== CACHE_NAME) {{
            return caches.delete(key);
          }}
          return undefined;
        }})
      );
    }}).then(function () {{
      return self.clients.claim();
    }})
  );
}});

function isNavigationRequest(request) {{
  return request.mode === "navigate" ||
    (request.method === "GET" &&
      request.headers.get("accept") &&
      request.headers.get("accept").indexOf("text/html") !== -1);
}}

function isStaticAsset(url) {{
  return /\\.(?:webp|png|css|js|json|ics|woff2?|ttf|otf)(?:\\?|$)/i.test(url.pathname) ||
    url.pathname === "/manifest.webmanifest";
}}

self.addEventListener("fetch", function (event) {{
  var request = event.request;
  if (request.method !== "GET") {{
    return;
  }}
  var url;
  try {{
    url = new URL(request.url);
  }} catch (err) {{
    return;
  }}
  if (url.origin !== self.location.origin) {{
    return;
  }}

  if (isNavigationRequest(request)) {{
    event.respondWith(
      fetch(request).then(function (response) {{
        if (response && response.ok) {{
          var copy = response.clone();
          caches.open(CACHE_NAME).then(function (cache) {{
            cache.put(request, copy);
          }});
        }}
        return response;
      }}).catch(function () {{
        return caches.match(request).then(function (cached) {{
          if (cached) {{
            return cached;
          }}
          return caches.match("/offline/");
        }});
      }})
    );
    return;
  }}

  if (isStaticAsset(url)) {{
    event.respondWith(
      caches.match(request).then(function (cached) {{
        var network = fetch(request).then(function (response) {{
          if (response && response.ok) {{
            var copy = response.clone();
            caches.open(CACHE_NAME).then(function (cache) {{
              cache.put(request, copy);
            }});
          }}
          return response;
        }}).catch(function () {{
          return cached;
        }});
        return cached || network;
      }})
    );
  }}
}});
"""


def pwa_headers() -> str:
    """Return Cloudflare `_headers` rules for SW and manifest."""
    return (
        "/sw.js\n"
        "  Cache-Control: no-cache\n"
        "/manifest.webmanifest\n"
        "  Content-Type: application/manifest+json; charset=utf-8\n"
    )


def offline_body_html() -> str:
    """Return the offline page main body (English default)."""
    return (
        '<main class="offline-page" id="main-content" data-offline-page>'
        '<h1 data-i18n="offline.title">You are offline</h1>'
        '<p data-i18n="offline.body">'
        "This page is not in your cache. Open a cached view below, "
        "or reconnect and try again."
        "</p>"
        '<ul class="offline-links">'
        '<li><a href="/" data-i18n="offline.link_today">Today</a></li>'
        '<li><a href="/monthly/" data-i18n="offline.link_monthly">Monthly</a></li>'
        '<li><a href="/holidays/" data-i18n="offline.link_holidays">Holidays</a></li>'
        '<li><a href="/muhurtham/" data-i18n="offline.link_muhurtham">Muhurtham</a></li>'
        '<li><a href="/search/" data-i18n="offline.link_search">Search</a></li>'
        "</ul>"
        "</main>\n"
    )


def write_pwa_assets(destination: Path) -> None:
    """Write icons, manifest, service worker under ``destination``."""
    write_icons(destination)
    (destination / "manifest.webmanifest").write_text(
        manifest_json(), encoding="utf-8", newline="\n"
    )
    (destination / "sw.js").write_text(service_worker_js(), encoding="utf-8", newline="\n")
