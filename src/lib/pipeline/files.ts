import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";

import {
  parseAstronomy,
  parseCities,
  parseThiyajyamFile,
  type AstronomySettings,
  type City,
  type CityYearFile,
  type ThiyajyamFile,
} from "../schema/records";

import { canonicalJson } from "./json";

export function readJson(path: string): unknown {
  return JSON.parse(readFileSync(path, "utf8")) as unknown;
}

export function loadComputationInputs(root: string): {
  astronomy: AstronomySettings;
  cities: City[];
  thiyajyam: ThiyajyamFile;
} {
  return {
    astronomy: parseAstronomy(readJson(join(root, "data", "astronomy.json"))),
    cities: parseCities(readJson(join(root, "data", "cities.json"))),
    thiyajyam: parseThiyajyamFile(
      readJson(join(root, "data", "manual", "thiyajyam-offsets.json")),
    ),
  };
}

export function selectCities(cities: readonly City[], cityId: string): City[] {
  if (cityId === "all") {
    return [...cities];
  }
  const found = cities.filter((city) => city.id === cityId);
  if (found.length === 0) {
    throw new Error(`unknown city ${cityId}`);
  }
  return found;
}

export function writeCityYear(directory: string, file: CityYearFile): string {
  mkdirSync(directory, { recursive: true });
  const path = join(directory, `${file.cityId}.json`);
  writeFileSync(path, canonicalJson(file));
  return path;
}
