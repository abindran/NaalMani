---
status: Approved
---

# Status

File: `SDD/specs/014-readme-and-search/status.md`.

`status` values and transitions: [workflow](../../_shared/workflow.md).

## Phase

Current phase: Verify

Fresh-context document and code reviews Pass. Ready for pull
request.

## Approvals

| Date | Gate | Owner's words |
| --- | --- | --- |
| 2026-12-21 | PRD, Spec, Plan, end-to-end | "Owner approved end-to-end implementation — do NOT pause at intermediate PRD/Spec/Plan approval gates. Keep SDD and code strictly in sync." |

## Review

### Document review (PRD, Spec, Plan, Design)

| Severity | Where | Finding | Resolution |
| --- | --- | --- | --- |
| Should-fix | `spec` REQ-SEARCH-002 placeholder | `data-i18n-title` is not placeholder | Require `data-i18n-placeholder` + English default placeholder. |
| Should-fix | `spec` REQ-SEARCH-002 keywords | Transliteration GWT without row keyword contract | Require `data-search` from REQ-SEARCH-001 keyword set + substring match rule. |
| Should-fix | `spec` REQ-SEARCH-001 shape | Array-or-object ambiguity | Lock top-level JSON array. |
| Should-fix | `spec` REQ-SEARCH-004 SW | Soft OR vs PRECACHE | Require PRECACHE of `/search/` + index, bump CACHE_NAME, `.json` static asset. |
| Should-fix | `plan` classification | “directory/ICS” misleading | Use directory / `MUHURTHAM_CATEGORIES` only. |
| Nit | `prd` path wording | `/day/` vs `/YYYY-MM-DD/` | Clarified to `/YYYY-MM-DD/`. |
| Nit | empty month blocks | Optional untestable | Made required hide/restore behavior. |

Verdict: Pass

### Code review (implementation)

| Severity | Where | Finding | Resolution |
| --- | --- | --- | --- |
| Should-fix | `site.js` match | Non-ASCII branch skipped ASCII case-fold | Unified `haystackMatches` with exact then casefold. |
| Should-fix | `site.js` result href | Index href not allowlisted | Allowlist `/YYYY-MM-DD/` before assigning `card.href`. |
| Should-fix | `test_search_and_readme` | Weak SW `.json` / cache bump asserts | Assert CACHE_NAME `naalmani-v1-014`, PRECACHE URLs, and `.json` in static matcher. |
| Nit | alias duplicates | Redundant Tamil-month aliases | Deduped. |
| Nit | `/search/` loading cue | Visible with JS off | Accepted progressive-enhancement cue. |

Verdict: Pass

## Validation

Each check is one of `local`, `CI`, `unavailable`, or `not applicable`.

| Check | Record |
| --- | --- |
| npx @google/design.md lint SDD/design/DESIGN.md | local (0 errors, 0 warnings) |
| ruff check naalmani tests | local |
| python3 -m unittest discover -s tests -v | local (142 tests OK, 1 skipped) |

NEVER record a check as passed that did not run.
