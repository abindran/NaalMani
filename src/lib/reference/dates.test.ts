import { describe, expect, it } from "vitest";

import { referenceDates } from "./dates";

describe("reference dates", () => {
  it("covers every month twice and the hard cases", () => {
    const dates = referenceDates();
    expect(dates.length).toBeGreaterThanOrEqual(32);
    const months = new Map<string, number>();
    for (const item of dates) {
      expect(item.date.startsWith("2027-")).toBe(true);
      expect(item.reason.length).toBeGreaterThan(0);
      const month = item.date.slice(5, 7);
      months.set(month, (months.get(month) ?? 0) + 1);
    }
    expect(months.size).toBe(12);
    for (const count of months.values()) {
      expect(count).toBeGreaterThanOrEqual(2);
    }
    const byDate = new Map(dates.map((item) => [item.date, item.reason]));
    expect(byDate.get("2027-01-19")).toMatch(/skipped/i);
    expect(byDate.get("2027-04-14")).toMatch(/Chithirai/);
    expect(byDate.get("2027-12-31")).toMatch(/last civil/);
    expect(byDate.get("2027-01-15")).toMatch(/middle/);
  });
});
