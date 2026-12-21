---
status: Approved
---

# Status

File: `SDD/specs/011-web-i18n-en-ta/status.md`.

`status` values and transitions: [workflow](../../_shared/workflow.md).

## Phase

Current phase: Verify

Fresh-context review Should-fix items resolved (query visit-scoped
persist, REQ-I18N-004 empty/count wording removed, binary-unchanged
test strengthened, tasks checked). Ready for pull request.

## Approvals

| Date | Gate | Owner's words |
| --- | --- | --- |
| 2026-12-21 | PRD, Spec, Plan, end-to-end | "I think the button can be in English by default. With an option to change it to tamil . English by default and i18n available in Tamil" — and the task instruction: approved end-to-end — DO NOT stop at intermediate PRD/Spec approval gates; keep SDD & code strictly in sync and open a clean PR against `main`, do not merge |

## Review

### Document review (PRD, Spec, Plan, Design)

| Severity | Where | Finding | Resolution |
| --- | --- | --- | --- |
| Should-fix | `spec` REQ-I18N-004 empty/count | Labels required but no such chrome | Removed empty/count from PRD/spec; filters + headings only. |
| Should-fix | `spec` REQ-I18N-003 query persist | Query vs persist conflict | Spec: `?lang=` visit-scoped; toggle click persists. |
| Nit | `tasks.md` unchecked | Tasks still open | Marked T1–T7 done. |
| Nit | PRD intro copy | No directory intro | Dropped intro wording. |

Verdict: Pass

### Code review (implementation)

| Severity | Where | Finding | Resolution |
| --- | --- | --- | --- |
| Should-fix | `site.js` applyLang | `?lang=` overwrote localStorage | Persist only on toggle click; query applies without write. |
| Should-fix | `test_web_i18n` REQ-I18N-005 | Only asserted files exist | HTML-only rebuild asserts WebP/PDF bytes unchanged. |
| Should-fix | `test_web_i18n` REQ-I18N-003 | Query/persist GWTs source-only | Asserts `applyLang(..., !queryLang)` and click persist. |
| Nit | mobile toggle stack | Below nav on narrow | Documented in web-shell layout. |
| Nit | ta `root.open` | Kept English `/ Open` | Tamil-only `தொடங்க`. |

Verdict: Pass

## Validation

Each check is one of `local`, `CI`, `unavailable`, or `not applicable`.

| Check | Record |
| --- | --- |
| npx @google/design.md lint SDD/design/DESIGN.md | local (0 errors, 0 warnings) |
| ruff check naalmani tests | local |
| python3 -m unittest discover -s tests -v | local (114 tests OK, 1 skipped) |

NEVER record a check as passed that did not run.
