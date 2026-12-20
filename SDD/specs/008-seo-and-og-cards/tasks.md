# Tasks: SEO, Open Graph, and crawler files

## Source spec

`SDD/specs/008-seo-and-og-cards/spec.md`

## Tasks

- [x] T1. `REQ-SEO-005`. Update `SDD/design/DESIGN.md` and
  `layouts/web-shell.md` for social meta, JSON-LD, sitemap, and
  robots; keep design.md lint 0/0.
- [x] T2. `REQ-SEO-001`. Extend `shell_head` and daily page generation
  with full OG / Twitter / canonical / bilingual description helpers.
- [x] T3. `REQ-SEO-002`. Wire monthly pages with month titles,
  festival digest descriptions, and `1800×1272` OG images.
- [x] T4. `REQ-SEO-003`. Wire root, `/monthly/`, `/holidays/`, and
  `/muhurtham/` heads; add JSON-LD `WebSite` on `/`.
- [x] T5. `REQ-SEO-004`. Generate deterministic `web/sitemap.xml` and
  `web/robots.txt` from `build_web`.
- [x] T6. `REQ-SEO-005`. Add tagged tests; rebuild committed `web/`
  HTML; run ruff, unittest, design.md lint; verify Oct 18 `சூன்ய`
  and report in the PR.
