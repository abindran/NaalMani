import { describe, expect, it } from "vitest";

import { errorText, parseComputeArgs } from "./args";

describe("parseComputeArgs", () => {
  it("reads a year, a city, and an output directory", () => {
    expect(
      parseComputeArgs(["--year", "2027", "--city", "chennai"], "/repo"),
    ).toEqual({
      cityId: "chennai",
      kind: "run",
      outDirectory: "/repo/data/2027",
      year: 2027,
    });
    const withOutput = parseComputeArgs(
      ["--city", "all", "--out", "/tmp/out", "--year", "2027"],
      "/repo",
    );
    expect(withOutput.kind).toBe("run");
    if (withOutput.kind === "run") {
      expect(withOutput.outDirectory).toBe("/tmp/out");
    }
    expect(parseComputeArgs(["--help"], "/repo")).toEqual({ kind: "help" });
  });

  it("rejects incomplete or out-of-scope arguments", () => {
    expect(() => parseComputeArgs([], "/repo")).toThrow(/--year/);
    expect(() => parseComputeArgs(["--year", "2027"], "/repo")).toThrow(
      /--city/,
    );
    expect(() =>
      parseComputeArgs(["--year", "2027", "--city", ""], "/repo"),
    ).toThrow(/--city/);
    expect(() =>
      parseComputeArgs(["--year", "2026", "--city", "chennai"], "/repo"),
    ).toThrow(/2027/);
    expect(() =>
      parseComputeArgs(["--year", "2028", "--city", "chennai"], "/repo"),
    ).toThrow(/2027/);
    expect(() =>
      parseComputeArgs(["--year", "year", "--city", "chennai"], "/repo"),
    ).toThrow(/integer/);
    expect(() => parseComputeArgs(["--year"], "/repo")).toThrow(
      /needs a value/,
    );
    expect(() => parseComputeArgs(["--year", "--city"], "/repo")).toThrow(
      /needs a value/,
    );
    expect(() => parseComputeArgs(["--city"], "/repo")).toThrow(
      /needs a value/,
    );
    expect(() => parseComputeArgs(["--out"], "/repo")).toThrow(/needs a value/);
    expect(() => parseComputeArgs(["--nope"], "/repo")).toThrow(
      /unknown argument/,
    );
    expect(() => parseComputeArgs(["--help", "more"], "/repo")).toThrow(
      /unknown argument/,
    );
  });
});

describe("errorText", () => {
  it("uses an error message and a fallback", () => {
    expect(errorText(new Error("boom"))).toBe("boom");
    expect(errorText("boom")).toBe("compute failed");
  });
});
