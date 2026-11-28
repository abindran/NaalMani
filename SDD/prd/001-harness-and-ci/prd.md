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
- Branch protection that requires CI.

## Open questions

These are not requirements. The agent MUST NOT answer them.
The owner answers by editing this file while `status` is `Draft`.

- Which published sources must the golden-file scrape use?
- Do those sources' terms allow this scrape and this commit?
- What date range must the scrape cover?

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
- `REQ-HRN-006` added. fast-check generates input bytes. The
  normalizer in `REQ-HRN-007` returns the same bytes on two runs
  of the same input. The tests do not assert panchangam results.
- `REQ-HRN-007` added. `tests/golden/` is the reference dataset.
  The owner's words "Scrap the data for golden test" name this
  scrape. A scrape of trusted published sources writes it, with
  attribution and deterministic normalization. CI compares the
  committed normalized file with a fresh normalization of the
  committed capture. A mismatch fails. This feature computes no
  panchangam output. It ships the runner and the dataset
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
  reads the spec. At Deliver the agent writes the spec from
  each `added`, `changed`, and `removed` bullet and from
  `supersedes`. A `removed` ID stays retired. When a later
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
