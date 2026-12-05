/* Admin page logic (site/admin.html).
   Sign-in is Firebase Email/Password. Being signed in is NOT enough: every action
   is enforced by firebase/database.rules.json, which only allows a UID listed at
   /admins/<UID> = true. Hiding buttons here is cosmetic only.

   NOT LIVE TESTED against a real Firebase project. */
(function () {
  "use strict";

  var C = (window.SITE || {}).firebase || {};
  var DB = String(C.databaseURL || "").replace(/\/$/, "");
  var OK = !!(C.apiKey && DB);
  var SKEY = "jsh_admin_session";

  var session = null; // {uid, email, token, refresh, exp, isAdmin}

  function $(id) { return document.getElementById(id); }
  function esc(s) {
    return String(s == null ? "" : s).replace(/[&<>"]/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c];
    });
  }
  /* A review rating must be an integer 1-5, because the database rules enforce it
     on /public/reviews. Old migrated reviews may have no rating at all, so never
     silently substitute 0: that would either fail validation or weaken it. */
  function validRating(v) {
    if (v === null || v === undefined || v === "") return null;
    var n = Math.round(Number(v));
    if (!isFinite(n) || n < 1 || n > 5) return null;
    return n;
  }
  function ratingPicker(uid, rid) {
    var opts = "";
    for (var i = 5; i >= 1; i--) opts += "<option value=\"" + i + "\">" + i + " stars</option>";
    return '<label class="lbl" for="rate-' + esc(uid) + "-" + esc(rid) + '">This review has no rating. Choose 1-5 before approving</label>' +
      '<select class="in" id="rate-' + esc(uid) + "-" + esc(rid) + '" data-rate="' + esc(uid) + "/" + esc(rid) + '">' +
      '<option value="">Choose a rating</option>' + opts + "</select>";
  }

  function say(msg, bad) {
    var el = $("amsg");
    if (!el) return;
    el.textContent = msg || "";
    el.className = bad ? "note" : "m";
  }
  function save() {
    try {
      if (session) sessionStorage.setItem(SKEY, JSON.stringify(session));
      else sessionStorage.removeItem(SKEY);
    } catch (e) { /* private mode */ }
  }
  function load() {
    try { return JSON.parse(sessionStorage.getItem(SKEY) || "null"); } catch (e) { return null; }
  }

  function api(path, opts) {
    opts = opts || {};
    var url = DB + path + (path.indexOf("?") >= 0 ? "&" : "?") + "auth=" + session.token;
    opts.headers = opts.headers || {};
    if (opts.body) opts.headers["Content-Type"] = "application/json";
    return fetch(url, opts).then(function (r) {
      if (r.status === 401 || r.status === 403) throw new Error("denied");
      if (!r.ok) throw new Error("request-failed");
      return r.text().then(function (t) { return t ? JSON.parse(t) : null; });
    });
  }

  function refresh() {
    if (!session) return Promise.reject(new Error("no-session"));
    if (session.exp > Date.now() + 60000) return Promise.resolve(session);
    return fetch("https://securetoken.googleapis.com/v1/token?key=" + C.apiKey, {
      method: "POST",
      headers: { "Content-Type": "application/x-www-form-urlencoded" },
      body: "grant_type=refresh_token&refresh_token=" + encodeURIComponent(session.refresh)
    }).then(function (r) {
      if (!r.ok) throw new Error("expired");
      return r.json();
    }).then(function (j) {
      session.token = j.id_token;
      session.refresh = j.refresh_token;
      session.exp = Date.now() + j.expires_in * 1000;
      save();
      return session;
    });
  }

  function signIn(email, password) {
    return fetch("https://identitytoolkit.googleapis.com/v1/accounts:signInWithPassword?key=" + C.apiKey, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ email: email, password: password, returnSecureToken: true })
    }).then(function (r) {
      return r.json().then(function (j) {
        if (!r.ok) {
          var code = (j && j.error && j.error.message) || "SIGN_IN_FAILED";
          if (code.indexOf("INVALID_PASSWORD") >= 0 || code.indexOf("EMAIL_NOT_FOUND") >= 0 || code.indexOf("INVALID_LOGIN_CREDENTIALS") >= 0) {
            throw new Error("Wrong email or password.");
          }
          if (code.indexOf("TOO_MANY_ATTEMPTS") >= 0) throw new Error("Too many attempts. Wait a few minutes.");
          if (code.indexOf("OPERATION_NOT_ALLOWED") >= 0) throw new Error("Email/Password sign-in is not enabled in the Firebase console.");
          throw new Error("Sign-in failed: " + code);
        }
        session = {
          uid: j.localId,
          email: j.email,
          token: j.idToken,
          refresh: j.refreshToken,
          exp: Date.now() + (+j.expiresIn || 3600) * 1000,
          isAdmin: false
        };
        save();
        return checkAdmin();
      });
    });
  }

  function checkAdmin() {
    return fetch(DB + "/admins/" + session.uid + ".json?auth=" + session.token)
      .then(function (r) { return r.json(); })
      .then(function (v) {
        session.isAdmin = v === true;
        save();
        return session.isAdmin;
      });
  }

  /* ---------------- views ---------------- */

  function showApp() {
    $("alogin").hidden = true;
    $("aapp").hidden = false;
    $("awho").textContent = session.email || session.uid;
    $("auid").textContent = session.uid;
    if (!session.isAdmin) {
      $("anotadmin").hidden = false;
      say("This account is signed in but is not an admin. Add " + session.uid + " to /admins in the Realtime Database.", true);
    } else {
      $("anotadmin").hidden = true;
      loadReviews();
      loadRequests();
      loadStatus();
    }
  }

  function loadReviews() {
    var box = $("rv");
    box.innerHTML = '<p class="m">Loading…</p>';
    api("/submissions.json").then(function (all) {
      var rows = [];
      Object.keys(all || {}).forEach(function (uid) {
        Object.keys(all[uid] || {}).forEach(function (rid) {
          var x = all[uid][rid] || {};
          if (x.type === "review") rows.push({ uid: uid, rid: rid, x: x });
        });
      });
      rows.sort(function (a, b) { return (+b.x.created_at || 0) - (+a.x.created_at || 0); });
      if (!rows.length) { box.innerHTML = '<p class="m">No reviews submitted yet.</p>'; return; }
      box.innerHTML = rows.map(function (r) {
        var x = r.x;
        var st = x.status || "new";
        var rating = validRating(x.rating);
        var actions = st === "new"
          ? (rating === null ? ratingPicker(r.uid, r.rid) + "<p>" : "<p>") +
            '<button class="btn" data-act="approve" data-uid="' + esc(r.uid) + '" data-rid="' + esc(r.rid) + '">Approve &amp; publish</button> ' +
            '<button class="btn" data-act="reject" data-uid="' + esc(r.uid) + '" data-rid="' + esc(r.rid) + '">Reject</button>'
          : '<span class="m">' + esc(st) + "</span>";
        return '<div class="card" style="margin-bottom:10px">' +
          '<span class="tag">' + (rating === null ? "no rating" : rating + "/5") + " · " + esc(st) + "</span>" +
          "<p>" + esc(x.message) + "</p>" +
          '<p class="m">' + esc(x.display_name || "Anonymous") + " · " + esc(new Date(+x.created_at || 0).toLocaleString()) + "</p>" +
          "<p>" + actions + "</p></div>";
      }).join("");
    }).catch(function (e) {
      box.innerHTML = '<p class="m">Could not load reviews: ' + esc(e.message) + "</p>";
    });
  }

  function loadRequests() {
    var box = $("sq");
    box.innerHTML = '<p class="m">Loading…</p>';
    api("/submissions.json").then(function (all) {
      var rows = [];
      Object.keys(all || {}).forEach(function (uid) {
        Object.keys(all[uid] || {}).forEach(function (rid) {
          var x = all[uid][rid] || {};
          if (x.type !== "review") rows.push({ uid: uid, rid: rid, x: x });
        });
      });
      rows.sort(function (a, b) { return (+b.x.created_at || 0) - (+a.x.created_at || 0); });
      if (!rows.length) { box.innerHTML = '<p class="m">No support requests yet.</p>'; return; }
      box.innerHTML = rows.map(function (r) {
        var x = r.x;
        var st = x.status || "new";
        return '<div class="card" style="margin-bottom:10px">' +
          '<span class="tag">' + esc(x.type) + " · " + esc(st) + "</span>" +
          "<p>" + esc(x.message) + "</p>" +
          '<p class="m">' + esc(new Date(+x.created_at || 0).toLocaleString()) +
          (x.contact ? " · contact: " + esc(x.contact) : "") + "</p>" +
          (x.admin_reply ? '<p><b>Reply:</b> ' + esc(x.admin_reply) + "</p>" : "") +
          '<textarea class="in" data-reply="' + esc(r.uid) + "/" + esc(r.rid) + '" rows="2" placeholder="Write a reply"></textarea>' +
          '<p><button class="btn" data-act="reply" data-uid="' + esc(r.uid) + '" data-rid="' + esc(r.rid) + '">Send reply &amp; resolve</button> ' +
          (st === "resolved"
            ? '<button class="btn" data-act="delete" data-uid="' + esc(r.uid) + '" data-rid="' + esc(r.rid) + '">Delete (resolved)</button>'
            : "") +
          "</p></div>";
      }).join("");
    }).catch(function (e) {
      box.innerHTML = '<p class="m">Could not load requests: ' + esc(e.message) + "</p>";
    });
  }

  function loadStatus() {
    api("/public/reviews.json").then(function (d) {
      $("astat").innerHTML = "<li>Database reachable: yes</li>" +
        "<li>Published reviews: " + Object.keys(d || {}).length + "</li>" +
        "<li>Signed in as: " + esc(session.email || "") + "</li>" +
        "<li>Admin flag: " + (session.isAdmin ? "true" : "false") + "</li>";
    }).catch(function () {
      $("astat").innerHTML = "<li>Database reachable: no</li>";
    });
  }

  function act(btn) {
    var a = btn.getAttribute("data-act");
    var uid = btn.getAttribute("data-uid");
    var rid = btn.getAttribute("data-rid");
    var base = "/submissions/" + uid + "/" + rid;

    if (a === "approve") {
      return api(base + ".json").then(function (x) {
        if (!x) throw new Error("Record not found.");

        var rating = validRating(x.rating);
        if (rating === null) {
          var sel = document.querySelector('[data-rate="' + uid + "/" + rid + '"]');
          rating = validRating(sel ? sel.value : null);
        }
        if (rating === null) {
          throw new Error("This review has no rating. Choose 1-5 before approving it.");
        }

        return api("/public/reviews/" + rid + ".json", {
          method: "PUT",
          body: JSON.stringify({
            rating: rating,
            message: String(x.message || ""),
            display_name: x.display_name || "Anonymous student",
            approved_at: Date.now(),
            source_submission: uid + "/" + rid
          })
        });
      }).then(function () {
        return api(base + ".json", { method: "PATCH", body: JSON.stringify({ status: "approved", approved_at: Date.now() }) });
      }).then(function () {
        say("Review published.");
        loadReviews();
      });
    }

    if (a === "reject") {
      return api(base + ".json", { method: "PATCH", body: JSON.stringify({ status: "rejected" }) })
        .then(function () { say("Review rejected. It stays stored but is not public."); loadReviews(); });
    }

    if (a === "reply") {
      var box = document.querySelector('[data-reply="' + uid + "/" + rid + '"]');
      var txt = box ? box.value.trim() : "";
      if (txt.length < 2) throw new Error("Write a reply first.");
      return api(base + ".json", {
        method: "PATCH",
        body: JSON.stringify({ admin_reply: txt, status: "resolved" })
      }).then(function () { say("Reply saved and request marked resolved."); loadRequests(); });
    }

    if (a === "delete") {
      if (!window.confirm("Delete this resolved request? This cannot be undone.")) return Promise.resolve();
      return api(base + ".json", { method: "DELETE" })
        .then(function () { say("Request deleted."); loadRequests(); });
    }
    return Promise.resolve();
  }

  /* ---------------- wiring ---------------- */

  document.addEventListener("click", function (e) {
    var btn = e.target.closest ? e.target.closest("[data-act]") : null;
    if (btn) {
      e.preventDefault();
      btn.disabled = true;
      Promise.resolve(act(btn)).catch(function (err) {
        say(err && err.message === "denied"
          ? "Denied by the database rules. Check that your UID is in /admins."
          : "Action failed: " + (err && err.message ? err.message : "unknown"), true);
      }).then(function () { btn.disabled = false; });
      return;
    }
    var tab = e.target.closest ? e.target.closest("[data-tab]") : null;
    if (tab) {
      e.preventDefault();
      var name = tab.getAttribute("data-tab");
      ["reviews", "requests", "content", "status"].forEach(function (t) {
        var p = $("p-" + t);
        if (p) p.hidden = t !== name;
      });
    }
  });

  document.addEventListener("DOMContentLoaded", function () {
    if (!OK) {
      say("Firebase is not configured. Fill firebase.apiKey and databaseURL in site/config.js.", true);
      $("alogin").hidden = false;
      return;
    }
    var f = $("aform");
    if (f) {
      f.addEventListener("submit", function (e) {
        e.preventDefault();
        say("Signing in…");
        signIn($("aemail").value.trim(), $("apass").value)
          .then(showApp)
          .catch(function (err) { say(err.message, true); });
      });
    }
    var out = $("aout");
    if (out) {
      out.addEventListener("click", function () {
        session = null;
        save();
        $("aapp").hidden = true;
        $("alogin").hidden = false;
        say("Signed out.");
      });
    }
    var saved = load();
    if (saved && saved.token) {
      session = saved;
      refresh().then(checkAdmin).then(showApp).catch(function () {
        session = null; save(); say("Session expired. Please sign in again.", true);
      });
    }
  });

  /* Exposed for the regression tests in tests/admin_js_test.js. */
  window.JSHAdmin = { validRating: validRating, ratingPicker: ratingPicker };
})();
