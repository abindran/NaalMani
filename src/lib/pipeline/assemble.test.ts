import { mkdtempSync, readFileSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";

import { describe, expect, it } from "vitest";

import { normalizeDegrees } from "../calendar/angle";
import { MILLISECONDS_PER_DAY } from "../calendar/constants";
import { civilToUtcMillis } from "../calendar/time";
import { parseCityYear } from "../schema/records";

import { assembleDay } from "./assemble";
import { writeCityYear } from "./files";
import { canonicalJson } from "./json";

const offset = 330;
const civil = { day: 15, month: 1, year: 2027 };

function at(day: number, month: number, year: number, hour: number): number {
  return civilToUtcMillis(
    { day, hour, minute: 0, month, second: 0, year },
    offset,
  );
}

function input(
  moonLongitude: number,
  thiyajyamStatus: "pending" | "ready" = "pending",
) {
  const sunriseMs = at(15, 1, 2027, 6);
  const sunsetMs = at(15, 1, 2027, 18);
  const nextSunriseMs = at(16, 1, 2027, 6);
  const span = {
    endMs: nextSunriseMs + MILLISECONDS_PER_DAY,
    index: 0,
    startMs: sunriseMs - MILLISECONDS_PER_DAY,
  };
  return {
    ascendant: (utcMillis: number) =>
      normalizeDegrees(
        10 + ((utcMillis - sunriseMs) / MILLISECONDS_PER_DAY) * 360,
      ),
    cityId: "chennai",
    civil,
    moonLongitude,
    nextSunriseMs,
    offsetMinutes: offset,
    sankrantis: [
      { atMs: at(14, 4, 2026, 3), rashi: 0 },
      { atMs: at(14, 1, 2027, 2), rashi: 9 },
    ],
    sky: { karana: [span], nakshatra: [span], thithi: [span], yoga: [span] },
    sunriseLookup: (date: { day: number; month: number; year: number }) =>
      at(date.day, date.month, date.year, 6),
    sunriseMs,
    sunsetLookup: (date: { day: number; month: number; year: number }) =>
      at(date.day, date.month, date.year, 18),
    sunsetMs,
    tamilMonthStart: "sunrise" as const,
    thiyajyam:
      thiyajyamStatus === "pending"
        ? {
            nakshatras: [{ durationNaazhigai: null, startNaazhigai: null }],
            status: "pending" as const,
          }
        : {
            nakshatras: [{ durationNaazhigai: 2, startNaazhigai: 1 }],
            status: "ready" as const,
          },
  };
}

describe("assembleDay", () => {
  it("builds a schema-valid day and a ready Thiyajyam window", () => {
    const day = assembleDay(input(1));
    expect(day.date).toBe("2027-01-15");
    expect(day.weekday.name).toBe("friday");
    expect(day.hijri).toMatchObject({ day: 6, month: 8, year: 1448 });
    expect(day.tamil.month.name).toBe("thai");
    expect(day.tamil.year.name).toBe("parabhava");
    expect(day.thiyajyam.status).toBe("pending");
    expect(day.lagna.irupu).toEqual({
      naazhigai: 3,
      remainderSeconds: 0,
      vinazhigai: 20,
    });
    const ready = assembleDay(input(1, "ready"));
    expect(ready.thiyajyam.status).toBe("ready");
    expect(ready.thiyajyam.nakshatra).toBe("ashwini");
    const directory = mkdtempSync(join(tmpdir(), "naalmani-day-"));
    try {
      const path = writeCityYear(
        directory,
        parseCityYear({
          astronomy: {
            ayanamsa: "lahiri",
            node: "mean",
            positions: "geocentric-apparent",
            sunrise: "apparent",
            tamilMonthStart: "sunrise",
            year: 2027,
          },
          cityId: "chennai",
          coordinatePlace: "city-centre",
          days: [day],
          elevationMetres: 7,
          ephemerisVersion: "2.10.03",
          latitude: "13.0827",
          longitude: "80.2707",
          offset: "+05:30",
          thiyajyamStatus: "pending",
          timeZone: "Asia/Kolkata",
          year: 2027,
        }),
      );
      expect(readFileSync(path, "utf8")).toBe(
        canonicalJson(JSON.parse(readFileSync(path, "utf8"))),
      );
    } finally {
      rmSync(directory, { force: true, recursive: true });
    }
  });

  it("rejects a sunrise, sunset, or moon longitude that does not belong to the day", () => {
    const base = input(1);
    expect(() =>
      assembleDay({ ...base, sunriseMs: at(15, 1, 2026, 6) }),
    ).toThrow(/civil date/);
    expect(() =>
      assembleDay({ ...base, sunriseMs: at(15, 2, 2027, 6) }),
    ).toThrow(/civil date/);
    expect(() =>
      assembleDay({ ...base, sunriseMs: at(16, 1, 2027, 6) }),
    ).toThrow(/civil date/);
    expect(() => assembleDay({ ...base, sunsetMs: base.sunriseMs })).toThrow(
      /after sunrise/,
    );
    expect(() =>
      assembleDay({ ...base, nextSunriseMs: base.sunsetMs }),
    ).toThrow(/after sunset/);
    expect(() => assembleDay(input(40))).toThrow(/nakshatra/);
  });
});
