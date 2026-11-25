import { festivalCalendar } from "../lib/site/export";

import type { APIRoute } from "astro";


export const GET: APIRoute = () => {
  return new Response(festivalCalendar(), {
    headers: { "Content-Type": "text/calendar; charset=utf-8" },
  });
};
