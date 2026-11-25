import { existsSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { fileURLToPath } from "node:url";

import {
  Ayanamsa,
  Body,
  Flag,
  HouseSystem,
  RiseTransit,
  createSwissEph,
} from "@kuntay/swisseph";

import { normalizeDegrees, roundToNearestSecond } from "../calendar/angle";
import { julianDayToUtcMillis, utcMillisToJulianDay } from "../calendar/time";

export const EPHEMERIS_FILES = ["sepl_18.se1", "semo_18.se1"] as const;

export type AyanamsaName = "krishnamurti" | "lahiri" | "true-chitra";

export type NodeName = "mean" | "true";

export type SunriseName = "apparent" | "centre" | "hindu";

export interface EngineSettings {
  ayanamsa: AyanamsaName;
  node: NodeName;
  sunrise: SunriseName;
}

export interface SkyEngine {
  ayanamsaDegrees: (utcMillis: number) => number;
  siderealLongitude: (utcMillis: number, body: number) => number;
  siderealAscendant: (
    utcMillis: number,
    latitude: number,
    longitude: number,
  ) => number;
  siderealMoon: (utcMillis: number) => number;
  siderealNode: (utcMillis: number) => number;
  siderealSun: (utcMillis: number) => number;
  sunEvent: (
    utcMillis: number,
    latitude: number,
    longitude: number,
    elevationMetres: number,
    event: "rise" | "set",
  ) => number;
  tropicalMoon: (utcMillis: number) => number;
  tropicalSun: (utcMillis: number) => number;
  version: () => string;
}

export function ephemerisDirectory(): string {
  return fileURLToPath(new URL("../../../ephe/", import.meta.url));
}

export function readEphemerisFiles(
  directory: string,
): Record<string, Uint8Array> {
  const files: Record<string, Uint8Array> = {};
  for (const name of EPHEMERIS_FILES) {
    const path = join(directory, name);
    if (!existsSync(path)) {
      throw new Error(`missing ephemeris file ${name}`);
    }
    files[name] = new Uint8Array(readFileSync(path));
  }
  return files;
}

export function assertSwissEphemeris(ephemeris: string): void {
  if (ephemeris !== "swiss") {
    throw new Error("Swiss Ephemeris file was not used");
  }
}

function ayanamsaId(name: AyanamsaName): number {
  switch (name) {
    case "lahiri":
      return Ayanamsa.Lahiri;
    case "true-chitra":
      return Ayanamsa.TrueCitra;
    case "krishnamurti":
      return Ayanamsa.Krishnamurti;
  }
}

function nodeBody(name: NodeName): number {
  switch (name) {
    case "mean":
      return Body.MeanNode;
    case "true":
      return Body.TrueNode;
  }
}

function eventBits(event: "rise" | "set", sunrise: SunriseName): number {
  const base = event === "rise" ? RiseTransit.Rise : RiseTransit.Set;
  switch (sunrise) {
    case "apparent":
      return base;
    case "hindu":
      return base | RiseTransit.HinduRising;
    case "centre":
      return base | RiseTransit.DiscCenter;
  }
}

export async function openSkyEngine(
  settings: EngineSettings,
  directory = ephemerisDirectory(),
): Promise<SkyEngine> {
  const swe = await createSwissEph({ files: readEphemerisFiles(directory) });
  swe.setSiderealMode(ayanamsaId(settings.ayanamsa), 0, 0);
  const node = nodeBody(settings.node);

  function longitude(
    utcMillis: number,
    body: number,
    sidereal: boolean,
  ): number {
    const position = swe.calc(
      utcMillisToJulianDay(utcMillis),
      body,
      sidereal ? { flags: Flag.Sidereal } : {},
    );
    assertSwissEphemeris(position.ephemeris);
    return normalizeDegrees(position.longitude);
  }

  return {
    ayanamsaDegrees(utcMillis) {
      return swe.ayanamsa(utcMillisToJulianDay(utcMillis));
    },
    siderealAscendant(utcMillis, latitude, longitudeDegrees) {
      const houses = swe.houses(
        utcMillisToJulianDay(utcMillis),
        latitude,
        longitudeDegrees,
        HouseSystem.EqualWholeSign,
        { flags: Flag.Sidereal },
      );
      return normalizeDegrees(houses.ascendant);
    },
    siderealLongitude(utcMillis, body) {
      return longitude(utcMillis, body, true);
    },
    siderealMoon(utcMillis) {
      return longitude(utcMillis, Body.Moon, true);
    },
    siderealNode(utcMillis) {
      return longitude(utcMillis, node, true);
    },
    siderealSun(utcMillis) {
      return longitude(utcMillis, Body.Sun, true);
    },
    sunEvent(utcMillis, latitude, longitudeDegrees, elevationMetres, event) {
      const result = swe.riseTransit(
        utcMillisToJulianDay(utcMillis),
        Body.Sun,
        { altitude: elevationMetres, latitude, longitude: longitudeDegrees },
        eventBits(event, settings.sunrise),
        { pressure: 1013.25, temperature: 15 },
      );
      if (result.jd === null) {
        throw new Error("sun does not rise or set");
      }
      return roundToNearestSecond(julianDayToUtcMillis(result.jd));
    },
    tropicalMoon(utcMillis) {
      return longitude(utcMillis, Body.Moon, false);
    },
    tropicalSun(utcMillis) {
      return longitude(utcMillis, Body.Sun, false);
    },
    version() {
      return swe.version;
    },
  };
}
