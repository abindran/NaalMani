import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";

import { entryAt } from "../calendar/entry";
import {
  parseFestivalsFile,
  parseHolidaysFile,
  parseMuhurthamFile,
  parseNeramFile,
  parseParigaramFile,
  parseRasiPalanFile,
} from "../schema/manual";
import {
  parseCities,
  parseCityYear,
  type CityYearFile,
} from "../schema/records";

import {
  clockRange,
  dayPath,
  localizedPath,
  monthPath,
  yearPath,
} from "./paths";

import type { LocaleCode } from "../../i18n/locales";

const root = fileURLToPath(new URL("../../../", import.meta.url));

function readJson(path: string): unknown {
  return JSON.parse(readFileSync(path, "utf8")) as unknown;
}

let chennaiCache: CityYearFile | null = null;

export function chennaiYear(): CityYearFile {
  chennaiCache ??= parseCityYear(readJson(`${root}data/2027/chennai.json`));
  return chennaiCache;
}

export function dayByDate(date: string) {
  const day = chennaiYear().days.find((item) => item.date === date);
  if (day === undefined) {
    throw new Error(`no Chennai day ${date}`);
  }
  return day;
}

export function neighbours(date: string): {
  next: string | null;
  previous: string | null;
} {
  const days = chennaiYear().days;
  const index = days.findIndex((item) => item.date === date);
  if (index < 0) {
    throw new Error(`no Chennai day ${date}`);
  }
  return {
    next: days[index + 1]?.date ?? null,
    previous: days[index - 1]?.date ?? null,
  };
}

export function monthDates(month: number): string[] {
  const prefix = `2027-${String(month).padStart(2, "0")}-`;
  return chennaiYear()
    .days.filter((day) => day.date.startsWith(prefix))
    .map((day) => day.date);
}

export function loadFestivals() {
  return parseFestivalsFile(readJson(`${root}data/manual/festivals-2027.json`));
}

export function loadHolidays() {
  return parseHolidaysFile(readJson(`${root}data/manual/holidays-2027.json`));
}

export function loadMuhurtham() {
  return parseMuhurthamFile(readJson(`${root}data/manual/muhurtham-2027.json`));
}

export function loadNallaNeram() {
  return parseNeramFile(readJson(`${root}data/manual/nalla-neram.json`));
}

export function loadGowriNeram() {
  return parseNeramFile(readJson(`${root}data/manual/gowri-nalla-neram.json`));
}

export function loadParigaram() {
  return parseParigaramFile(readJson(`${root}data/manual/parigaram.json`));
}

export function loadRasiPalan() {
  return parseRasiPalanFile(
    readJson(`${root}data/manual/rasi-palan-2027.json`),
  );
}

export function loadCities() {
  return parseCities(readJson(`${root}data/cities.json`));
}

export function observedDates(
  kind:
    "amavasai" | "ekadashi" | "karthigai" | "pournami" | "pradosham" | "sashti",
): string[] {
  return chennaiYear()
    .days.filter((day) => day.specialDays[kind].observed)
    .map((day) => day.date);
}

export function weekdayNeram(
  weekdays: readonly {
    evening: { end: string; start: string } | null;
    morning: { end: string; start: string } | null;
    weekday: string;
  }[],
  weekday: string,
): { evening: string | null; morning: string | null } {
  const row = weekdays.find((item) => item.weekday === weekday);
  if (row === undefined) {
    throw new Error(`no neram for ${weekday}`);
  }
  return {
    evening:
      row.evening === null
        ? null
        : clockRange(
            `2000-01-01T${row.evening.start}:00+00:00`,
            `2000-01-01T${row.evening.end}:00+00:00`,
          ),
    morning:
      row.morning === null
        ? null
        : clockRange(
            `2000-01-01T${row.morning.start}:00+00:00`,
            `2000-01-01T${row.morning.end}:00+00:00`,
          ),
  };
}

export function searchDocs(
  locale: LocaleCode,
): { href: string; title: string }[] {
  const festivals = loadFestivals().festivals.map((item) => ({
    href: dayPath(locale, item.date),
    title: locale === "ta" ? item.nameTa : item.nameEn,
  }));
  const holidays = loadHolidays().holidays.map((item) => ({
    href: dayPath(locale, item.date),
    title: locale === "ta" ? item.nameTa : item.nameEn,
  }));
  return [...festivals, ...holidays];
}

const LIST_PATHS = [
  "/festivals/",
  "/holidays/",
  "/muhurtham/",
  "/amavasai/",
  "/pournami/",
  "/pradosham/",
  "/sashti/",
  "/ekadashi/",
  "/karthigai/",
  "/rasi-palan/",
  "/search/",
  "/tamil-calendar-today/",
  "/about/",
  "/privacy/",
  "/methodology/",
  "/sources/",
] as const;

export function sitePathnames(): string[] {
  const bare = [
    "/",
    yearPath("ta", 2027),
    ...Array.from({ length: 12 }, (_unused, index) =>
      monthPath("ta", 2027, index + 1),
    ),
    ...chennaiYear().days.map((day) => dayPath("ta", day.date)),
    ...LIST_PATHS,
  ];
  const localized = bare.flatMap((path) => [
    localizedPath("ta", path),
    localizedPath("en", path),
  ]);
  return [...localized].sort();
}

export function routeCount(): number {
  return sitePathnames().length;
}

export function chennaiDayIndex(date: string): number {
  return chennaiYear().days.findIndex((day) => day.date === date);
}

export function requireDay(date: string) {
  return entryAt(chennaiYear().days, chennaiDayIndex(date));
}
