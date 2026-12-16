# Russell Smith — Portfolio

A fast, accessible static portfolio, built by a small, tested Python static site generator.
Content lives in YAML. Templates and styles never need touching to update it.

- **Stack**: Python 3.10+ · Jinja2 · PyYAML · Pydantic · hand-written CSS · ~100 lines of optional JS
- **Quality gates**: pytest, html-validate, linkinator, pa11y-ci (WCAG 2.1 AA), Lighthouse CI (≥ 95)
- **Hosting**: GitHub Pages, deployed by GitHub Actions on push to `main`
- **Design docs**: [`specs/001-portfolio-site/`](specs/001-portfolio-site/) (spec, plan, data model, tasks)

## Quick start

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt

python -m portfolio build        # → dist/
python -m portfolio serve        # → http://localhost:8000
pytest                           # unit + build tests
```

Optional, for the full quality gates (needs Node 22):

```bash
npm ci
python -m portfolio build && npm run check
```

> **macOS 12 (Monterey) or older:** the Chrome that Puppeteer downloads needs a newer macOS.
> Point the tools at your installed Chrome instead:
> ```bash
> export CHROME_PATH="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
> export PUPPETEER_EXECUTABLE_PATH="$CHROME_PATH"
> ```

## Updating content

All content is in `content/`:

| File | What it holds |
|------|---------------|
| `site.yaml` | Name, headline, intro, email, GitHub, LinkedIn, optional CV |
| `projects.yaml` | Projects (cards, detail pages, featured on Home) |
| `about.yaml` | Background, skills (5 fixed areas), experience timeline |
| `diagrams/<slug>.svg` | Architecture diagram for each project |

### Add or replace a project

1. Add an entry to `content/projects.yaml` (copy an existing one). Required: `slug`, `title`,
   `summary` (≤ 160 chars), `order`, `problem`, `architecture.description`, at least one
   `tradeoffs`, `stack` and `outcomes` item, and **exactly one** of `repo` or `private_note`.
2. Remove `sample: true` for real projects. Set `featured: true` to show it on Home (max 3, by `order`).
3. Optionally add `content/diagrams/<slug>.svg`. Use the classes `node`, `node-accent`, `edge`,
   `label` and `sublabel` so it follows the light/dark theme, and include `<title>`/`<desc>`.
4. Run `python -m portfolio build`. Invalid content fails with a message like
   `content/projects.yaml: projects[my-slug]: problem: Field required`.

### Change the ASCII banner

The big name on Home comes from `banner:` in `content/site.yaml`. To regenerate it:

```bash
pip install pyfiglet
python -c "import pyfiglet; [print(pyfiglet.figlet_format(w, font='ansi_shadow')) for w in ['RUSSELL', 'SMITH']]"
```

Paste the output under `banner: |`, indented by two spaces. Keep each line within about 60 characters
so it scales down to phone width. Delete `banner:` to show your name as plain text.

### Change the colours

All colours are CSS variables at the top of `static/css/site.css`: light theme in `:root`, and dark
theme in the two dark blocks, which must stay identical (a test checks this). After changing them,
run `pytest tests/test_contrast.py` to confirm every pair still meets WCAG AA.

### The boot sequence

The first page someone opens in a browser session shows a power-on screen. A key press or click
starts a short fake boot with sound, synthesised in the browser with no sound files: a CRT thunk,
typing clicks, a BIOS beep, and "guest" typed at the login prompt. Browsers only allow sound after
the visitor interacts, which is why it waits for that first key or click.

It lives in `templates/partials/boot.html` (the lines) and `static/js/boot.js` (timing and sound).
It lists your projects automatically, so it stays in sync with `projects.yaml`. It is skipped:
- on later pages in the same session;
- when the visitor prefers reduced motion;
- when JS is off;
- with Esc on the power-on screen, or any key, click, tap or scroll during the boot.

To watch it again, add `?boot` to any URL, e.g. `http://localhost:8000/?boot`.
To remove it, delete the `{% include "partials/boot.html" %}` line in `templates/base.html`.

### Update the link preview image

`static/og-image.png` is what LinkedIn, Slack and others show when your link is shared. It's a
screenshot of the Home page, so regenerate it after changing the headline or intro:

```bash
python -m portfolio build && npm run og-image
```

### Add a CV

Put the PDF in `static/` (e.g. `static/russell-smith-cv.pdf`) and set `cv: russell-smith-cv.pdf`
in `content/site.yaml`. A "Download CV" link then appears on About.

## Build options

```
python -m portfolio build [--content content] [--out dist] [--base-url /] [--site-url https://…]
python -m portfolio serve [--out dist] [--port 8000] [--base-url /]
```

`--base-url` prefixes every internal link, e.g. `/web-portfolio/` for a GitHub Pages project
site. CI sets this automatically.

## Deploying

1. Push this repo to GitHub.
2. In **Settings → Pages**, set **Source** to **GitHub Actions**.
3. Push to `main`. The `check` job must pass before `deploy` runs.

## Project layout

```
portfolio/   build package (models.py, content.py, build.py, __main__.py)
content/     YAML content + SVG diagrams
templates/   Jinja2 templates
static/      CSS, JS, favicon, OG image (copied to dist/ as-is)
tests/       pytest suite
```
