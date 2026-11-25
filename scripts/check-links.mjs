import { readdirSync, readFileSync, statSync } from "node:fs";
import { join } from "node:path";

function files(dir) {
  const found = [];
  for (const name of readdirSync(dir)) {
    const path = join(dir, name);
    if (statSync(path).isDirectory()) {
      found.push(...files(path));
    } else if (name.endsWith(".html")) {
      found.push(path);
    }
  }
  return found;
}

const pages = files("dist");
let missing = 0;
for (const page of pages) {
  const html = readFileSync(page, "utf8");
  if (html.includes("Sample") || html.includes("later phase")) {
    process.stderr.write(`placeholder text in ${page}\n`);
    missing += 1;
  }
  if (!html.includes("<main") || !html.includes('lang="')) {
    process.stderr.write(`missing main or lang in ${page}\n`);
    missing += 1;
  }
  for (const match of html.matchAll(/href="(\/[^"#?]*)"/g)) {
    const href = match[1];
    if (
      href === undefined ||
      href.startsWith("/cities/") ||
      href.startsWith("/favicon")
    ) {
      continue;
    }
    const target = href.endsWith("/")
      ? join("dist", href, "index.html")
      : join("dist", href);
    try {
      statSync(target);
    } catch {
      process.stderr.write(`missing ${href} from ${page}\n`);
      missing += 1;
    }
  }
}
if (missing > 0) {
  process.stderr.write(`${String(missing)} link problems\n`);
  process.exitCode = 1;
} else {
  process.stdout.write(`links ok pages=${String(pages.length)}\n`);
}
