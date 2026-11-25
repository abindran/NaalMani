# Rebuild

Naalmani does not need a daily rebuild. Every 2027 date is already a file. The today page reads the visitor's clock in the browser and opens that file. The build itself must not read the clock.

## When a rebuild happens

Cloudflare Pages rebuilds when `main` changes, if the project in the README is connected. The build command is `pnpm build`. The output directory is `dist`.

A retry of the same commit is the **Retry deployment** control on that deployment. It should produce the same bytes. `pnpm check:repro` is the local check for that.

## No cron

Do not add a daily cron, a scheduled GitHub Action, or a Pages build that runs because the date changed. There is no new page to generate overnight in 2027.

A cron would be a reason to look at the host clock. That is the failure `check:repro` is there to catch.

## What a content change looks like

Change the source, open a pull request, and wait for `verify`, `check:data`, and `check:repro`. Merging to `main` is the rebuild.

The collector stays manual. It is not a deploy step.
