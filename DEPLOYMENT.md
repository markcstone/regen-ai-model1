# Deploying the Regenerative AI Teaching Dashboard

Step-by-step guide from zero to a public URL. First-time deploy takes roughly 30-45 minutes. Each subsequent update is a single `git push`.

Everything is free.

---

## What you need before you start

- A GitHub account. If you don't have one, create one at https://github.com/signup (two minutes, no payment info needed).
- Git installed locally. On macOS: `git --version` should print a version number. If not: `xcode-select --install`.
- The `student-model/` folder, with the files already prepared.

The folder should contain at a minimum: `regen_ai_app.py`, `regen_ai_model.py`, `requirements.txt`, `.gitignore`, `.streamlit/config.toml`, `README.md`.

---

## Step 1 · Create a new repository on GitHub

1. Go to https://github.com/new.
2. Name the repository something like `regen-ai-teaching` or `prairie-regen-ai`.
3. Set it to **Public**. Streamlit Community Cloud's free tier requires a public repo.
4. Do NOT check "Initialize this repository with a README" — the folder already has one.
5. Do NOT add a `.gitignore` or license here — both are in the folder.
6. Click **Create repository**.

You'll land on a page titled "Quick setup" with a URL like `https://github.com/yourusername/regen-ai-teaching.git`. Keep this tab open; you'll paste the URL in step 3.

---

## Step 2 · Initialize the local repository

Open a terminal and navigate to the `student-model/` folder:

```bash
cd path/to/student-model
```

Initialize git, stage the files, and make the first commit:

```bash
git init
git add .
git commit -m "Initial commit: Regenerative AI teaching dashboard"
```

Verify the staged files look right:

```bash
git status
```

You should see "nothing to commit, working tree clean." If there are untracked files you don't want shipped (for example, a local copy of the .xlsx workbook), add them to `.gitignore` and re-run `git add .` before committing.

---

## Step 3 · Push to GitHub

Rename the default branch to `main` (GitHub's default):

```bash
git branch -M main
```

Add the GitHub remote (replace the URL with yours from step 1):

```bash
git remote add origin https://github.com/yourusername/regen-ai-teaching.git
```

Push:

```bash
git push -u origin main
```

GitHub may ask you to authenticate. If you have two-factor authentication enabled, you'll need a personal access token instead of your password. Generate one at https://github.com/settings/tokens/new (scope: `repo`). Paste the token as the password.

Refresh the GitHub page. All your files should now be visible.

---

## Step 4 · Deploy on Streamlit Community Cloud

1. Go to https://share.streamlit.io.
2. Click **Sign in with GitHub**. Authorize Streamlit Cloud to see your repositories.
3. Click **New app** (top right).
4. Fill in:
   - **Repository:** `yourusername/regen-ai-teaching`
   - **Branch:** `main`
   - **Main file path:** `regen_ai_app.py`
   - **App URL (optional):** pick a custom subdomain, e.g. `regen-ai-nic`. This becomes `https://regen-ai-nic.streamlit.app`. If you leave this blank, you get a random URL.
5. Click **Advanced settings** (optional):
   - **Python version:** pick 3.11 or 3.12 (match what you tested locally; 3.11 is a safe default).
   - **Secrets:** leave empty. The app doesn't use any.
6. Click **Deploy!**

Streamlit Cloud will clone the repo, install the `requirements.txt` dependencies, and start the app. The first build takes 3-5 minutes. Subsequent builds (triggered by `git push`) take about 60-90 seconds.

You'll land on your app's page. A build log streams in real time. When it finishes, you'll see your app running.

---

## Step 5 · Verify, then share

Once the app is live:

1. Open the URL in an incognito window (to confirm no login is required).
2. Test the sidebar controls — change the greenhouse footprint, switch topology, toggle the buffer. Every action should recompute instantly.
3. Click through all five tabs (Coverage curve, Monthly balance, Buffer state, Scenario detail, Teaching notes).
4. If something looks broken, the error message appears directly in the app. Check the build log from the Streamlit Cloud dashboard.

When satisfied, share the URL:

- Put it in your course Canvas page.
- Drop it in your syllabus next to the assignment.
- Email it to collaborators.

Anyone with the link can use the app. No accounts required.

---

## Step 6 · Updating the app later

When you want to change the app (tweak a caption, bump a default, fix a bug):

```bash
# make your edits locally, then:
git add .
git commit -m "Describe the change"
git push
```

Streamlit Cloud detects the push and rebuilds automatically within a minute or two. The URL stays the same.

---

## Troubleshooting

**The app builds but won't run.** Check the build log on the Streamlit Cloud dashboard. Usually it's a missing package in `requirements.txt`. Add it and push again.

**The app is slow to wake up.** Community Cloud sleeps apps after about 7 days of no traffic. A cold start takes 30-60 seconds. Regular class use keeps it hot.

**I pushed a change but the app didn't update.** Check that the push succeeded (`git log origin/main` on your machine). Check Streamlit Cloud's "Manage app" page — it shows the last deployed commit SHA.

**Can I use a custom domain?** The Streamlit Community Cloud free tier only offers `*.streamlit.app` URLs. For `*.unl.edu` or similar, you'd need to self-host or use Streamlit's paid plan.

**What if I want the repo private?** Private repos require a paid Streamlit tier. For a classroom tool shared openly, public is fine and simpler.

**Can I restrict access to students?** Not on the free tier. The app is open to anyone with the URL. If access control matters, talk to UNL IT about internal hosting options instead.

---

## Confidence check

After deployment, your repository on GitHub contains source and the app is publicly accessible at a Streamlit URL. Every `git push` to `main` rebuilds the app. Total ongoing maintenance: about zero minutes per semester unless you actively change the pedagogy.

Contact: Mark Stone · `markstone@nebraska.edu`
