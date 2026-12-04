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

**Status:** code written (`site/assets/js/feedback.js`, REST based) but **never run against a real Firebase project**.
Known gaps: no rate limiting (rules can't), spam possible; admin reply UI is the Firebase console for now (open a request, add `admin_reply` and set `status`); public reviews are copied by the admin to `public/reviews` (display page not built yet).
