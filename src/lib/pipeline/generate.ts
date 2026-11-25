import {
  normalizeDegrees,
  SOLAR_WALK,
  LUNAR_WALK,
  walkSegments,
} from "../calendar/angle";
import { SUPPORTED_YEAR } from "../calendar/constants";
import {
  addCivilDays,
  civilDaysFromUntil,
  civilToUtcMillis,
  formatDegrees,
  formatIsoDate,
  formatOffset,
  utcMillisToCivil,
  type CivilDate,
} from "../calendar/time";
import {
  openSkyEngine,
  type EngineSettings,
  type SkyEngine,
} from "../ephemeris/swiss";
import {
  parseCityYear,
  type AstronomySettings,
  type City,
  type CityYearFile,
  type ThiyajyamFile,
} from "../schema/records";

import { assembleDay } from "./assemble";

export function assertSupportedYear(year: number): void {
  if (year !== SUPPORTED_YEAR) {
    throw new Error("Only 2027 can be computed in this phase");
  }
}

function engineSettings(settings: AstronomySettings): EngineSettings {
  return {
    ayanamsa: settings.ayanamsa,
    node: settings.node,
    sunrise: settings.sunrise,
  };
}

export async function openConfiguredEngine(
  settings: AstronomySettings,
  directory?: string,
): Promise<SkyEngine> {
  assertSupportedYear(settings.year);
  if (directory === undefined) {
    return openSkyEngine(engineSettings(settings));
  }
  return openSkyEngine(engineSettings(settings), directory);
}

function midnight(date: CivilDate, offset: number): number {
  return civilToUtcMillis({ ...date, hour: 0, minute: 0, second: 0 }, offset);
}

export function mapValue(
  values: ReadonlyMap<string, number>,
  key: string,
  label: string,
): number {
  const value = values.get(key);
  if (value === undefined) {
    throw new Error(`${label} was not computed for ${key}`);
  }
  return value;
}

export function assertSunriseOnDate(
  riseMs: number,
  date: CivilDate,
  offset: number,
): void {
  const local = utcMillisToCivil(riseMs, offset);
  if (
    local.year !== date.year ||
    local.month !== date.month ||
    local.day !== date.day
  ) {
    throw new Error(`sunrise is not on ${formatIsoDate(date)}`);
  }
}

export function buildCityYear(input: {
  city: City;
  engine: SkyEngine;
  settings: AstronomySettings;
  thiyajyam: ThiyajyamFile;
  year: number;
}): CityYearFile {
  assertSupportedYear(input.year);
  const offset = input.city.offsetMinutes;
  const from = midnight({ day: 1, month: 3, year: 2026 }, offset);
  const to = midnight({ day: 1, month: 2, year: 2028 }, offset);
  const sun = (utcMillis: number) => input.engine.siderealSun(utcMillis);
  const moon = (utcMillis: number) => input.engine.siderealMoon(utcMillis);
  const elongation = (utcMillis: number) =>
    normalizeDegrees(moon(utcMillis) - sun(utcMillis));
  const sum = (utcMillis: number) =>
    normalizeDegrees(moon(utcMillis) + sun(utcMillis));
  const solar = walkSegments(sun, 12, from, to, SOLAR_WALK);
  const sky = {
    karana: walkSegments(elongation, 60, from, to, LUNAR_WALK),
    nakshatra: walkSegments(moon, 27, from, to, LUNAR_WALK),
    thithi: walkSegments(elongation, 30, from, to, LUNAR_WALK),
    yoga: walkSegments(sum, 27, from, to, LUNAR_WALK),
  };
  const sankrantis = solar.map((span) => ({
    atMs: span.startMs,
    rashi: span.index,
  }));
  const bufferDays = civilDaysFromUntil(
    { day: 1, month: 2, year: 2026 },
    { day: 3, month: 1, year: 2028 },
  );
  const sunriseMs = new Map<string, number>();
  const sunsetMs = new Map<string, number>();
  for (const date of bufferDays) {
    const start = midnight(date, offset);
    const rise = input.engine.sunEvent(
      start,
      input.city.latitude,
      input.city.longitude,
      input.city.elevationMetres,
      "rise",
    );
    const set = input.engine.sunEvent(
      start,
      input.city.latitude,
      input.city.longitude,
      input.city.elevationMetres,
      "set",
    );
    assertSunriseOnDate(rise, date, offset);
    sunriseMs.set(formatIsoDate(date), rise);
    sunsetMs.set(formatIsoDate(date), set);
  }
  const lookup = (date: CivilDate): number =>
    mapValue(sunriseMs, formatIsoDate(date), "sunrise");
  const sunsetLookup = (date: CivilDate): number =>
    mapValue(sunsetMs, formatIsoDate(date), "sunset");
  const days = civilDaysFromUntil(
    { day: 1, month: 1, year: input.year },
    { day: 1, month: 1, year: input.year + 1 },
  ).map((date) => {
    const rise = lookup(date);
    return assembleDay({
      ascendant: (utcMillis) =>
        input.engine.siderealAscendant(
          utcMillis,
          input.city.latitude,
          input.city.longitude,
        ),
      cityId: input.city.id,
      civil: date,
      moonLongitude: moon(rise),
      nextSunriseMs: lookup(addCivilDays(date, 1)),
      offsetMinutes: offset,
      sankrantis,
      sky,
      sunriseLookup: lookup,
      sunriseMs: rise,
      sunsetLookup,
      sunsetMs: sunsetLookup(date),
      tamilMonthStart: input.settings.tamilMonthStart,
      thiyajyam: input.thiyajyam,
    });
  });
  return parseCityYear({
    astronomy: input.settings,
    cityId: input.city.id,
    coordinatePlace: input.city.coordinatePlace,
    days,
    elevationMetres: input.city.elevationMetres,
    ephemerisVersion: input.engine.version(),
    latitude: formatDegrees(input.city.latitude),
    longitude: formatDegrees(input.city.longitude),
    offset: formatOffset(offset),
    thiyajyamStatus: input.thiyajyam.status,
    timeZone: input.city.timeZone,
    year: input.year,
  });
}
