import { entryAt } from "./entry";

export interface Label {
  name: string;
  nameTa: string;
}

export const THITHI_BASE = [
  { name: "pratamai", nameTa: "பிரதமை" },
  { name: "dvithiyai", nameTa: "துவிதியை" },
  { name: "thrithiyai", nameTa: "திரிதியை" },
  { name: "chathurthi", nameTa: "சதுர்த்தி" },
  { name: "panchami", nameTa: "பஞ்சமி" },
  { name: "sashti", nameTa: "சஷ்டி" },
  { name: "sapthami", nameTa: "சப்தமி" },
  { name: "ashtami", nameTa: "அஷ்டமி" },
  { name: "navami", nameTa: "நவமி" },
  { name: "dasami", nameTa: "தசமி" },
  { name: "ekadashi", nameTa: "ஏகாதசி" },
  { name: "dvadashi", nameTa: "துவாதசி" },
  { name: "trayodashi", nameTa: "திரயோதசி" },
  { name: "chathurdashi", nameTa: "சதுர்த்தசி" },
] as const satisfies readonly Label[];

export const POURNAMI: Label = { name: "pournami", nameTa: "பௌர்ணமி" };

export const AMAVASAI: Label = { name: "amavasai", nameTa: "அமாவாசை" };

export const NAKSHATRAS = [
  { name: "ashwini", nameTa: "அசுவினி" },
  { name: "bharani", nameTa: "பரணி" },
  { name: "karthigai", nameTa: "கார்த்திகை" },
  { name: "rohini", nameTa: "ரோகிணி" },
  { name: "mrigashirsham", nameTa: "மிருகசீரிடம்" },
  { name: "thiruvathirai", nameTa: "திருவாதிரை" },
  { name: "punarpoosam", nameTa: "புனர்பூசம்" },
  { name: "poosam", nameTa: "பூசம்" },
  { name: "ayilyam", nameTa: "ஆயில்யம்" },
  { name: "magam", nameTa: "மகம்" },
  { name: "pooram", nameTa: "பூரம்" },
  { name: "uthram", nameTa: "உத்திரம்" },
  { name: "astham", nameTa: "அஸ்தம்" },
  { name: "chithirai", nameTa: "சித்திரை" },
  { name: "swathi", nameTa: "சுவாதி" },
  { name: "visakam", nameTa: "விசாகம்" },
  { name: "anusham", nameTa: "அனுஷம்" },
  { name: "kettai", nameTa: "கேட்டை" },
  { name: "mulam", nameTa: "மூலம்" },
  { name: "pooradam", nameTa: "பூராடம்" },
  { name: "uthradam", nameTa: "உத்திராடம்" },
  { name: "thiruvonam", nameTa: "திருவோணம்" },
  { name: "avittam", nameTa: "அவிட்டம்" },
  { name: "sathayam", nameTa: "சதயம்" },
  { name: "poorattathi", nameTa: "பூரட்டாதி" },
  { name: "uthrattathi", nameTa: "உத்திரட்டாதி" },
  { name: "revathi", nameTa: "ரேவதி" },
] as const satisfies readonly Label[];

export const YOGAS = [
  { name: "vishkambam", nameTa: "விஷ்கம்பம்" },
  { name: "preethi", nameTa: "பிரீதி" },
  { name: "aayushmaan", nameTa: "ஆயுஷ்மான்" },
  { name: "saubhaagyam", nameTa: "சௌபாக்கியம்" },
  { name: "sobanam", nameTa: "சோபனம்" },
  { name: "athigandam", nameTa: "அதிகண்டம்" },
  { name: "sukarmam", nameTa: "சுகர்மம்" },
  { name: "dhruthi", nameTa: "த்ருதி" },
  { name: "soolam", nameTa: "சூலம்" },
  { name: "gandam", nameTa: "கண்டம்" },
  { name: "vruddhi", nameTa: "விருத்தி" },
  { name: "dhruvam", nameTa: "த்ருவம்" },
  { name: "vyaaghaatham", nameTa: "வியாகாதம்" },
  { name: "harshanam", nameTa: "ஹர்ஷணம்" },
  { name: "vajiram", nameTa: "வஜிரம்" },
  { name: "siddhi", nameTa: "சித்தி" },
  { name: "vyatheepatham", nameTa: "வியதீபாதம்" },
  { name: "variyaan", nameTa: "வரீயான்" },
  { name: "parigam", nameTa: "பரிகம்" },
  { name: "sivam", nameTa: "சிவம்" },
  { name: "siddham", nameTa: "சித்தம்" },
  { name: "saathyam", nameTa: "சாத்தியம்" },
  { name: "subam", nameTa: "சுபம்" },
  { name: "suklam", nameTa: "சுக்லம்" },
  { name: "brahmam", nameTa: "பிரம்மம்" },
  { name: "indhiram", nameTa: "இந்திரம்" },
  { name: "vaidhruthi", nameTa: "வைத்ருதி" },
] as const satisfies readonly Label[];

export const KARANAS = [
  { name: "kimstughnam", nameTa: "கிம்ஸ்துக்னம்" },
  { name: "bava", nameTa: "பவம்" },
  { name: "balava", nameTa: "பாலவம்" },
  { name: "kaulava", nameTa: "கௌலவம்" },
  { name: "thaithulam", nameTa: "தைதுலம்" },
  { name: "karasai", nameTa: "கரசை" },
  { name: "vanisai", nameTa: "வணிசை" },
  { name: "vishti", nameTa: "விஷ்டி" },
  { name: "shakuni", nameTa: "சகுனி" },
  { name: "chatushpadam", nameTa: "சதுஷ்பாதம்" },
  { name: "nagavam", nameTa: "நாகவம்" },
] as const satisfies readonly Label[];

export const RASHIS = [
  { name: "mesham", nameTa: "மேஷம்" },
  { name: "rishabam", nameTa: "ரிஷபம்" },
  { name: "mithunam", nameTa: "மிதுனம்" },
  { name: "kadagam", nameTa: "கடகம்" },
  { name: "simmam", nameTa: "சிம்மம்" },
  { name: "kanni", nameTa: "கன்னி" },
  { name: "thulam", nameTa: "துலாம்" },
  { name: "vrischikam", nameTa: "விருச்சிகம்" },
  { name: "dhanusu", nameTa: "தனுசு" },
  { name: "makaram", nameTa: "மகரம்" },
  { name: "kumbam", nameTa: "கும்பம்" },
  { name: "meenam", nameTa: "மீனம்" },
] as const satisfies readonly Label[];

export const TAMIL_MONTHS = [
  { name: "chithirai", nameTa: "சித்திரை" },
  { name: "vaikasi", nameTa: "வைகாசி" },
  { name: "aani", nameTa: "ஆனி" },
  { name: "aadi", nameTa: "ஆடி" },
  { name: "aavani", nameTa: "ஆவணி" },
  { name: "purattasi", nameTa: "புரட்டாசி" },
  { name: "aippasi", nameTa: "ஐப்பசி" },
  { name: "karthigai", nameTa: "கார்த்திகை" },
  { name: "margazhi", nameTa: "மார்கழி" },
  { name: "thai", nameTa: "தை" },
  { name: "maasi", nameTa: "மாசி" },
  { name: "panguni", nameTa: "பங்குனி" },
] as const satisfies readonly Label[];

export const TAMIL_YEARS = [
  { name: "prabhava", nameTa: "பிரபவ" },
  { name: "vibhava", nameTa: "விபவ" },
  { name: "sukla", nameTa: "சுக்ல" },
  { name: "pramodoota", nameTa: "பிரமோதூத" },
  { name: "prachorpaththi", nameTa: "பிரசோற்பத்தி" },
  { name: "aangirasa", nameTa: "ஆங்கீரச" },
  { name: "srimukha", nameTa: "ஸ்ரீமுக" },
  { name: "bhava", nameTa: "பவ" },
  { name: "yuva", nameTa: "யுவ" },
  { name: "dhaathu", nameTa: "தாது" },
  { name: "eesvara", nameTa: "ஈசுவர" },
  { name: "vehudhanya", nameTa: "வெகுதானிய" },
  { name: "pramathi", nameTa: "பிரமாதி" },
  { name: "vikrama", nameTa: "விக்கிரம" },
  { name: "vishu", nameTa: "விசு" },
  { name: "chitrabaanu", nameTa: "சித்திரபானு" },
  { name: "subaanu", nameTa: "சுபானு" },
  { name: "thaarana", nameTa: "தாரண" },
  { name: "paarthiba", nameTa: "பார்த்திப" },
  { name: "viya", nameTa: "விய" },
  { name: "sarvajith", nameTa: "சர்வஜித்து" },
  { name: "sarvadhaari", nameTa: "சர்வதாரி" },
  { name: "virodhi", nameTa: "விரோதி" },
  { name: "vikruthi", nameTa: "விக்ருதி" },
  { name: "khara", nameTa: "கர" },
  { name: "nandhana", nameTa: "நந்தன" },
  { name: "vijaya", nameTa: "விஜய" },
  { name: "jaya", nameTa: "ஜய" },
  { name: "manmatha", nameTa: "மன்மத" },
  { name: "dhunmuki", nameTa: "துன்முகி" },
  { name: "hevilambi", nameTa: "ஹேவிளம்பி" },
  { name: "vilambi", nameTa: "விளம்பி" },
  { name: "vikari", nameTa: "விகாரி" },
  { name: "saarvari", nameTa: "சார்வரி" },
  { name: "plava", nameTa: "பிலவ" },
  { name: "subakruth", nameTa: "சுபகிருது" },
  { name: "sobakruth", nameTa: "சோபகிருது" },
  { name: "krodhi", nameTa: "க்ரோதி" },
  { name: "visuvaavasu", nameTa: "விசுவாவசு" },
  { name: "parabhava", nameTa: "பரபாவ" },
  { name: "plavanga", nameTa: "பிலவங்க" },
  { name: "keelaka", nameTa: "கீலக" },
  { name: "saumya", nameTa: "சௌமிய" },
  { name: "saadhaarana", nameTa: "சாதாரண" },
  { name: "virodhikruthu", nameTa: "விரோதிகிருது" },
  { name: "paridhaabi", nameTa: "பரிதாபி" },
  { name: "pramaadheesa", nameTa: "பிரமாதீச" },
  { name: "aananda", nameTa: "ஆனந்த" },
  { name: "raakshasa", nameTa: "ராட்சச" },
  { name: "nala", nameTa: "நள" },
  { name: "pingala", nameTa: "பிங்கள" },
  { name: "kaalayukthi", nameTa: "காலயுக்தி" },
  { name: "siddhaarthi", nameTa: "சித்தார்த்தி" },
  { name: "raudhri", nameTa: "ரௌத்திரி" },
  { name: "dhunmathi", nameTa: "துன்மதி" },
  { name: "dhundhubhi", nameTa: "துந்துபி" },
  { name: "rudhrodhgaari", nameTa: "ருத்ரோத்காரி" },
  { name: "rakthaakshi", nameTa: "ரக்தாட்சி" },
  { name: "krodhana", nameTa: "க்ரோதன" },
  { name: "akshaya", nameTa: "அட்சய" },
] as const satisfies readonly Label[];

export const WEEKDAYS = [
  { name: "sunday", nameTa: "ஞாயிறு" },
  { name: "monday", nameTa: "திங்கள்" },
  { name: "tuesday", nameTa: "செவ்வாய்" },
  { name: "wednesday", nameTa: "புதன்" },
  { name: "thursday", nameTa: "வியாழன்" },
  { name: "friday", nameTa: "வெள்ளி" },
  { name: "saturday", nameTa: "சனி" },
] as const satisfies readonly Label[];

export const HIJRI_MONTHS = [
  { name: "muharram", nameTa: "முஹர்ரம்" },
  { name: "safar", nameTa: "சஃபர்" },
  { name: "rabi-al-awwal", nameTa: "ரபிஉல் அவ்வல்" },
  { name: "rabi-al-thani", nameTa: "ரபிஉல் ஆகிர்" },
  { name: "jumada-al-awwal", nameTa: "ஜுமாதல் அவ்வல்" },
  { name: "jumada-al-thani", nameTa: "ஜுமாதல் ஆகிர்" },
  { name: "rajab", nameTa: "ரஜப்" },
  { name: "shaban", nameTa: "ஷஃபான்" },
  { name: "ramadan", nameTa: "ரமலான்" },
  { name: "shawwal", nameTa: "ஷவ்வால்" },
  { name: "dhu-al-qidah", nameTa: "துல் கஃதா" },
  { name: "dhu-al-hijjah", nameTa: "துல் ஹிஜ்ஜா" },
] as const satisfies readonly Label[];

export const PAKSHA = {
  krishna: { name: "krishna", nameTa: "தேய்பிறை" },
  shukla: { name: "shukla", nameTa: "வளர்பிறை" },
} as const;

export const DIRECTIONS = {
  east: { name: "east", nameTa: "கிழக்கு" },
  north: { name: "north", nameTa: "வடக்கு" },
  south: { name: "south", nameTa: "தெற்கு" },
  west: { name: "west", nameTa: "மேற்கு" },
} as const;

export type DirectionName = keyof typeof DIRECTIONS;

export type PakshaName = keyof typeof PAKSHA;

export interface NumberedLabel extends Label {
  number: number;
  paksha: PakshaName | null;
}

function numbered(
  label: Label,
  number: number,
  paksha: PakshaName | null,
): NumberedLabel {
  return { name: label.name, nameTa: label.nameTa, number, paksha };
}

export function thithiLabel(index: number): NumberedLabel {
  if (!Number.isInteger(index) || index < 0 || index > 29) {
    throw new Error("thithi index must be an integer from 0 to 29");
  }
  const paksha: PakshaName = index < 15 ? "shukla" : "krishna";
  const number = (index % 15) + 1;
  if (number === 15) {
    return numbered(paksha === "shukla" ? POURNAMI : AMAVASAI, number, paksha);
  }
  return numbered(entryAt(THITHI_BASE, number - 1), number, paksha);
}

export function nakshatraLabel(index: number): NumberedLabel {
  if (!Number.isInteger(index) || index < 0 || index > 26) {
    throw new Error("nakshatra index must be an integer from 0 to 26");
  }
  return numbered(entryAt(NAKSHATRAS, index), index + 1, null);
}

export function yogaLabel(index: number): NumberedLabel {
  if (!Number.isInteger(index) || index < 0 || index > 26) {
    throw new Error("yoga index must be an integer from 0 to 26");
  }
  return numbered(entryAt(YOGAS, index), index + 1, null);
}

export function rashiLabel(index: number): NumberedLabel {
  if (!Number.isInteger(index) || index < 0 || index > 11) {
    throw new Error("rashi index must be an integer from 0 to 11");
  }
  return numbered(entryAt(RASHIS, index), index + 1, null);
}

export function tamilMonthLabel(index: number): NumberedLabel {
  if (!Number.isInteger(index) || index < 0 || index > 11) {
    throw new Error("Tamil month index must be an integer from 0 to 11");
  }
  return numbered(entryAt(TAMIL_MONTHS, index), index + 1, null);
}

export function tamilYearLabel(index: number): NumberedLabel {
  if (!Number.isInteger(index) || index < 0 || index > 59) {
    throw new Error("Tamil year index must be an integer from 0 to 59");
  }
  return numbered(entryAt(TAMIL_YEARS, index), index + 1, null);
}

export function weekdayLabel(index: number): NumberedLabel {
  if (!Number.isInteger(index) || index < 0 || index > 6) {
    throw new Error("weekday index must be an integer from 0 to 6");
  }
  return numbered(entryAt(WEEKDAYS, index), index, null);
}

export function hijriMonthLabel(month: number): NumberedLabel {
  if (!Number.isInteger(month) || month < 1 || month > 12) {
    throw new Error("Hijri month must be an integer from 1 to 12");
  }
  return numbered(entryAt(HIJRI_MONTHS, month - 1), month, null);
}

export function karanaLabel(name: string): Label {
  const found = KARANAS.find((item) => item.name === name);
  if (found === undefined) {
    throw new Error("unknown karana");
  }
  return found;
}

export function directionLabel(name: DirectionName): Label {
  switch (name) {
    case "east":
      return DIRECTIONS.east;
    case "north":
      return DIRECTIONS.north;
    case "south":
      return DIRECTIONS.south;
    case "west":
      return DIRECTIONS.west;
  }
}
