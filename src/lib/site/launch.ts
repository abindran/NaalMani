export const REQUIRED_HEADER_LINES = [
  "X-Content-Type-Options: nosniff",
  "Referrer-Policy: strict-origin-when-cross-origin",
  "X-Frame-Options: DENY",
  "Strict-Transport-Security: max-age=31536000",
  "object-src 'none'",
  "Cache-Control: public, max-age=31536000, immutable",
] as const;

export const REQUIRED_REDIRECTS = [
  "/tamil-calendar /tamil-calendar/2027/ 301",
  "/en/tamil-calendar /en/tamil-calendar/2027/ 301",
] as const;

export function assertLaunchFiles(headers: string, redirects: string): void {
  for (const line of REQUIRED_HEADER_LINES) {
    if (!headers.includes(line)) {
      throw new Error(`missing header ${line}`);
    }
  }
  if (headers.includes("unsafe-eval")) {
    throw new Error("eval is not allowed");
  }
  for (const line of REQUIRED_REDIRECTS) {
    if (!redirects.includes(line)) {
      throw new Error(`missing redirect ${line}`);
    }
  }
}
