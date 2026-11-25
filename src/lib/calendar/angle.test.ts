import { describe, expect, it } from "vitest";

import {
  bisectSignChange,
  classifyDay,
  containedIntervals,
  forwardDistance,
  intervalAt,
  nextForwardCrossing,
  normalizeDegrees,
  overlappingIntervals,
  roundToNearestSecond,
  segmentAt,
  segmentIndex,
  signedDelta,
  walkSegments,
} from "./angle";
import { MILLISECONDS_PER_DAY } from "./constants";

const HOUR = 3_600_000;

function perDay(utcMillis: number): number {
  return (utcMillis / MILLISECONDS_PER_DAY) * 360;
}

function perHour(utcMillis: number): number {
  return (utcMillis / HOUR) * 360;
}

describe("normalizeDegrees", () => {
  it("wraps positive, negative, and exact turns", () => {
    expect(normalizeDegrees(10)).toBe(10);
    expect(normalizeDegrees(370)).toBe(10);
    expect(normalizeDegrees(-10)).toBe(350);
    expect(normalizeDegrees(-360)).toBe(0);
    expect(normalizeDegrees(0)).toBe(0);
    expect(normalizeDegrees(360)).toBe(0);
  });

  it("rejects a non-finite angle", () => {
    expect(() => normalizeDegrees(Number.NaN)).toThrow(/not finite/);
    expect(() => normalizeDegrees(Number.POSITIVE_INFINITY)).toThrow(
      /not finite/,
    );
  });
});

describe("forwardDistance and signedDelta", () => {
  it("measures the forward arc and the signed offset", () => {
    expect(forwardDistance(10, 40)).toBe(30);
    expect(forwardDistance(350, 10)).toBe(20);
    expect(forwardDistance(20, 20)).toBe(0);
    expect(signedDelta(29, 30)).toBe(-1);
    expect(signedDelta(31, 30)).toBe(1);
    expect(signedDelta(30, 30)).toBe(0);
  });
});

describe("segmentIndex", () => {
  it("numbers equal slices from zero", () => {
    expect(segmentIndex(0, 12)).toBe(0);
    expect(segmentIndex(29.999, 12)).toBe(0);
    expect(segmentIndex(30, 12)).toBe(1);
    expect(segmentIndex(359, 27)).toBe(26);
    expect(segmentIndex(-1, 27)).toBe(26);
  });

  it("rejects a bad boundary count", () => {
    expect(() => segmentIndex(0, 0)).toThrow(/positive integer/);
    expect(() => segmentIndex(0, 1.5)).toThrow(/positive integer/);
  });
});

describe("roundToNearestSecond", () => {
  it("rounds half toward positive infinity", () => {
    expect(roundToNearestSecond(1_499)).toBe(1_000);
    expect(roundToNearestSecond(1_500)).toBe(2_000);
    expect(roundToNearestSecond(2_000)).toBe(2_000);
  });

  it("rejects a non-finite instant", () => {
    expect(() => roundToNearestSecond(Number.NaN)).toThrow(/not finite/);
  });
});

describe("bisectSignChange", () => {
  it("returns an endpoint that is already the root", () => {
    expect(bisectSignChange((ms) => ms, 0, 1_000)).toBe(0);
    expect(bisectSignChange((ms) => ms - 2_000, 0, 2_000)).toBe(2_000);
  });

  it("rejects an empty window or a missing rising crossing", () => {
    expect(() => bisectSignChange((ms) => ms, 5, 5)).toThrow(/empty/);
    expect(() => bisectSignChange((ms) => ms, 5, 4)).toThrow(/empty/);
    expect(() => bisectSignChange(() => 1, 0, 5_000)).toThrow(/no sign change/);
    expect(() => bisectSignChange(() => -1, 0, 5_000)).toThrow(
      /no sign change/,
    );
  });

  it("finds an interior root to within one second", () => {
    const root = 1_600_000;
    const found = bisectSignChange((ms) => ms - root, 0, 3_000_000);
    expect(Math.abs(found - root)).toBeLessThanOrEqual(1_000);
  });

  it("returns a root that lands on a midpoint sample", () => {
    const found = bisectSignChange(
      (ms) => {
        if (ms < 1_000) {
          return -1;
        }
        if (ms === 1_000) {
          return 0;
        }
        return 1;
      },
      0,
      4_000,
    );
    expect(found).toBe(1_000);
  });
});

describe("nextForwardCrossing", () => {
  it("returns the start when the target is already there", () => {
    expect(nextForwardCrossing(perDay, 0, 0, HOUR, MILLISECONDS_PER_DAY)).toBe(
      0,
    );
  });

  it("returns a sample that lands on the target", () => {
    const targetMs = HOUR;
    expect(nextForwardCrossing(perDay, 0, 15, HOUR, MILLISECONDS_PER_DAY)).toBe(
      targetMs,
    );
  });

  it("bisects a crossing between samples", () => {
    const found = nextForwardCrossing(
      perDay,
      0,
      90,
      HOUR,
      MILLISECONDS_PER_DAY,
    );
    const expected = MILLISECONDS_PER_DAY / 4;
    expect(Math.abs(found - expected)).toBeLessThanOrEqual(1_000);
  });

  it("throws when the step or window is not positive", () => {
    expect(() => nextForwardCrossing(perDay, 0, 10, 0, HOUR)).toThrow(
      /positive/,
    );
    expect(() => nextForwardCrossing(perDay, 0, 10, HOUR, 0)).toThrow(
      /positive/,
    );
  });

  it("throws when the target is never reached", () => {
    expect(() => nextForwardCrossing(() => 10, 0, 20, HOUR, 2 * HOUR)).toThrow(
      /not found/,
    );
  });
});

describe("segmentAt and walkSegments", () => {
  const options = {
    lookbackMs: 3 * HOUR,
    maxSegmentMs: 6 * HOUR,
    stepMs: 30 * 60 * 1000,
  };

  it("walks one uniform turn as twelve abutting signs", () => {
    const spans = walkSegments(perDay, 12, 0, MILLISECONDS_PER_DAY, options);
    expect(spans).toHaveLength(12);
    expect(spans[0]?.startMs).toBe(0);
    expect(spans[11]?.endMs).toBe(MILLISECONDS_PER_DAY);
    for (let index = 0; index < spans.length; index += 1) {
      const span = spans[index];
      expect(span?.index).toBe(index);
      const previous = spans[index - 1];
      if (previous !== undefined && span !== undefined) {
        expect(span.startMs).toBe(previous.endMs);
      }
    }
  });

  it("rejects an empty range", () => {
    expect(() => walkSegments(perDay, 12, 10, 10, options)).toThrow(/empty/);
    expect(() => walkSegments(perDay, 12, 10, 9, options)).toThrow(/empty/);
  });

  it("throws when the lookback does not reach the segment start", () => {
    expect(() =>
      segmentAt(perDay, 12, 10 * MILLISECONDS_PER_DAY + 3 * HOUR, {
        lookbackMs: 0,
        maxSegmentMs: 2 * MILLISECONDS_PER_DAY,
        stepMs: 30 * 60 * 1000,
      }),
    ).toThrow(/start is after/);
  });

  it("throws when the lookback covers more than one cycle", () => {
    expect(() =>
      segmentAt(perHour, 12, 10 * HOUR, {
        lookbackMs: 3 * HOUR,
        maxSegmentMs: 2 * HOUR,
        stepMs: 60_000,
      }),
    ).toThrow(/end is before/);
  });
});

describe("interval queries", () => {
  const intervals = [
    { endMs: 100, index: 0, startMs: 0 },
    { endMs: 200, index: 1, startMs: 100 },
    { endMs: 300, index: 2, startMs: 200 },
  ];

  it("finds the half-open interval that contains an instant", () => {
    expect(intervalAt(intervals, 100).index).toBe(1);
    expect(intervalAt(intervals, 0).index).toBe(0);
  });

  it("throws when nothing contains the instant", () => {
    expect(() => intervalAt(intervals, 300)).toThrow(/no interval/);
    expect(() => intervalAt([], 0)).toThrow(/no interval/);
  });

  it("lists contained and overlapping intervals", () => {
    expect(
      containedIntervals(intervals, 100, 300).map((item) => item.index),
    ).toEqual([1, 2]);
    expect(containedIntervals(intervals, 50, 150)).toEqual([]);
    expect(
      overlappingIntervals(intervals, 150, 250).map((item) => item.index),
    ).toEqual([1, 2]);
    expect(overlappingIntervals(intervals, 300, 400)).toEqual([]);
    expect(overlappingIntervals(intervals, -10, 0)).toEqual([]);
  });

  it("classifies the sunrise phase, a skipped segment, and a repeat", () => {
    const repeated = classifyDay(intervals, 50, 90);
    expect(repeated.atSunrise.index).toBe(0);
    expect(repeated.repeatsNextDay).toBe(true);
    expect(repeated.skipped).toEqual([]);

    const skipped = classifyDay(intervals, 50, 250);
    expect(skipped.atSunrise.index).toBe(0);
    expect(skipped.repeatsNextDay).toBe(false);
    expect(skipped.skipped.map((item) => item.index)).toEqual([1]);

    const exact = classifyDay(intervals, 0, 100);
    expect(exact.repeatsNextDay).toBe(false);
    expect(exact.skipped).toEqual([]);
  });
});
