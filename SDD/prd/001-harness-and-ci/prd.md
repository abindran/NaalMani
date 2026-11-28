---
status: Draft
supersedes: []
---

# PRD: Harness and CI

## Problem

Later features have no enforced harness. Nothing checks types, lint,
tests, traceability, or docs before merge. Deploy of `main` is
separate.

## Users

- The owner.
- The AI agents.

## Goals

A working harness so every later feature is checked before merge.
Tools and versions: [tech stack](../../project/tech-stack.md).
Do not restate them.

- Strict type checking.
- Lint fails on any warning. The format check fails when files
  differ.
- The stack's pre-commit hook runs lint and format.
- Vitest coverage must reach 100% of lines, branches, functions,
  and statements under `src/`, including Astro pages. Files named
  `*.test.ts` or `*.spec.ts` are excluded.
- Property tests: `REQ-HRN-006`.
- Golden-file tests: `REQ-HRN-007`.
- End-to-end cases: `REQ-HRN-008`. Chromium only.
- Traceability: `REQ-HRN-009`.
- Doc generation: `REQ-HRN-010`. This feature does not run it.
- CI: `REQ-HRN-011`.
- Deploy `main` only. No preview deploy. The Cloudflare Pages
  project name is `naalmani`.
- A minimal placeholder page exists only to prove build and deploy.
- The repository uses the license named in the tech stack.

## Non-goals

- A panchangam engine.
- Ephemeris integration.
- Real UI design.

## Owner-only

The agent MUST list these and MUST NEVER work around them.

- Squash-only merge setting, with the title as the commit message.
- Connecting Cloudflare Pages, including turning preview
  deployments off.
- Secrets.
- Verifying extracted golden values before they are committed.
- Branch protection that requires CI.

## Open questions

These are not requirements. The agent MUST NOT answer them.
The owner answers by editing this file while `status` is `Draft`.

The owner chose the source:

- "Use
  <https://www.dailycalendartamil.com/tamil-calendar-january-2027/>
  as data source"
- "The images like the attached in the website is the data source first"

The daily sheet is a JPEG, not HTML text. One checked file,
`01-01-2027.jpeg`, is 1446 by 1068 pixels, RGB, 300 DPI.
Its path is `/wp-content/dctimages/daily/2027/`.
The file name is `{dd}-{mm}-{year}.jpeg` on
`www.dailycalendartamil.com`. A diagonal watermark on that
image reads `www.dailycalendartamil.com`.

- Do those sources' terms allow this scrape and this commit?
  `https://www.dailycalendartamil.com/robots.txt` says
  `User-agent: *` and `Disallow: /*//1000$`. That file does not
  name the image path. The January 2027 page script says
  `You are not allowed to save images!`, `Context Menu disabled!`,
  and `Content is protected !!`. The page footer says
  `Copyright © 2026 Daily Calendar Tamil 2027 - 2021`.
  `https://www.dailycalendartamil.com/terms/`, `/disclaimer/`,
  and `/copyright/` each returned 404.
  `https://www.dailycalendartamil.com/privacy-policy/` says
  `This Privacy Policy outlines how DailyCalendarTamil.com
  ("we," "our," or "us") collects, uses, and protects the
  personal information you provide when you use our website.`
  That page does not mention images, copying, or scraping.
- What date range must the scrape cover?
  These image URLs returned 200: 1 January 2021, 1 May 2022,
  15 June 2026, 1 January 2027, and 31 January 2027.
  1 January 2020 and 1 January 2028 returned 404.
  The homepage links month pages for 2021 through 2027, except
  May 2022. That month page still returned 200.
- Which OCR engine reads the Tamil on the sheet?
  Not chosen. Candidates: Tesseract with its Tamil traineddata,
  EasyOCR, PaddleOCR, Google Cloud Vision, Amazon Textract,
  and Azure AI Document Intelligence.
- Which fields from the daily sheet are in the golden schema?
  Not chosen. The 1 January 2027 sheet shows a Gregorian date,
  Tamil year, month, and day, weekday, Islamic date, tithi and
  nakshatra with end times, thyajyam, yoga, notes, sunrise,
  lagna irruppu, gowri nalla neram, nalla neram, rahu kalam,
  kuligai, yamagandam, soolam and parigaram, karana, rasi palan,
  chandrashtamam, and a planet grid.
- Are the raw image bytes committed, or only the URL and a hash?

## Changes

- `REQ-HRN-001` added. Scaffold the app from the tech stack, with
  pins, a lockfile, and frozen installs. Include the UI toolchain
  for the placeholder page. Do not add the ephemeris dependency.
- `REQ-HRN-002` added. CI typechecks with `tsc --noEmit`.
- `REQ-HRN-003` added. Oxlint runs first, with type-aware rules
  and warnings as errors. ESLint then covers only the rules Oxlint
  does not, and turns off the rules Oxlint already covers.
  Stylelint and markdownlint fail on any warning. The format check
  fails when files differ.
- `REQ-HRN-004` added. The pre-commit hook runs lint and format.
- `REQ-HRN-005` added. Vitest coverage must reach 100% of lines,
  branches, functions, and statements under `src/`, including
  Astro pages. Files named `*.test.ts` or `*.spec.ts` are
  excluded. A file with no executable statements is not a gap.
- `REQ-HRN-006` added. fast-check generates a byte string. Two
  runs of the `REQ-HRN-007` normalizer on that string return the
  same bytes. The tests do not read the committed OCR text, and
  they do not assert panchangam results.
- `REQ-HRN-007` added. The golden source is the daily sheet
  JPEGs on `www.dailycalendartamil.com`, at
  `/wp-content/dctimages/daily/{year}/{dd}-{mm}-{year}.jpeg`.
  The pipeline downloads each image,
  OCRs the Tamil, and normalizes that text to a schema. The
  owner verifies the OCR text and the normalized file before
  either is committed. The agent MUST NOT commit either without
  that check. CI runs the normalizer again on the committed OCR
  text and compares the result with the committed normalized
  file. A mismatch fails. Whether the image
  bytes are committed is an open question. This feature computes
  no panchangam output. It ships the runner and the dataset
  pipeline. Comparison to computed output starts with the first
  panchangam feature.
- `REQ-HRN-008` added. End-to-end YAML cases under `tests/e2e/cases/`
  have no selectors or code. They are schema-validated. One runner
  maps step names and check names to page-object methods. They use
  the stack's locator limits, carry a REQ id, and fail on an
  unknown step or an unknown check name. The browser is
  Chromium only.
- `REQ-HRN-009` added. The traceability check follows
  [traceability](../../_shared/traceability.md). It reads every
  feature PRD under `SDD/prd/`.
  `SDD/specs/<feature>/status.md` governs this check, and it
  matches that feature PRD's `status`. Before that status is
  `Delivered`, the PRD is the only live source. After it is
  `Delivered`, the spec is the only live source and the check
  reads the spec. The spec is written at the Spec gate. At
  Deliver it is updated to shipped behavior from each `added`,
  `changed`, and `removed` bullet and from `supersedes`. A
  `removed` ID stays retired. A test whose REQ ID is retired, or
  whose spec has left the live set, fails this check. When a later
  feature is `Delivered` and its PRD `supersedes` another, that
  other spec leaves the live set. The check fails if the feature
  status file and the PRD `status` differ. The check fails if
  `SDD/_shared/traceability.md`, `SDD/AI_ROOT.md`, or
  `SDD/project/tech-stack.md` is missing, or if a feature PRD or
  `SDD/specs/<feature>/status.md` is missing. A missing spec does
  not fail before that status is `Delivered`. After that, a
  missing spec fails. A missing ADR does not fail.
- `REQ-HRN-010` added. This feature does not run TypeDoc. The
  tech stack records that its peer excludes TypeScript 7.0.2.
- `REQ-HRN-011` added. CI runs install, Oxlint, ESLint,
  Stylelint, markdownlint, `prettier --check`, `tsc --noEmit`,
  unit tests with coverage, golden tests, Playwright, the
  traceability check, and the build on each pull request. Each
  must pass before merge.
- `REQ-HRN-012` added. The owner's Cloudflare Pages connection
  deploys `main` only, to project `naalmani` at
  `naalmani.uyil.org`. CI does not deploy. The CI workflow MUST
  NOT define a preview deploy.
- `REQ-HRN-013` added. A minimal placeholder page proves build and
  deploy.
- `REQ-HRN-014` added. The repository uses the license named in the
  tech stack.

Status, shipped specs, and append-only PRDs:
[workflow](../../_shared/workflow.md).
