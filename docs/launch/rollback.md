# Rollback

The site is a folder of files. Rolling back means serving an older folder. Do not force-push `main`.

## Cloudflare Pages

1. Open the Pages project.
2. Open **Deployments**.
3. Find the last deployment that was good.
4. Use **Rollback** on that deployment.

That serves the old `dist/` again. It does not change git. The next push to `main` builds whatever `main` contains, so a rollback that should stick also needs a revert in git.

## Git

1. Open the merge that caused the bad deploy.
2. Revert that merge with a new pull request.
3. Wait until the `verify` check is green.
4. Merge to `main`.

Pages builds that merge and replaces the rolled-back deployment. The day records, the manual files, and the city JSON travel with the same commit as the pages, so the revert puts those back together.

## Do not

- Do not delete the Pages project to "clear" a bad file. The previous deployment is the copy you can serve.
- Do not edit `dist/` on a server. There is no server copy apart from the Pages deployment.
- Do not run `pnpm collect` as part of a rollback.
