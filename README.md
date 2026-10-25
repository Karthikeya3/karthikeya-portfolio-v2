# Karthikeya Gadadhasu — portfolio

A static portfolio built with Python 3, HTML, CSS and JavaScript. Python uses
only its standard library. There are no application dependencies, database,
server functions or required environment variables.

## Edit

- `build.py`: content and shared HTML templates.
- `assets/css/style.css`: layout, typography, responsive styles and print styles.
- `assets/css/fonts/`: local Archivo, Inter and Instrument Serif font files.
- `assets/js/main.js`: theme controls, résumé printing and scroll controls.
- `assets/img/`: portfolio images.

The HTML files in the project root are existing offline copies. Make page edits
in `build.py` so a later build preserves them. The new publishing build writes
only to `dist/` and does not overwrite those offline copies.

## Build and check

```sh
python3 scripts/build_site.py
```

This generates and validates eight pages in `dist/`: Story, Work, Contact,
Résumé and the Oramas, Hilo Design, Smile Guard and Nilah Collective case studies.
The check fails on missing or unexpected pages, broken local links, missing
image candidates, invalid fragment targets and duplicate HTML IDs.

Run the checker separately after a build:

```sh
python3 scripts/check_site.py
```

## Preview

```sh
python3 -m http.server 8765 --bind 127.0.0.1 --directory dist
```

Open <http://127.0.0.1:8765/>. Stop the preview with Control-C. After source
edits, rebuild and refresh the browser.

The generated pages include a content version on CSS and JavaScript URLs so
design updates load after rebuilding instead of using an older cached asset.

## Publish through GitHub and Vercel

1. Push this project to the owner's GitHub repository.
2. Import that repository into Vercel and grant its GitHub integration access.
3. Use Framework Preset **Other**. The tracked `vercel.json` sets the build
   command to `python3 scripts/build_site.py` and output directory to `dist`.
   No dependency installation or environment variables are needed.
4. Use the `main` branch for production and feature branches for preview work.
5. Check the preview before merging a change, then check the production URL.

Only `dist/` is published. Source scripts, documentation, superseded case-study
files and unused fonts are excluded from the public output. The superseded
files remain available locally and are ignored by Git.

## Working with two developers

Assign a primary owner to each area to reduce conflicts:

- Page structure and content: `build.py` and generated page review.
- Visuals and behaviour: `assets/css/`, `assets/js/` and images.

Use one branch per change, describe the intended result in a pull request, and
have the other developer review it. Build/check before review. The designer/PM
accepts the working preview against the approved designs and test checklist.

## Add a page

Add its content/template in `build.py`, register its generated path in
`scripts/build_site.py`, and update `EXPECTED_PAGES` in `scripts/check_site.py`.
Rebuild, review its links and include it in the same change.
