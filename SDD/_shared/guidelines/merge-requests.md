# Merge requests

- Every pull request uses this repository's pull request template.
- `bugfix__` and `hotfix__` branches use the bug-fix template:
  `?template=bugfix.md`.
- Other branches use the default template.
- The default template has Spec, Summary, QA, Help doc, and Mobile.
- The bug-fix template has Spec, Summary, Current behavior, Expected
  behavior, Root cause, QA, and Help doc.
- QA lists the spec's Given/When/Then scenarios. It does not link out
  to a separate use-case document.
- Root cause names the pull request that introduced the bug, when that
  is known.
- Every pull request targets `main`.
- The continuous integration pipeline must pass before merge.
- Comments stay minimal.
