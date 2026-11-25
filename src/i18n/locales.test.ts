import { describe, expect, it } from "vitest";

import { defaultLocale, localeCodes, otherLocale } from "./locales";

describe("locales", () => {
  it("serves Tamil without a prefix and English as the other locale", () => {
    expect(defaultLocale).toBe("ta");
    expect(localeCodes).toEqual(["ta", "en"]);
    expect(otherLocale("ta").code).toBe("en");
    expect(otherLocale("en").code).toBe("ta");
  });
});
