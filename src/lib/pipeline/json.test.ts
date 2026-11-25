import { format, resolveConfig } from "prettier";
import { describe, expect, it } from "vitest";

import { canonicalJson } from "./json";

describe("canonicalJson", () => {
  it("sorts keys, keeps array order, and matches Prettier", async () => {
    const text = canonicalJson({
      b: 1,
      a: [true, null, "சென்னை", { d: 2, c: 3 }],
    });
    expect(text).toBe(
      `${JSON.stringify({ a: [true, null, "சென்னை", { c: 3, d: 2 }], b: 1 }, null, 2)}\n`,
    );
    const config = await resolveConfig(
      new URL("../../../package.json", import.meta.url).pathname,
    );
    const formatted = await format(text, { ...config, parser: "json" });
    expect(formatted).toBe(text);
  });

  it("rejects values that are not stable JSON", () => {
    expect(() => canonicalJson(undefined)).toThrow(/undefined/);
    expect(() => canonicalJson([undefined])).toThrow(/undefined/);
    expect(() => canonicalJson({ a: undefined })).toThrow(/undefined/);
    expect(() => canonicalJson(1.5)).toThrow(/integers/);
    expect(() => canonicalJson(Number.NaN)).toThrow(/integers/);
    expect(() => canonicalJson(Symbol("x"))).toThrow(/does not allow/);
    expect(() => canonicalJson(() => 1)).toThrow(/does not allow/);
  });
});
