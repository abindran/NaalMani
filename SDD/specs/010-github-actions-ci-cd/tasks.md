# Tasks: GitHub Actions CI/CD

## Source spec

`SDD/specs/010-github-actions-ci-cd/spec.md`

## Tasks

- [x] T1. `REQ-CICD-001` `REQ-CICD-005`. Add `[dev]` extras with
      Ruff 0.8.6; update tech-stack, git Release, traceability,
      and bootstrap-harness for CI + main deploy.
- [x] T2. `REQ-CICD-001`. Add `.github/workflows/ci.yml`.
- [x] T3. `REQ-CICD-002` `REQ-CICD-003`. Add
      `.github/workflows/deploy.yml`; leave `wrangler.jsonc`
      intact.
- [x] T4. `REQ-CICD-004`. Add `tests/test_cicd_workflows.py`.
- [x] T5. `REQ-CICD-001` `REQ-CICD-002` `REQ-CICD-003`
      `REQ-CICD-004`. Run unittest, Ruff, and design.md lint;
      open PR against `main`.
