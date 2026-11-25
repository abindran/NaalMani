import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";

import { describe, expect, it } from "vitest";

import { collectPages } from "./collect";
import { inferMonthStarts, parseMuhurthamRows } from "./muhurtham";
import { buildAccuracyReport } from "./report";
import { minutesApart, scoreDates } from "./score";
import { parseSpecialDayTable } from "./specials";

const root = fileURLToPath(new URL("../../../", import.meta.url));

function monthRow(month: string, day: string): string {
  const cells = [
    `<td>${month}</td>`,
    ...Array.from({ length: 14 }, () => `<td>${day}</td>`),
  ];
  return `<tr>${cells.join("")}</tr>`;
}

describe("reference parsers", () => {
  it("reads the saved 2027 tables", () => {
    const specials = parseSpecialDayTable(
      readFileSync(
        `${root}data/reference/snapshots/amavasai-2027.html`,
        "utf8",
      ),
    );
    expect(specials.amavasai).toContain("2027-01-07");
    expect(specials.ekadashi).toContain("2027-01-18");
    expect(specials.pradosham).toHaveLength(25);
    const rows = parseMuhurthamRows(
      readFileSync(
        `${root}data/reference/snapshots/muhurtham-2027.html`,
        "utf8",
      ),
    );
    const starts = inferMonthStarts(rows);
    expect(starts).toContainEqual({ date: "2027-01-15", month: "thai" });
    expect(starts).toContainEqual({ date: "2027-04-14", month: "chithirai" });
    expect(starts.some((item) => item.month === "margazhi")).toBe(false);
  });

  it("rejects a broken special-day page and skips rows that are not dates", () => {
    expect(() => parseSpecialDayTable("<p>none</p>")).toThrow(/not found/);
    const months = [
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
    ];
    expect(() =>
      parseSpecialDayTable(
        `Year - 2027${months.map((month) => monthRow(month, "1")).join("")}`,
      ),
    ).toThrow(/missing a month/);
    expect(() =>
      parseSpecialDayTable(
        `Year - 2027${monthRow("January", "32")}${months
          .slice(1)
          .map((month) => monthRow(month, "1"))
          .join("")}${monthRow("December", "1")}`,
      ),
    ).toThrow(/day 32/);
    const ignored = parseSpecialDayTable(
      `Year - 2027<tr><td>Note</td></tr><tr><td>Friday</td><td>1</td></tr>${[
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
      ]
        .map((month) => monthRow(month, "Thu"))
        .join("")}`,
    );
    expect(ignored.amavasai).toEqual([]);
  });

  it("checks muhurtham rows before inferring a start", () => {
    expect(() =>
      parseMuhurthamRows("<table><tr><td>x</td></tr></table>"),
    ).toThrow(/no dated/);
    const mixed = parseMuhurthamRows(
      `<tr><td>only</td></tr>
      <tr><td>xx<br/>yy</td><td>January<br/>தை</td><td>a</td><td>b</td><td>c</td></tr>
      <tr><td>10<br/>1</td><td>Notamonth<br/>தை</td><td>a</td><td>b</td><td>c</td></tr>
      <tr><td>10<br/>1</td><td>January<br/>இல்லை</td><td>a</td><td>b</td><td>c</td></tr>
      <tr><td>15<br/>1</td><td>January<br/>தை</td><td>2027</td><td>Fri</td><td>x</td></tr>`,
    );
    expect(mixed).toEqual([
      { date: "2027-01-15", tamilDay: 1, tamilMonth: "thai" },
    ]);
    expect(() =>
      inferMonthStarts([
        { date: "2027-01-20", tamilDay: 6, tamilMonth: "thai" },
        { date: "2027-01-21", tamilDay: 6, tamilMonth: "thai" },
      ]),
    ).toThrow(/starts on both/);
    expect(() =>
      inferMonthStarts([
        { date: "2027-01-20", tamilDay: 0, tamilMonth: "thai" },
      ]),
    ).toThrow(/no Tamil day/);
    expect(() =>
      inferMonthStarts([{ date: "bad", tamilDay: 1, tamilMonth: "thai" }]),
    ).toThrow(/bad date/);
  });

  it("scores date lists and clock gaps", () => {
    expect(scoreDates(["2027-01-01", "2027-01-01"], ["2027-01-02"])).toEqual({
      both: 0,
      computed: 1,
      onlyComputed: ["2027-01-02"],
      onlyReference: ["2027-01-01"],
      reference: 1,
    });
    expect(scoreDates(["2027-01-02"], ["2027-01-01", "2027-01-02"]).both).toBe(
      1,
    );
    expect(
      minutesApart("2027-01-15T14:13:59+05:30", "2027-01-15T09:43:00+05:30"),
    ).toBe(270);
    expect(() => minutesApart("noon", "2027-01-15T09:43:00+05:30")).toThrow(
      /ISO/,
    );
  });

  it("stops a collection on 429 and refuses a disallowed path", async () => {
    const slept: number[] = [];
    const stopped = await collectPages({
      fetchPage: (url) =>
        Promise.resolve({
          body: new Uint8Array([1]),
          status: url.endsWith("/b") ? 429 : 200,
        }),
      robots: "User-agent: *\nDisallow:\n",
      sleep: (milliseconds) => {
        slept.push(milliseconds);
        return Promise.resolve();
      },
      urls: [
        "https://example.test/a",
        "https://example.test/b",
        "https://example.test/c",
      ],
    });
    expect(stopped.stopped).toBe(429);
    expect(stopped.pages.map((page) => page.status)).toEqual([200, 429]);
    expect(stopped.pages[1]?.body).toBeNull();
    expect(slept).toEqual([3000]);
    const empty = await collectPages({
      fetchPage: () => Promise.resolve({ body: new Uint8Array(), status: 200 }),
      robots: "User-agent: *\nDisallow:\n",
      sleep: () => Promise.resolve(),
      urls: [],
    });
    expect(empty.pages).toEqual([]);
    expect(empty.stopped).toBeNull();
    await expect(
      collectPages({
        fetchPage: () =>
          Promise.resolve({ body: new Uint8Array(), status: 200 }),
        robots: "User-agent: *\nDisallow: /secret\n",
        sleep: () => Promise.resolve(),
        urls: ["https://example.test/secret"],
      }),
    ).rejects.toThrow(/disallows/);
  });
});

describe("accuracy report", () => {
  it("matches the committed page", () => {
    const report = buildAccuracyReport(root);
    expect(report).toBe(readFileSync(`${root}docs/accuracy/2027.md`, "utf8"));
    expect(report).toContain("Differing from Chennai: 0");
    expect(report).toContain("270 minutes");
  });
});
