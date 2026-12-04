# Security policy

## Reporting a problem
Do **not** post security problems publicly. Use GitHub's **Security -> Report a vulnerability** on this repository (private). If that is not enabled, open an Issue titled "Security contact request" without details and the maintainer will reply.

## What is in scope
The website code, the data pipeline, workflows and the Firebase rules in `firebase/database.rules.json`.

## Practices
- No passwords, tokens or private keys in the repository (`.gitignore` blocks common key files). The Firebase web config is public by design; protection comes from the database rules.
- Workflows use the minimum permissions and the built-in `GITHUB_TOKEN` only.
- The crawler obeys robots.txt and never submits forms.
- Third-party GitHub Actions used are the official `actions/*` ones; keep them updated.
- The Firebase rules were reviewed by tests, but **not** yet tested in the Firebase emulator or console. Do that before launch.
