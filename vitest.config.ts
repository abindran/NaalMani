import { defineConfig } from "vitest/config";

export default defineConfig({
  test: {
    coverage: {
      exclude: ["src/**/*.test.ts"],
      include: ["src/lib/**/*.ts"],
      provider: "v8",
      reporter: ["text"],
      thresholds: {
        branches: 100,
        functions: 100,
        lines: 100,
        statements: 100,
      },
    },
    environment: "node",
    hookTimeout: 30_000,
    include: ["src/**/*.test.ts"],
    server: {
      deps: {
        external: ["@kuntay/swisseph", "astronomy-engine"],
      },
    },
    testTimeout: 120_000,
  },
});
