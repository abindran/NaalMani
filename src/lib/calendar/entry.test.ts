import { describe, expect, it } from "vitest";

import { entryAt } from "./entry";

describe("entryAt", () => {
  it("returns the item at a known index", () => {
    expect(entryAt(["ashwini", "bharani"], 1)).toBe("bharani");
  });

  it("throws when the index is outside the table", () => {
    expect(() => entryAt(["ashwini"], 1)).toThrow(/outside the table/);
    expect(() => entryAt(["ashwini"], -1)).toThrow(/outside the table/);
  });
});
