"""Generates the static pages in /site from tools/template.html.
Run:  python tools/build_site.py      (stdlib only)"""
import json, pathlib
R = pathlib.Path(__file__).resolve().parent.parent
S = R / "site"
BASE = json.load(open(R / "config/platform.json"))["site_url"].rstrip("/") + "/"
TPL = (R / "tools/template.html").read_text(encoding="utf-8")

NAV = [("syllabus","Syllabus"),("papers","Previous Papers"),("results","Results"),("date-sheets","Date Sheets"),("notifications","Notifications"),("calendar","Holidays & Calendar"),("schools","Schools"),("scholarships","Scholarships"),("library","PDF Library")]
FOOT = [("about","About"),("guides","Student Guides"),("verification","Verification Policy"),("privacy","Privacy Policy"),("terms","Terms"),("contact","Contact / Help"),("report","Report a Mistake"),("contribute","Contribute"),("search","Search")]
# slug: (data-page key, title, description, intro, kind)
DYN = {
 "syllabus":("syllabus","Syllabus — JKBOSE Classes 6–12","Find JKBOSE syllabus by class and subject, with the official source and verification status.","Choose a class, then a subject."),
 "papers":("papers","Previous Question Papers — JKBOSE","Previous three years’ JKBOSE question papers by class and subject, with official source links.","Choose a class, subject and year. Missing papers are shown as unavailable, never invented."),
 "results":("results","Results — JKBOSE Notices","Official JKBOSE result notices and links. We never collect students’ private result details.","Official result notices only. To see your own result, use the official link on the notice."),
 "date-sheets":("dates","Date Sheets — JKBOSE Examinations","JKBOSE examination date sheets by class, with official PDF links.","Examination schedules by class."),
 "notifications":("notices","Notifications — JKBOSE and Education Department","Official JKBOSE and J&K School Education notices with dates and sources.","Search official circulars and announcements."),
 "scholarships":("scholarships","Scholarships for Students","Scholarship schemes with eligibility, dates and official application links.","Check eligibility and last dates. Closed schemes are labelled."),
 "library":("library","PDF Library","One searchable library of syllabus, papers, results, date sheets, notices and scholarship documents.","Search every document by class, subject, year and category."),
 "calendar":("calendar","Holidays & Academic Calendar","Monthly calendar of public holidays, examination dates and academic events for Jammu Division schools.","Use Prev and Next to change month."),
 "schools":("schools","School Directory — Jammu Division","Find schools in all 10 Jammu Division districts. Details are shown only when an official source supports them.","Pick a district or search by school name."),
 "search":("search","Search","Search syllabus, papers, notices, schools and scholarships on Jammu Student Hub.","Use simple words like “Class 10 Mathematics”.")}
def doc(h): return f'<div class="doc">{h}</div>'
STATIC = {
 "about":("About Us","Jammu Student Hub is an independent, open-source education information service for students of Jammu Division.",
  doc("<p>Jammu Student Hub (working name) brings official education information into one simple place: syllabus, previous papers, results, date sheets, notices, holidays, schools and scholarships for Classes 6–12.</p><p><b>We are not a government website.</b> We link to official documents and show where each came from and how far it has been checked. Later we plan to add Kashmir Division, CBSE and other Indian state boards.</p><p>The project is open source and reviewed through public pull requests.</p>")),
 "verification":("Verification Policy","How Jammu Student Hub labels the source and check status of every record.",
  doc('<p>Every record shows a label and a reason:</p><p><b>Verified official</b> — from an official site, fingerprint recorded, no conflicts.</p><p><b>Official source — not fully verified</b> — official, but details need a human check.</p><p><b>Supplementary source</b> — not official; never shown as official.</p><p><b>Unverified</b> — origin not confirmed.</p><p><b>Superseded</b> — replaced by a newer document (kept for history).</p><p><b>Source unavailable</b> — the last check failed.</p><p>Text read by OCR or uncertain records are never marked verified automatically. Copies of one document on several sites count as one source. We do not claim 100% accuracy; if you find a mistake, <a href="report.html">report it</a>.</p>')),
 "privacy":("Privacy Policy","What information Jammu Student Hub collects and how it is used.",
  doc("<p><i>Template draft. Have it reviewed and adapted to your final setup before launch.</i></p><p><b>Browsing and search</b> need no account and send nothing to us.</p><p><b>Messages.</b> If you send a review, help request or mistake report, your message and optional contact detail are stored in Google Firebase so we can reply. Name, phone or email are optional. We keep a small anonymous identifier in your browser so you can see replies. Please do not send children’s personal details.</p><p><b>Advertising.</b> No ads are shown today. If Google AdSense is approved later, this page will list the cookies and consent choices involved.</p><p><b>Sharing.</b> We do not sell personal data. To ask for deletion of a message, use the <a href=\"contact.html\">Contact page</a>.</p>")),
 "terms":("Terms and Conditions","Terms of use for Jammu Student Hub, an independent education information service for students.",
  doc("<p><i>Template draft. Have it reviewed before launch.</i></p><ul><li>This site is for information only and is not an official government service.</li><li>Documents belong to their original publishers; we link to them.</li><li>We aim for accuracy but give no guarantee. Confirm important details on the official source.</li><li>Abusive, false or private-information submissions may be removed.</li></ul>")),
 "contribute":("Contribution Guide","How to suggest official sources or improve Jammu Student Hub.",
  doc("<p>Anyone can help through GitHub pull requests. Nothing reaches the live site without owner review.</p><ul><li><b>Suggest a source:</b> use <a href=\"report.html\">Report a Mistake</a> and choose “Suggest an official source”. Only official government or board sources are accepted.</li><li><b>Fix a record:</b> open a pull request that edits the record and explains the official source.</li><li>We respect robots.txt and website terms and never bypass CAPTCHA or logins.</li></ul>")),
 "guides":("Student Guides","Plain-language guides for JKBOSE students: finding syllabus, reading date sheets and checking notices.",
  doc("<h2>How to find the right syllabus</h2><p>Open <a href=\"syllabus.html\">Syllabus</a>, tap your class, then pick the subject. Check the academic year on the card: syllabus can change between sessions. Use the official link to read the full document.</p><h2>How to read a date sheet</h2><p>A date sheet lists each subject with its date and time. Match your class and subject codes, note reporting time, and check the notice date: a newer date sheet replaces an older one, which we mark as superseded.</p><h2>How to check a notice is genuine</h2><p>Look at the source and the label. “Verified official” means we fetched it from an official site. Anything else needs confirming on the board’s website before you act on it.</p><h2>Using previous papers well</h2><p>Solve a paper in exam time without looking at answers, then compare with the syllabus to find weak topics. Papers from the last three years show how questions are framed.</p>")),
 "contact":("Contact & Help","Get help with Jammu Student Hub or send feedback to the team.",'<p>Ask a question or leave a review. Replies from the admin appear under “Your messages on this device”.</p><div id="fb" data-kind="support"></div><h2>Student reviews</h2><p class="m">Only reviews checked and approved by the admin are shown here.</p><div id="reviews"></div><script>if(window.initReviews)window.initReviews()</script>'),
 "report":("Report a Mistake","Report incorrect, outdated or missing information on Jammu Student Hub.",'<p>Tell us what is wrong and, if you can, where the correct information is published. We check against the official source.</p><div id="fb" data-kind="error_report"></div>'),
}
def nav(cur):
    return "".join(f'<a href="{s}.html"' + (' aria-current="page"' if s == cur else "") + f'>{t}</a>' for s, t in NAV)
HERO = ('''<section class="hero"><div class="w hg"><div>
<h1>Everything for your class, in one place</h1>
<p class="lead">Syllabus, previous papers, results and date sheets for Classes 6 to 12. Free, and easy to use on any phone.</p>
<form class="sb" action="search.html" role="search"><input name="q" type="search" list="sug" placeholder="Search, e.g. Class 10 Maths" aria-label="Search"><button class="btn" type="submit">Search</button></form>
<p class="herohint">Or tap your class:</p>
<div class="chips hero-chips">''' + "".join(f'<a class="chip" href="library.html?c={c}">Class {c}</a>' for c in range(6, 13)) + '''</div>
</div><img src="assets/img/hero.svg" alt="Student with a backpack and books" width="320" height="240"></div></section>''')
def page(slug, key, title, desc, body, scripts, hero=""):
    canon = BASE if slug == "index" else f"{BASE}{slug}.html"
    h = TPL
    for k, v in dict(title=title, desc=desc, canonical=canon, slug=key, nav=nav(slug), hero=hero, body=body, scripts=scripts,
                     footnav="".join(f'<a href="{s}.html">{t}</a>' for s, t in FOOT)).items():
        h = h.replace("{{" + k + "}}", v)
    (S / f"{slug}.html").write_text(h, encoding="utf-8")
def head(t, intro, crumb): return f'<div class="crumb"><a href="index.html">Home</a> / {crumb}</div><h1>{t}</h1><p class="m" style="font-size:16px;margin-bottom:16px">{intro}</p>'
APPJS = '<script src="assets/js/app.js"></script>'

# Home page cards are written into the HTML, not only drawn by app.js, so the
# links exist for search engines and for anyone whose browser blocks scripts.
HOME_TILES = [
    ("Syllabus", "syllabus.html", "icon-syllabus", "Official course content, by class and subject."),
    ("Previous Papers", "papers.html", "icon-question-papers", "Question papers from the last three years."),
    ("Results", "results.html", "icon-results", "Result notices and gazettes."),
    ("Date Sheets", "date-sheets.html", "icon-date-sheets", "Examination schedules."),
    ("Notifications", "notifications.html", "icon-notifications", "Circulars and official announcements."),
    ("Scholarships", "scholarships.html", "icon-scholarships", "Schemes and application notices."),
    ("Holidays &amp; Calendar", "calendar.html", "icon-calendar", "Holidays, exams and academic dates."),
    ("School Directory", "schools.html", "icon-school-finder", "Schools in 10 Jammu Division districts."),
    ("PDF Library", "library.html", "icon-pdf-library", "Browse all available documents in one place."),
]

def home_body():
    tiles = "".join(
        f'<a class="tile" href="{href}"><img src="assets/img/{icon}.svg" alt="" width="44" height="44">'
        f"<b>{label}</b><span>{desc}</span></a>"
        for label, href, icon, desc in HOME_TILES
    )
    chips = "".join(f'<a class="chip" href="library.html?c={c}">Class {c}</a>' for c in range(6, 13))
    return (
        '<section class="sec"><div class="sh"><div><h2>What do you need?</h2><p>Tap a card below.</p></div></div>'
        f'<div class="tiles">{tiles}</div></section>'
        '<section class="sec"><div class="sh"><div><h2>Choose your class</h2>'
        '<p>See everything for one class.</p></div></div>'
        f'<div class="chips">{chips}</div></section>'
    )

ADMIN_BODY = '''
<h1>Admin</h1>
<p class="m">Moderation of student reviews, help requests and site content. This page is not linked from the public menu and is excluded from the sitemap.</p>
<div id="amsg" class="m" role="status"></div>

<section id="alogin" class="panel" style="margin-top:16px">
<h2>Sign in</h2>
<p class="m">Use the Email/Password admin account created in the Firebase console. No password is stored in this site.</p>
<form id="aform">
<label class="lbl" for="aemail">Email</label>
<input class="in" id="aemail" type="email" autocomplete="username" required>
<label class="lbl" for="apass" style="margin-top:14px">Password</label>
<input class="in" id="apass" type="password" autocomplete="current-password" required>
<p style="margin-top:14px"><button class="btn" type="submit">Sign in</button></p>
</form>
</section>

<section id="aapp" hidden>
<p class="m">Signed in as <b id="awho"></b> · UID <code id="auid"></code> <button class="btn" id="aout" type="button">Sign out</button></p>
<div class="note" id="anotadmin" hidden><b>Not an admin yet.</b> Add this UID at <code>/admins/&lt;UID&gt;: true</code> in the Realtime Database, then reload.</div>
<nav class="chips" aria-label="Admin sections">
<a class="chip" href="#reviews" data-tab="reviews">Reviews</a>
<a class="chip" href="#requests" data-tab="requests">Help requests</a>
<a class="chip" href="#content" data-tab="content">Content</a>
<a class="chip" href="#status" data-tab="status">Status</a>
</nav>

<div id="p-reviews">
<h2>Reviews waiting for a decision</h2>
<p class="m">Approve copies a review to <code>/public/reviews</code>, where the public site reads it. Reject keeps the record but never publishes it.</p>
<div id="rv"></div>
</div>

<div id="p-requests" hidden>
<h2>Help requests and reports</h2>
<div id="sq"></div>
</div>

<div id="p-content" hidden>
<h2>Site content</h2>
<p class="m">Documents, schools, calendar entries and notices live under <code>/content</code>. Edit them in the Firebase console: this page does not write bulk content, to avoid accidental overwrites.</p>
</div>

<div id="p-status" hidden>
<h2>System status</h2>
<ul id="astat"></ul>
</div>
</section>
'''

def admin_page():
    h = TPL
    for k, v in dict(title="Admin", desc="Admin area for Jammu Student Hub moderation.",
                     canonical=BASE + "admin.html", slug="admin", nav=nav(""), hero="",
                     body=ADMIN_BODY, scripts=APPJS + '<script src="assets/js/admin.js"></script>',
                     footnav="").items():
        h = h.replace("{{" + k + "}}", v)
    h = h.replace("<head>", '<head>\n<meta name="robots" content="noindex,nofollow">')
    (S / "admin.html").write_text(h, encoding="utf-8")

def main():
    slugs = ["index"]
    page("index", "home", "Official Education Information for Jammu Division Students",
         "Find JKBOSE syllabus, previous papers, results, date sheets, notices, holidays, schools and scholarships for Classes 6–12, with sources shown.",
         '<div id="app">' + home_body() + '</div>', APPJS, HERO)
    for slug, (key, title, desc, intro) in DYN.items():
        page(slug, key, title, desc, head(title.split(" — ")[0], intro, title.split(" — ")[0]) + '<div id="app"></div>', APPJS); slugs.append(slug)
    for slug, (title, desc, body) in STATIC.items():
        fb = 'id="fb"' in body
        has_reviews = 'id="reviews"' in body
        sc = ""
        if fb:
            sc = APPJS + '<script src="assets/js/feedback.js"></script>'
        if has_reviews:
            sc += '<script src="assets/js/reviews.js"></script>'
        page(slug, slug, title, desc, head(title, "", title) + body, sc); slugs.append(slug)
    admin_page()
    (S / "404.html").write_text(TPL.replace("<head>","<head>\n<meta name=\"robots\" content=\"noindex\">").replace("{{title}}", "Page not found").replace("{{desc}}", "This page could not be found. Use the menu or search to find syllabus, papers, results and notices.").replace("{{canonical}}", BASE).replace("{{slug}}", "404").replace("{{nav}}", nav("")).replace("{{hero}}", "").replace("{{footnav}}", "").replace("{{scripts}}", "").replace("{{body}}", '<h1>Page not found</h1><p><a href="index.html">Go to the home page</a> or <a href="search.html">search</a>.</p>'), encoding="utf-8")
    urls = "".join(f"<url><loc>{BASE if s == 'index' else BASE + s + '.html'}</loc></url>" for s in slugs)
    (S / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>', encoding="utf-8")
    (S / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {BASE}sitemap.xml\n", encoding="utf-8")
    print(len(slugs), "pages written; site_url =", BASE)
if __name__ == "__main__":
    main()
