import { createHash } from "node:crypto";
import { readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { fileURLToPath } from "node:url";

import { describe, expect, it } from "vitest";

import { EPHEMERIS_FILES, ephemerisDirectory } from "./swiss";

describe("ephemeris checksums", () => {
  it("matches the committed SHA-256 list and no other se1 file", () => {
    const directory = ephemerisDirectory();
    const listed = readFileSync(join(directory, "checksums.sha256"), "utf8")
      .trim()
      .split("\n");
    const present = readdirSync(directory)
      .filter((name) => name.endsWith(".se1"))
      .sort();
    expect(present).toEqual([...EPHEMERIS_FILES].sort());
    expect(listed).toHaveLength(EPHEMERIS_FILES.length);
    const names: string[] = [];
    for (const line of listed) {
      const match = /^([0-9a-f]{64}) {2}(\S+)$/.exec(line);
      expect(match).not.toBeNull();
      if (match === null) {
        continue;
      }
      const digest = match[1];
      const name = match[2];
      expect(digest).toBeDefined();
      expect(name).toBeDefined();
      if (digest === undefined || name === undefined) {
        continue;
      }
      names.push(name);
      const actual = createHash("sha256")
        .update(readFileSync(join(directory, name)))
        .digest("hex");
      expect(actual).toBe(digest);
    }
    expect(names.slice().sort()).toEqual([...EPHEMERIS_FILES].sort());
    expect(fileURLToPath(new URL("../../../ephe/", import.meta.url))).toBe(
      directory,
    );
  });
});
