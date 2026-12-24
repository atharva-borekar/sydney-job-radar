# Sydney Job Radar

Portfolio-matched software job dashboard for Sydney and remote Australia.

**Web app:** https://atharva-borekar.github.io/sydney-job-radar/

**Android:** Existing APK and installable web app load the same dashboard. [Build Android APK](https://github.com/atharva-borekar/sydney-job-radar/actions/workflows/android.yml) provides a debug-signed preview APK; not a Play Store release. Export private tracker before reinstalling.

## Search independently of ChatGPT

[Portfolio job search](https://github.com/atharva-borekar/sydney-job-radar/actions/workflows/job-search.yml) runs daily at 8:05 am Australia/Sydney (GitHub may queue runs). Run manually from that page on master. The Python engine reads https://atharva-borekar.github.io/ and extracts structured professional skills, toolkit skills, learning focus and industry experience. It searches the employer job APIs listed in job_search.py, including Q-CTRL, Deputy, Dovetail, Airwallex, Culture Amp, Canva, Nearmap, Lendi Group, Sitemate, Lorikeet, NinjaTech AI, Sierra, Wield and Coreflow, plus Jobicy remote listings. Jobicy is reused on same-day manual runs rather than repeatedly requested. Optional authorised Adzuna API access requires ADZUNA_APP_ID and ADZUNA_APP_KEY Actions secrets. SEEK, LinkedIn, Indeed, Jora, Hatch, Wellfound and university portals are not directly queried. Results are not exhaustive.

## Recommendations

- Apply now: strong evidence of advertised skills, no detected experience-years gap, no lead/principal role.
- Apply with practice: meaningful overlap and specific areas to practise.
- Stretch / review: substantial gaps or seniority mismatch; inspect the listing.
- Review manually: insufficient skill evidence.

The heuristic weights professional experience more heavily than toolkit familiarity. Skills absent from the portfolio are not necessarily missing. Required vs mentioned skills are approximated from ad section headings. Match scores are not hiring probabilities. All automatically gathered listings are leads, not independently verified opportunities. Check eligibility, location, work rights, hours and sponsorship before applying.

Filter by employment type, seniority, recommendation, technical fit, verification and text search. Check targeted practice suggestions in the details panel. Use the private application tracker to organise applications.

## Data pipeline

The workflow tests the search, reads the previous deployed jobs.json, generates a compatible schema-version-1 feed with up to 30 dated reports, and publishes the static app through GitHub Pages. The repository jobs.json is the original seed archive, not modified by the workflow. Failed archive/profile retrieval or total API failure stops deployment and preserves existing published data. Partial source failures show coverage.

Run python3 -m unittest -v test_job_search.py to test. Run python3 job_search.py --output _site/jobs.json to generate a feed. Run python3 -m http.server 4173 in the repository to preview the app with the seed feed.

## Privacy

The generated matching profile and feed are public; only already-public portfolio information is used. Saved jobs, statuses and notes remain on your device; they do not sync automatically and are not sent to GitHub.
