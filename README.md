# Sydney Job Radar

A responsive, installable job-search dashboard for part-time and flexible software engineering opportunities in Sydney and remote Australia.

**Web app:** https://atharva-borekar.github.io/sydney-job-radar/
**Android:** https://github.com/atharva-borekar/sydney-job-radar/releases/tag/android-v1 (available after the APK workflow succeeds). The APK is a debug-signed preview, not a Play Store release.

## Features
- Daily job-search feed, with archive of published reports.
- Search, technical fit, verification and sort filters.
- Actual advertisement/source links; search-result-only links are indicated.
- Separate verification, posting date, weekly hours, compensation, work rights and employer screening fields.
- Private on-device application stages and notes. JSON export/import for transferring tracker data; no login or automatic cross-device sync.
- Installable PWA, with cached offline content. The Android wrapper opens the same HTTPS-hosted dashboard.

## Data pipeline
The dashboard reads `jobs.json` from GitHub Pages. The existing daily ChatGPT search task is the intended producer; when publishing, it should update this file with genuine public job data only and report publication failures explicitly. A stale or partial report is not a guarantee that a vacancy is available.

Schema: `{"schemaVersion":1,"reports":[{"date":"YYYY-MM-DD","status":"complete|partial|no_matches|failed","summary":"...","coverage":{"source":"status"},"jobs":[...]}]}`. Use stable job IDs, date and status from the actual search, retain reports up to 30 days, and never fabricate unavailable details. Job keys: id, company, title, location, employment, hours, salary, posted, fit, verification (verified or lead), skills, workRights, employerScreening, description, url (HTTPS), linkType (direct or search), source and isNew. Never publish resumes, visa status, private tracker entries, personal data or unsupported employer allegations.

## Run locally
```sh
python -m http.server 4173
```
Open http://localhost:4173. GitHub Pages uses the master branch root. The Android workflow builds the wrapper with JDK 17 and Gradle 8.9. Debug signing keys on different CI runners can differ, so future preview builds may require uninstalling/reinstalling the APK; export tracker data first.

## Privacy
All saved jobs, application statuses and notes are browser/WebView local storage only. Public repository contents contain the app and public job leads, not personal application history.
