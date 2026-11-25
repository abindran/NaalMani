# 3. Thiyajyam offsets stay empty

## Status

Accepted on 25 November 2026.

## Context

The offset file must be derived from collected timings. The 15 January sheet prints `தியாஜ் 03.00` on the same line as the nakshatra. It does not print a start clock and an end clock. The same sheet's nakshatra clock is hours away from the ephemeris, so a 27-row table fitted to that one figure would not be a measurement.

## Decision

Leave `data/manual/thiyajyam-offsets.json` at `pending`. Do not invent the 27 numbers.

## Consequences

Every day record keeps `"thiyajyam": { "status": "pending" }` until a later collection prints a real range for each star.
