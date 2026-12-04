/* Public site settings. Nothing secret belongs here.
   Firebase web config is public by design; security comes from database rules. */
window.SITE = {
  demo: true,            // true = also show clearly-labelled DEMO records. Set false for launch.
  issuesUrl: "",         // e.g. https://github.com/USER/REPO/issues/new  (fallback for reports)
  firebase: { apiKey: "", databaseURL: "" }   // fill in after Firebase setup (docs/FIREBASE_SETUP.md)
};
