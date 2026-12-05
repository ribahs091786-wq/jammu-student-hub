/* "Is today a holiday?" — the first thing a student checks.
   Reads data/calendar.json and answers plainly. Never guesses:
   if the list has nothing for today, it says so. Re-renders when the
   language changes. */
(function () {
  "use strict";
  var box = document.getElementById("holiday");
  if (!box) return;

  function T(en, hi, hing) {
    return window.JSH_T ? window.JSH_T(en, hi, hing) : en;
  }

  function dayKey(d) {
    return d.getFullYear() + "-" + String(d.getMonth() + 1).padStart(2, "0") + "-" + String(d.getDate()).padStart(2, "0");
  }

  function pretty(iso, long) {
    var p = iso.split("-");
    var d = new Date(+p[0], +p[1] - 1, +p[2]);
    return d.toLocaleDateString("en-IN", long
      ? { weekday: "long", day: "numeric", month: "long", year: "numeric" }
      : { day: "numeric", month: "long", year: "numeric" });
  }

  function render(list) {
    var today = new Date();
    var key = dayKey(today);
    var isWeekend = today.getDay() === 0 || today.getDay() === 6;
    var todayItem = (list || []).filter(function (x) { return x.date === key; })[0];
    var next = (list || [])
      .filter(function (x) { return x.date > key; })
      .sort(function (a, b) { return a.date < b.date ? -1 : 1; })[0];

    var head, body;
    if (todayItem) {
      head = T("Today is a holiday", "आज छुट्टी है", "Aaj chhutti hai");
      body = todayItem.title + " — " + pretty(key, true) + ".";
    } else if (isWeekend) {
      head = T("Today is a weekend", "आज वीकेंड है", "Aaj weekend hai");
      body = T(
        "Schools are usually closed on Saturday and Sunday. No government holiday is listed for " + pretty(key, true) + ".",
        "स्कूल शनिवार और रविवार को आमतौर पर बंद रहते हैं। " + pretty(key, true) + " के लिए कोई सरकारी छुट्टी सूची में नहीं है।",
        "School shanivar aur ravivar ko aamtaur par band rehte hain. " + pretty(key, true) + " ke liye koi sarkari chhutti list mein nahi hai."
      );
    } else {
      head = T("Today is a working day", "आज स्कूल खुला है", "Aaj school khula hai");
      body = T(
        "No holiday is listed for " + pretty(key, true) + " in the government holiday list.",
        pretty(key, true) + " के लिए सरकारी छुट्टी की सूची में कुछ नहीं है।",
        pretty(key, true) + " ke liye sarkari chhutti ki list mein kuch nahi hai."
      );
    }

    var nextHtml = next
      ? "<p class='hnext'><b>" + T("Next holiday:", "अगली छुट्टी:", "Agli chhutti:") + "</b> " +
        next.title + " — " + pretty(next.date, false) + "</p>"
      : "<p class='hnext'><b>" + T("Next holiday:", "अगली छुट्टी:", "Agli chhutti:") + "</b> " +
        T("not listed yet.", "अभी सूची में नहीं है।", "abhi list mein nahi hai.") + "</p>";

    box.innerHTML =
      "<div class='hcard" + (todayItem ? " hoff" : "") + "'>" +
      "<span class='htag'>" + T("Holiday check", "छुट्टी की जाँच", "Chhutti check") + "</span>" +
      "<b class='hh'>" + head + "</b>" +
      "<p class='hb'>" + body + "</p>" +
      nextHtml +
      "<p class='hnote'>" +
      T(
        "Only fixed government holidays are listed. Your school can announce its own holiday — check the school notice too.",
        "यहाँ सिर्फ़ तय सरकारी छुट्टियाँ हैं। स्कूल अपनी छुट्टी अलग घोषित कर सकता है — स्कूल का नोटिस भी देखिए।",
        "Yahan sirf fixed sarkari chhuttiyan hain. School apni chhutti alag announce kar sakta hai — school ka notice bhi dekho."
      ) +
      "</p></div>";
  }

  fetch("data/calendar.json")
    .then(function (r) { return r.ok ? r.json() : []; })
    .catch(function () { return []; })
    .then(function (list) {
      render(list);
      document.addEventListener("jsh:lang", function () { render(list); });
    });
})();
