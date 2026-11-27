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
- Lint and format fail on any warning.
- The stack's pre-commit hook runs lint and format.
- CI enforces 100% coverage of lines, branches, functions, and
  statements.
- Property tests: `REQ-HRN-006`.
- Golden-file tests: `REQ-HRN-007`.
- End-to-end cases: `REQ-HRN-008`. Chromium only.
- Traceability: `REQ-HRN-009`.
- Doc generation when the stack defines it.
- CI: `REQ-HRN-011`.
- Deploy `main` only. No preview deploy. The Cloudflare Pages
  project name is `naalmani`.
- A minimal placeholder page exists only to prove build and deploy.
- The repository uses the license named in the tech stack.

## Non-goals

- A calendar engine. Golden-file fixtures stay in scope.
- Ephemeris integration.
- Real UI design.

## Owner-only

The agent MUST list these and MUST NEVER work around them.

- Squash-only merge setting, with the title as the commit message.
- Connecting Cloudflare Pages.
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
- `REQ-HRN-002` added. Strict type checking as the stack requires.
- `REQ-HRN-003` added. Lint and format use the maximum-strictness
  setup in the tech stack and fail on any warning.
- `REQ-HRN-004` added. The pre-commit hook runs lint and format.
- `REQ-HRN-005` added. CI enforces 100% coverage of lines,
  branches, functions, and statements.
- `REQ-HRN-006` added. Property tests assert that two builds of
  the same inputs produce the same bytes, not calendar results.
- `REQ-HRN-007` added. `tests/golden/` is the reference dataset.
  A scrape of trusted published sources writes it, with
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
  [traceability](../../_shared/traceability.md). Until a spec
  exists, REQ IDs come from this PRD. It also fails if
  `SDD/specs/001-harness-and-ci/status.md`, `SDD/AI_ROOT.md`, or
  `SDD/project/tech-stack.md` is missing. A missing spec or ADR
  does not, by itself, fail the check.
- `REQ-HRN-010` added. Generate docs when the stack defines it.
- `REQ-HRN-011` added. CI runs every stack check on each pull
  request and must pass before merge.
- `REQ-HRN-012` added. Deploy `main` only, to Cloudflare Pages
  project `naalmani`. The CI workflow MUST NOT define a preview
  deploy.
- `REQ-HRN-013` added. A minimal placeholder page proves build and
  deploy.
- `REQ-HRN-014` added. The repository uses the license named in the
  tech stack.

Status, shipped specs, and append-only PRDs:
[workflow](../../_shared/workflow.md).
