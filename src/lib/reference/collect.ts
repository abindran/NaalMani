import { entryAt } from "../calendar/entry";

import { gapMilliseconds, mustStop, robotsAllows } from "./polite";

export interface FetchResult {
  body: Uint8Array;
  status: number;
}

export interface CollectedPage {
  body: Uint8Array | null;
  status: number;
  url: string;
}

export async function collectPages(input: {
  fetchPage: (url: string) => Promise<FetchResult>;
  robots: string;
  sleep: (milliseconds: number) => Promise<void>;
  urls: readonly string[];
}): Promise<{ pages: CollectedPage[]; stopped: number | null }> {
  const pages: CollectedPage[] = [];
  for (let index = 0; index < input.urls.length; index += 1) {
    const url = entryAt(input.urls, index);
    const path = new URL(url).pathname;
    if (!robotsAllows(input.robots, path)) {
      throw new Error(`robots.txt disallows ${path}`);
    }
    if (index > 0) {
      await input.sleep(gapMilliseconds(index - 1));
    }
    const result = await input.fetchPage(url);
    pages.push({
      body: mustStop(result.status) ? null : result.body,
      status: result.status,
      url,
    });
    if (mustStop(result.status)) {
      return { pages, stopped: result.status };
    }
  }
  return { pages, stopped: null };
}
