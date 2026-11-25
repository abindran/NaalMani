import { entryAt } from "../calendar/entry";
import { addCivilDays, formatIsoDate, type CivilDate } from "../calendar/time";
import { stableSortByKey } from "../stable-sort";

import { cellLines, htmlCells, htmlRows } from "./html";

const ENGLISH_MONTHS = [
  "January",
  "February",
  "March",
  "April",
  "May",
  "June",
  "July",
  "August",
  "September",
  "October",
  "November",
  "December",
] as const;

const TAMIL_MONTHS: readonly [string, string][] = [
  ["தை", "thai"],
  ["மாசி", "maasi"],
  ["பங்குனி", "panguni"],
  ["சித்திரை", "chithirai"],
  ["வைகாசி", "vaikasi"],
  ["ஆனி", "aani"],
  ["ஆடி", "aadi"],
  ["ஆவணி", "aavani"],
  ["புரட்டாசி", "purattasi"],
  ["ஐப்பசி", "aippasi"],
  ["கார்த்திகை", "karthigai"],
  ["மார்கழி", "margazhi"],
];

export interface MuhurthamRow {
  date: string;
  tamilDay: number;
  tamilMonth: string;
}

export interface InferredMonthStart {
  date: string;
  month: string;
}

function padDate(year: number, month: number, day: number): string {
  return formatIsoDate({ day, month, year });
}

function parseIso(iso: string): CivilDate {
  const match = /^(\d{4})-(\d{2})-(\d{2})$/.exec(iso);
  if (
    match?.[1] === undefined ||
    match[2] === undefined ||
    match[3] === undefined
  ) {
    throw new Error(`bad date ${iso}`);
  }
  return {
    day: Number(match[3]),
    month: Number(match[2]),
    year: Number(match[1]),
  };
}

export function parseMuhurthamRows(html: string): MuhurthamRow[] {
  const rows: MuhurthamRow[] = [];
  for (const row of htmlRows(html)) {
    const cells = htmlCells(row);
    if (cells.length !== 5) {
      continue;
    }
    const dateLines = cellLines(entryAt(cells, 0));
    const monthLines = cellLines(entryAt(cells, 1));
    const gregorianDay = dateLines[0];
    const tamilDayText = dateLines[1];
    const englishMonth = monthLines[0];
    const tamilMonthText = monthLines[1];
    if (
      gregorianDay === undefined ||
      tamilDayText === undefined ||
      englishMonth === undefined ||
      tamilMonthText === undefined
    ) {
      continue;
    }
    if (!/^\d{1,2}$/.test(gregorianDay) || !/^\d{1,2}$/.test(tamilDayText)) {
      continue;
    }
    const month = ENGLISH_MONTHS.indexOf(
      englishMonth as (typeof ENGLISH_MONTHS)[number],
    );
    const tamil = TAMIL_MONTHS.find(([label]) => label === tamilMonthText);
    if (month < 0 || tamil === undefined) {
      continue;
    }
    rows.push({
      date: padDate(2027, month + 1, Number(gregorianDay)),
      tamilDay: Number(tamilDayText),
      tamilMonth: tamil[1],
    });
  }
  if (rows.length === 0) {
    throw new Error("muhurtham table has no dated rows");
  }
  return rows;
}

export function inferMonthStarts(
  rows: readonly MuhurthamRow[],
): InferredMonthStart[] {
  const byMonth = new Map<string, string>();
  for (const row of rows) {
    if (row.tamilDay < 1) {
      throw new Error(`${row.date} has no Tamil day`);
    }
    const start = formatIsoDate(
      addCivilDays(parseIso(row.date), 1 - row.tamilDay),
    );
    const previous = byMonth.get(row.tamilMonth);
    if (previous !== undefined && previous !== start) {
      throw new Error(
        `${row.tamilMonth} starts on both ${previous} and ${start}`,
      );
    }
    byMonth.set(row.tamilMonth, start);
  }
  return stableSortByKey(
    [...byMonth.entries()].map(([month, date]) => ({ date, month })),
    (item) => item.date,
  );
}
