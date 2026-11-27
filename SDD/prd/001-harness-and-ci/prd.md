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
- CI enforces the stack's coverage threshold. The percent is an
  open question. This PRD MUST NOT choose it.
- Property tests assert that two builds of the same inputs
  produce the same bytes. They do not assert calendar results.
- Golden-file tests: `REQ-HRN-007`.
- End-to-end cases: `REQ-HRN-008`.
- Traceability: `REQ-HRN-009`.
- Doc generation when the stack defines it.
- CI: `REQ-HRN-011`.
- `main` deploys to the host named in the tech stack.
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

- What coverage threshold percent must CI enforce?
- Which Playwright browsers must run?
- Must each pull request get a preview deploy?
- What is the Cloudflare Pages project name?

## Changes

- `REQ-HRN-001` added. Scaffold the app from the tech stack, with
  pins, a lockfile, and frozen installs. Exclude the ephemeris and
  the UI design sections named in the non-goals.
- `REQ-HRN-002` added. Strict type checking as the stack requires.
- `REQ-HRN-003` added. Lint and format fail on any warning.
- `REQ-HRN-004` added. The pre-commit hook runs lint and format.
- `REQ-HRN-005` added. CI enforces the coverage threshold. The
  percent stays an open question.
- `REQ-HRN-006` added. Property tests assert that two builds of
  the same inputs produce the same bytes, not calendar results.
- `REQ-HRN-007` added. Golden-file tests run in CI against the
  reference dataset named in the tech stack.
- `REQ-HRN-008` added. End-to-end YAML cases under `tests/e2e/cases/`
  have no selectors or code. They are schema-validated. One runner
  maps step names and check names to page-object methods. They use
  the stack's locator limits, carry a REQ id, and fail on an
  unknown step.
- `REQ-HRN-009` added. The traceability check follows
  [traceability](../../_shared/traceability.md), so an untested
  REQ ID or an orphan test fails. It also fails if
  `SDD/specs/001-harness-and-ci/status.md`, `SDD/AI_ROOT.md`, or
  `SDD/project/tech-stack.md` is missing. It does not fail for a
  missing spec or a missing ADR.
- `REQ-HRN-010` added. Generate docs when the stack defines it.
- `REQ-HRN-011` added. CI runs every stack check on each pull
  request and must pass before merge.
- `REQ-HRN-012` added. Deploy `main` to the stack's host.
- `REQ-HRN-013` added. A minimal placeholder page proves build and
  deploy.
- `REQ-HRN-014` added. The repository uses the license named in the
  tech stack.

Status, shipped specs, and append-only PRDs: [workflow](../../_shared/workflow.md).
