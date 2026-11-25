import { z } from "zod";

import { schemaError } from "./records";

const date = z.string().regex(/^\d{4}-\d{2}-\d{2}$/);
const clock = z.string().regex(/^\d{2}:\d{2}$/);

export const sourceSchema = z.strictObject({
  name: z.string().min(1),
  note: z.string().min(1),
  retrieved: z.string().regex(/^\d{4}-\d{2}-\d{2}$/),
  url: z.string().regex(/^https:\/\/\S+$/),
});

const span = z.strictObject({ end: clock, start: clock });

export const neramFileSchema = z.strictObject({
  basis: z.literal("weekday-clock"),
  source: sourceSchema,
  weekdays: z
    .array(
      z.strictObject({
        evening: span.nullable(),
        morning: span.nullable(),
        weekday: z.enum([
          "friday",
          "monday",
          "saturday",
          "sunday",
          "thursday",
          "tuesday",
          "wednesday",
        ]),
      }),
    )
    .length(7),
});

export const parigaramFileSchema = z.strictObject({
  source: sourceSchema,
  weekdays: z
    .array(
      z.strictObject({
        direction: z.enum(["east", "north", "south", "west"]),
        remedy: z.string().min(1),
        remedyTa: z.string().min(1),
        weekday: z.enum([
          "friday",
          "monday",
          "saturday",
          "sunday",
          "thursday",
          "tuesday",
          "wednesday",
        ]),
      }),
    )
    .length(7),
});

export const festivalsFileSchema = z.strictObject({
  festivals: z.array(
    z.strictObject({
      date,
      descriptionEn: z.string().min(1),
      descriptionTa: z.string().min(1),
      nameEn: z.string().min(1),
      nameTa: z.string().min(1),
    }),
  ),
  source: sourceSchema,
  year: z.literal(2027),
});

export const holidaysFileSchema = z.strictObject({
  holidays: z.array(
    z.strictObject({
      date,
      nameEn: z.string().min(1),
      nameTa: z.string().min(1),
    }),
  ),
  source: sourceSchema,
  year: z.literal(2027),
});

export const muhurthamFileSchema = z.strictObject({
  dates: z.array(
    z.strictObject({
      date,
      paksha: z.enum(["krishna", "shukla"]),
      tamilDay: z.number().int().positive(),
      tamilMonth: z.string().min(1),
    }),
  ),
  source: sourceSchema,
  year: z.literal(2027),
});

export const rasiPalanFileSchema = z.strictObject({
  gaps: z.array(z.string().min(1)),
  periods: z.array(
    z.strictObject({
      id: z.string().min(1),
      signs: z
        .array(
          z.strictObject({
            rasi: z.string().min(1),
            text: z.string().min(1),
          }),
        )
        .length(12),
      source: sourceSchema,
    }),
  ),
  year: z.literal(2027),
});

function parsed<T>(
  label: string,
  result: { success: true; data: T } | { success: false; error: z.ZodError },
): T {
  if (!result.success) {
    throw schemaError(label, result.error);
  }
  return result.data;
}

export function parseNeramFile(input: unknown) {
  return parsed("neram", neramFileSchema.safeParse(input));
}

export function parseParigaramFile(input: unknown) {
  return parsed("parigaram", parigaramFileSchema.safeParse(input));
}

export function parseFestivalsFile(input: unknown) {
  return parsed("festivals", festivalsFileSchema.safeParse(input));
}

export function parseHolidaysFile(input: unknown) {
  return parsed("holidays", holidaysFileSchema.safeParse(input));
}

export function parseMuhurthamFile(input: unknown) {
  return parsed("muhurtham", muhurthamFileSchema.safeParse(input));
}

export function parseRasiPalanFile(input: unknown) {
  return parsed("rasi palan", rasiPalanFileSchema.safeParse(input));
}
