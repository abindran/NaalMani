import { z } from "zod";

import { entryAt } from "../calendar/entry";
import { NAKSHATRAS } from "../calendar/names";
import { offsetMinutes, type SupportedZone } from "../calendar/time";

const instant = z
  .string()
  .regex(/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}[+-]\d{2}:\d{2}$/);

const phasePoint = z.strictObject({
  end: instant,
  name: z.string().min(1),
  nameTa: z.string().min(1),
  number: z.number().int().positive(),
  pada: z.number().int().min(1).max(4).nullable(),
  paksha: z.enum(["krishna", "shukla"]).nullable(),
});

const phase = z.strictObject({
  atSunrise: phasePoint,
  repeatsNextDay: z.boolean(),
  skipped: z.array(phasePoint.extend({ start: instant })),
});

const count = z.strictObject({
  naazhigai: z.number().int().nonnegative(),
  remainderSeconds: z.number().int().nonnegative(),
  vinazhigai: z.number().int().min(0).max(59),
});

const named = z.strictObject({
  name: z.string().min(1),
  nameTa: z.string().min(1),
  number: z.number().int().nonnegative(),
  paksha: z.enum(["krishna", "shukla"]).nullable(),
});

const observance = z.strictObject({
  observed: z.boolean(),
  paksha: z.enum(["krishna", "shukla"]).nullable(),
  rule: z.string().nullable(),
});

export const dayRecordSchema = z.strictObject({
  chandrashtamam: named,
  cityId: z.string().min(1),
  date: z.string().regex(/^\d{4}-\d{2}-\d{2}$/),
  hijri: z.strictObject({
    calendar: z.literal("tabular-islamic"),
    day: z.number().int().min(1).max(30),
    month: z.number().int().min(1).max(12),
    monthName: z.string().min(1),
    monthNameTa: z.string().min(1),
    year: z.number().int().positive(),
  }),
  karana: phase,
  kuligai: z.strictObject({ end: instant, start: instant }),
  lagna: z.strictObject({
    atSunrise: named,
    irupu: count,
    timetable: z
      .array(
        z.strictObject({
          duration: count,
          name: z.string().min(1),
          nameTa: z.string().min(1),
          number: z.number().int().min(1).max(12),
          start: count,
        }),
      )
      .length(12),
  }),
  nakshatra: phase,
  nextSunrise: instant,
  rahuKalam: z.strictObject({ end: instant, start: instant }),
  soolam: z.strictObject({
    direction: z.enum(["east", "north", "south", "west"]),
    directionTa: z.string().min(1),
    parigaram: z.enum(["east", "north", "south", "west"]),
    parigaramTa: z.string().min(1),
  }),
  specialDays: z.strictObject({
    amavasai: observance,
    ekadashi: observance,
    karthigai: z.strictObject({
      deepam: z.boolean(),
      observed: z.boolean(),
      onPournami: z.boolean(),
      rule: z.string().nullable(),
    }),
    pournami: observance,
    pradosham: observance,
    sashti: observance.extend({ skanda: z.boolean() }),
  }),
  sunrise: instant,
  sunset: instant,
  tamil: z.strictObject({
    day: z.number().int().positive(),
    month: named,
    monthStartRule: z.enum(["civil-date", "sunrise", "sunset"]),
    year: named,
  }),
  thithi: phase,
  thiyajyam: z.strictObject({
    end: instant.nullable(),
    nakshatra: z.string().min(1).nullable(),
    start: instant.nullable(),
    status: z.enum(["pending", "ready"]),
  }),
  weekday: named,
  yamagandam: z.strictObject({ end: instant, start: instant }),
  yoga: phase,
});

export const CITY_IDS = [
  "chennai",
  "coimbatore",
  "colombo",
  "dubai",
  "erode",
  "jaffna",
  "kanyakumari",
  "kuala-lumpur",
  "madurai",
  "salem",
  "singapore",
  "thanjavur",
  "thoothukudi",
  "tiruchirappalli",
  "tirunelveli",
  "vellore",
] as const;

const zoneSchema = z.enum([
  "Asia/Colombo",
  "Asia/Dubai",
  "Asia/Kolkata",
  "Asia/Kuala_Lumpur",
  "Asia/Singapore",
]);

const citySchema = z.strictObject({
  coordinatePlace: z.enum(["city-centre", "nagercoil"]),
  defaultCity: z.boolean(),
  elevationMetres: z.number().int().nonnegative(),
  id: z.string().regex(/^[a-z0-9]+(?:-[a-z0-9]+)*$/),
  latitude: z.number().gte(-90).lte(90),
  longitude: z.number().gte(-180).lte(180),
  nameEn: z.string().min(1),
  nameTa: z.string().min(1),
  offsetMinutes: z.number().int(),
  timeZone: zoneSchema,
});

export const cityFileSchema = z
  .array(citySchema)
  .superRefine((cities, context) => {
    const ids = cities.map((city) => city.id);
    if (new Set(ids).size !== ids.length) {
      context.addIssue({ code: "custom", message: "city ids must be unique" });
    }
    if (ids.length !== CITY_IDS.length) {
      context.addIssue({ code: "custom", message: "expected 16 cities" });
    }
    for (const id of CITY_IDS) {
      if (!ids.includes(id)) {
        context.addIssue({ code: "custom", message: `missing city ${id}` });
      }
    }
    const defaults = cities.filter((city) => city.defaultCity);
    if (defaults.length !== 1) {
      context.addIssue({
        code: "custom",
        message: "Chennai must be the only default city",
      });
    } else if (entryAt(defaults, 0).id !== "chennai") {
      context.addIssue({
        code: "custom",
        message: "Chennai must be the only default city",
      });
    }
    for (const city of cities) {
      if (city.offsetMinutes !== offsetMinutes(city.timeZone)) {
        context.addIssue({
          code: "custom",
          message: `${city.id} offset does not match its time zone`,
        });
      }
      const place = city.id === "kanyakumari" ? "nagercoil" : "city-centre";
      if (city.coordinatePlace !== place) {
        context.addIssue({
          code: "custom",
          message: `${city.id} coordinate place is wrong`,
        });
      }
    }
  });

export const astronomySchema = z.strictObject({
  ayanamsa: z.enum(["krishnamurti", "lahiri", "true-chitra"]),
  node: z.enum(["mean", "true"]),
  positions: z.literal("geocentric-apparent"),
  sunrise: z.enum(["apparent", "centre", "hindu"]),
  tamilMonthStart: z.enum(["civil-date", "sunrise", "sunset"]),
  year: z.literal(2027),
});

const thiyajyamRow = z.strictObject({
  durationNaazhigai: z.number().positive().nullable(),
  name: z.string().min(1),
  number: z.number().int().min(1).max(27),
  startNaazhigai: z.number().nonnegative().nullable(),
});

export const thiyajyamFileSchema = z
  .strictObject({
    basis: z.literal("nakshatra"),
    nakshatras: z.array(thiyajyamRow).length(27),
    status: z.enum(["pending", "ready"]),
    unit: z.literal("naazhigai-from-nakshatra-start"),
  })
  .superRefine((file, context) => {
    file.nakshatras.forEach((row, index) => {
      if (row.number !== index + 1) {
        context.addIssue({
          code: "custom",
          message: `nakshatra ${String(index + 1)} number is wrong`,
        });
      }
      if (row.name !== entryAt(NAKSHATRAS, index).name) {
        context.addIssue({
          code: "custom",
          message: `nakshatra ${row.name} is not in order`,
        });
      }
      if (file.status === "pending") {
        if (row.startNaazhigai !== null || row.durationNaazhigai !== null) {
          context.addIssue({
            code: "custom",
            message: "pending Thiyajyam offsets must be null",
          });
        }
      } else if (
        row.startNaazhigai === null ||
        row.durationNaazhigai === null
      ) {
        context.addIssue({
          code: "custom",
          message: "ready Thiyajyam offsets must be numbers",
        });
      }
    });
  });

export const cityYearSchema = z.strictObject({
  astronomy: astronomySchema,
  cityId: z.string().min(1),
  coordinatePlace: z.enum(["city-centre", "nagercoil"]),
  days: z.array(dayRecordSchema).min(1),
  elevationMetres: z.number().int().nonnegative(),
  ephemerisVersion: z.string().min(1),
  latitude: z.string().regex(/^-?\d+\.\d{4}$/),
  longitude: z.string().regex(/^-?\d+\.\d{4}$/),
  offset: z.string().regex(/^[+-]\d{2}:\d{2}$/),
  thiyajyamStatus: z.enum(["pending", "ready"]),
  timeZone: zoneSchema,
  year: z.literal(2027),
});

export type City = z.infer<typeof citySchema> & { timeZone: SupportedZone };

export type AstronomySettings = z.infer<typeof astronomySchema>;

export type ThiyajyamFile = z.infer<typeof thiyajyamFileSchema>;

export type CityYearFile = z.infer<typeof cityYearSchema>;

export function schemaError(label: string, error: z.ZodError): Error {
  const text = error.issues
    .map((issue) => {
      const path = issue.path.map((part) => String(part)).join(".");
      if (path.length === 0) {
        return issue.message;
      }
      return `${path}: ${issue.message}`;
    })
    .join("; ");
  return new Error(`${label}: ${text}`);
}

function parsed<T>(
  label: string,
  result: { success: true; data: T } | { success: false; error: z.ZodError },
): T {
  if (!result.success) {
    throw schemaError(label, result.error);
  }
  return result.data;
}

export function parseCities(input: unknown): City[] {
  return parsed("cities", cityFileSchema.safeParse(input));
}

export function parseAstronomy(input: unknown): AstronomySettings {
  return parsed("astronomy", astronomySchema.safeParse(input));
}

export function parseThiyajyamFile(input: unknown): ThiyajyamFile {
  return parsed("thiyajyam", thiyajyamFileSchema.safeParse(input));
}

export function parseCityYear(input: unknown): CityYearFile {
  return parsed("city year", cityYearSchema.safeParse(input));
}
