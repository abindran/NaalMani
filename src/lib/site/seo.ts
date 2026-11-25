import type { LocaleCode } from "../../i18n/locales";

export const TITLE_MARK = "Tamil Daily Calendar";
export const TITLE_LIMIT = 60;
export const DESCRIPTION_LIMIT = 160;
export const SITE_ORIGIN = "https://naalmani.uyil.org";

export function assertPageMeta(title: string, description: string): void {
  if (!title.includes(TITLE_MARK) || title.length > TITLE_LIMIT) {
    throw new Error(`title length ${String(title.length)}`);
  }
  if (description.length === 0 || description.length > DESCRIPTION_LIMIT) {
    throw new Error(`description length ${String(description.length)}`);
  }
}

export function pageTitle(lead: string): string {
  const title = lead.length === 0 ? TITLE_MARK : `${lead} – ${TITLE_MARK}`;
  assertPageMeta(title, "x");
  return title;
}

export function pageDescription(text: string): string {
  assertPageMeta(TITLE_MARK, text);
  return text;
}

export function dayDescription(
  locale: LocaleCode,
  day: {
    nakshatra: { atSunrise: { name: string; nameTa: string } };
    tamil: { day: number; month: { name: string; nameTa: string } };
    thithi: { atSunrise: { name: string; nameTa: string } };
  },
): string {
  const text =
    locale === "ta"
      ? `${day.tamil.month.nameTa} ${String(day.tamil.day)}, ${day.thithi.atSunrise.nameTa}, ${day.nakshatra.atSunrise.nameTa}.`
      : `${day.tamil.month.name} ${String(day.tamil.day)}, ${day.thithi.atSunrise.name}, ${day.nakshatra.atSunrise.name}.`;
  return pageDescription(text);
}

export function beaconToken(value: string | undefined): string | null {
  if (value === undefined || value === "") {
    return null;
  }
  if (!/^[A-Za-z0-9_-]+$/.test(value)) {
    throw new Error("PUBLIC_CF_BEACON_TOKEN has an unexpected character");
  }
  return value;
}

export function jsonScript(value: unknown): string {
  return JSON.stringify(value).replaceAll("<", "\\u003c");
}

export function pageJsonLd(input: {
  canonical: string;
  description: string;
  home: boolean;
  locale: LocaleCode;
  title: string;
}): string {
  const page = {
    "@type": "WebPage",
    description: input.description,
    inLanguage: input.locale,
    name: input.title,
    url: input.canonical,
  };
  const crumbs = {
    "@type": "BreadcrumbList",
    itemListElement: [
      {
        "@type": "ListItem",
        item: input.home ? input.canonical : `${SITE_ORIGIN}/`,
        name: input.locale === "ta" ? "முகப்பு" : "Home",
        position: 1,
      },
      {
        "@type": "ListItem",
        item: input.canonical,
        name: input.title,
        position: 2,
      },
    ],
  };
  const graph = input.home
    ? [
        {
          "@type": "WebSite",
          inLanguage: ["ta", "en"],
          name: "நாள்மணி",
          url: `${SITE_ORIGIN}/`,
        },
        page,
        crumbs,
      ]
    : [page, crumbs];
  return jsonScript({ "@context": "https://schema.org", "@graph": graph });
}

export function sitemapXml(
  origin: string,
  pathnames: readonly string[],
): string {
  const body = pathnames
    .map((pathname) => `  <url><loc>${origin}${pathname}</loc></url>`)
    .join("\n");
  return `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n${body}\n</urlset>\n`;
}

export function robotsTxt(origin: string): string {
  return `User-agent: *\nAllow: /\n\nSitemap: ${origin}/sitemap.xml\n`;
}
