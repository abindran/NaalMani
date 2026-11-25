import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";

import { normalizeDegrees } from "../calendar/angle";
import { entryAt } from "../calendar/entry";
import { openSkyEngine } from "../ephemeris/swiss";
import { parseAstronomy, parseCityYear } from "../schema/records";

import {
  PLANET_MARKS,
  emptyMarks,
  placeMark,
  signIndex,
  type ChartMark,
} from "./chart";

const root = fileURLToPath(new URL("../../../", import.meta.url));

async function computeCharts(): Promise<Map<string, ChartMark[][]>> {
  const astronomy = parseAstronomy(
    JSON.parse(readFileSync(`${root}data/astronomy.json`, "utf8")) as unknown,
  );
  const engine = await openSkyEngine({
    ayanamsa: astronomy.ayanamsa,
    node: astronomy.node,
    sunrise: astronomy.sunrise,
  });
  const chennai = parseCityYear(
    JSON.parse(
      readFileSync(`${root}data/2027/chennai.json`, "utf8"),
    ) as unknown,
  );
  const charts = new Map<string, ChartMark[][]>();
  for (const day of chennai.days) {
    const at = Date.parse(day.sunrise);
    const marks = emptyMarks();
    for (let body = 0; body <= 6; body += 1) {
      placeMark(
        marks,
        signIndex(engine.siderealLongitude(at, body)),
        entryAt(PLANET_MARKS, body),
      );
    }
    const node = engine.siderealNode(at);
    placeMark(marks, signIndex(node), entryAt(PLANET_MARKS, 7));
    placeMark(
      marks,
      signIndex(normalizeDegrees(node + 180)),
      entryAt(PLANET_MARKS, 8),
    );
    placeMark(
      marks,
      signIndex(
        engine.siderealAscendant(
          at,
          Number(chennai.latitude),
          Number(chennai.longitude),
        ),
      ),
      entryAt(PLANET_MARKS, 9),
    );
    charts.set(day.date, marks);
  }
  return charts;
}

let cache: Promise<Map<string, ChartMark[][]>> | null = null;

export function chennaiCharts(): Promise<Map<string, ChartMark[][]>> {
  cache ??= computeCharts();
  return cache;
}
