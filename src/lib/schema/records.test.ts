import { fileURLToPath } from "node:url";

import { describe, expect, it } from "vitest";
import { z } from "zod";

import {
  loadComputationInputs,
  readJson,
  selectCities,
} from "../pipeline/files";

import {
  CITY_IDS,
  parseAstronomy,
  parseCities,
  parseCityYear,
  parseThiyajyamFile,
  schemaError,
} from "./records";

const root = fileURLToPath(new URL("../../../", import.meta.url));

describe("input schemas", () => {
  it("loads the committed cities, astronomy settings, and pending Thiyajyam table", () => {
    const inputs = loadComputationInputs(root);
    expect(inputs.cities).toHaveLength(16);
    expect(inputs.cities[0]?.id).toBe("chennai");
    expect(
      inputs.cities.filter((city) => city.defaultCity).map((city) => city.id),
    ).toEqual(["chennai"]);
    expect(
      inputs.cities.find((city) => city.id === "kanyakumari")?.coordinatePlace,
    ).toBe("nagercoil");
    expect(new Set(inputs.cities.map((city) => city.id))).toEqual(
      new Set(CITY_IDS),
    );
    expect(inputs.astronomy).toMatchObject({
      ayanamsa: "true-chitra",
      sunrise: "apparent",
      tamilMonthStart: "sunset",
      year: 2027,
    });
    expect(inputs.thiyajyam.status).toBe("pending");
    expect(
      inputs.thiyajyam.nakshatras.every((row) => row.startNaazhigai === null),
    ).toBe(true);
    expect(selectCities(inputs.cities, "all")).toHaveLength(16);
    expect(selectCities(inputs.cities, "dubai")[0]?.timeZone).toBe(
      "Asia/Dubai",
    );
    expect(() => selectCities(inputs.cities, "trichy")).toThrow(/unknown city/);
    expect(() =>
      readJson(fileURLToPath(new URL("./records.test.ts", import.meta.url))),
    ).toThrow();
  });

  it("reports schema failures for cities, settings, and offsets", () => {
    const inputs = loadComputationInputs(root);
    const cities = structuredClone(inputs.cities);
    expect(() => parseCities({})).toThrow(/cities:/);
    expect(() => parseAstronomy({ ...inputs.astronomy, year: 2026 })).toThrow(
      /astronomy/,
    );
    expect(() => parseCityYear({})).toThrow(/city year/);
    const duplicate = structuredClone(cities);
    const second = duplicate[1];
    if (second !== undefined) {
      second.id = "chennai";
    }
    expect(() => parseCities(duplicate)).toThrow(/unique/);
    expect(() => parseCities(cities.slice(0, 15))).toThrow(/16 cities/);
    const renamed = structuredClone(cities);
    const madurai = renamed.find((city) => city.id === "madurai");
    if (madurai !== undefined) {
      madurai.id = "trichy";
    }
    expect(() => parseCities(renamed)).toThrow(/missing city/);
    const none = structuredClone(cities);
    for (const city of none) {
      city.defaultCity = false;
    }
    expect(() => parseCities(none)).toThrow(/default city/);
    const two = structuredClone(cities);
    const extraDefault = two.find((city) => city.id === "madurai");
    if (extraDefault !== undefined) {
      extraDefault.defaultCity = true;
    }
    expect(() => parseCities(two)).toThrow(/default city/);
    const otherDefault = structuredClone(cities);
    for (const city of otherDefault) {
      city.defaultCity = city.id === "madurai";
    }
    expect(() => parseCities(otherDefault)).toThrow(/default city/);
    const offset = structuredClone(cities);
    const chennai = offset[0];
    if (chennai !== undefined) {
      chennai.offsetMinutes = 0;
    }
    expect(() => parseCities(offset)).toThrow(/offset/);
    const place = structuredClone(cities);
    const kanyakumari = place.find((city) => city.id === "kanyakumari");
    if (kanyakumari !== undefined) {
      kanyakumari.coordinatePlace = "city-centre";
    }
    expect(() => parseCities(place)).toThrow(/coordinate place/);
    const swapped = structuredClone(cities);
    const erode = swapped.find((city) => city.id === "erode");
    if (erode !== undefined) {
      erode.coordinatePlace = "nagercoil";
    }
    expect(() => parseCities(swapped)).toThrow(/coordinate place/);

    const pending = structuredClone(inputs.thiyajyam);
    const first = pending.nakshatras[0];
    if (first !== undefined) {
      first.startNaazhigai = 1;
    }
    expect(() => parseThiyajyamFile(pending)).toThrow(/null/);
    const duration = structuredClone(inputs.thiyajyam);
    const durationRow = duration.nakshatras[0];
    if (durationRow !== undefined) {
      durationRow.durationNaazhigai = 1;
    }
    expect(() => parseThiyajyamFile(duration)).toThrow(/null/);
    const ready = structuredClone(inputs.thiyajyam);
    ready.status = "ready";
    expect(() => parseThiyajyamFile(ready)).toThrow(/numbers/);
    const halfReady = structuredClone(inputs.thiyajyam);
    halfReady.status = "ready";
    const half = halfReady.nakshatras[1];
    if (half !== undefined) {
      half.startNaazhigai = 1;
    }
    expect(() => parseThiyajyamFile(halfReady)).toThrow(/numbers/);
    const named = structuredClone(inputs.thiyajyam);
    const namedRow = named.nakshatras[0];
    if (namedRow !== undefined) {
      namedRow.name = "not-a-nakshatra";
    }
    expect(() => parseThiyajyamFile(named)).toThrow(/not in order/);
    const numbered = structuredClone(inputs.thiyajyam);
    const numberedRow = numbered.nakshatras[0];
    if (numberedRow !== undefined) {
      numberedRow.number = 2;
    }
    expect(() => parseThiyajyamFile(numbered)).toThrow(/number is wrong/);
    const filled = structuredClone(inputs.thiyajyam);
    filled.status = "ready";
    for (const row of filled.nakshatras) {
      row.startNaazhigai = 1;
      row.durationNaazhigai = 2;
    }
    expect(parseThiyajyamFile(filled).status).toBe("ready");
    expect(schemaError("sample", new z.ZodError([]))).toBeInstanceOf(Error);
  });
});
