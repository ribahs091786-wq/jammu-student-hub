/* Public site settings. Nothing secret belongs here.
   Firebase web config is public by design; security comes from the database rules
   in firebase/database.rules.json and from Firebase Authentication.

   Reused from the previous (Netlify) version of this project:
     projectId   = jammu-student-hub
     databaseURL = https://jammu-student-hub-default-rtdb.asia-southeast1.firebasedatabase.app

   Still empty because those values were not available in a form that could be
   copied safely. Fill them from the Firebase console:
     Project settings -> General -> Your apps -> Web app -> SDK setup and configuration.
   Until apiKey is filled, the forms fall back to the prefilled GitHub issue link. */
window.SITE = {
  demo: true,            // true = also show clearly-labelled DEMO records. Set false for launch.
  issuesUrl: "",         // e.g. https://github.com/USER/REPO/issues/new  (fallback for reports)

  firebase: {
    apiKey: "",                       // REQUIRED for live reviews / help requests
    authDomain: "",                   // e.g. jammu-student-hub.firebaseapp.com
    databaseURL: "https://jammu-student-hub-default-rtdb.asia-southeast1.firebasedatabase.app",
    projectId: "jammu-student-hub",
    storageBucket: "",
    messagingSenderId: "",
    appId: "",
    measurementId: ""
  },

  /* Admin page (/admin.html) uses Email/Password sign-in, never a password in code.
     A signed-in account only becomes admin when its UID is set to true at
     /admins/<UID> in the Realtime Database by hand. */
  admin: {
    enabled: true,
    path: "admin.html"
  }
};
