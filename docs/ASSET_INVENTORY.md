# SVG / image asset inventory

**Shared style for every asset** (paste before each prompt): *Flat vector illustration, clean paths, rounded shapes, 3px rounded strokes, no gradients, no shadows, no text inside the artwork, no embedded raster images, transparent background, original artwork (no logos or characters from any brand). Palette: navy #0B1F4B, royal blue #2347C5, white #FFFFFF, light blue #D6E0F5, with ONE small accent of amber #F59E0B. Output: optimized SVG under 8 KB, correct viewBox, a `<title>` element for meaning. Friendly to Indian school students.*

Status: ✅ you supplied it (colours differ slightly: uses #1d5fd1/orange/purple; acceptable for now) · 🟡 placeholder in use · ❌ missing.

| # | Filename (in `site/assets/img/`) | Used where | Size / format | Essential? | Status | Prompt (after shared style) |
|---|---|---|---|---|---|---|
| 1 | `logo-full.svg` | Header (replaces the "J" box + text) | viewBox 0 0 240 48, SVG | Essential | 🟡 CSS "J" mark | "Logo: a rounded-square mark containing an open book whose pages form a tiny mountain peak (Jammu hills), next to space for the words Jammu Student Hub drawn as live text elsewhere. Mark only, navy with royal-blue peak." |
| 2 | `logo-mark.svg` | Favicon, mobile header | 0 0 64 64, SVG | Essential | 🟡 temporary placeholder file in use (also the favicon) | "Same open-book-and-peak mark, centred in a navy rounded square, white book, blue peak." |
| 3 | `apple-touch-icon.png` | Home-screen icon on phones | 180×180 PNG | Optional | ❌ | "Export of logo-mark on solid navy, no transparency." |
| 4 | `og-share.png` | Link preview when shared on WhatsApp/Facebook | 1200×630 PNG | Essential for sharing | ❌ | "Wide banner: logo mark left, empty space right for text added later; light #F5F8FF background; hero student illustration on the right. Non-transparent." |
| 5 | `hero.svg` | Homepage hero | 320×240 SVG | Essential | ✅ | "Student with backpack and books in front of a school building, sun and clouds." |
| 6 | `icon-syllabus.svg` | Syllabus tile/page | 64×64 | Essential | ✅ | "Open book with three text lines." |
| 7 | `icon-question-papers.svg` | Previous Papers | 64×64 | Essential | ✅ | "Paper sheet with folded corner and ticked lines." |
| 8 | `icon-results.svg` | Results | 64×64 | Essential | ✅ | "Trophy cup with star." |
| 9 | `icon-date-sheets.svg` | Date Sheets | 64×64 | Essential | 🟡 temporary placeholder file in use (replace by uploading yours with the same name) | "Clipboard with a table grid and a pencil." |
| 10 | `icon-notifications.svg` | Notifications | 64×64 | Essential | ✅ (icon-updates) | "Bell with a small dot." |
| 11 | `icon-calendar.svg` | Holidays & Calendar | 64×64 | Essential | 🟡 temporary placeholder file in use (replace by uploading yours with the same name) | "Monthly calendar page with two binder rings and one highlighted day." |
| 12 | `icon-school-finder.svg` | School Directory | 64×64 | Essential | ✅ | "School building with flag." |
| 13 | `icon-scholarships.svg` | Scholarships | 64×64 | Essential | 🟡 temporary placeholder file in use (replace by uploading yours with the same name) | "Graduation cap above a small certificate scroll." |
| 14 | `icon-pdf-library.svg` | PDF Library | 64×64 | Essential | 🟡 temporary placeholder file in use (replace by uploading yours with the same name) | "Three stacked document sheets with the front one showing a PDF-style folded corner, no text." |
| 15 | `empty-search.svg` | "No results" state | 240×160 | Optional | ❌ (text only) | "Magnifying glass over an empty sheet with a small question mark made of shapes." |
| 16 | `empty-documents.svg` | "Nothing published yet" state | 240×160 | Optional | ❌ (text only) | "Open empty folder with a few floating dots." |
| 17 | `help-support.svg` | Contact / Help page | 240×160 | Optional | ❌ | "Friendly speech bubble and a question-mark bubble, a headset outline." |
| — | `icon-donation.svg` | Not used (no donation feature planned) | — | — | Skipped | — |

Once you send files, name them exactly as above, upload to `site/assets/img/`, and tell me; I will wire up #1, #3, #4 and #15–#17. Files #2, #9, #11, #13 and #14 already load from `site/assets/img/`, so uploading a file with the same name replaces the placeholder with no code change.
