# Firebase Realtime Database plan (Stage 8 - NOT implemented yet)

Purpose: student reviews, error reports, support requests, admin replies. Never for core content.

## Design
- Students sign in **anonymously** (Firebase Auth) so rules can require `auth != null`; no personal data required. Optional contact field is voluntary.
- `submissions/{uid}/{id}`: a student can create once and read only their own; admins read all and write `admin_reply`/`status`.
- `public/reviews`: admin-approved reviews only (moderation before display); publicly readable.
- `admins/{uid}`: set manually in the Firebase console; no client can write it.
- Static site includes the Firebase web config. That config is not a secret; **security comes from the rules**.

## Draft rules
`firebase/database.rules.json` - written but **not tested** (no Firebase emulator available in this environment). Test in the Firebase console Rules Playground before launch.

## Known limitations
- Realtime Database rules cannot rate-limit. Mitigation: Firebase App Check, size limits, moderation, ability to disable writes.
- Spam is possible; admin moderation is manual.
- Free (Spark) plan has storage/bandwidth/connection caps; check current limits at setup.
- Collecting any user data brings privacy duties (privacy policy page, retention). Keep it minimal.
- Admin page (static, behind Firebase Auth + `admins/{uid}`) is Stage 8 work.

## Fallback
If Firebase is down or not set up, "Report an issue" links open a prefilled GitHub Issue instead.
