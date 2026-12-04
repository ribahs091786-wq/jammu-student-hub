# Publish on GitHub Pages — Android steps

1. Extract the ZIP (Files app → Extract). Upload everything to your GitHub repo (Add file → Upload files). Hidden `.github` folder: see `docs/ANDROID_STAGE1.md`. If uploading folders is difficult, tell me and I will give a different method.
2. In `config/platform.json` set `site_url` to `https://YOUR-USERNAME.github.io/YOUR-REPO/`. Edit file in browser (pencil icon).
3. Settings → **Pages** → Source: **GitHub Actions**.
4. Actions tab → "Deploy site to GitHub Pages" → Run workflow. Wait for a green tick; the URL appears in the job.
5. Open the URL on your phone. The yellow-blue "DEMO DATA ON" banner shows because `site/config.js` has `demo: true`. **Before real launch set `demo: false`.**
6. Re-run "Validate data and tests" and tell me any red errors.

Not done by me: publishing, domain purchase, your GitHub account changes. AdSense needs a domain you own plus approval; no ads are in the code.

## Turning on the daily data update (later, after sources are checked)
1. Settings -> Actions -> General -> *Workflow permissions*: tick **Allow GitHub Actions to create and approve pull requests**. Save.
2. Do the source steps in `docs/ADMIN_GUIDE.md` section 1.
3. Actions -> **Scheduled data update** -> Run workflow once and read the log. It runs daily afterwards (UTC). GitHub's free minutes are limited and scheduled runs in a repo with no activity for 60 days get paused; check GitHub's current limits.
Neither workflow has been run on GitHub yet.
