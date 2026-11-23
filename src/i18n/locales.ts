export const defaultLocale = "ta" as const;

export const locales = [
  { code: "ta", hreflang: "ta", label: "தமிழ்" },
  { code: "en", hreflang: "en", label: "English" },
] as const;

export type LocaleCode = (typeof locales)[number]["code"];

export type LocaleDefinition = (typeof locales)[number];

export const localeCodes: readonly LocaleCode[] = locales.map(
  (locale) => locale.code,
);

export const wordmark = "நாள்மணி";

export function otherLocale(code: LocaleCode): LocaleDefinition {
  const match = locales.find((locale) => locale.code !== code);
  if (match === undefined) {
    throw new Error(
      "Naalmani currently has two locales; the other one was missing.",
    );
  }
  return match;
}
