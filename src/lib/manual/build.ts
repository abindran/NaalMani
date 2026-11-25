import { readFileSync } from "node:fs";
import { join } from "node:path";

import { entryAt } from "../calendar/entry";
import { canonicalJson } from "../pipeline/json";
import {
  parseFestivalsFile,
  parseHolidaysFile,
  parseMuhurthamFile,
  parseNeramFile,
  parseParigaramFile,
  parseRasiPalanFile,
} from "../schema/manual";
import { parseCityYear } from "../schema/records";
import { stableSortByKey } from "../stable-sort";

import { festivalLabel, holidayLabel } from "./labels";
import {
  parseFestivalNames,
  parseHolidayNames,
  parseMuhurthamEntries,
  parseRasiText,
  rasiId,
} from "./parse";

const RETRIEVED = "2026-11-25";

const RASI_SLUGS = [
  "mesham",
  "rishabam",
  "mithunam",
  "katakam",
  "simmam",
  "kanni",
  "thulam",
  "viruchikam",
  "danusu",
  "makaram",
  "kumbam",
  "meenam",
] as const;

const SHEET_SOURCE = {
  name: "tamildailycalendar.com",
  note: "Clock times read from the 10 to 16 January 2027 daily sheet images. Thursday evening Nalla Neram is printed as a blank row.",
  retrieved: RETRIEVED,
  url: "https://www.tamildailycalendar.com/tamil_monthly_calendar.php?month=01&year=2027",
};

function span(start: string, end: string): { end: string; start: string } {
  return { end, start };
}

function nallaNeram() {
  return {
    basis: "weekday-clock" as const,
    source: SHEET_SOURCE,
    weekdays: [
      {
        evening: span("15:30", "16:30"),
        morning: span("07:30", "08:30"),
        weekday: "sunday",
      },
      {
        evening: span("16:30", "17:30"),
        morning: span("09:30", "10:30"),
        weekday: "monday",
      },
      {
        evening: span("16:30", "17:30"),
        morning: span("07:30", "08:30"),
        weekday: "tuesday",
      },
      {
        evening: span("16:30", "17:30"),
        morning: span("09:30", "10:30"),
        weekday: "wednesday",
      },
      { evening: null, morning: span("10:30", "11:30"), weekday: "thursday" },
      {
        evening: span("16:30", "17:30"),
        morning: span("09:30", "10:30"),
        weekday: "friday",
      },
      {
        evening: span("17:15", "18:00"),
        morning: span("07:30", "08:30"),
        weekday: "saturday",
      },
    ],
  };
}

function gowriNeram() {
  return {
    basis: "weekday-clock" as const,
    source: SHEET_SOURCE,
    weekdays: [
      {
        evening: span("13:30", "14:30"),
        morning: span("10:30", "11:30"),
        weekday: "sunday",
      },
      {
        evening: span("19:30", "20:30"),
        morning: span("13:30", "14:30"),
        weekday: "monday",
      },
      {
        evening: span("19:30", "20:30"),
        morning: span("10:30", "11:30"),
        weekday: "tuesday",
      },
      {
        evening: span("18:30", "19:30"),
        morning: span("10:30", "11:30"),
        weekday: "wednesday",
      },
      {
        evening: span("18:30", "19:30"),
        morning: span("12:30", "13:30"),
        weekday: "thursday",
      },
      {
        evening: span("18:30", "19:30"),
        morning: span("12:30", "13:30"),
        weekday: "friday",
      },
      {
        evening: span("21:30", "22:30"),
        morning: span("10:30", "11:30"),
        weekday: "saturday",
      },
    ],
  };
}

function parigaram() {
  const rows = [
    ["sunday", "west", "jaggery", "வெல்லம்"],
    ["monday", "east", "curd", "தயிர்"],
    ["tuesday", "north", "milk", "பால்"],
    ["wednesday", "north", "milk", "பால்"],
    ["thursday", "south", "oil", "தைலம்"],
    ["friday", "west", "jaggery", "வெல்லம்"],
    ["saturday", "east", "curd", "தயிர்"],
  ] as const;
  return {
    source: {
      ...SHEET_SOURCE,
      note: "Direction and remedy read from the same 10 to 16 January 2027 sheet images.",
    },
    weekdays: rows.map(([weekday, direction, remedy, remedyTa]) => ({
      direction,
      remedy,
      remedyTa,
      weekday,
    })),
  };
}

function readText(path: string): string {
  return readFileSync(path, "utf8");
}

function signs(root: string, folder: string) {
  return RASI_SLUGS.map((slug) => ({
    rasi: rasiId(slug),
    text: parseRasiText(
      readText(join(root, "data/raw/rasi-palan", folder, `${slug}.html`)),
    ),
  }));
}

const CHECKS: readonly {
  kind: "flag" | "star" | "thithi";
  nameTa: string;
  value: string;
}[] = [
  { kind: "flag", nameTa: "தை அமாவாசை", value: "amavasai" },
  { kind: "thithi", nameTa: "ராம நவமி", value: "navami" },
  { kind: "flag", nameTa: "சித்ரா பௌர்ணமி", value: "pournami" },
  { kind: "flag", nameTa: "ஆடி அமாவாசை", value: "amavasai" },
  { kind: "thithi", nameTa: "மஹாளய அமவாஸ்யை", value: "amavasai" },
  { kind: "thithi", nameTa: "விஜய தசமி", value: "dasami" },
  { kind: "star", nameTa: "தைப் பூசம்", value: "poosam" },
  { kind: "star", nameTa: "ஆடி கிருத்திகை", value: "karthigai" },
  { kind: "star", nameTa: "வைகாசி விசாகம்", value: "visakam" },
  { kind: "star", nameTa: "மாசி மகம்", value: "magam" },
  { kind: "star", nameTa: "பங்குனி உத்திரம்", value: "uthram" },
  { kind: "star", nameTa: "ஆடிப் பூரம்", value: "pooram" },
  { kind: "star", nameTa: "கார்த்திகை தீபம்", value: "karthigai" },
  { kind: "star", nameTa: "ஆவணி அவிட்டம்", value: "avittam" },
];

export function buildManual(root: string): Record<string, string> {
  const festivals = stableSortByKey(
    parseFestivalNames(
      readText(join(root, "data/reference/snapshots/festivals-2027.html")),
    ).map((item) => {
      const label = festivalLabel(item.name);
      return {
        date: item.date,
        descriptionEn: label.descriptionEn,
        descriptionTa: label.descriptionTa,
        nameEn: label.nameEn,
        nameTa: item.name,
      };
    }),
    (item) => `${item.date} ${item.nameTa}`,
  );
  const holidays = parseHolidayNames(
    readText(
      join(root, "data/reference/snapshots/dailycalendartamil-2027.html"),
    ),
  ).map((item) => ({
    date: item.date,
    nameEn: item.name,
    nameTa: holidayLabel(item.name).nameTa,
  }));
  const muhurtham = parseMuhurthamEntries(
    readText(join(root, "data/reference/snapshots/muhurtham-2027.html")),
  );
  const english = signs(root, "english-2027");
  const tamilYear = signs(root, "tamil-year-2027");
  const chennai = parseCityYear(
    JSON.parse(readText(join(root, "data/2027/chennai.json"))) as unknown,
  );
  const tamilMismatches = muhurtham.filter((item) => {
    const day = entryAt(
      chennai.days.filter((entry) => entry.date === item.date),
      0,
    );
    return !sameTamilDay(item, {
      day: day.tamil.day,
      month: day.tamil.month.name,
    });
  });
  const differingSigns = countTextDifferences(
    english.map((item) => item.text),
    tamilYear.map((item) => item.text),
  );
  const festivalFile = parseFestivalsFile({
    festivals,
    source: {
      name: "tamildailycalendar.com",
      note: "Tamil names are the page text. English names and the one-line descriptions were written for this site.",
      retrieved: RETRIEVED,
      url: "https://www.tamildailycalendar.com/tamil_festival_dates.php?Year=2027",
    },
    year: 2027,
  });
  const holidayFile = parseHolidaysFile({
    holidays,
    source: {
      name: "dailycalendartamil.com",
      note: "tamildailycalendar.com has no 2027 government-holiday list. The Tamil Nadu government order was not available to compare. Tamil labels are translations of the English names on this page.",
      retrieved: RETRIEVED,
      url: "https://www.dailycalendartamil.com/tamil-calendar-2027/",
    },
    year: 2027,
  });
  const checks = CHECKS.map((check) => {
    const festival = entryAt(
      festivalFile.festivals.filter((item) => item.nameTa === check.nameTa),
      0,
    );
    const day = entryAt(
      chennai.days.filter((item) => item.date === festival.date),
      0,
    );
    const actual =
      check.kind === "thithi"
        ? day.thithi.atSunrise.name
        : check.kind === "star"
          ? day.nakshatra.atSunrise.name
          : flagText(
              day.specialDays.amavasai.observed,
              day.specialDays.pournami.observed,
              check.value,
            );
    return `- ${festival.date} ${festival.nameEn}: expected ${check.value}, found ${actual}`;
  });
  const coverage = [
    "# Manual data coverage, 2027",
    "",
    "## Festivals",
    "",
    `${String(festivalFile.festivals.length)} festivals from tamildailycalendar.com.`,
    "June has no row on that page.",
    "",
    "## Holidays",
    "",
    `${String(holidayFile.holidays.length)} holidays from dailycalendartamil.com.`,
    "tamildailycalendar.com `Year=2027` has no holiday list.",
    "The Tamil Nadu government order for 2027 was not available, so it is not compared.",
    "February, July, and November are marked on the second reference as having no holiday.",
    "",
    "## Muhurtham",
    "",
    `${String(muhurtham.length)} dates.`,
    `Tamil day numbers that differ from Chennai: ${String(tamilMismatches.length)}.`,
    "",
    "## Good times",
    "",
    "Nalla Neram, Gowri Nalla Neram, and the parigaram remedy are fixed weekday clocks from the 10 to 16 January 2027 sheets.",
    "Thursday evening Nalla Neram is blank on the sheet and is stored as null.",
    "",
    "## Rasi Palan",
    "",
    "English-year 2027: 12 signs, general descriptions as the pages wrote them.",
    "Tamil-year 2027: 12 signs.",
    `Signs whose Tamil-year text differs from the English-year text: ${String(differingSigns)}.`,
    "Monthly 2027: the site returned HTTP 500, so there is no text.",
    "Weekly 2027: the index page has no prediction text.",
    "Daily 2027: not published. The daily page is the current day.",
    "",
    "## Festival cross-check",
    "",
    "Each line compares the festival name with the Chennai day record.",
    "A difference is reported. The date is not edited.",
    "",
    ...checks,
    "",
  ].join("\n");
  return {
    "data/manual/festivals-2027.json": canonicalJson(festivalFile),
    "data/manual/gowri-nalla-neram.json": canonicalJson(
      parseNeramFile(gowriNeram()),
    ),
    "data/manual/holidays-2027.json": canonicalJson(holidayFile),
    "data/manual/muhurtham-2027.json": canonicalJson(
      parseMuhurthamFile({
        dates: muhurtham,
        source: {
          name: "tamildailycalendar.com",
          note: "English date, Tamil day, Tamil month, and paksha from the 2027 muhurtham tables.",
          retrieved: RETRIEVED,
          url: "https://www.tamildailycalendar.com/tamil_muhurtham_dates.php?Year=2027",
        },
        year: 2027,
      }),
    ),
    "data/manual/nalla-neram.json": canonicalJson(parseNeramFile(nallaNeram())),
    "data/manual/parigaram.json": canonicalJson(
      parseParigaramFile(parigaram()),
    ),
    "data/manual/rasi-palan-2027.json": canonicalJson(
      parseRasiPalanFile({
        gaps: [
          "monthly-2027: HTTP 500, no text",
          "weekly-2027: index page has no prediction text",
          "daily-2027: not published",
        ],
        periods: [
          {
            id: "english-year-2027",
            signs: english,
            source: {
              name: "tamildailycalendar.com",
              note: "Unedited general description from each sign page for date=2027.",
              retrieved: RETRIEVED,
              url: "https://www.tamildailycalendar.com/tamil_rasi_palan_yearly.php?date=2027",
            },
          },
          {
            id: "tamil-year-2027",
            signs: tamilYear,
            source: {
              name: "tamildailycalendar.com",
              note: "Unedited text from the Tamil-new-year sign pages for date=2027.",
              retrieved: RETRIEVED,
              url: "https://www.tamildailycalendar.com/tamil_rasi_palan_yearly_tamil.php?date=2027",
            },
          },
        ],
        year: 2027,
      }),
    ),
    "docs/manual/coverage-2027.md": coverage,
  };
}

export function sameTamilDay(
  expected: { tamilDay: number; tamilMonth: string },
  actual: { day: number; month: string },
): boolean {
  return (
    expected.tamilMonth === actual.month && expected.tamilDay === actual.day
  );
}

export function countTextDifferences(
  left: readonly string[],
  right: readonly string[],
): number {
  return left.filter((text, index) => text !== entryAt(right, index)).length;
}

export function flagText(
  amavasai: boolean,
  pournami: boolean,
  value: string,
): string {
  if (value === "amavasai") {
    return amavasai ? "amavasai" : "not-observed";
  }
  if (value === "pournami") {
    return pournami ? "pournami" : "not-observed";
  }
  return "not-observed";
}
