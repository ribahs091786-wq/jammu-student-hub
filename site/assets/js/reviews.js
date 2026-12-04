/* Public display of approved reviews only.
   Reads /public/reviews, which the database rules allow anyone to read and only
   an admin to write. A pending review lives under /submissions/{uid}/{rid} and
   is never shown here until the admin copies it across. */
(function () {
  "use strict";

  var C = (window.SITE || {}).firebase || {};
  var DB = String(C.databaseURL || "").replace(/\/$/, "");
  var OK = !!(C.apiKey && DB);

  function esc(s) {
    return String(s == null ? "" : s).replace(/[&<>"]/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c];
    });
  }
  function stars(n) {
    var k = Math.max(0, Math.min(5, Math.round(+n || 0)));
    var out = "";
    for (var i = 0; i < 5; i++) out += i < k ? "★" : "☆";
    return out;
  }
  function when(ts) {
    var d = new Date(+ts || 0);
    if (isNaN(d.getTime()) || !ts) return "";
    return d.toLocaleDateString(undefined, { year: "numeric", month: "short", day: "numeric" });
  }

  function render(el) {
    if (!el) return;
    if (!OK) {
      el.innerHTML = '<p class="m">Student reviews will appear here once the site owner switches on live messaging.</p>';
      return;
    }
    el.innerHTML = '<p class="m">Loading reviews…</p>';
    fetch(DB + "/public/reviews.json")
      .then(function (r) {
        if (!r.ok) throw new Error("read-failed");
        return r.json();
      })
      .then(function (d) {
        var list = Object.keys(d || {}).map(function (k) {
          var x = d[k] || {};
          x.__id = k;
          return x;
        }).sort(function (a, b) { return (+b.approved_at || 0) - (+a.approved_at || 0); }).slice(0, 12);

        if (!list.length) {
          el.innerHTML = '<p class="m">No reviews have been published yet. Be the first to send one using the form above.</p>';
          return;
        }
        el.innerHTML = list.map(function (x) {
          return '<div class="card" style="margin-bottom:10px">' +
            '<span class="tag">' + stars(x.rating) + " " + (+x.rating || 0) + "/5</span>" +
            '<p>' + esc(x.message) + "</p>" +
            '<p class="m">' + (x.display_name ? esc(x.display_name) : "Anonymous student") +
            (x.approved_at ? " · " + esc(when(x.approved_at)) : "") + "</p></div>";
        }).join("");
      })
      .catch(function () {
        el.innerHTML = '<p class="m">Reviews could not be loaded right now.</p>';
      });
  }

  window.initReviews = function () {
    render(document.getElementById("reviews"));
  };
})();
