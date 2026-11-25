# 8. No daily rebuild

## Status

Accepted on 25 November 2026.

## Context

A calendar site often rebuilds every night so "today" can change. Naalmani already has one file per date in 2027. The build is required to ignore the host clock, and two builds of the same commit must match.

## Decision

There is no cron and no scheduled workflow. Publishing is a merge to `main`. The today page picks the date in the browser.

## Consequences

Nothing changes on the site at midnight unless someone merges. That is intentional. A later year is a new set of data, not a nightly job.
