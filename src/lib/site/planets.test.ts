import { describe, expect, it } from "vitest";

import { entryAt } from "../calendar/entry";

import { chennaiCharts } from "./planets";

describe("Chennai planet charts", () => {
  it("puts the Sun in Makaram on 15 January 2027", async () => {
    const first = await chennaiCharts();
    const second = await chennaiCharts();
    expect(second).toBe(first);
    expect(first.size).toBe(365);
    const marks = first.get("2027-01-15");
    expect(marks).toBeDefined();
    if (marks === undefined) {
      return;
    }
    expect(entryAt(marks, 9).some((mark) => mark.id === "sun")).toBe(true);
  });
});
