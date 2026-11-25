import { readFileSync } from "node:fs";
import { createRequire } from "node:module";

import { describe, expect, it } from "vitest";

const require = createRequire(import.meta.url);

const fontStyles = [
  "@fontsource/noto-sans/latin-400.css",
  "@fontsource/noto-sans/latin-700.css",
  "@fontsource/noto-sans-tamil/tamil-400.css",
  "@fontsource/noto-sans-tamil/tamil-700.css",
];

describe("self-hosted fonts", () => {
  it("ships Noto faces with font-display swap and no font CDN", () => {
    for (const specifier of fontStyles) {
      const css = readFileSync(require.resolve(specifier), "utf8");
      expect(css).toContain("font-display: swap");
      expect(css).toContain(".woff2");
      expect(css).not.toContain("fonts.googleapis.com");
      expect(css).not.toContain("fonts.gstatic.com");
      expect(css).not.toMatch(/url\(\s*["']?https?:/);
    }
  });
});
