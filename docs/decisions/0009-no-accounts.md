# 9. No accounts in the shipped site

## Status

Accepted on 25 November 2026.

## Context

The calendar is a set of files. People have asked, in the phase plan, about offline use, a database, ads, and payments. Those last three need an account or a third party. The first does not.

## Decision

The shipped site can be installed as a small offline cache, and it can download one 2027 calendar file. It does not grow an account, a D1 database, AdSense, or Razorpay. Those stay in [docs/plans/paid-features.md](../plans/paid-features.md) until a separate decision builds them outside the static pages.

## Consequences

Visited pages can open again without a network. The first visit still needs the network. The calendar file is a fixed ICS export of the festivals and holidays, with one timestamp for every event so the build stays repeatable.
