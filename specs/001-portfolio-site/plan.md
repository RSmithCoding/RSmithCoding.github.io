# Implementation Plan: Portfolio Site

**Branch**: `001-portfolio-site` | **Date**: 2026-11-08 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `/specs/001-portfolio-site/spec.md`

## Summary

A static portfolio for Russell Smith (Python backend developer) with Home, Projects, a detail
page per project, About, Contact and a 404 page. All content lives in YAML under `content/`,
is validated by Pydantic models, and is rendered by a small Python build script through Jinja2
templates into `dist/`. Styling is hand-written CSS with custom properties for light and dark
themes. Architecture diagrams are inline SVGs stored per project. One small, optional script
adds a theme toggle. CI on GitHub Actions runs pytest, HTML validation, link checking, pa11y and
Lighthouse CI, then deploys `dist/` to GitHub Pages from `main`.

## Technical Context

**Language/Version**: Python 3.10+ (local 3.10.8; CI uses 3.12). Node.js 22 for quality tools only.

**Primary Dependencies**: Jinja2, PyYAML, Pydantic v2. Dev: pytest. Node dev: html-validate,
linkinator, pa11y-ci, @lhci/cli. All pinned to exact versions.

**Storage**: Files only. YAML under `content/`, SVG diagrams under `content/diagrams/`.

**Testing**: pytest (content validation, build output, base-path handling); Node tools for
HTML, links, accessibility and Lighthouse checks against the built `dist/`.

**Target Platform**: Static hosting (GitHub Pages); evergreen browsers. Must work without JS.

**Project Type**: Static site generator (CLI build script) plus its content and templates.

**Performance Goals**: Under 200 KB per page; visually complete under 1.5 s on mobile; Lighthouse ≥ 95.

**Constraints**: No runtime backend, no web fonts (system font stack), no third-party scripts;
configurable base path (`/` or `/web-portfolio/`); no flash of the wrong theme.

**Scale/Scope**: About 8 pages, 3 seeded projects, a single author.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Check | Status |
|-----------|-------|--------|
| I. Static-First Simplicity | Output is static files. The build step is justified because it renders N project pages and shared layout from data, which would otherwise mean duplicated HTML. JS is limited to an optional theme toggle; the site works fully without it. | ✅ Pass |
| II. Content as Data | All content lives in `content/*.yaml`. Pydantic schemas fail the build on missing or invalid fields. Adding a project is a YAML entry plus an optional SVG. | ✅ Pass |
| III. Performance & Accessibility | Semantic templates, skip link, focus styles, system fonts, no blocking third parties, `prefers-color-scheme` and `prefers-reduced-motion` support, responsive down to 320px. Lighthouse CI asserts ≥ 0.95. | ✅ Pass |
| IV. Showcase Backend Craft | Project schema requires problem, architecture (SVG plus text), trade-offs, stack, outcomes and repo-or-private-note. | ✅ Pass |
| V. Automated Quality Gates | The GitHub Actions `check` job (pytest, html-validate, linkinator, pa11y-ci, lhci) gates the `deploy` job. Deploys come only from `main`. | ✅ Pass |
| Tech constraints | Python-first build, Node only for QA tooling, exact pins (`requirements*.txt`, `package-lock.json`), no secrets needed to build. | ✅ Pass |

**Post-design re-check (after Phase 1)**: ✅ All gates still pass. No violations.

## Project Structure

### Documentation (this feature)

```text
specs/001-portfolio-site/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   ├── build-cli.md
│   └── site-routes.md
└── tasks.md             # created by /speckit-tasks
```

### Source Code (repository root)

```text
portfolio/                # build package
├── __init__.py
├── __main__.py           # CLI: python -m portfolio build|serve
├── models.py             # Pydantic content models
├── content.py            # YAML loading + validation + derived data
└── build.py              # Jinja2 rendering, asset copy, URL helper

content/
├── site.yaml             # profile, contact, nav, SEO defaults
├── projects.yaml         # list of projects
├── about.yaml            # background, skills, experience
└── diagrams/<slug>.svg   # architecture diagrams

templates/
├── base.html
├── partials/ (header.html, footer.html, project_card.html, meta.html)
├── index.html  projects.html  project.html  about.html  contact.html  404.html

static/
├── css/site.css
├── js/theme.js
├── favicon.svg
└── og-image.png

tests/
├── conftest.py
├── test_models.py
├── test_content.py
└── test_build.py

.github/workflows/ci.yml
package.json  package-lock.json  .htmlvalidate.json  .pa11yci.json  lighthouserc.json
requirements.txt  requirements-dev.txt  pyproject.toml  README.md  .gitignore
```

**Structure Decision**: Single project. The build lives in the `portfolio/` package, and
content, templates and static assets sit in top-level folders, so editing content never means
touching code. Output goes to `dist/` and is git-ignored.

## Complexity Tracking

No violations to justify.
