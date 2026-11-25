# 6. Static search instead of Pagefind

## Status

Accepted on 25 November 2026.

## Context

The page plan asked for Pagefind so search needs no server. The site also has to build twice to the same bytes. A generated search index from an external tool can include timestamps or file order that changes between builds.

## Decision

Search is a list of festival and holiday titles written into the page. It filters in the browser. `பொங்கல்` finds Thai Pongal.

## Consequences

The index only covers festivals and holidays, not every paragraph of Rasi Palan. That can be widened later without a server.
