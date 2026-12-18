# Tasks: 2027 calendar dataset

## Source spec

`SDD/specs/002-2027-calendar-dataset/spec.md`

## Tasks

- [x] T1. `REQ-DATA-001`. Copy the 365 audited JSON files into
  `data/2027/`.
- [x] T2. `REQ-DATA-004`. Normalize the sixteen days with
  space-separated or concatenated `rasi_chart` cells to
  newline-separated planet abbreviations.
- [x] T3. `REQ-DATA-001` `REQ-DATA-002` `REQ-DATA-003`
  `REQ-DATA-004` `REQ-DATA-005`. Add tests per
  [traceability](../../_shared/traceability.md).
- [x] T4. Run `ruff check naalmani tests` and
  `python -m unittest discover -s tests -v`.
