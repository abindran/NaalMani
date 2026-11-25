# 7. Analytics stays off unless a token is set

## Status

Accepted on 25 November 2026.

## Context

Cloudflare Web Analytics needs a site token. The token must not be committed. The two production builds also have to match byte for byte.

## Decision

`PUBLIC_CF_BEACON_TOKEN` is read at build time. An empty or missing value omits the beacon. A value may contain only letters, digits, `_`, and `-`. The owner sets it in the host's environment, not in git.

## Consequences

The repository build has no analytics request. A deploy that sets the token produces different HTML from this repository's `check:repro` hash, which is expected.
