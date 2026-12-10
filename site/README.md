# Public page

Plain HTML/CSS/JS (D3 from a CDN), no build step. Every chart reads `data/*.json`.

Rebuild the data from the repository's result files:

    python3 scripts/build_data.py

The prophet animation reads `results/band_history.json`, made by:

    nice -n 10 python3 scripts/run_band_history.py

Preview locally:

    cd site && python3 -m http.server 8000

Publish (GitHub Pages serves the `gh-pages` branch, which holds the contents of this folder):

    git subtree push --prefix site origin gh-pages

`build_data.py` finishes by running `scripts/stamp_site.py`, which adds a content hash (`?v=...`) to the page's
script, style and data links so a cached old file is never paired with a new page. The Chinese page is `zh/index.html`;
its chart labels are translated in `zh/i18n.js`, and it reads the same `data/*.json` as the English page.
