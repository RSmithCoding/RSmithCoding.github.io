# Quickstart: Portfolio Site

## Prerequisites
Python 3.10+ and Node.js 22.

## Setup
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
npm ci
```

## Validation scenarios

| # | Scenario | Command | Expected |
|---|----------|---------|----------|
| 1 | Build succeeds | `python -m portfolio build` | exit 0; `dist/` has the routes in [site-routes](contracts/site-routes.md) |
| 2 | Unit tests | `pytest` | all pass |
| 3 | Preview | `python -m portfolio serve` → http://localhost:8000 | Home shows name, headline, 3 sample-badged projects |
| 4 | Bad content fails | remove `problem:` from a project, then build | exit 1, message names the project and `problem` |
| 5 | Add project | append an entry to `content/projects.yaml`, then build | new card on `/projects/` and a new detail page |
| 6 | Base path | `python -m portfolio build --base-url /web-portfolio/` | every internal href starts with `/web-portfolio/` |
| 7 | No-JS | disable JS in the browser | all pages and nav work; theme follows the OS |
| 8 | Quality gates | `npm run check` | html-validate, linkinator, pa11y-ci and lhci all pass |
