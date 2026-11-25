import { fileURLToPath } from "node:url";

import {
  Body,
  EclipticGeoMoon,
  MakeTime,
  Observer,
  SearchRiseSet,
  SunPosition,
} from "astronomy-engine";
import { describe, expect, it } from "vitest";

import { normalizeDegrees } from "../calendar/angle";
import { civilToUtcMillis } from "../calendar/time";
import { loadComputationInputs } from "../pipeline/files";
import {
  assertSunriseOnDate,
  mapValue,
  openConfiguredEngine,
} from "../pipeline/generate";

import {
  assertSwissEphemeris,
  ephemerisDirectory,
  openSkyEngine,
  readEphemerisFiles,
} from "./swiss";

function separationArcseconds(left: number, right: number): number {
  const raw = Math.abs(left - right) % 360;
  return Math.min(raw, 360 - raw) * 3600;
}

describe("Swiss Ephemeris", () => {
  it("rejects a missing file and a non-Swiss result", () => {
    expect(() =>
      readEphemerisFiles(fileURLToPath(new URL(".", import.meta.url))),
    ).toThrow(/missing ephemeris/);
    expect(() => {
      assertSwissEphemeris("moshier");
    }).toThrow(/not used/);
    expect(() => {
      assertSwissEphemeris("swiss");
    }).not.toThrow();
  });

  it("matches published Sun and Moon positions and Lahiri ayanamsa", async () => {
    const engine = await openSkyEngine({
      ayanamsa: "lahiri",
      node: "mean",
      sunrise: "apparent",
    });
    const trueChitra = await openSkyEngine({
      ayanamsa: "true-chitra",
      node: "true",
      sunrise: "hindu",
    });
    const krishnamurti = await openSkyEngine({
      ayanamsa: "krishnamurti",
      node: "mean",
      sunrise: "centre",
    });
    expect(engine.version()).toBe("2.10.03");
    const samples = [
      Date.UTC(2000, 0, 1, 12, 0, 0),
      Date.UTC(1992, 3, 12, 0, 0, 0),
      Date.UTC(2027, 0, 15, 0, 0, 0),
    ];
    for (const utc of samples) {
      const time = MakeTime(new Date(utc));
      expect(
        separationArcseconds(engine.tropicalSun(utc), SunPosition(time).elon),
      ).toBeLessThan(5);
      expect(
        separationArcseconds(
          engine.tropicalMoon(utc),
          EclipticGeoMoon(time).lon,
        ),
      ).toBeLessThan(10);
      const siderealGap = normalizeDegrees(
        engine.tropicalSun(utc) - engine.siderealSun(utc),
      );
      expect(engine.siderealLongitude(utc, 0)).toBe(engine.siderealSun(utc));
      expect(siderealGap).toBeCloseTo(engine.ayanamsaDegrees(utc), 6);
    }
    const j2000 = Date.UTC(2000, 0, 1, 12, 0, 0);
    expect(engine.tropicalSun(j2000)).toBeCloseTo(280.3689186699, 4);
    expect(engine.tropicalMoon(j2000)).toBeCloseTo(223.3237514464, 4);
    expect(engine.ayanamsaDegrees(j2000)).toBeCloseTo(23.853222486, 4);
    const year2027 = Date.UTC(2027, 0, 15, 0, 0, 0);
    expect(engine.ayanamsaDegrees(year2027)).not.toBeCloseTo(
      trueChitra.ayanamsaDegrees(year2027),
      6,
    );
    expect(engine.ayanamsaDegrees(year2027)).not.toBeCloseTo(
      krishnamurti.ayanamsaDegrees(year2027),
      6,
    );
    expect(engine.siderealNode(year2027)).not.toBeCloseTo(
      trueChitra.siderealNode(year2027),
      4,
    );
    const ascendant = engine.siderealAscendant(year2027, 13.0827, 80.2707);
    expect(ascendant).toBeGreaterThanOrEqual(0);
    expect(ascendant).toBeLessThan(360);

    const { cities } = loadComputationInputs(
      fileURLToPath(new URL("../../../", import.meta.url)),
    );
    const dates = [
      { day: 15, month: 1 },
      { day: 21, month: 3 },
      { day: 21, month: 6 },
      { day: 21, month: 12 },
    ];
    for (const city of cities) {
      for (const date of dates) {
        const midnight = civilToUtcMillis(
          {
            day: date.day,
            hour: 0,
            minute: 0,
            month: date.month,
            second: 0,
            year: 2027,
          },
          city.offsetMinutes,
        );
        const rise = engine.sunEvent(
          midnight,
          city.latitude,
          city.longitude,
          city.elevationMetres,
          "rise",
        );
        const set = engine.sunEvent(
          midnight,
          city.latitude,
          city.longitude,
          city.elevationMetres,
          "set",
        );
        const observer = new Observer(
          city.latitude,
          city.longitude,
          city.elevationMetres,
        );
        const expectedRise = SearchRiseSet(
          Body.Sun,
          observer,
          1,
          new Date(midnight),
          1,
        );
        const expectedSet = SearchRiseSet(
          Body.Sun,
          observer,
          -1,
          new Date(midnight + 6 * 3_600_000),
          1,
        );
        expect(expectedRise).not.toBeNull();
        expect(expectedSet).not.toBeNull();
        if (expectedRise === null || expectedSet === null) {
          continue;
        }
        expect(Math.abs(rise - expectedRise.date.getTime())).toBeLessThan(
          10_000,
        );
        expect(Math.abs(set - expectedSet.date.getTime())).toBeLessThan(10_000);
        const hindu = trueChitra.sunEvent(
          midnight,
          city.latitude,
          city.longitude,
          city.elevationMetres,
          "rise",
        );
        const centre = krishnamurti.sunEvent(
          midnight,
          city.latitude,
          city.longitude,
          city.elevationMetres,
          "rise",
        );
        expect(Math.abs(hindu - rise)).toBeGreaterThan(60_000);
        expect(Math.abs(centre - rise)).toBeGreaterThan(10_000);
      }
    }
    expect(() =>
      engine.sunEvent(Date.UTC(2027, 0, 15), 89, 0, 0, "rise"),
    ).toThrow(/does not rise or set/);
    expect(() =>
      engine.sunEvent(Date.UTC(2027, 5, 21), 89, 0, 0, "set"),
    ).toThrow(/does not rise or set/);

    const configured = await openConfiguredEngine({
      ayanamsa: "lahiri",
      node: "mean",
      positions: "geocentric-apparent",
      sunrise: "apparent",
      tamilMonthStart: "sunrise",
      year: 2027,
    });
    const explicit = await openConfiguredEngine(
      {
        ayanamsa: "lahiri",
        node: "mean",
        positions: "geocentric-apparent",
        sunrise: "apparent",
        tamilMonthStart: "sunrise",
        year: 2027,
      },
      ephemerisDirectory(),
    );
    expect(configured.version()).toBe(explicit.version());
    await expect(
      openConfiguredEngine(
        {
          ayanamsa: "lahiri",
          node: "mean",
          positions: "geocentric-apparent",
          sunrise: "apparent",
          tamilMonthStart: "sunrise",
          year: 2027,
        },
        fileURLToPath(new URL(".", import.meta.url)),
      ),
    ).rejects.toThrow(/missing ephemeris/);
  });
});

describe("generation guards", () => {
  it("checks stored sunrises and map lookups", () => {
    const date = { day: 15, month: 1, year: 2027 };
    assertSunriseOnDate(
      civilToUtcMillis({ ...date, hour: 6, minute: 0, second: 0 }, 330),
      date,
      330,
    );
    expect(() => {
      assertSunriseOnDate(
        civilToUtcMillis(
          { ...date, hour: 6, minute: 0, second: 0, year: 2026 },
          330,
        ),
        date,
        330,
      );
    }).toThrow(/not on/);
    expect(() => {
      assertSunriseOnDate(
        civilToUtcMillis(
          { day: 15, hour: 6, minute: 0, month: 2, second: 0, year: 2027 },
          330,
        ),
        date,
        330,
      );
    }).toThrow(/not on/);
    expect(() => {
      assertSunriseOnDate(
        civilToUtcMillis(
          { day: 16, hour: 6, minute: 0, month: 1, second: 0, year: 2027 },
          330,
        ),
        date,
        330,
      );
    }).toThrow(/not on/);
    expect(
      mapValue(new Map([["2027-01-15", 5]]), "2027-01-15", "sunrise"),
    ).toBe(5);
    expect(() => mapValue(new Map(), "2027-01-15", "sunset")).toThrow(/sunset/);
  });
});
