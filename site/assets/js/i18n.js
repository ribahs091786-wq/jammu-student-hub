/* Jammu Student Hub — three languages: English, Hindi, Hinglish.
   Works by translating known phrases in place, so every page and every
   JS-rendered card is covered by one dictionary. The original English text
   of each node is remembered, so switching back to English restores it. */
(function () {
  "use strict";

  var P = {
    /* ---- navigation and tiles ---- */
    "Syllabus": ["सिलेबस", "Syllabus"],
    "Previous Papers": ["पिछले साल के पेपर", "Pichhle saal ke papers"],
    "Previous Question Papers": ["पिछले साल के प्रश्न पत्र", "Pichhle saal ke question papers"],
    "Results": ["रिज़ल्ट", "Result"],
    "Date Sheets": ["डेट शीट", "Date sheet"],
    "Notifications": ["नोटिस", "Notice"],
    "Scholarships": ["स्कॉलरशिप", "Scholarship"],
    "Scholarships for Students": ["स्टूडेंट्स के लिए स्कॉलरशिप", "Students ke liye scholarship"],
    "Holidays & Calendar": ["छुट्टियाँ और कैलेंडर", "Chhutti aur calendar"],
    "Holidays & Academic Calendar": ["छुट्टियाँ और अकादमिक कैलेंडर", "Chhutti aur academic calendar"],
    "School Directory": ["स्कूल डायरेक्टरी", "School directory"],
    "PDF Library": ["पीडीएफ लाइब्रेरी", "PDF library"],
    "Search": ["खोजें", "Search karo"],
    "Home": ["होम", "Home"],

    /* ---- home page ---- */
    "Everything for your class, in one place": ["आपकी क्लास की हर चीज़, एक जगह", "Aapki class ki har cheez, ek jagah"],
    "Syllabus, previous papers, results and date sheets for Classes 6 to 12. Free, and easy to use on any phone.": ["क्लास 6 से 12 तक का सिलेबस, पिछले पेपर, रिज़ल्ट और डेट शीट। मुफ़्त, और किसी भी फोन पर आसान।", "Class 6 se 12 tak syllabus, pichhle papers, result aur date sheet. Free, aur kisi bhi phone par aasan."],
    "What do you need?": ["आपको क्या चाहिए?", "Aapko kya chahiye?"],
    "Tap a card below.": ["नीचे किसी कार्ड पर टैप कीजिए।", "Neeche kisi card par tap karo."],
    "Choose your class": ["अपनी क्लास चुनिए", "Apni class chuno"],
    "See everything for one class.": ["एक क्लास की सारी चीज़ें देखिए।", "Ek class ki saari cheezein dekho."],
    "Latest notifications": ["ताज़ा नोटिस", "Taaza notice"],
    "Official circulars and announcements.": ["सरकारी सर्कुलर और घोषणाएँ।", "Sarkari circular aur announcement."],
    "Upcoming exams & holidays": ["आने वाले इम्तिहान और छुट्टियाँ", "Aane wale exam aur chhuttiyan"],
    "From the academic calendar.": ["अकादमिक कैलेंडर से।", "Academic calendar se."],
    "Featured syllabus": ["चुनिंदा सिलेबस", "Chuninda syllabus"],
    "Newest syllabus records.": ["सबसे नए सिलेबस।", "Sabse naye syllabus."],
    "Newest question papers.": ["सबसे नए प्रश्न पत्र।", "Sabse naye question papers."],
    "Scholarship highlights": ["स्कॉलरशिप की मुख्य बातें", "Scholarship ki main baatein"],
    "Schemes and deadlines.": ["स्कीम और आख़िरी तारीखें।", "Scheme aur last date."],
    "Why you can trust what you read": ["जो पढ़ते हैं वो भरोसे लायक क्यों है", "Jo padhte ho wo bharose layak kyun hai"],
    "Official sources first": ["पहले सरकारी स्रोत", "Pehle sarkari source"],
    "Clear labels": ["साफ़ लेबल", "Saaf label"],
    "Honest about gaps": ["जो नहीं है, वो साफ़ बताते हैं", "Jo nahi hai, wo saaf batate hain"],
    "See all →": ["सब देखिए →", "Sab dekho →"],
    "Open calendar →": ["कैलेंडर खोलिए →", "Calendar kholo →"],
    "PDF Library →": ["पीडीएफ लाइब्रेरी →", "PDF library →"],
    "How verification works →": ["जाँच कैसे होती है →", "Verification kaise hoti hai →"],

    /* ---- tile descriptions ---- */
    "Official course content, by class and subject.": ["क्लास और विषय के हिसाब से सरकारी कोर्स।", "Class aur subject ke hisaab se official course."],
    "Question papers from the last three years.": ["पिछले तीन साल के प्रश्न पत्र।", "Pichhle teen saal ke question papers."],
    "Result notices and gazettes.": ["रिज़ल्ट की सूचनाएँ और गजट।", "Result ki notice aur gazette."],
    "Examination schedules.": ["इम्तिहान का शेड्यूल।", "Exam ka schedule."],
    "Circulars and official announcements.": ["सर्कुलर और सरकारी घोषणाएँ।", "Circular aur official announcement."],
    "Schemes and application notices.": ["स्कीम और आवेदन की सूचनाएँ।", "Scheme aur application ki notice."],
    "Holidays, exams and academic dates.": ["छुट्टियाँ, इम्तिहान और तारीखें।", "Chhuttiyan, exam aur dates."],
    "Schools in 10 Jammu Division districts.": ["जम्मू डिवीज़न के 10 ज़िलों के स्कूल।", "Jammu division ke 10 zilon ke school."],
    "Browse all available documents in one place.": ["सारे डॉक्यूमेंट एक ही जगह देखिए।", "Saare documents ek hi jagah dekho."],

    /* ---- page intros ---- */
    "Use Prev and Next to change month.": ["महीना बदलने के लिए पिछला और अगला दबाइए।", "Month badalne ke liye Prev aur Next dabao."],
    "Check eligibility and last dates. Closed schemes are labelled.": ["पात्रता और आख़िरी तारीख देखिए। बंद हो चुकी स्कीम पर लिखा है।", "Eligibility aur last date dekho. Band ho chuki scheme par likha hai."],

    /* ---- footer ---- */
    "About": ["हमारे बारे में", "About"],
    "Student Guides": ["स्टूडेंट गाइड", "Student guides"],
    "Verification Policy": ["जाँच की नीति", "Verification policy"],
    "Privacy Policy": ["प्राइवेसी पॉलिसी", "Privacy policy"],
    "Terms": ["शर्तें", "Terms"],
    "Contact / Help": ["संपर्क / मदद", "Contact / Help"],
    "Report a Mistake": ["गलती बताइए", "Galti batao"],
    "Contribute": ["योगदान दीजिए", "Contribute"],
    "Jammu Student Hub is an independent education information service. It is not a government website. Always confirm important details on the official source.": [
      "जम्मू स्टूडेंट हब एक स्वतंत्र शिक्षा सूचना सेवा है। यह सरकारी वेबसाइट नहीं है। ज़रूरी बातें हमेशा सरकारी स्रोत पर पक्की कीजिए।",
      "Jammu Student Hub ek independent education info service hai. Ye sarkari website nahi hai. Zaroori baatein hamesha official source par confirm karo."
    ],

    /* ---- common ---- */
    "Or tap your class:": ["या अपनी क्लास चुनिए:", "Ya apni class chuno:"],
    "Class 6": ["क्लास 6", "Class 6"],
    "Class 7": ["क्लास 7", "Class 7"],
    "Class 8": ["क्लास 8", "Class 8"],
    "Class 9": ["क्लास 9", "Class 9"],
    "Class 10": ["क्लास 10", "Class 10"],
    "Class 11": ["क्लास 11", "Class 11"],
    "Class 12": ["क्लास 12", "Class 12"],
    "Subject": ["विषय", "Subject"],
    "Year": ["साल", "Saal"],
    "District": ["ज़िला", "Zila"],
    "School name": ["स्कूल का नाम", "School ka naam"],
    "Search within this list": ["इस लिस्ट में खोजिए", "Is list mein search karo"],
    "Clear filters": ["फ़िल्टर हटाइए", "Filter hatao"],
    "e.g. mathematics 2024": ["जैसे: गणित 2024", "jaise: maths 2024"],
    "Choose a class, subject and year. Missing papers are shown as unavailable, never invented.": [
      "क्लास, विषय और साल चुनिए। जो पेपर नहीं हैं उन पर \"उपलब्ध नहीं\" लिखा आता है — कभी बनाया हुआ नहीं दिखाते।",
      "Class, subject aur saal chuno. Jo paper nahi hain un par 'available nahi' likha aata hai — kabhi banaya hua nahi dikhate."
    ],
    "Every document in one searchable place.": ["हर डॉक्यूमेंट एक ही जगह, खोजने लायक।", "Har document ek hi jagah, search karne layak."],
    "Skip to content": ["सीधे मुख्य हिस्से पर जाइए", "Seedhe main content par jao"],
    "All 10 districts": ["सभी 10 ज़िले", "Saare 10 zile"],
    "All classes": ["सभी क्लास", "Saari class"],
    "All subjects": ["सभी विषय", "Saare subject"],
    "All years": ["सभी साल", "Saare saal"],
    "All types": ["सभी तरह के", "Saare type"],
    "Clear": ["हटाइए", "Clear"],
    "More": ["और देखिए", "Aur dekho"],
    "Load more": ["और लोड कीजिए", "Aur load karo"],
    "Class": ["क्लास", "Class"],
    "Source:": ["स्रोत:", "Source:"],
    "Last updated:": ["आख़िरी अपडेट:", "Last update:"],
    "Eligibility:": ["पात्रता:", "Eligibility:"],
    "Apply:": ["आवेदन:", "Apply:"],
    "Closed": ["बंद", "Band"],
    "Open": ["खुला", "Khula"],
    "Not available": ["उपलब्ध नहीं", "Available nahi"],
    "See official notice": ["सरकारी नोटिस देखिए", "Official notice dekho"],
    "Verified official": ["सरकारी स्रोत से पक्का", "Official source se pakka"],
    "Unverified": ["पक्का नहीं", "Pakka nahi"],
    "Official source — not fully verified": ["सरकारी स्रोत — पूरी जाँच बाकी", "Official source — poori jaanch baaki"],
    "Nothing here yet": ["अभी यहाँ कुछ नहीं है", "Abhi yahan kuch nahi hai"],
    "No results": ["कुछ नहीं मिला", "Kuch nahi mila"]
  };

  var LANGS = [["en", "English"], ["hi", "हिंदी"], ["hing", "Hinglish"]];
  var cur = "en";
  var urlLang = null;
  try { urlLang = new URLSearchParams(location.search).get("lang"); } catch (e) { urlLang = null; }
  try { cur = urlLang || localStorage.getItem("jsh_lang") || "en"; } catch (e) { cur = urlLang || "en"; }
  if (cur !== "hi" && cur !== "hing") cur = "en";

  var orig = new WeakMap();
  var observer = null;

  function dict(s) {
    var p = P[s];
    if (!p) return null;
    return cur === "hi" ? p[0] : cur === "hing" ? p[1] : null;
  }

  function walk(root) {
    if (!root) return;
    var w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, null);
    var node, list = [];
    while ((node = w.nextNode())) list.push(node);
    for (var i = 0; i < list.length; i++) {
      var n = list[i];
      if (n.parentNode && /^(SCRIPT|STYLE|OPTION)$/.test(n.parentNode.nodeName)) continue;
      var raw = n.nodeValue;
      if (!raw) continue;
      var key = raw.trim();
      if (!key) continue;
      if (!orig.has(n)) orig.set(n, raw);
      var base = orig.get(n);
      var baseKey = base.trim();
      var out = cur === "en" ? base : (dict(baseKey) || base);
      if (out !== raw) {
        var lead = base.match(/^\s*/)[0] || "";
        var tail = base.match(/\s*$/)[0] || "";
        n.nodeValue = lead + out + tail;
      }
    }
  }

  function walkAll() {
    walk(document.body);
    var d = document.documentElement;
    if (d && d.lang) d.lang = cur === "hi" ? "hi" : "en";
  }

  function schedule() {
    if (observer) return;
    var t = null;
    observer = new MutationObserver(function () {
      if (t) clearTimeout(t);
      t = setTimeout(function () { walkAll(); }, 40);
    });
    observer.observe(document.body, { childList: true, subtree: true });
  }

  function buildSwitcher() {
    var bar = document.querySelector("header.top .bar");
    if (!bar || bar.querySelector(".langsw")) return;
    var box = document.createElement("div");
    box.className = "langsw";
    box.setAttribute("role", "group");
    box.setAttribute("aria-label", "Language / भाषा");
    for (var i = 0; i < LANGS.length; i++) {
      var b = document.createElement("button");
      b.type = "button";
      b.className = "langbtn" + (LANGS[i][0] === cur ? " on" : "");
      b.setAttribute("data-lang", LANGS[i][0]);
      b.textContent = LANGS[i][1];
      b.addEventListener("click", function () {
        cur = this.getAttribute("data-lang");
        try { localStorage.setItem("jsh_lang", cur); } catch (e) {}
        var all = document.querySelectorAll(".langbtn");
        for (var j = 0; j < all.length; j++) {
          all[j].className = "langbtn" + (all[j].getAttribute("data-lang") === cur ? " on" : "");
        }
        walkAll();
        document.dispatchEvent(new CustomEvent("jsh:lang", { detail: cur }));
      });
      box.appendChild(b);
    }
    bar.appendChild(box);
  }

  function start() {
    buildSwitcher();
    walkAll();
    schedule();
  }

  window.JSH_LANG = function () { return cur; };
  window.JSH_T = function (en, hi, hing) { return cur === "hi" ? hi : cur === "hing" ? hing : en; };
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", start);
  } else {
    start();
  }
})();
