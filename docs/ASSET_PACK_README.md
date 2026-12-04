# Jammu Student Hub — Brand & UI Asset Pack

A complete, production-ready set of vector assets for **Jammu Student Hub**, an
independent education information platform for Indian students (JKBOSE Jammu
Division, Classes 6–12).

All artwork is original, hand-built vector geometry. No embedded raster images,
no external dependencies, no third-party or copyrighted marks.

## 1. Folder placement

```
JAMMU-STUDENT-HUB-ASSETS/
  ASSET-README.md
  site/
    assets/
      img/            <-- copy this folder's contents into your project
        logo-full.svg
        logo-mark.svg
        hero.svg
        icon-*.svg          (9 category icons)
        empty-search.svg
        empty-documents.svg
        help-support.svg
        apple-touch-icon.png
        og-share.png
```

Drop the contents of `site/assets/img/` straight into `site/assets/img/` of your
existing project. All filenames match the agreed naming exactly, so no markup
needs to change.

## 2. Colour palette (strict)

| Token          | Hex       | Use                                   |
|----------------|-----------|---------------------------------------|
| Navy Blue      | `#0B1F4B` | Primary text, outlines, dark surfaces |
| Royal Blue     | `#2347C5` | Primary actions, accents, fills       |
| White          | `#FFFFFF` | Page and card surfaces                |
| Light Blue     | `#D6E0F5` | Secondary fills, dividers, windows    |
| Soft Background| `#F5F8FF` | Section backgrounds, illustration base|
| Amber Accent   | `#F59E0B` | Highlights, stars, badges, CTAs       |

Every file uses only these six colours.

## 3. Branding

### `logo-full.svg` — 430 × 96, horizontal lockup
Mark on the left, wordmark on the right. The words "Jammu Student Hub" are live
**editable `<text>`** (not outlines), split into two `<tspan>` runs: "Jammu" in
Navy, "Student Hub" in Royal Blue. To rename or re-brand, edit the text nodes
directly in any editor or in code; change the `font-family` list if you want a
different typeface. Recommended display height on the web: 40–56 px.

### `logo-mark.svg` — 96 × 96, square mark
Open book with a Jammu mountain peak and an amber sun, inside a navy rounded
tile. Use for the header on mobile, the favicon source, app icons, watermarks
and social avatars. Legible down to ~32 px; the design also survives 16 px.

## 4. Hero illustration

### `hero.svg` — 520 × 400
A school student carrying books in front of a school building, on a soft
background with a ground shadow. Flat vector, no gradients, no filters.
Suggested use: homepage hero, right-hand column at 420–560 px wide; also works
as a section divider at 280–320 px. The illustration sits on white; for coloured
sections place it on `#F5F8FF`.

## 5. Category icons — all 48 × 48

Consistent line + fill style: 3 px rounded navy strokes, royal/light-blue fills,
amber accents. Recognisable at 32–64 px. No text inside any icon.

| File | Symbol | Where it is used |
|------|--------|------------------|
| `icon-syllabus.svg` | Open textbook with text lines | Syllabus pages, subject cards |
| `icon-question-papers.svg` | Paper with folded corner + tick | Question paper downloads |
| `icon-results.svg` | Trophy with a star | Results / merit pages |
| `icon-date-sheets.svg` | Clipboard grid + pencil | Date sheet listings |
| `icon-notifications.svg` | Bell with alert dot | Notices, update bell, badges |
| `icon-calendar.svg` | Calendar, rings, highlighted day | Academic calendar, events |
| `icon-school-finder.svg` | School building with a flag | School directory / finder |
| `icon-scholarships.svg` | Graduation cap above a certificate | Scholarship listings |
| `icon-pdf-library.svg` | Stacked sheets, folded front page | PDF library, downloads (no third-party logo) |

Suggested inline usage: 24 px (nav), 32 px (list rows), 48 px (feature cards).

## 6. Empty states and support — all 120 × 120

| File | Symbol | Where it is used |
|------|--------|------------------|
| `empty-search.svg` | Magnifier over an empty document | Zero-result search |
| `empty-documents.svg` | Empty open folder + floating shapes | No documents for a class/subject |
| `help-support.svg` | Speech bubbles + support headset | Help / Contact page |

Display at 96–160 px. Pair with a one-line message and a single action button.

## 7. Raster assets

### `apple-touch-icon.png` — exactly 180 × 180 px
Logo mark on the soft background, ready for "Add to Home Screen". Reference it
with:

```html
<link rel="apple-touch-icon" sizes="180x180" href="/assets/img/apple-touch-icon.png">
```

Do not pre-round the corners — iOS applies its own mask.

### `og-share.png` — exactly 1200 × 630 px
Social sharing card: brand mark and wordmark on the left, tagline, and the
education illustration on the right, on the light background.

```html
<meta property="og:image" content="https://jammustudenthub.in/assets/img/og-share.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:title" content="Jammu Student Hub">
<meta property="og:description" content="Syllabus, question papers, date sheets and results for JKBOSE Jammu Division.">
<meta name="twitter:card" content="summary_large_image">
```

## 8. Technical notes

- All 15 SVGs are genuine vector files: `<path>`, `<rect>`, `<circle>`, `<text>`
  only. No `<image>`, no base64 payloads, no embedded fonts.
- Each SVG has an explicit `viewBox`, a `<title>` element and `role="img"` for
  screen readers. Add `aria-labelledby`/`alt` text where the asset carries
  meaning, or `aria-hidden="true"` when it is decorative.
- Backgrounds are transparent on the mark, icons and empty states; `hero.svg`
  carries a white background by design.
- Sizes: every file is under 5 KB except the hero (≈4 KB) — nothing to optimise.
- Rounded strokes use `stroke-linecap="round"` and `stroke-linejoin="round"` so
  they render identically on Android WebView and desktop browsers.
- Icons inherit no colour from CSS: they are self-contained, so they can be used
  as `<img>`, as inline SVG, or as CSS masks without changes.
- No filters, masks, gradients or animations are used, so no extra GPU cost.

## 9. Suggested favicon set

`logo-mark.svg` is the source for the favicon. Minimal set:

```html
<link rel="icon" href="/assets/img/logo-mark.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/assets/img/apple-touch-icon.png">
```

Generate 32 px and 16 px PNG fallbacks from `logo-mark.svg` only if you need to
support very old browsers.

## 10. Credits and licence

Artwork created for Jammu Student Hub. Original geometry, no stock assets, no
copied marks. Use freely within the project.
