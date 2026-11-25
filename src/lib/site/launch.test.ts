import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";

import { describe, expect, it } from "vitest";

import { assertLaunchFiles } from "./launch";

const root = fileURLToPath(new URL("../../../", import.meta.url));

describe("launch files", () => {
  it("keeps the Pages headers and the year redirects", () => {
    const headers = readFileSync(`${root}public/_headers`, "utf8");
    const redirects = readFileSync(`${root}public/_redirects`, "utf8");
    expect(() => {
      assertLaunchFiles(headers, redirects);
    }).not.toThrow();
    expect(() => {
      assertLaunchFiles("X-Content-Type-Options: nosniff", redirects);
    }).toThrow(/missing header/);
    expect(() => {
      assertLaunchFiles(`${headers}\nunsafe-eval`, redirects);
    }).toThrow(/eval/);
    expect(() => {
      assertLaunchFiles(headers, "");
    }).toThrow(/missing redirect/);
  });
});
