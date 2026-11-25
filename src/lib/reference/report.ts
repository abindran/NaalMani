import { createHash } from "node:crypto";
import { readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";

import { entryAt } from "../calendar/entry";
import { parseCityYear } from "../schema/records";

import { inferMonthStarts, parseMuhurthamRows } from "./muhurtham";
import { minutesApart, scoreDates, type DateScore } from "./score";
import { parseSpecialDayTable } from "./specials";

const SHEET_SUNRISE = "2027-01-15T06:34:00+05:30";
const SHEET_THITHI_END = "2027-01-15T09:43:00+05:30";
const SHEET_NAKSHATRA_END = "2027-01-15T19:43:00+05:30";

function readText(path: string): string {
  return readFileSync(path, "utf8");
}

function dataDigest(directory: string): string {
  const names = readdirSync(directory)
    .filter((name) => name.endsWith(".json"))
    .sort();
  const lines = names.map((name) => {
    const digest = createHash("sha256")
      .update(readFileSync(join(directory, name)))
      .digest("hex");
    return `${digest}  ${name}`;
  });
  lines.sort();
  return createHash("sha256").update(lines.join("\n")).digest("hex");
}

function scoreRow(label: string, score: DateScore): string {
  const onlyReference = score.onlyReference.join(", ");
  const onlyComputed = score.onlyComputed.join(", ");
  return `| ${label} | ${String(score.reference)} | ${String(score.computed)} | ${String(score.both)} | ${onlyReference.length > 0 ? onlyReference : "none"} | ${onlyComputed.length > 0 ? onlyComputed : "none"} |`;
}

export function buildAccuracyReport(root: string): string {
  const specials = parseSpecialDayTable(
    readText(join(root, "data/reference/snapshots/amavasai-2027.html")),
  );
  const starts = inferMonthStarts(
    parseMuhurthamRows(
      readText(join(root, "data/reference/snapshots/muhurtham-2027.html")),
    ),
  );
  const directory = join(root, "data/2027");
  const chennai = parseCityYear(
    JSON.parse(readText(join(directory, "chennai.json"))) as unknown,
  );
  const sample = entryAt(
    chennai.days.filter((day) => day.date === "2027-01-15"),
    0,
  );
  const observed = (
    column: "amavasai" | "ekadashi" | "karthigai" | "pournami" | "pradosham",
  ) =>
    chennai.days
      .filter((day) => day.specialDays[column].observed)
      .map((day) => day.date);
  const scores: [string, DateScore][] = [
    ["Amavasai", scoreDates(specials.amavasai, observed("amavasai"))],
    ["Pournami", scoreDates(specials.pournami, observed("pournami"))],
    ["Pradosham", scoreDates(specials.pradosham, observed("pradosham"))],
    ["Karthigai", scoreDates(specials.karthigai, observed("karthigai"))],
    ["Ekadashi", scoreDates(specials.ekadashi, observed("ekadashi"))],
    [
      "Shukla Sashti",
      scoreDates(
        specials.sashti,
        chennai.days
          .filter((day) => day.specialDays.sashti.skanda)
          .map((day) => day.date),
      ),
    ],
    [
      "Thiruvonam",
      scoreDates(
        specials.thiruvonam,
        chennai.days
          .filter((day) => day.nakshatra.atSunrise.name === "thiruvonam")
          .map((day) => day.date),
      ),
    ],
  ];
  const computedStarts = chennai.days
    .filter((day) => day.tamil.day === 1)
    .map((day) => `${day.tamil.month.name} ${day.date}`);
  const inferred = starts.map((item) => `${item.month} ${item.date}`);
  const monthMismatches = inferred.filter(
    (item) => !computedStarts.includes(item),
  );
  const aani = readdirSync(directory)
    .filter((name) => name.endsWith(".json"))
    .sort()
    .map((name) => {
      const file = parseCityYear(
        JSON.parse(readText(join(directory, name))) as unknown,
      );
      const start = entryAt(
        file.days.filter(
          (day) => day.tamil.month.name === "aani" && day.tamil.day === 1,
        ),
        0,
      );
      return `${file.cityId} ${start.date}`;
    });
  const sunriseDelta = minutesApart(sample.sunrise, SHEET_SUNRISE);
  const thithiDelta = minutesApart(
    sample.thithi.atSunrise.end,
    SHEET_THITHI_END,
  );
  const nakshatraDelta = minutesApart(
    sample.nakshatra.atSunrise.end,
    SHEET_NAKSHATRA_END,
  );
  return [
    "# Accuracy report, Chennai 2027",
    "",
    "Tolerances were fixed from the phase plan before these results were scored.",
    "A thithi or nakshatra end may differ by 2 minutes.",
    "Sunrise may differ by 1 minute.",
    "The Hijri date must be the same civil day.",
    "Thiyajyam, when a clock range is published, uses the same 2 minutes.",
    "",
    "## Choice",
    "",
    "The committed settings are True Chitra ayanamsa, apparent sunrise, and a Tamil month that starts on the sunset of the sankranti.",
    "Hijri stays the tabular calendar.",
    "Ekadashi stays the four-naazhigai arunodaya rule.",
    "Pradosham stays the 96 minutes before sunset.",
    "Thiyajyam stays pending.",
    "No day was patched on its own.",
    "",
    "## Tamil month starts",
    "",
    "The muhurtham pages give an English date and a Tamil day number.",
    "Counting back that day number gives the month start.",
    `Inferred starts: ${String(inferred.length)}. Differing from Chennai: ${String(monthMismatches.length)}.`,
    "",
    ...inferred.map((item) => `- ${item}`),
    "",
    "Margazhi does not appear as a crossed month on those pages.",
    `Computed Chennai month starts: ${computedStarts.join("; ")}.`,
    "",
    "Aani 1 by city, because the Mithuna sankranti is a few seconds from sunset:",
    "",
    ...aani.map((item) => `- ${item}`),
    "",
    "## Special-day table",
    "",
    "Source: `data/reference/snapshots/amavasai-2027.html`.",
    "The Sashti column on that page is the Shukla viratham, so it is compared with `skanda`.",
    "",
    "| Column | Reference | Computed | Same date | Only on the site | Only computed |",
    "| --- | --- | --- | --- | --- | --- |",
    ...scores.map(([label, score]) => scoreRow(label, score)),
    "",
    "## 15 January sheet",
    "",
    "The daily sheet is the image `2027/15012027.jpg` on tamildailycalendar.com.",
    "A saved copy is `data/reference/snapshots/sheets/15012027.jpg`.",
    "The readable line is Shukla Saptami until 09:43, Revathi until 19:43, sunrise 06:34, and Thai 1.",
    `Computed sunrise differs by ${String(sunriseDelta)} minute.`,
    `Computed Saptami end differs by ${String(thithiDelta)} minutes.`,
    `Computed Revathi end differs by ${String(nakshatraDelta)} minutes.`,
    "Thithi is Moon minus Sun, so changing the ayanamsa does not move it.",
    "The sheet clock is not used as a patch.",
    "The same image does not publish yogam, a karanam name, Hijri, sunset, or a Thiyajyam start and end.",
    "It prints `தியாஜ் 03.00`, which is one figure and not a clock range, so the offset table stays empty.",
    "",
    "## Data digest",
    "",
    `\`data/2027\` sha256 \`${dataDigest(directory)}\`.`,
    "",
  ].join("\n");
}
