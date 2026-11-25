import type { LocaleCode } from "./locales";

export interface PageCopy {
  cardBody: string;
  cardTitle: string;
  description: string;
  eyebrow: string;
  heading: string;
  lead: string;
  navLabel: string;
  skip: string;
  themeLabel: string;
  timeZoneLabel: string;
  title: string;
}

export const pageCopy = {
  ta: {
    cardBody:
      "தினசரி பஞ்சாங்க விவரம் அடுத்த கட்டத்தில் இங்கே தோன்றும். இந்தக் கட்டத்தில் எந்தக் கணக்கும் இல்லை.",
    cardTitle: "நாள் அட்டை",
    description: "நாள்மணி — தமிழ் தினசரி நாட்காட்டி மற்றும் பஞ்சாங்கம்.",
    eyebrow: "தமிழ் நாட்காட்டி",
    heading: "வணக்கம், நாள்மணி",
    lead: "தமிழ் தினசரி நாட்காட்டி மற்றும் பஞ்சாங்கத்துக்கான இடம். இந்தப் பக்கம் திட்ட அமைப்பு மட்டுமே.",
    navLabel: "தளக் கட்டுப்பாடுகள்",
    skip: "உள்ளடக்கத்துக்குச் செல்",
    themeLabel: "நிறத்தை மாற்று",
    timeZoneLabel: "நிலையான நேர மண்டலம்",
    title: "நாள்மணி",
  },
  en: {
    cardBody:
      "The daily panchangam will appear here in a later phase. Nothing is calculated in this phase.",
    cardTitle: "Daily card",
    description: "Naalmani — a Tamil daily calendar and panchangam.",
    eyebrow: "Tamil daily calendar",
    heading: "Hello, Naalmani",
    lead: "A home for the Tamil daily calendar and panchangam. This page is only the project shell.",
    navLabel: "Site controls",
    skip: "Skip to content",
    themeLabel: "Toggle theme",
    timeZoneLabel: "Canonical time zone",
    title: "Naalmani",
  },
} as const satisfies Record<LocaleCode, PageCopy>;
