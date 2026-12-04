/* Student feedback / reviews / help requests, using the Firebase REST API (no SDK).
   Anonymous sign-in gives every visitor a UID, so database rules can require auth
   and let a visitor read back only their own messages.

   Live only when site/config.js has firebase.apiKey filled. Until then the form
   opens a prefilled GitHub issue instead (site/config.js -> issuesUrl).

   NOT LIVE TESTED against the Firebase project. See docs/FIREBASE_SETUP.md. */
(function () {
  "use strict";

  var C = (window.SITE || {}).firebase || {};
  var OK = !!(C.apiKey && C.databaseURL);
  var KEY = "jsh_fb_auth";
  var DB = String(C.databaseURL || "").replace(/\/$/, "");

  function esc(s) {
    return String(s == null ? "" : s).replace(/[&<>"]/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c];
    });
  }
  function store(v) {
    try {
      if (v === undefined) return JSON.parse(localStorage.getItem(KEY) || "null");
      localStorage.setItem(KEY, JSON.stringify(v));
    } catch (e) { return null; }
  }
  function post(url, body) {
    return fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body)
    }).then(function (r) {
      if (!r.ok) throw new Error("auth-failed");
      return r.json();
    });
  }

  /* Anonymous session, refreshed when the ID token is close to expiring. */
  function auth() {
    var a = store(), now = Date.now();
    if (a && a.exp > now + 60000) return Promise.resolve(a);

    var p = (a && a.refresh)
      ? fetch("https://securetoken.googleapis.com/v1/token?key=" + C.apiKey, {
          method: "POST",
          headers: { "Content-Type": "application/x-www-form-urlencoded" },
          body: "grant_type=refresh_token&refresh_token=" + encodeURIComponent(a.refresh)
        }).then(function (r) {
          if (!r.ok) throw new Error("auth-refresh-failed");
          return r.json();
        }).then(function (j) {
          return { uid: j.user_id, token: j.id_token, refresh: j.refresh_token, exp: now + j.expires_in * 1000 };
        })
      : post("https://identitytoolkit.googleapis.com/v1/accounts:signUp?key=" + C.apiKey, { returnSecureToken: true })
        .then(function (j) {
          return { uid: j.localId, token: j.idToken, refresh: j.refreshToken, exp: now + j.expiresIn * 1000 };
        });

    return p.then(function (x) { store(x); return x; }).catch(function () {
      store(null);
      throw new Error("auth-failed");
    });
  }

  function rid() {
    return Date.now().toString(36) + Math.random().toString(36).slice(2, 8);
  }

  var STATUS_TEXT = {
    new: "Waiting for admin review",
    approved: "Published",
    rejected: "Not published",
    resolved: "Answered"
  };

  function mine(el) {
    if (!OK || !el) return;
    el.innerHTML = '<p class="m">Loading your messages…</p>';
    auth().then(function (a) {
      return fetch(DB + "/submissions/" + a.uid + ".json?auth=" + a.token);
    }).then(function (r) {
      if (!r.ok) throw new Error("read-failed");
      return r.json();
    }).then(function (d) {
      var k = Object.keys(d || {});
      if (!k.length) {
        el.innerHTML = '<p class="m">You have not sent any messages from this device.</p>';
        return;
      }
      el.innerHTML = k.sort().reverse().map(function (i) {
        var x = d[i] || {};
        var label = STATUS_TEXT[x.status] || x.status || "new";
        return '<div class="card" style="margin-bottom:10px">' +
          '<span class="tag">' + esc(x.type) + " · " + esc(label) + "</span>" +
          '<p class="m">' + esc(x.message) + "</p>" +
          (x.admin_reply
            ? '<p><b>Reply from the admin:</b> ' + esc(x.admin_reply) + "</p>"
            : '<p class="m">No reply yet.</p>') +
          "</div>";
      }).join("");
    }).catch(function () {
      el.innerHTML = '<p class="m">Could not load your messages right now. Please try again later.</p>';
    });
  }

  window.initFeedback = function (q) {
    var el = document.getElementById("fb");
    if (!el) return;
    var kind = el.dataset.kind || "error_report";

    var notice = OK ? "" :
      '<div class="note">Live messaging is not switched on yet. Your message will open as a prefilled GitHub issue instead' +
      ((window.SITE || {}).issuesUrl ? "." : " once the project owner adds the issues link in site/config.js.") + "</div>";

    el.innerHTML = notice +
      '<form id="ff" class="panel">' +
      '<label class="lbl" for="ft">What do you want to do?</label>' +
      '<select id="ft">' +
      '<option value="error_report">Report incorrect information</option>' +
      '<option value="support">Ask for help</option>' +
      '<option value="review">Leave a review</option>' +
      '<option value="source_suggestion">Suggest an official source</option>' +
      "</select>" +
      '<label class="lbl" for="fr" style="margin-top:14px">Page or record (optional)</label>' +
      '<input class="in" id="fr" maxlength="190" value="' + esc((q && q.ref) || "") + '">' +
      '<label class="lbl" for="fn" style="margin-top:14px">Name to show publicly (reviews only, optional)</label>' +
      '<input class="in" id="fn" maxlength="40" placeholder="e.g. A Class 10 student">' +
      '<label class="lbl" for="fg" style="margin-top:14px">Rating (reviews only)</label>' +
      '<select id="fg"><option value="">No rating</option><option>5</option><option>4</option><option>3</option><option>2</option><option>1</option></select>' +
      '<label class="lbl" for="fm" style="margin-top:14px">Your message</label>' +
      '<textarea id="fm" maxlength="1500" required></textarea>' +
      '<label class="lbl" for="fc" style="margin-top:14px">Contact (optional — do not share children’s personal details)</label>' +
      '<input class="in" id="fc" maxlength="120">' +
      '<p style="margin-top:14px"><button class="btn" id="fbtn" type="submit">' + (OK ? "Send" : "Open as GitHub issue") + "</button></p>" +
      '<p id="fs" class="m" role="status"></p></form>' +
      (OK ? '<h2>Your messages on this device</h2><div id="mine"></div>' : "");

    var sel = document.getElementById("ft");
    if (sel) sel.value = kind;

    var f = document.getElementById("ff");
    var s = document.getElementById("fs");
    var btn = document.getElementById("fbtn");
    var lastSent = "";

    f.addEventListener("submit", function (e) {
      e.preventDefault();
      if (btn.disabled) return;

      var m = document.getElementById("fm").value.trim();
      if (m.length < 5) {
        s.textContent = "Please write at least 5 characters.";
        return;
      }
      if (m === lastSent) {
        s.textContent = "You just sent this same message. Please wait a moment before sending it again.";
        return;
      }

      var o = {
        type: document.getElementById("ft").value,
        message: m,
        created_at: Date.now(),
        status: "new"
      };
      var r = document.getElementById("fr").value.trim();
      var n = document.getElementById("fn").value.trim();
      var g = document.getElementById("fg").value;
      var c = document.getElementById("fc").value.trim();
      if (r) o.record_id = r;
      if (n) o.display_name = n;
      if (g && o.type === "review") o.rating = +g;
      if (c) o.contact = c;

      if (!OK) {
        var u = (window.SITE || {}).issuesUrl;
        if (!u) {
          s.textContent = "Cannot send yet: the site owner has not configured messaging.";
          return;
        }
        window.open(u + "?title=" + encodeURIComponent("[" + o.type + "] " + (r || "site feedback")) +
          "&body=" + encodeURIComponent(m + (c ? "\n\nContact: " + c : "")), "_blank", "noopener");
        s.textContent = "GitHub opened in a new tab. Press Submit there.";
        return;
      }

      btn.disabled = true;
      s.textContent = "Sending…";

      auth().then(function (a) {
        return fetch(DB + "/submissions/" + a.uid + "/" + rid() + ".json?auth=" + a.token, {
          method: "PUT",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(o)
        });
      }).then(function (x) {
        if (!x.ok) throw new Error("write-failed");
        lastSent = m;
        s.textContent = o.type === "review"
          ? "Thank you. Your review was received and will appear after the admin checks it."
          : "Thank you. Your message was sent.";
        f.reset();
        var sel2 = document.getElementById("ft");
        if (sel2) sel2.value = kind;
        mine(document.getElementById("mine"));
      }).catch(function (err) {
        s.textContent = String(err && err.message) === "auth-failed"
          ? "Sign-in failed, so the message was not sent. Please reload the page and try again."
          : "Sorry, sending failed. Please check your connection and try again later.";
      }).then(function () {
        btn.disabled = false;
      });
    });

    if (OK) mine(document.getElementById("mine"));
  };

  /* Small helper used by the admin page and tests. */
  window.JSHFB = { auth: auth, db: DB, configured: OK, store: store };
})();
