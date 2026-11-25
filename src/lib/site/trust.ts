import { pageDescription, pageTitle } from "./seo";

export interface TrustCopy {
  description: string;
  heading: string;
  paragraphs: readonly string[];
  title: string;
}

function copy(
  lead: string,
  description: string,
  heading: string,
  paragraphs: readonly string[],
): TrustCopy {
  return {
    description: pageDescription(description),
    heading,
    paragraphs,
    title: pageTitle(lead),
  };
}

export const trustPages = {
  about: {
    path: "/about/",
    ta: copy(
      "பற்றி",
      "நாள்மணி 2027 தமிழ் நாட்காட்டியை எப்படி வெளியிடுகிறது.",
      "பற்றி",
      [
        "நாள்மணி 2027 ஆம் ஆண்டுக்கான தமிழ் தினசரி நாட்காட்டி. சென்னை நேரம் பக்கத்தில் எழுதப்பட்டுள்ளது. மற்ற 15 நகரங்கள் உலாவியில் ஏற்றப்படும்.",
        "கணக்கு True Chitra அயனாம்சம், தோன்றும் சூரிய உதயம், மற்றும் சூரிய அஸ்தமனத்துக்குப் பின் தொடங்கும் தமிழ் மாதம். கணக்கு விவரம் முறைப்பக்கம் உள்ளது.",
        "கணக்குகள் இல்லை. தரவு விற்கப்படவில்லை.",
      ],
    ),
    en: copy(
      "About",
      "How Naalmani publishes the 2027 Tamil calendar.",
      "About",
      [
        "Naalmani is the Tamil daily calendar for 2027. Chennai time is written into the pages. The other 15 cities load in the browser.",
        "The calculation uses True Chitra ayanamsa, apparent sunrise, and a Tamil month that starts at sunset. The method page has the rules.",
        "There are no accounts. The site does not sell data.",
      ],
    ),
  },
  methodology: {
    path: "/methodology/",
    ta: copy("முறை", "2027 பஞ்சாங்கக் கணக்கின் விதிகள்.", "முறை", [
      "சூரியன் மற்றும் சந்திரன் Swiss Ephemeris 2.10.03. அயனாம்சம் True Chitra. சூரிய உதயம் தோன்றும் வட்டு.",
      "தமிழ் மாதம், சங்கராந்திக்குப் பின் வரும் சூரிய அஸ்தமனத்தின் சிவில் தேதியில் தொடங்கும்.",
      "ஹிஜ்ரி தேதி அட்டவணை முறை. இது நிலவின் பிறை அல்ல.",
      "தியாஜ்யம் நேரம் இன்னும் வெளியிடப்படவில்லை. வெற்று எண் இல்லை.",
    ]),
    en: copy("Method", "The rules behind the 2027 panchangam.", "Method", [
      "The Sun and Moon come from Swiss Ephemeris 2.10.03. The ayanamsa is True Chitra. Sunrise is the apparent disc.",
      "A Tamil month starts on the civil date whose sunset is at or after the sankranti.",
      "The Hijri date is tabular. It is not a crescent-moon sighting.",
      "Thiyajyam times are not published yet. The site does not invent a number.",
    ]),
  },
  privacy: {
    path: "/privacy/",
    ta: copy(
      "தனியுரிமை",
      "நாள்மணி என்ன சேமிக்கிறது, என்ன சேமிக்கவில்லை.",
      "தனியுரிமை",
      [
        "கணக்கு இல்லை. கடவுச்சொல் இல்லை. படிவங்கள் சேவையகத்துக்கு அனுப்பப்படவில்லை.",
        "உலாவி இரண்டு மதிப்புகளை localStorage இல் வைக்கும்: naalmani-theme மற்றும் naalmani-city. அவை இந்த உலாவியில் மட்டுமே இருக்கும்.",
        "PUBLIC_CF_BEACON_TOKEN அமைக்கப்படாவிட்டால் பகுப்பாய்வு ஏற்றப்படாது. டோக்கன் களஞ்சியத்தில் இல்லை.",
      ],
    ),
    en: copy(
      "Privacy",
      "What Naalmani stores on this browser, and what it does not store.",
      "Privacy",
      [
        "There is no account and no password. Forms are not sent to a server.",
        "The browser may keep two values in localStorage: naalmani-theme and naalmani-city. They stay on this browser.",
        "Analytics is not loaded unless PUBLIC_CF_BEACON_TOKEN is set for the deploy. The token is not in the repository.",
      ],
    ),
  },
  sources: {
    path: "/sources/",
    ta: copy("மூலங்கள்", "2027 நாட்காட்டி எந்த மூலங்களைப் பயன்படுத்துகிறது.", "மூலங்கள்", [
      "சிறப்பு நாள் அட்டவணை மற்றும் முகூர்த்த நாள் எண்கள் tamildailycalendar.com. இரண்டாவது ஒப்பீடு dailycalendartamil.com.",
      "சூரியன், சந்திரன், சூரிய உதயம் Swiss Ephemeris. உரிமம் AGPL.",
      "23 விடுமுறைகள் dailycalendartamil.com இலிருந்து. 2027 தமிழ்நாடு அரசு விடுமுறை ஆணை இந்தத் தரவில் இல்லை.",
    ]),
    en: copy("Sources", "Which sources the 2027 calendar uses.", "Sources", [
      "The special-day table and muhurtham day numbers come from tamildailycalendar.com. The second comparison is dailycalendartamil.com.",
      "The Sun, Moon, and sunrise come from Swiss Ephemeris, under the AGPL.",
      "The 23 holidays come from dailycalendartamil.com. A 2027 Tamil Nadu government holiday order is not in this data.",
    ]),
  },
} as const;

export const trustIds = ["about", "methodology", "privacy", "sources"] as const;
