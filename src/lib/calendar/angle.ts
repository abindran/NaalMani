import { MILLISECONDS_PER_DAY, ROOT_TOLERANCE_MS } from "./constants";

export interface IndexedInterval {
  endMs: number;
  index: number;
  startMs: number;
}

export interface WalkOptions {
  lookbackMs: number;
  maxSegmentMs: number;
  stepMs: number;
}

export function normalizeDegrees(value: number): number {
  if (!Number.isFinite(value)) {
    throw new Error("angle is not finite");
  }
  const turns = value % 360;
  if (turns < 0) {
    return turns + 360;
  }
  if (turns === 0) {
    return 0;
  }
  return turns;
}

export function forwardDistance(from: number, to: number): number {
  return normalizeDegrees(to - from);
}

export function signedDelta(longitude: number, target: number): number {
  return normalizeDegrees(longitude - target + 180) - 180;
}

export function segmentIndex(longitude: number, boundaries: number): number {
  if (!Number.isInteger(boundaries) || boundaries < 1) {
    throw new Error("boundary count must be a positive integer");
  }
  return Math.floor((normalizeDegrees(longitude) / 360) * boundaries);
}

export function roundToNearestSecond(utcMillis: number): number {
  if (!Number.isFinite(utcMillis)) {
    throw new Error("instant is not finite");
  }
  return Math.round(utcMillis / 1000) * 1000;
}

export function bisectSignChange(
  sign: (utcMillis: number) => number,
  startMs: number,
  endMs: number,
): number {
  if (!(endMs > startMs)) {
    throw new Error("bisect window is empty");
  }
  let low = startMs;
  let high = endMs;
  const lowSign = sign(low);
  if (lowSign === 0) {
    return roundToNearestSecond(low);
  }
  const highSign = sign(high);
  if (highSign === 0) {
    return roundToNearestSecond(high);
  }
  if (lowSign > 0 || highSign < 0) {
    throw new Error("no sign change");
  }
  while (high - low > ROOT_TOLERANCE_MS) {
    const mid = low + Math.floor((high - low) / 2);
    const midSign = sign(mid);
    if (midSign === 0) {
      return roundToNearestSecond(mid);
    }
    if (midSign < 0) {
      low = mid;
    } else {
      high = mid;
    }
  }
  return roundToNearestSecond((low + high) / 2);
}

export function nextForwardCrossing(
  read: (utcMillis: number) => number,
  startMs: number,
  target: number,
  stepMs: number,
  maxMs: number,
): number {
  if (!(stepMs > 0) || !(maxMs > 0)) {
    throw new Error("step and window must be positive");
  }
  const targetNorm = normalizeDegrees(target);
  let cursor = startMs;
  const limit = startMs + maxMs;
  let distance = forwardDistance(normalizeDegrees(read(cursor)), targetNorm);
  if (distance === 0) {
    return roundToNearestSecond(cursor);
  }
  while (cursor < limit) {
    const next = Math.min(cursor + stepMs, limit);
    const nextDistance = forwardDistance(
      normalizeDegrees(read(next)),
      targetNorm,
    );
    if (nextDistance === 0) {
      return roundToNearestSecond(next);
    }
    if (nextDistance > distance + 1) {
      return bisectSignChange(
        (instant) => signedDelta(normalizeDegrees(read(instant)), targetNorm),
        cursor,
        next,
      );
    }
    cursor = next;
    distance = nextDistance;
  }
  throw new Error("crossing not found");
}

export function segmentAt(
  read: (utcMillis: number) => number,
  boundaries: number,
  atMs: number,
  options: WalkOptions,
): IndexedInterval {
  const index = segmentIndex(read(atMs), boundaries);
  const span = 360 / boundaries;
  const startLongitude = normalizeDegrees(index * span);
  const endLongitude = normalizeDegrees((index + 1) * span);
  const startMs = nextForwardCrossing(
    read,
    atMs - options.lookbackMs,
    startLongitude,
    options.stepMs,
    options.lookbackMs + options.maxSegmentMs,
  );
  if (startMs > atMs) {
    throw new Error("segment start is after the instant");
  }
  const endMs = nextForwardCrossing(
    read,
    startMs + ROOT_TOLERANCE_MS,
    endLongitude,
    options.stepMs,
    options.maxSegmentMs,
  );
  if (endMs <= atMs) {
    throw new Error("segment end is before the instant");
  }
  return { endMs, index, startMs };
}

export function walkSegments(
  read: (utcMillis: number) => number,
  boundaries: number,
  fromMs: number,
  toMs: number,
  options: WalkOptions,
): IndexedInterval[] {
  if (!(toMs > fromMs)) {
    throw new Error("empty range");
  }
  const first = segmentAt(read, boundaries, fromMs, options);
  const spans = [first];
  let previous = first;
  while (previous.endMs < toMs) {
    const index = (previous.index + 1) % boundaries;
    const endLongitude = normalizeDegrees(((index + 1) * 360) / boundaries);
    const endMs = nextForwardCrossing(
      read,
      previous.endMs + ROOT_TOLERANCE_MS,
      endLongitude,
      options.stepMs,
      options.maxSegmentMs,
    );
    const next = { endMs, index, startMs: previous.endMs };
    spans.push(next);
    previous = next;
  }
  return spans;
}

export function intervalAt(
  intervals: readonly IndexedInterval[],
  instant: number,
): IndexedInterval {
  const found = intervals.find(
    (item) => item.startMs <= instant && instant < item.endMs,
  );
  if (found === undefined) {
    throw new Error("no interval contains the instant");
  }
  return found;
}

export function containedIntervals(
  intervals: readonly IndexedInterval[],
  startMs: number,
  endMs: number,
): IndexedInterval[] {
  return intervals.filter(
    (item) => item.startMs >= startMs && item.endMs <= endMs,
  );
}

export function overlappingIntervals(
  intervals: readonly IndexedInterval[],
  startMs: number,
  endMs: number,
): IndexedInterval[] {
  return intervals.filter(
    (item) => item.startMs < endMs && item.endMs > startMs,
  );
}

export function classifyDay(
  intervals: readonly IndexedInterval[],
  sunriseMs: number,
  nextSunriseMs: number,
): {
  atSunrise: IndexedInterval;
  repeatsNextDay: boolean;
  skipped: IndexedInterval[];
} {
  const atSunrise = intervalAt(intervals, sunriseMs);
  const skipped = containedIntervals(
    intervals,
    sunriseMs,
    nextSunriseMs,
  ).filter((item) => item.startMs !== atSunrise.startMs);
  return {
    atSunrise,
    repeatsNextDay: atSunrise.endMs > nextSunriseMs,
    skipped,
  };
}

export const LUNAR_WALK: WalkOptions = {
  lookbackMs: 5 * MILLISECONDS_PER_DAY,
  maxSegmentMs: 4 * MILLISECONDS_PER_DAY,
  stepMs: 6 * 60 * 60 * 1000,
};

export const SOLAR_WALK: WalkOptions = {
  lookbackMs: 45 * MILLISECONDS_PER_DAY,
  maxSegmentMs: 45 * MILLISECONDS_PER_DAY,
  stepMs: MILLISECONDS_PER_DAY,
};
