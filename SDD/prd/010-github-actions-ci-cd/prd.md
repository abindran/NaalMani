---
status: Approved
supersedes: []
---

# PRD: GitHub Actions CI/CD

## Problem

Pull requests and merges to `main` have no automated lint, unit
test, or design.md gate. Operators deploy
`https://naalmani.uyil.org` by hand with `wrangler deploy`, so
`web/` changes can land on `main` without a production update or a
post-deploy smoke check. Status files already record GitHub Actions
as unavailable or not applicable.

## Users

Contributors opening pull requests, and the owner merging to
`main` and expecting the public static site to stay current.

## Goals

- Run Ruff, unittest, and `@google/design.md` lint on every pull
  request to `main`, every push to `main`, and on manual dispatch.
- Auto-deploy Cloudflare Workers Static Assets when `web/` (or
  related deploy config) changes on `main`, then smoke-check key
  public URLs.
- Keep workflow permissions minimal (`contents: read`), cancel
  stale PR CI runs, and never cancel an in-flight production
  deploy.
- Prove the workflows and `wrangler.jsonc` contract with unit
  tests that do not add a YAML dependency.

## Non-goals

- Cloudflare build steps that regenerate pages at deploy time.
- Paid self-hosted runners or private-repo minute budgeting (the
  repository is public).
- Replacing local operator `wrangler deploy` for ad-hoc checks.
- Adding PyYAML or other new runtime dependencies for tests.
- Browser / Playwright CI, Chrome sheet capture, or full WebP
  rebuild in CI.

## Changes

- `REQ-CICD-001` added. Continuous integration workflow
  `.github/workflows/ci.yml` runs on `pull_request` to `main`,
  `push` to `main`, and `workflow_dispatch`, with concurrency that
  cancels in-progress runs except on `main`, minimal
  `contents: read` permissions, parallel `python-checks` (Ruff +
  unittest after `pip install -e ".[dev]"`) and `design-lint`
  (`npx --yes @google/design.md lint SDD/design/DESIGN.md`).
- `REQ-CICD-002` added. Deploy workflow
  `.github/workflows/deploy.yml` runs on `push` to `main` for
  `web/**`, `wrangler.jsonc`, and the workflow itself, plus
  `workflow_dispatch`; uses a single `deploy-production`
  concurrency group with `cancel-in-progress: false`; deploys with
  official Wrangler action or `wrangler deploy` using
  `CLOUDFLARE_API_TOKEN` and `CLOUDFLARE_ACCOUNT_ID`; smoke-checks
  production URLs;   guards forks missing Cloudflare secrets while
  failing loudly on `abindran/NaalMani` when secrets
  are missing or a real deploy fails.
- `REQ-CICD-003` added. `wrangler.jsonc` keeps Worker name
  `naalmani`, `compatibility_date` `2026-12-18`, assets directory
  `web` with `not_found_handling` `404-page`, and existing custom
  domain routes.
- `REQ-CICD-004` added. Unit tests under `tests/` assert both
  workflows exist, parse without an external YAML package, and
  encode the required triggers, permissions, concurrency, and
  commands; also assert the `wrangler.jsonc` contract.
- `REQ-CICD-005` added. Tech stack, git release notes,
  traceability, and bootstrap-harness record that CI is the
  merge gate and that production static-site deploy follows
  `deploy.yml` on `main` (replacing tag-only production deploy
  for this site).

Owner approval (end-to-end): "Implement feature
`010-github-actions-ci-cd` … DO NOT stop at intermediate PRD/Spec
approval gates. Author the complete SDD docs AND implement, test,
verify, and open a single clean PR against `main` (do not merge)."

Status, shipped specs, and append-only PRDs: [workflow](../../_shared/workflow.md).
