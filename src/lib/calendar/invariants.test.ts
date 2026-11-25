import fc from "fast-check";
import { describe, expect, it } from "vitest";

import { normalizeDegrees, segmentIndex } from "./angle";
import { chandrashtamamIndex } from "./day-parts";

describe("calendar invariants", () => {
  it("keeps star indexes on the 27-star circle", () => {
    fc.assert(
      fc.property(fc.integer({ max: 359_999, min: 0 }), (milliDegree) => {
        const longitude = milliDegree / 1_000;
        const index = segmentIndex(longitude, 27);
        expect(index).toBeGreaterThanOrEqual(0);
        expect(index).toBeLessThan(27);
        expect(segmentIndex(normalizeDegrees(longitude + 360), 27)).toBe(index);
        const eighth = chandrashtamamIndex(index);
        expect(eighth).toBeGreaterThanOrEqual(0);
        expect(eighth).toBeLessThan(27);
        expect(eighth).not.toBe(index);
      }),
      { numRuns: 500, seed: 20270115 },
    );
  });
});
