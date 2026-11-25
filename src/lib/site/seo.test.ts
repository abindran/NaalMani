import { describe, expect, it } from "vitest";

import { chennaiYear, dayByDate } from "./content";
import {
  assertPageMeta,
  beaconToken,
  dayDescription,
  jsonScript,
  pageDescription,
  pageJsonLd,
  pageTitle,
  robotsTxt,
  sitemapXml,
  TITLE_MARK,
} from "./seo";
import { trustIds, trustPages } from "./trust";

describe("page meta", () => {
  it("keeps titles and descriptions inside the limits", () => {
    expect(pageTitle("நாள்மணி")).toContain(TITLE_MARK);
    expect(pageTitle("").length).toBeLessThanOrEqual(60);
    expect(pageDescription("A short line.")).toBe("A short line.");
    expect(() => pageTitle("x".repeat(40))).toThrow(/title length/);
    expect(() => {
      assertPageMeta("too short", "ok");
    }).toThrow(/title length/);
    expect(() => {
      assertPageMeta(TITLE_MARK.repeat(4), "ok");
    }).toThrow(/title length/);
    expect(() => pageDescription("")).toThrow(/description length/);
    expect(() => pageDescription("y".repeat(161))).toThrow(
      /description length/,
    );
    const day = dayByDate("2027-01-15");
    expect(dayDescription("ta", day)).toContain("தை");
    expect(dayDescription("en", day)).toContain("thai");
    for (const item of chennaiYear().days) {
      dayDescription("ta", item);
      dayDescription("en", item);
    }
  });

  it("omits the analytics token unless it is a plain id", () => {
    expect(beaconToken(undefined)).toBeNull();
    expect(beaconToken("")).toBeNull();
    expect(beaconToken("abc_123")).toBe("abc_123");
    expect(() => beaconToken("not a token")).toThrow(/unexpected/);
  });

  it("writes JSON-LD, the sitemap, and robots.txt", () => {
    expect(jsonScript({ name: "<நாள்மணி>" })).toBe('{"name":"\\u003cநாள்மணி>"}');
    const home = pageJsonLd({
      canonical: "https://naalmani.uyil.org/",
      description: "Home",
      home: true,
      locale: "ta",
      title: TITLE_MARK,
    });
    expect(home).toContain("WebSite");
    expect(home).toContain("BreadcrumbList");
    const inner = pageJsonLd({
      canonical: "https://naalmani.uyil.org/about/",
      description: "About",
      home: false,
      locale: "en",
      title: pageTitle("About"),
    });
    expect(inner).not.toContain("WebSite");
    const xml = sitemapXml("https://naalmani.uyil.org", ["/", "/en/"]);
    expect(xml).toContain("<loc>https://naalmani.uyil.org/</loc>");
    expect(xml).toContain("<loc>https://naalmani.uyil.org/en/</loc>");
    expect(robotsTxt("https://naalmani.uyil.org")).toContain(
      "Sitemap: https://naalmani.uyil.org/sitemap.xml",
    );
    for (const id of trustIds) {
      expect(trustPages[id].ta.title).toContain(TITLE_MARK);
      expect(trustPages[id].en.description.length).toBeGreaterThan(0);
    }
  });
});
