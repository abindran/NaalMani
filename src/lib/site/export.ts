import { entryAt } from "../calendar/entry";
import { stableSortByKey } from "../stable-sort";

import { loadFestivals, loadHolidays } from "./content";

export const ICS_STAMP = "20241123T000000Z";

export function icsSlug(title: string): string {
  const slug = title
    .toLowerCase()
    .replaceAll(/[^a-z0-9]+/g, "-")
    .replaceAll(/^-+/g, "")
    .replaceAll(/-+$/g, "");
  return slug.length === 0 ? "event" : slug;
}

export function escapeIcs(text: string): string {
  return text
    .replaceAll("\\", "\\\\")
    .replaceAll("\n", "\\n")
    .replaceAll(",", "\\,")
    .replaceAll(";", "\\;");
}

export function foldIcsLine(line: string): string {
  const encoder = new TextEncoder();
  if (encoder.encode(line).length <= 75) {
    return line;
  }
  const parts: string[] = [];
  let current = "";
  for (const char of line) {
    const next = `${current}${char}`;
    if (encoder.encode(next).length > 75) {
      parts.push(current);
      current = char;
    } else {
      current = next;
    }
  }
  parts.push(current);
  return parts
    .map((part, index) => (index === 0 ? part : ` ${part}`))
    .join("\r\n");
}

export function nextIsoDate(iso: string): string {
  const match = /^(\d{4})-(\d{2})-(\d{2})$/.exec(iso);
  if (match === null) {
    throw new Error(`bad date ${iso}`);
  }
  const utc = new Date(
    Date.UTC(
      Number(entryAt(match, 1)),
      Number(entryAt(match, 2)) - 1,
      Number(entryAt(match, 3)) + 1,
    ),
  );
  const month = String(utc.getUTCMonth() + 1).padStart(2, "0");
  const day = String(utc.getUTCDate()).padStart(2, "0");
  return `${String(utc.getUTCFullYear())}-${month}-${day}`;
}

export interface CalendarEvent {
  date: string;
  summary: string;
  uid: string;
}

export function calendarIcs(events: readonly CalendarEvent[]): string {
  const lines = [
    "BEGIN:VCALENDAR",
    "VERSION:2.0",
    "PRODID:-//Naalmani//Tamil Daily Calendar//EN",
    "CALSCALE:GREGORIAN",
    "METHOD:PUBLISH",
    "X-WR-CALNAME:Naalmani 2027",
  ];
  for (const event of stableSortByKey(
    events,
    (item) => `${item.date}\n${item.uid}`,
  )) {
    const day = event.date.replaceAll("-", "");
    lines.push(
      "BEGIN:VEVENT",
      `UID:${event.uid}`,
      `DTSTAMP:${ICS_STAMP}`,
      `DTSTART;VALUE=DATE:${day}`,
      `DTEND;VALUE=DATE:${nextIsoDate(event.date).replaceAll("-", "")}`,
      `SUMMARY:${escapeIcs(event.summary)}`,
      "END:VEVENT",
    );
  }
  lines.push("END:VCALENDAR");
  return `${lines.map((line) => foldIcsLine(line)).join("\r\n")}\r\n`;
}

export function festivalCalendar(): string {
  const festivals = loadFestivals().festivals.map((item) => ({
    date: item.date,
    summary: item.nameEn,
    uid: `naalmani-${item.date}-${icsSlug(item.nameEn)}@naalmani.uyil.org`,
  }));
  const holidays = loadHolidays().holidays.map((item) => ({
    date: item.date,
    summary: item.nameEn,
    uid: `naalmani-${item.date}-${icsSlug(item.nameEn)}@naalmani.uyil.org`,
  }));
  return calendarIcs([...festivals, ...holidays]);
}
