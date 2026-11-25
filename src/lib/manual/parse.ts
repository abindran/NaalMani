import { entryAt } from "../calendar/entry";
import { cellLines, htmlCells, htmlRows } from "../reference/html";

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

export interface DatedName {
  date: string;
  name: string;
}

export interface MuhurthamEntry {
  date: string;
  paksha: "krishna" | "shukla";
  tamilDay: number;
  tamilMonth: string;
}

function pad(value: number): string {
  return String(value).padStart(2, "0");
}

function definedTexts(
  values: readonly (string | undefined)[],
): string[] | null {
  const texts: string[] = [];
  for (const value of values) {
    if (value === undefined) {
      return null;
    }
    texts.push(value);
  }
  return texts;
}

function monthNumber(name: string): number {
  const index = MONTHS.indexOf(name as (typeof MONTHS)[number]);
  if (index < 0) {
    throw new Error(`unknown month ${name}`);
  }
  return index + 1;
}

export function parseFestivalNames(html: string): DatedName[] {
  const found: DatedName[] = [];
  for (const row of htmlRows(html)) {
    const cells = htmlCells(row);
    if (cells.length !== 1) {
      continue;
    }
    const lines = cellLines(entryAt(cells, 0));
    const heading = lines[0];
    if (heading === undefined) {
      continue;
    }
    const name = lines.slice(1).join(" ").trim();
    if (name.length === 0) {
      continue;
    }
    const match =
      /^(\d{1,2})\s+(January|February|March|April|May|June|July|August|September|October|November|December|Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\s+2027/.exec(
        heading,
      );
    if (match === null) {
      continue;
    }
    const short: Record<string, string> = {
      Apr: "April",
      Aug: "August",
      Dec: "December",
      Feb: "February",
      Jan: "January",
      Jul: "July",
      Jun: "June",
      Mar: "March",
      May: "May",
      Nov: "November",
      Oct: "October",
      Sep: "September",
    };
    const monthName = short[entryAt(match, 2)] ?? entryAt(match, 2);
    found.push({
      date: `2027-${pad(monthNumber(monthName))}-${pad(Number(entryAt(match, 1)))}`,
      name,
    });
  }
  if (found.length === 0) {
    throw new Error("festival page has no dated rows");
  }
  return found;
}

export function parseHolidayNames(html: string): DatedName[] {
  const tables = html.match(
    /<table id="tablepress-[^"]+_holiday"[\s\S]*?<\/table>/g,
  );
  if (tables === null) {
    throw new Error("holiday tables were not found");
  }
  const found: DatedName[] = [];
  for (const table of tables) {
    for (const row of htmlRows(table)) {
      const cells = htmlCells(row);
      if (cells.length < 3) {
        continue;
      }
      const dateText = cellLines(entryAt(cells, 0)).join(" ");
      const name = cellLines(entryAt(cells, 2)).join(" ").trim();
      if (name.toLowerCase().startsWith("no holiday")) {
        continue;
      }
      const match =
        /^(January|February|March|April|May|June|July|August|September|October|November|December)\s+(\d{1,2})$/.exec(
          dateText,
        );
      if (match === null) {
        throw new Error(`holiday date is not readable: ${dateText}`);
      }
      found.push({
        date: `2027-${pad(monthNumber(entryAt(match, 1)))}-${pad(Number(entryAt(match, 2)))}`,
        name,
      });
    }
  }
  if (found.length === 0) {
    throw new Error("holiday tables have no dates");
  }
  return found;
}

export function parseMuhurthamEntries(html: string): MuhurthamEntry[] {
  const found: MuhurthamEntry[] = [];
  for (const row of htmlRows(html)) {
    const cells = htmlCells(row);
    if (cells.length !== 5) {
      continue;
    }
    const dateLines = cellLines(entryAt(cells, 0));
    const monthLines = cellLines(entryAt(cells, 1));
    const pirai = cellLines(entryAt(cells, 4))[0];
    const gregorianDay = dateLines[0];
    const tamilDayText = dateLines[1];
    const englishMonth = monthLines[0];
    const tamilMonthText = monthLines[1];
    const texts = definedTexts([
      gregorianDay,
      tamilDayText,
      englishMonth,
      tamilMonthText,
      pirai,
    ]);
    if (texts === null) {
      continue;
    }
    const dayText = entryAt(texts, 0);
    const tamilDayTextPresent = entryAt(texts, 1);
    const monthText = entryAt(texts, 2);
    const tamilMonthPresent = entryAt(texts, 3);
    const piraiText = entryAt(texts, 4);
    if (!/^\d{1,2}$/.test(dayText) || !/^\d{1,2}$/.test(tamilDayTextPresent)) {
      continue;
    }
    const tamil = TAMIL_MONTHS.find(([label]) => label === tamilMonthPresent);
    if (tamil === undefined) {
      continue;
    }
    const paksha =
      piraiText === "Valarpirai"
        ? "shukla"
        : piraiText === "Theipirai"
          ? "krishna"
          : null;
    if (paksha === null) {
      throw new Error(`unknown pirai ${piraiText}`);
    }
    found.push({
      date: `2027-${pad(monthNumber(monthText))}-${pad(Number(dayText))}`,
      paksha,
      tamilDay: Number(tamilDayTextPresent),
      tamilMonth: tamil[1],
    });
  }
  if (found.length === 0) {
    throw new Error("muhurtham page has no dated rows");
  }
  return found;
}

const RASI_IDS: Record<string, string> = {
  danusu: "dhanusu",
  kanni: "kanni",
  katakam: "kadagam",
  kumbam: "kumbam",
  makaram: "makaram",
  meenam: "meenam",
  mesham: "mesham",
  mithunam: "mithunam",
  rishabam: "rishabam",
  simmam: "simmam",
  thulam: "thulam",
  viruchikam: "vrischikam",
};

export function parseRasiText(html: string): string {
  const match =
    /<div class="col-sm-12">\s*<strong>\s*(General Predictions[\s\S]*?)<\/div>/.exec(
      html,
    );
  const block = match?.[1];
  if (block === undefined) {
    throw new Error("rasi prediction text was not found");
  }
  const text = block
    .replace(/<br\s*\/?>/gi, "\n")
    .replace(/<[^>]+>/g, "")
    .replaceAll("&nbsp;", " ")
    .replaceAll("&amp;", "&");
  const paragraphs = text
    .split("\n")
    .map((line) => line.replace(/\s+/g, " ").trim())
    .filter((line) => line.length > 0);
  if (paragraphs.length < 2) {
    throw new Error("rasi prediction text is too short");
  }
  return paragraphs.join("\n\n");
}

export function rasiId(slug: string): string {
  const id = RASI_IDS[slug];
  if (id === undefined) {
    throw new Error(`unknown rasi ${slug}`);
  }
  return id;
}
