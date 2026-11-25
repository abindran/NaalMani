import { entryAt } from "../calendar/entry";

import { cellLines, htmlCells, htmlRows } from "./html";

export const SPECIAL_COLUMNS = [
  "amavasai",
  "pournami",
  "pradosham",
  "karthigai",
  "ashtami",
  "navami",
  "sashti",
  "sankatahara-chathurthi",
  "thiruvonam",
  "maadha-sivarathiri",
  "ekadashi",
  "chathurthi",
  "chandra-darisanam",
  "karinaal",
] as const;

export type SpecialColumn = (typeof SPECIAL_COLUMNS)[number];

const MONTHS = [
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

function pad(value: number): string {
  return String(value).padStart(2, "0");
}

function daysInMonth(month: number): number {
  return new Date(Date.UTC(2027, month, 0)).getUTCDate();
}

export function parseSpecialDayTable(
  html: string,
): Record<SpecialColumn, string[]> {
  const start = html.indexOf("Year - 2027");
  if (start < 0) {
    throw new Error("special-day table for 2027 was not found");
  }
  const found = Object.fromEntries(
    SPECIAL_COLUMNS.map((column) => [column, [] as string[]]),
  ) as Record<SpecialColumn, string[]>;
  const monthsSeen = new Set<string>();
  for (const row of htmlRows(html.slice(start))) {
    const cells = htmlCells(row);
    if (cells.length !== SPECIAL_COLUMNS.length + 1) {
      continue;
    }
    const monthName = cellLines(entryAt(cells, 0)).join(" ");
    const month = MONTHS.indexOf(monthName as (typeof MONTHS)[number]);
    if (month < 0) {
      continue;
    }
    monthsSeen.add(monthName);
    const limit = daysInMonth(month + 1);
    for (let index = 0; index < SPECIAL_COLUMNS.length; index += 1) {
      const column = entryAt(SPECIAL_COLUMNS, index);
      const lines = cellLines(entryAt(cells, index + 1));
      for (const line of lines) {
        const match = /\b(\d{1,2})\b/.exec(line);
        if (match?.[1] === undefined) {
          continue;
        }
        const day = Number(match[1]);
        if (day < 1 || day > limit) {
          throw new Error(`${monthName} ${column} has day ${String(day)}`);
        }
        found[column].push(`2027-${pad(month + 1)}-${pad(day)}`);
      }
    }
  }
  if (monthsSeen.size !== 12) {
    throw new Error("special-day table is missing a month");
  }
  return found;
}
