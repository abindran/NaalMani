import { describe, expect, it } from "vitest";

import {
  ARUNODAYA_BEFORE_SUNRISE_MS,
  PRADOSHA_BEFORE_SUNSET_MS,
} from "./constants";
import { isAmavasai, isEkadashi } from "./elements";
import {
  ekadashiObservance,
  karthigaiObservance,
  pradoshamObservance,
  sashtiObservance,
  thithiObservance,
} from "./special";

const span = (index: number, startMs: number, endMs: number) => ({
  endMs,
  index,
  startMs,
});

describe("special days", () => {
  it("assigns thithi observances at sunrise or when the thithi is skipped", () => {
    const sunrise = span(29, 0, 100);
    expect(thithiObservance(sunrise, [], isAmavasai)).toEqual({
      observed: true,
      paksha: "krishna",
      rule: "sunrise",
    });
    expect(thithiObservance(span(10, 0, 100), [], isAmavasai)).toEqual({
      observed: false,
      paksha: null,
      rule: null,
    });
    expect(
      thithiObservance(
        span(1, 0, 50),
        [span(14, 50, 80), span(29, 80, 100)],
        isAmavasai,
      ),
    ).toEqual({
      observed: true,
      paksha: "krishna",
      rule: "contained",
    });
    expect(
      thithiObservance(span(0, 0, 50), [span(14, 50, 80)], isEkadashi).observed,
    ).toBe(false);
    expect(sashtiObservance(span(5, 0, 10), []).skanda).toBe(true);
    expect(sashtiObservance(span(20, 0, 10), []).skanda).toBe(false);
    expect(sashtiObservance(span(0, 0, 10), []).skanda).toBe(false);
  });

  it("marks Ekadashi from arunodaya and a contained fallback", () => {
    const sunrise = 1_000_000;
    const next = sunrise + 86_400_000;
    const arunodaya = sunrise - ARUNODAYA_BEFORE_SUNRISE_MS;
    const atArunodaya = ekadashiObservance(
      [span(10, arunodaya - 10, next)],
      sunrise,
      next,
    );
    expect(atArunodaya).toEqual({
      observed: true,
      paksha: "shukla",
      rule: "arunodaya",
    });
    const contained = ekadashiObservance(
      [
        span(9, arunodaya - 10, arunodaya + 10),
        span(25, arunodaya + 10, arunodaya + 20),
      ],
      sunrise,
      next,
    );
    expect(contained.rule).toBe("contained");
    expect(contained.paksha).toBe("krishna");
    expect(
      ekadashiObservance([span(0, arunodaya - 10, next)], sunrise, next)
        .observed,
    ).toBe(false);
  });

  it("marks Pradosham when Trayodashi overlaps the evening window", () => {
    const sunset = 5_000_000;
    const start = sunset - PRADOSHA_BEFORE_SUNSET_MS;
    expect(
      pradoshamObservance([span(12, start - 10, sunset - 10)], sunset),
    ).toEqual({
      observed: true,
      paksha: "shukla",
      rule: "pradosha-kala",
    });
    expect(
      pradoshamObservance(
        [span(11, start - 10, start + 10), span(27, start + 10, sunset)],
        sunset,
      ).paksha,
    ).toBe("krishna");
    expect(pradoshamObservance([span(0, start, sunset)], sunset).observed).toBe(
      false,
    );
  });

  it("marks Karthigai and Karthigai Deepam", () => {
    const karthigai = span(2, 0, 10);
    const other = span(3, 0, 10);
    expect(karthigaiObservance(karthigai, [], true, 8)).toEqual({
      deepam: true,
      observed: true,
      onPournami: true,
      rule: "sunrise",
    });
    expect(karthigaiObservance(karthigai, [], true, 7).deepam).toBe(false);
    expect(karthigaiObservance(karthigai, [], false, 8).onPournami).toBe(false);
    expect(
      karthigaiObservance(other, [span(1, 0, 1), span(2, 1, 2)], false, 1),
    ).toMatchObject({
      observed: true,
      rule: "contained",
    });
    expect(karthigaiObservance(other, [span(4, 0, 1)], false, 8)).toEqual({
      deepam: false,
      observed: false,
      onPournami: false,
      rule: null,
    });
  });
});
