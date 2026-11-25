import { describe, expect, it } from "vitest";

import { normalizeDegrees } from "./angle";
import { MILLISECONDS_PER_DAY } from "./constants";
import { lagnaTimetable } from "./lagna";
import { naazhigaiParts } from "./naazhigai";

describe("lagnaTimetable", () => {
  it("keeps Mesham for 80 minutes when it is at 10 degrees", () => {
    const sunrise = 10_000_000_000;
    const read = (utcMillis: number) =>
      normalizeDegrees(
        10 + ((utcMillis - sunrise) / MILLISECONDS_PER_DAY) * 360,
      );
    const table = lagnaTimetable(read, sunrise);
    expect(table.atSunrise).toBe(0);
    expect(table.spans).toHaveLength(12);
    const first = table.spans[0];
    expect(first).toBeDefined();
    if (first !== undefined) {
      expect(
        Math.abs(first.endMs - first.startMs - 80 * 60 * 1000),
      ).toBeLessThanOrEqual(1000);
      expect(naazhigaiParts(first.endMs - first.startMs)).toEqual({
        naazhigai: 3,
        remainderSeconds: 0,
        vinazhigai: 20,
      });
    }
    const backToMesham = sunrise + (350 / 360) * MILLISECONDS_PER_DAY;
    expect(
      Math.abs((table.spans[11]?.endMs ?? 0) - backToMesham),
    ).toBeLessThanOrEqual(1000);
    for (let index = 0; index < 12; index += 1) {
      expect(table.spans[index]?.index).toBe(index);
    }
  });

  it("throws when the ascendant does not advance", () => {
    expect(() => lagnaTimetable(() => 10, 0)).toThrow(/not found/);
  });
});
