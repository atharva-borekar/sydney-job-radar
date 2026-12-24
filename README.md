# Sydney Job Radar

A responsive, installable job-search dashboard for part-time and flexible software engineering opportunities in Sydney and remote Australia.

**Web app:** https://atharva-borekar.github.io/sydney-job-radar/

**Android:** Install the web app through Chrome, or open [Build Android APK](https://github.com/atharva-borekar/sydney-job-radar/actions/workflows/android.yml), select a successful run and download the Sydney-Job-Radar-APK artifact. The APK is a debug-signed preview, not a Play Store release; unzip the artifact to install the APK. Android project source is in android-source.zip.

## Features
- Daily reports, search, technical-fit and verification filters, and sorting.
- Direct advertisement or clearly labeled search links.
- Hours, salary, posting date, work rights and employer screening.
- Private saved jobs, application stages and notes with JSON export/import.
- Installable PWA and cached offline content. Android wrapper loads the HTTPS dashboard.

## Data pipeline
The dashboard reads jobs.json from GitHub Pages. The daily ChatGPT search task is the intended producer; authorization to write this repository is needed for automatic publication. A stale or partial report is not a guarantee of vacancy availability.

Schema version 1 contains reports with date (YYYY-MM-DD), status (complete, partial, no_matches, failed), summary, coverage (source/status map), and jobs. Preserve stable job IDs. Retain up to 30 reports. Job fields: id, company, title, location, employment, hours, salary, posted, fit, verification (verified or lead), skills, workRights, employerScreening, description, url (HTTPS), linkType (direct or search), source, isNew. Do not publish any private information or unsupported allegations. Never invent job details.

## Run locally
Run python -m http.server 4173 from the repo root and open http://localhost:4173. GitHub Pages uses master root. The Android workflow extracts the project and builds with JDK 17 and Gradle 8.9. Debug signing keys may differ between runners; if reinstalling is required, export the private tracker first.

## Privacy
Saved jobs, statuses and notes are stored locally on the device. They are not sent to GitHub, and are not automatically synced across devices.
