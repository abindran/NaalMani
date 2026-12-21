---
status: Approved
---

# Plan: GitHub Actions CI/CD

## Source spec

`SDD/specs/010-github-actions-ci-cd/spec.md`

## Approach

1. Add `[project.optional-dependencies] dev` with `ruff==0.8.6` so
   CI can `pip install -e ".[dev]"`.
2. Author `.github/workflows/ci.yml` with the required triggers,
   concurrency, permissions, and parallel `python-checks` /
   `design-lint` jobs.
3. Author `.github/workflows/deploy.yml` with path-filtered `main`
   push + `workflow_dispatch`, `deploy-production` concurrency,
   credential guard, `cloudflare/wrangler-action@v3` with
   `wranglerVersion: "4"`, and curl smoke checks. Leave
   `wrangler.jsonc` bindings and routes unchanged.
4. Update `SDD/project/tech-stack.md`,
   `SDD/_shared/skills/git/SKILL.md` Release section,
   `SDD/_shared/traceability.md`, and
   `SDD/_shared/skills/bootstrap-harness/SKILL.md` so docs match
   main-branch deploy and the new CI gate.
5. Add `tests/test_cicd_workflows.py` that parses workflow YAML
   with the standard library only (no PyYAML dependency), asserts
   triggers / permissions / concurrency / commands, and locks the
   `wrangler.jsonc` contract.
6. Run unittest, Ruff, and design.md lint locally; open one PR
   against `main`.

## Risks

- `CLOUDFLARE_API_TOKEN` / `CLOUDFLARE_ACCOUNT_ID` may be unset on
  the first merge; the guard must fail clearly on
  `abindran/NaalMani` while staying fork-friendly.
- Path filters mean pure Python/docs commits skip deploy — that is
  intentional.
- Replacing tag-only production deploy in the git skill must stay
  scoped to this static site; version tagging rules for release
  numbering remain owner-controlled.

`status` values and transitions: [workflow](../../_shared/workflow.md).
