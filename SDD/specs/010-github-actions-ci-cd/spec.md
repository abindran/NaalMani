---
status: Approved
---

# Spec: GitHub Actions CI/CD

This file holds the contract for continuous integration and
Cloudflare Workers auto-deploy. Follow
[workflow](../../_shared/workflow.md).

## Source PRD

`SDD/prd/010-github-actions-ci-cd/prd.md`

## Requirements

Follow [requirements format](../../_shared/requirements-format.md).

### REQ-CICD-001

WHEN a pull request targets `main`, a push lands on `main`, or
`workflow_dispatch` runs the CI workflow, the system shall run
`.github/workflows/ci.yml` with:

1. Minimal permissions `contents: read`.
2. Concurrency group keyed by workflow and ref, with
   `cancel-in-progress: ${{ github.ref != 'refs/heads/main' }}`.
3. Parallel job `python-checks` on `ubuntu-latest` that installs
   Python matching `requires-python` in `pyproject.toml` (≥ 3.11),
   installs the package with dev extras via `pip install -e ".[dev]"`,
   runs `ruff check naalmani tests`, and runs
   `python3 -m unittest discover -s tests -v`.
4. Parallel job `design-lint` on `ubuntu-latest` with Node LTS that
   runs `npx --yes @google/design.md lint SDD/design/DESIGN.md` and
   fails on any error or warning.
5. Dev extras in `pyproject.toml` that include Ruff 0.8.6 so the
   CI install command resolves.

- Given a pull request to `main`
- When CI starts
- Then both `python-checks` and `design-lint` run with
  `contents: read` and cancel any prior in-progress run for that
  PR ref
- Given a push to `main`
- When CI starts
- Then the same jobs run and do not cancel other `main` runs via
  `cancel-in-progress: false` for that ref expression
- Given `pyproject.toml` and the CI workflow
- When `python-checks` installs dependencies
- Then it uses `pip install -e ".[dev]"` and Ruff 0.8.6 is
  available for `ruff check naalmani tests`

### REQ-CICD-002

WHEN `web/**`, `wrangler.jsonc`, or `.github/workflows/deploy.yml`
changes on a push to `main`, or when `workflow_dispatch` runs the
deploy workflow, the system shall run
`.github/workflows/deploy.yml` with:

1. Minimal permissions `contents: read`.
2. Concurrency group `deploy-production` with
   `cancel-in-progress: false`.
3. A credential guard: IF `CLOUDFLARE_API_TOKEN` or
   `CLOUDFLARE_ACCOUNT_ID` is unset on a fork, THEN the job
   prints a clear skip message and does not attempt deploy; IF
   the repository is `abindran/NaalMani` and either secret is
   missing or the deploy fails, THEN the job fails loudly.
4. A deploy step using `cloudflare/wrangler-action@v3` (or
   equivalent `npx wrangler deploy`) with
   `CLOUDFLARE_API_TOKEN` and `CLOUDFLARE_ACCOUNT_ID` from
   repository secrets, and `wranglerVersion: "4"` (or another
   Wrangler v4 pin such as `4.x`) so the action installs
   Wrangler 4 and can read `wrangler.jsonc` Workers Static
   Assets config. Wrangler 3 does not support that config
   shape and fails with a missing entry-point error.
5. A post-deploy smoke check that each of these URLs returns
   HTTP 200:
   - `https://naalmani.uyil.org/`
   - `https://naalmani.uyil.org/monthly/`
   - `https://naalmani.uyil.org/sitemap.xml`
   - `https://naalmani.uyil.org/downloads/naalmani-2027-monthly.pdf`

- Given a push to `main` that changes `web/index.html`
- When the deploy workflow runs with secrets present
- Then Wrangler 4 deploys the Worker from `wrangler.jsonc` and
  the four smoke URLs return 200
- Given a fork without `CLOUDFLARE_API_TOKEN` or
  `CLOUDFLARE_ACCOUNT_ID`
- When the deploy workflow runs
- Then the job prints that the secrets are not configured and
  skips deploy without a cryptic failure
- Given `abindran/NaalMani` `main` with secrets present and a
  Wrangler error
- When the deploy step fails
- Then the workflow fails

### REQ-CICD-003

The system shall keep `wrangler.jsonc` with:

- `name`: `naalmani`
- `compatibility_date`: `2026-12-18`
- `assets.directory`: `web` (or `./web`)
- `assets.not_found_handling`: `404-page`
- Existing `routes` entry for `naalmani.uyil.org` with
  `custom_domain: true`

Deploy automation MUST NOT remove or rewrite those bindings or
routes.

- Given the repository root
- When `wrangler.jsonc` is read
- Then name, compatibility date, assets directory,
  `not_found_handling`, and the custom domain route remain as
  above

### REQ-CICD-004

WHEN tests for this feature run, the system shall prove under
`tests/` without requiring PyYAML as a project dependency that:

1. `.github/workflows/ci.yml` and `.github/workflows/deploy.yml`
   exist and parse as structured workflow documents.
2. CI declares the required triggers, `contents: read`,
   concurrency cancel expression, `ruff check`, unittest discover,
   and `@google/design.md lint`.
3. Deploy declares the required triggers and path filters,
   `contents: read`, `deploy-production` concurrency with
   `cancel-in-progress: false`, Wrangler deploy usage with
   `wranglerVersion` set to Wrangler v4 (`"4"` or `4.x`),
   credential guard messaging, and the four smoke URLs.
4. `wrangler.jsonc` satisfies `REQ-CICD-003`.

Each assertion method name carries `[REQ-CICD-00N]` per
[traceability](../../_shared/traceability.md).

- Given the committed tree
- When CI/CD unit tests run
- Then both workflows parse, encode the required commands and
  guards, and `wrangler.jsonc` keeps the Worker contract

### REQ-CICD-005

WHEN project docs are updated for this feature, the system shall
record that:

1. GitHub Actions CI is the merge gate (Ruff, unittest,
   design.md lint).
2. Production static-site deploy for `https://naalmani.uyil.org`
   runs from `.github/workflows/deploy.yml` on qualifying pushes
   to `main` (and manual dispatch), not from a tag-only release
   path, and tech-stack records that the deploy action sets
   `wranglerVersion: "4"` for `wrangler.jsonc` Workers Static
   Assets.
3. Traceability notes that CI is implemented.
4. Bootstrap harness release/deploy steps match the git skill and
   tech stack (CI workflow + `deploy.yml` on `main`, no
   tag-only release-workflow bypass requirement).

- Given `SDD/project/tech-stack.md`,
  `SDD/_shared/skills/git/SKILL.md`,
  `SDD/_shared/traceability.md`, and
  `SDD/_shared/skills/bootstrap-harness/SKILL.md`
- When those docs are read after this feature
- Then they describe CI as present and production web deploy via
  `deploy.yml` on `main` with Wrangler v4 pinned, and
  bootstrap-harness does not require a removed tag-only release
  workflow

## Out of scope

Cloudflare page regeneration at deploy time. Playwright or Chrome
sheet capture in CI. Private-runner minute policy. Adding PyYAML
to project dependencies.

## Open questions

None. Owner approved end-to-end implementation of this feature.

`status` values and transitions: [workflow](../../_shared/workflow.md).
