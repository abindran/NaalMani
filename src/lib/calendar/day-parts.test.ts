import fc from "fast-check";
import { describe, expect, it } from "vitest";

import {
  chandrashtamamIndex,
  eighthWindow,
  inauspiciousParts,
  soolamForWeekday,
} from "./day-parts";

describe("eighth parts", () => {
  it("tiles daylight and keeps each part equal to one eighth", () => {
    fc.assert(
      fc.property(
        fc.integer({ max: 6, min: 0 }),
        fc.integer({ max: 2_000_000_000_000, min: 0 }),
        fc.integer({ max: 16 * 3_600_000, min: 8 * 60_000 }),
        (weekday, sunrise, daylight) => {
          const sunset = sunrise + daylight;
          const parts = inauspiciousParts(weekday);
          const windows = [parts.rahu, parts.yamagandam, parts.kuligai].map(
            (part) => eighthWindow(sunrise, sunset, part),
          );
          for (const window of windows) {
            expect(window.endMs - window.startMs).toBeCloseTo(daylight / 8, 5);
            expect(window.startMs).toBeGreaterThanOrEqual(sunrise);
            expect(window.endMs).toBeLessThanOrEqual(sunset + 1e-6);
          }
          expect(
            new Set([parts.rahu, parts.yamagandam, parts.kuligai]).size,
          ).toBe(3);
          let cursor = sunrise;
          for (let part = 1; part <= 8; part += 1) {
            const window = eighthWindow(sunrise, sunset, part);
            expect(window.startMs).toBeCloseTo(cursor, 5);
            cursor = window.endMs;
          }
          expect(cursor).toBeCloseTo(sunset, 5);
        },
      ),
      { numRuns: 100, seed: 20261125 },
    );
  });

  it("uses the standard soolam table and the eighth nakshatra", () => {
    expect(soolamForWeekday(0)).toEqual({
      direction: "west",
      parigaram: "east",
    });
    expect(soolamForWeekday(1)).toEqual({
      direction: "east",
      parigaram: "west",
    });
    expect(soolamForWeekday(2)).toEqual({
      direction: "north",
      parigaram: "south",
    });
    expect(soolamForWeekday(3)).toEqual({
      direction: "north",
      parigaram: "south",
    });
    expect(soolamForWeekday(4)).toEqual({
      direction: "south",
      parigaram: "north",
    });
    expect(soolamForWeekday(5)).toEqual({
      direction: "west",
      parigaram: "east",
    });
    expect(soolamForWeekday(6)).toEqual({
      direction: "east",
      parigaram: "west",
    });
    expect(chandrashtamamIndex(0)).toBe(7);
    expect(chandrashtamamIndex(26)).toBe(6);
  });

  it("rejects a bad part, weekday, or nakshatra", () => {
    expect(() => eighthWindow(0, 8, 0)).toThrow(/1 to 8/);
    expect(() => eighthWindow(0, 8, 9)).toThrow(/1 to 8/);
    expect(() => eighthWindow(0, 8, 1.5)).toThrow(/1 to 8/);
    expect(() => eighthWindow(10, 10, 1)).toThrow(/after sunrise/);
    expect(() => eighthWindow(10, 9, 1)).toThrow(/after sunrise/);
    expect(() => inauspiciousParts(7)).toThrow(/0 to 6/);
    expect(() => inauspiciousParts(-1)).toThrow(/0 to 6/);
    expect(() => soolamForWeekday(7)).toThrow(/0 to 6/);
    expect(() => chandrashtamamIndex(-1)).toThrow(/0 to 26/);
    expect(() => chandrashtamamIndex(27)).toThrow(/0 to 26/);
    expect(() => chandrashtamamIndex(1.5)).toThrow(/0 to 26/);
  });
});
