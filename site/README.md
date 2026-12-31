# Experiment explorer

The site is static HTML, CSS, JavaScript and JSON. Build with Python 3.12 from the repository root. Use a new empty directory for every build.

```sh
out=$(mktemp -d)
python3 site/build.py "$out"
python3 -m http.server --bind 127.0.0.1 --directory "$out" 4321
```

Open the server root to see the latest experiment. The experiment menu links to each permanent subdirectory. All assets use relative paths to support the GitHub Pages project URL. Language defaults to the browser preference and can be switched or set with `?lang=zh` or `?lang=en`.

## Add a page

1. Create `experiments/<slug>/web/page.json` with a unique, increasing number and a title, for example `{"number":2,"title":"Example"}`. Use a lowercase URL slug with digits or hyphens.
2. Put the experiment's body fragment in `web/static/index.html`, its CSS in `web/static/style.css` and its JS module in `web/static/app.js`. The build wraps the fragment with the shared layout. Set the status text and provide a sibling experiment report in `experiments/<slug>/report.md`. The shared layout provides `tr(chinese, english)` and bilingual spans.
3. Optionally supply `web/export.py OUTPUT_DIR` to generate public data into the page directory. Only the static directory and generated outputs are published. Review all contents before deploying.
4. Build and test locally. The 2048 exporter verifies the archived hashes and simulates every recorded action in the six full runs. The client loads one game at a time. A deep link such as `2048/?trial=33&seed=58&step=1855` opens the position after 1,855 completed moves.

## Publish

Push the reviewed source to `main`. From a clean checkout at that exact commit run `bash site/publish.sh`. The script builds from Git's tracked snapshot and pushes the generated files to the dedicated `gh-pages` branch without switching branches. It checks for an identical build before publishing. Do not edit the generated branch manually.

In repository Settings → Pages use **Deploy from a branch**, **gh-pages**, **/ (root)**. Publishing is explicit. A push to main alone does not rebuild the site.

DM Sans is bundled unmodified from [Google Fonts](https://github.com/google/fonts/tree/main/ofl/dmsans) under the [SIL Open Font License](static/OFL.txt).
