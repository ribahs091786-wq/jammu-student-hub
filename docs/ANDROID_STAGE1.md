# Android steps for Stage 1 (about 15 minutes)

You need: the GitHub app (or github.com in Chrome) and a free GitHub account.

1. **Download** the ZIP from Claude and open it with your phone's Files app -> tap **Extract**.
2. **Create the repo:** github.com -> **+** -> **New repository**. Name it e.g. `openedu-platform`. Choose **Public**. Tick **Add a README** (we will replace it). Tap **Create**.
3. **Upload files:** in the repo tap **Add file -> Upload files**, pick the extracted files and folders, scroll down, tap **Commit changes**.
   - Chrome on Android sometimes uploads folders poorly. If folders are missing, upload folder by folder, or tell me and I will give a different method.
   - Hidden folders like `.github` may not appear in the picker. In the Files app, enable **Show hidden files**. If it still fails, use **Add file -> Create new file**, type `.github/workflows/validate.yml` as the name, and paste the file text. I can provide this text on request.
4. **Check Actions:** open the **Actions** tab. If asked, tap **I understand my workflows, enable them**. Open "Validate data and tests" and run it (**Run workflow**). A green tick means the checks passed *on GitHub*. Report back what you see, including any red failure.
5. **Protect main (do this now):** Settings -> Branches (or Rules) -> add a rule for `main`: require a pull request before merging. This stops unreviewed changes.

Terms: **repo** = project folder on GitHub. **Commit** = saving a change. **Pull request** = a proposed change waiting for your approval. **Action** = an automatic job run by GitHub.
