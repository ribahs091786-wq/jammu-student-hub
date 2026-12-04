/* Regression tests for site/assets/js/admin.js.
   Run: node tests/admin_js_test.js
   Also invoked from tests/test_admin_js.py so the Python suite covers it.

   Issue under test: approving a migrated review that has no rating used to send
   "rating: +x.rating || 0", which the database rules reject (rating must be 1-5).
   Approving must never send 0, and must never weaken the rule. */
"use strict";

const fs = require("fs");
const path = require("path");

let failures = 0;
function check(name, fn) {
  try {
    fn();
    console.log("ok   " + name);
  } catch (err) {
    failures++;
    console.error("FAIL " + name + "\n     " + err.message);
  }
}
function assert(cond, msg) {
  if (!cond) throw new Error(msg || "assertion failed");
}
function eq(actual, expected, msg) {
  if (actual !== expected) {
    throw new Error((msg || "value mismatch") + ": got " + JSON.stringify(actual) + ", expected " + JSON.stringify(expected));
  }
}

/* ---- load admin.js in a stub browser ---- */
global.window = { SITE: { firebase: { apiKey: "test-key", databaseURL: "https://example.firebaseio.com" } } };
global.document = {
  addEventListener: function () {},
  getElementById: function () { return null; },
  querySelector: function () { return null; }
};
global.sessionStorage = {
  getItem: function () { return null; },
  setItem: function () {},
  removeItem: function () {}
};
global.fetch = function () { return Promise.reject(new Error("offline")); };

const file = path.join(__dirname, "..", "site", "assets", "js", "admin.js");
const source = fs.readFileSync(file, "utf8");
require(file);

const A = global.window.JSHAdmin;

check("admin.js exposes its rating helpers for testing", function () {
  assert(A && typeof A.validRating === "function", "window.JSHAdmin.validRating missing");
  assert(typeof A.ratingPicker === "function", "window.JSHAdmin.ratingPicker missing");
});

check("validRating accepts 1-5", function () {
  eq(A.validRating(1), 1);
  eq(A.validRating(5), 5);
  eq(A.validRating("3"), 3);
  eq(A.validRating(4.4), 4);
});

check("validRating rejects a missing rating", function () {
  eq(A.validRating(undefined), null, "undefined must not become a rating");
  eq(A.validRating(null), null, "null must not become a rating");
  eq(A.validRating(""), null, "empty string must not become a rating");
});

check("validRating rejects 0 - the old bug", function () {
  eq(A.validRating(0), null, "0 must never be accepted as a rating");
});

check("validRating rejects out-of-range and junk", function () {
  eq(A.validRating(6), null);
  eq(A.validRating(-2), null);
  eq(A.validRating("abc"), null);
  eq(A.validRating(NaN), null);
  eq(A.validRating({}), null);
});

check("ratingPicker offers only 1-5 and no default", function () {
  const html = A.ratingPicker("uid1", "rid1");
  assert(html.indexOf('value="0"') === -1, "picker must not offer 0");
  assert(html.indexOf('<option value="">') !== -1, "picker must start with no selection");
  assert(html.indexOf('data-rate="uid1/rid1"') !== -1, "picker must be addressable per record");
  for (let i = 1; i <= 5; i++) {
    assert(html.indexOf('value="' + i + '"') !== -1, "picker missing option " + i);
  }
  assert(html.indexOf('value="6"') === -1, "picker must not offer 6");
});

check("approve path no longer sends a 0 fallback", function () {
  assert(source.indexOf("+x.rating || 0") === -1, "the unsafe '+x.rating || 0' fallback is back");
});

check("approve path refuses a review with no rating", function () {
  assert(source.indexOf("This review has no rating") !== -1, "missing guard message for unrated reviews");
  const approveBlock = source.slice(source.indexOf('if (a === "approve")'), source.indexOf('if (a === "reject")'));
  assert(approveBlock.indexOf("validRating(x.rating)") !== -1, "approve must validate the stored rating");
  assert(approveBlock.indexOf("data-rate=") !== -1, "approve must read the admin's chosen rating");
  assert(approveBlock.indexOf("rating: rating") !== -1, "approve must send the validated rating");
});

check("rules still require a rating for published reviews", function () {
  const rules = JSON.parse(fs.readFileSync(path.join(__dirname, "..", "firebase", "database.rules.json"), "utf8")).rules;
  const pub = rules.public.reviews.$rid;
  assert(String(pub[".validate"]).indexOf("rating") !== -1, "published review must require a rating");
  const rv = String(pub.rating[".validate"]);
  assert(rv.indexOf(">= 1") !== -1 && rv.indexOf("<= 5") !== -1, "rating range must stay 1-5");
});

check("admin.js reads only its own /admins/<uid> entry", function () {
  assert(source.indexOf('"/admins/" + session.uid') !== -1, "checkAdmin must read the signed-in user's own entry");
  assert(source.indexOf('"/admins.json"') === -1, "admin.js must never fetch the whole admin list");
});

if (failures) {
  console.error("\n" + failures + " check(s) failed");
  process.exit(1);
}
console.log("\nall admin.js checks passed");
