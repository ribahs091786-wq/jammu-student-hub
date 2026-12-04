# Firebase setup (needed only for live reviews / help requests)

The site works without this. Until configured, the Contact/Report forms open a prefilled GitHub issue.

1. console.firebase.google.com → Add project (free Spark plan; check current limits).
2. Build → **Authentication** → Get started → Sign-in method → enable **Anonymous**.
3. Build → **Realtime Database** → Create database → start in *locked mode*.
4. Realtime Database → **Rules** → paste `firebase/database.rules.json` → Publish. Use the **Rules Playground** to test: an unauthenticated read of `/submissions` must be denied.
5. Project settings → *Your apps* → Web app → copy `apiKey` and the database URL.
6. Put them in `site/config.js` (`firebase.apiKey`, `firebase.databaseURL`). These are public by design; the rules protect the data.
7. Add yourself as admin: Authentication → Users → sign in once on the site (creates an anonymous user) is NOT enough for admin. Create an admin user (Email/Password) in Authentication, copy its UID, and in Realtime Database add `admins/<UID>: true` by hand.
8. Restrict the API key to your site domain (Google Cloud Console → Credentials → HTTP referrers). Consider Firebase App Check.

**Status:** code written (`site/assets/js/feedback.js`, `site/assets/js/reviews.js`, `site/assets/js/admin.js`, REST based) but **never run against a real Firebase project**. Nothing is live until `firebase.apiKey` is filled in `site/config.js`.

What is now built:
- Public reviews page block on `contact.html`, reading `/public/reviews` (approved reviews only).
- Admin page at `admin.html` (noindex, not in the menu): approve or reject reviews, reply to and resolve help requests, delete resolved requests, system status.
- Full rule set in `firebase/database.rules.json` with an admin UID allowlist and per-field validation.
- Old-to-new data mapping: `tools/migrate_firebase.py` (dry run by default).

See `docs/FIREBASE_MIGRATION.md` for the old/new structure comparison, the manual console steps, and the status of every piece.
