import { nextForwardCrossing, normalizeDegrees, segmentIndex } from "./angle";

export interface LagnaSpan {
  endMs: number;
  index: number;
  startMs: number;
}

const LAGNA_STEP_MS = 10 * 60 * 1000;
const LAGNA_MAX_MS = 6 * 60 * 60 * 1000;

export function lagnaTimetable(
  read: (utcMillis: number) => number,
  sunriseMs: number,
): { atSunrise: number; spans: LagnaSpan[] } {
  let index = segmentIndex(read(sunriseMs), 12);
  const atSunrise = index;
  let cursor = sunriseMs;
  const spans: LagnaSpan[] = [];
  for (let step = 0; step < 12; step += 1) {
    const boundary = normalizeDegrees((index + 1) * 30);
    const endMs = nextForwardCrossing(
      read,
      cursor,
      boundary,
      LAGNA_STEP_MS,
      LAGNA_MAX_MS,
    );
    spans.push({ endMs, index, startMs: cursor });
    index = (index + 1) % 12;
    cursor = endMs;
  }
  return { atSunrise, spans };
}
