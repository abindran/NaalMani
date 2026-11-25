import { readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";

import { collectPages } from "../src/lib/reference/collect";
import { COLLECTOR_USER_AGENT } from "../src/lib/reference/polite";

const USAGE = `pnpm collect --robots robots.txt --out data/reference/incoming url [url...]

Fetches one URL at a time. Stops on HTTP 403 or 429.
`;

function argument(flag: string): string {
  const index = process.argv.indexOf(flag);
  const value = index < 0 ? undefined : process.argv[index + 1];
  if (value === undefined || value.startsWith("--")) {
    throw new Error(`missing ${flag}`);
  }
  return value;
}

try {
  if (process.argv.includes("--help")) {
    process.stdout.write(USAGE);
  } else {
    const robots = readFileSync(argument("--robots"), "utf8");
    const out = argument("--out");
    const urls = process.argv
      .slice(process.argv.indexOf(argument("--out")) + 1)
      .filter((item) => item.startsWith("http"));
    if (urls.length === 0) {
      throw new Error("no urls");
    }
    const result = await collectPages({
      fetchPage: async (url) => {
        const response = await fetch(url, {
          headers: { "user-agent": COLLECTOR_USER_AGENT },
        });
        return {
          body: new Uint8Array(await response.arrayBuffer()),
          status: response.status,
        };
      },
      robots,
      sleep: (milliseconds) =>
        new Promise((resolve) => {
          setTimeout(resolve, milliseconds);
        }),
      urls,
    });
    for (const page of result.pages) {
      if (page.body === null) {
        process.stderr.write(`stopped ${String(page.status)} ${page.url}\n`);
        continue;
      }
      const name =
        new URL(page.url).pathname
          .split("/")
          .filter((part) => part.length > 0)
          .join("-") || "index";
      writeFileSync(join(out, name), page.body);
      process.stdout.write(`saved ${name} ${String(page.status)}\n`);
    }
    if (result.stopped !== null) {
      process.exitCode = 1;
    }
  }
} catch (error: unknown) {
  const message = error instanceof Error ? error.message : "collect failed";
  process.stderr.write(`${message}\n`);
  process.exitCode = 1;
}
