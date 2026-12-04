# Admin guide (everything from an Android phone)

## 0. Review moderation and help requests (admin page)
Once `firebase.apiKey` is set in `site/config.js`, open `/admin.html` on the site (it is not in the public menu).
1. Sign in with the Email/Password admin account you created in the Firebase console.
2. If it says "not an admin yet", copy the UID shown and add `/admins/<UID> = true` in Realtime Database, then reload.
3. **Reviews** tab: *Approve & publish* copies the review to `/public/reviews`, where `contact.html` shows it. *Reject* keeps the record but never publishes it.
4. **Help requests** tab: write a reply, then *Send reply & resolve*. The student sees it under "Your messages on this device". Delete only resolved requests.
5. **Status** tab: confirms the database is reachable and how many reviews are published.

The admin page only hides buttons; the real permission check is in the database rules. Nothing here works unless your UID is in `/admins`.

## 1. Switch a source on (one source at a time)
Nothing is crawled until you do this. For each source in `data/registry/sources.json`:
1. Actions tab -> **Check sources (manual)** -> Run. Open the run -> download the `source-checks` file. It reports whether the site opens and what its `robots.txt` says. It does **not** read the terms of use.
2. Open the site yourself and read its terms / copyright notice. If automated access or reuse is not clearly allowed, leave it off (or email the department).
3. Edit `sources.json` (pencil icon): set `accessibility_checked`, `robots_checked`, `terms_checked` to `true`, `last_check_date`, choose `crawl_method` (`scrapy`), then `active: true`. Commit through a pull request. The validator refuses `active: true` without all checks.

## 2. Review the daily data pull request
The **Scheduled data update** workflow opens a pull request only when something changed. In the GitHub app: Pull requests -> open it -> *Files changed*.
- `data/review/queue.json` lists records waiting for a human (OCR text, vague titles, unsure class or subject).
- For each record open its `original_url` and compare title, class, subject, year and dates.
- **Approve a record as it is:** in its file set `review.state` to `approved`, `review.reviewer` to your name, `review.reviewed_at` to today. It will then be published with the label it already has.
- **Confirm it fully:** also set `verification.status` to `VERIFIED_OFFICIAL` (allowed only after approval for OCR or low-confidence records).
- **Correct metadata:** edit `class`, `subject`, `academic_year` or `title` in the file (pencil icon on the PR branch).
- **Reject:** set `review.state` to `rejected` (never published), or remove the record from the PR and comment why.
- **Mark outdated:** set `verification.status` to `SUPERSEDED` and `version.superseded_by` to the new record's id. Never delete old versions.
- When done: *Review changes -> Approve -> Merge*. The site redeploys automatically. Records still `pending` are **not** published.

## 3. Answer students (Firebase)
Firebase console -> Realtime Database -> `submissions` -> the student's folder -> the request. Add `admin_reply` and set `status` to `answered` or `closed`. Students see the reply under "My requests" on the Contact / Help page. To show a good review publicly, copy it to `public/reviews`. There is no separate admin web page by design: a fake admin page that appears to save would be worse than the console. See `docs/FIREBASE_SETUP.md`.

## 4. Schools, scholarships, calendar
These are **not** collected automatically (the official school search forms use CAPTCHAs we will not bypass). Add records by pull request to `site/data/schools.json`, `scholarships` (documents file) or `site/data/calendar.json`, only from an official page, with its source and date. `python -m pipeline.validate_data` checks the shape.

## 5. Safety
Protect `main` (Settings -> Rules -> require a pull request). Never paste passwords or tokens into any file. Before launch set `demo: false` in `site/config.js`.
