# 1. True Chitra and a sunset month start

## Status

Accepted on 25 November 2026.

## Context

Phase 2 left the ayanamsa and the Tamil month rule as switches. The muhurtham pages on tamildailycalendar.com print a Tamil day number beside each English date. Counting back that number gives the month start.

Sunrise matches Thai 1 on 15 January and misses the later months. The civil date of the sankranti matches those later months and makes 14 January Thai 1. The pages make 15 January Thai 1, because Makara sankranti is after sunset on the 14th.

## Decision

Use True Chitra and start the Tamil month on the first civil date whose sunset is at or after the sankranti.

True Chitra is about 0.016 degrees from Lahiri here. Nakshatra ends move by about two minutes. Thithi does not move. The Mithuna sankranti then falls a few seconds before Chennai sunset, so Aani 1 is 15 June in Chennai, which is the date the pages use. Colombo, Jaffna, Singapore, and Kuala Lumpur have an earlier sunset, so Aani 1 is 16 June there.

## Consequences

`data/astronomy.json` records the choice. Regenerating 2027 applies it to every city. A day is not edited on its own.
