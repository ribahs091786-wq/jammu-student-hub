# Contributing

Thank you for helping students. All changes come through **pull requests**; nobody (including the owner) edits `main` directly.

## What helps most
- **Suggest an official source:** open an Issue with the "Suggest a source" form. Only government or board websites are accepted as official sources.
- **Report a mistake:** use "Report a mistake" (Issue form) or the form on the website.
- **Fix data or code:** fork, change, open a pull request, fill the template.

## Rules
1. Official sources only. Respect robots.txt and each site's terms. Never bypass CAPTCHA, login or paywalls.
2. Never invent data. If something is unknown, write "Not publicly available" or leave it out.
3. Never mark OCR-read or uncertain data as verified.
4. Link to documents instead of copying them unless the publisher allows redistribution.
5. No private information (phone numbers of individuals, student results).

## Run the checks (Python 3.12, nothing to install)
```
python -m pipeline.validate_data
python -m unittest discover -s tests -v
python tools/build_site.py
```
On Android, open a pull request and GitHub runs the checks for you.

By contributing you agree your code is released under the MIT licence (see LICENSE).
