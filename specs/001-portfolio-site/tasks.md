# Tasks: Portfolio Site

**Input**: Design documents from `/specs/001-portfolio-site/`
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/, quickstart.md

**Tests**: Included. The plan specifies pytest, and constitution Principle V requires automated gates.

**Organization**: Tasks are grouped by user story so each story can be built and tested on its own.

## Phase 1: Setup

- [X] T001 Create directories `portfolio/`, `content/diagrams/`, `templates/partials/`, `static/css/`, `static/js/`, `tests/`, `.github/workflows/` per plan.md
- [X] T002 [P] Create pinned `requirements.txt` (Jinja2, PyYAML, pydantic) and `requirements-dev.txt` (`-r requirements.txt`, pytest)
- [X] T003 [P] Create `pyproject.toml` with project metadata and pytest config (`testpaths = ["tests"]`)
- [X] T004 [P] Create `.gitignore` (`.venv/`, `dist/`, `node_modules/`, `__pycache__/`, `.lighthouseci/`)
- [X] T005 [P] Create `package.json` with pinned devDependencies html-validate, linkinator, pa11y-ci, @lhci/cli, plus scripts `check:html`, `check:links`, `check:a11y`, `check:lh`, `check`

## Phase 2: Foundational (blocks all stories)

- [X] T006 Implement Pydantic models in `portfolio/models.py`: `Site` (headline "≤ 120 chars", intro "≤ 600 chars", description "≤ 160 chars", email "contains @", github/linkedin http(s) URLs, optional cv), `Project` (slug `^[a-z0-9-]+$`, summary "≤ 160 chars", sample/featured default false, order int, problem, architecture {description, diagram?}, tradeoffs ≥ 1 {decision, rationale}, stack ≥ 1, outcomes ≥ 1 {text, metric?}, "exactly one of repo or private_note"), `About` (background ≥ 1; skills area ∈ {Languages, Frameworks, Data, Infrastructure, Practices}, each area at most once; experience start/end `YYYY-MM`, end ≥ start, highlights 1–3); all `extra="forbid"`
- [X] T007 Implement `portfolio/content.py`: load the three YAML files, validate, raise `ContentError` listing `content/<file>: <entry>: <field>: <message>`; enforce unique slugs, existing cv file, diagram resolution to `content/diagrams/<slug>.svg`; derive `featured_projects` (first 3 featured by order, warn if > 3, fall back to first 3 by order); sort experience newest first and skills in fixed area order
- [X] T008 Implement `portfolio/build.py`: Jinja2 env (autoescape), `url()` helper honouring the normalised base URL, `abs_url()` using site-url, render page → `path/index.html`, copy `static/` → `dist/`, write `.nojekyll`; wipe `--out` first
- [X] T009 Implement CLI in `portfolio/__main__.py` per contracts/build-cli.md (`build`, `serve`; exit codes 0/1/2; BASE_URL/SITE_URL env)
- [X] T010 [P] Create `templates/base.html` with skip link, header/nav (`aria-current`), `<main id="main">`, footer, head meta per contracts/site-routes.md, and an inline pre-paint theme script; plus `templates/partials/header.html`, `footer.html`, `meta.html`
- [X] T011 [P] Create `static/css/site.css`: tokens on `:root`, dark tokens via `prefers-color-scheme` (guarded by `:not([data-theme="light"])`) and `[data-theme="dark"]`, system font stack, layout from 320px, focus-visible styles, reduced-motion, cards, badges, timeline, diagram styles
- [X] T012 [P] Create `static/js/theme.js` (toggle button revealed only with JS; persists choice in localStorage behind try/catch), plus `static/favicon.svg`
- [X] T013 [P] Create `content/site.yaml` with Russell Smith's profile and placeholder contact details (`russell@example.com`, placeholder GitHub/LinkedIn URLs)
- [X] T014 [P] Write `tests/conftest.py` fixtures (temp content dir copied from `content/`, built `dist/` fixture)
- [X] T015 [P] Write `tests/test_models.py`: valid entries pass; a missing required field, an unknown field, both/neither repo+private_note, a bad slug, a bad date order, and duplicate skill areas all fail

**Checkpoint**: `python -m portfolio build` renders a base page from valid content.

## Phase 3: User Story 1 – Recruiter gets the 30-second picture (P1) 🎯 MVP

**Goal**: Home page with name, headline, intro, featured projects, CTAs; working nav.
**Independent Test**: build, open `/`, and see name, headline and up to 3 project cards, with "View projects" and "Get in touch" visible.

- [X] T016 [P] [US1] Create `templates/partials/project_card.html` (title, summary, stack tags, "Sample project" badge, link to detail)
- [X] T017 [US1] Create `templates/index.html` (hero, CTAs, featured projects grid) and render it from `portfolio/build.py`
- [X] T018 [P] [US1] Create `content/projects.yaml` with 3 sample projects (`order-api`, `ingest-pipeline`, `edge-gateway`), all `sample: true, featured: true`, with full problem/architecture/tradeoffs/stack/outcomes
- [X] T019 [P] [US1] Create `templates/contact.html` (minimal; nav target for "Get in touch") and render it
- [X] T020 [P] [US1] Create `templates/404.html` and render it to `dist/404.html`
- [X] T021 [US1] Add `tests/test_build.py::test_home` checking name, headline, 3 cards, CTA hrefs, `aria-current` on Home

## Phase 4: User Story 2 – Engineer evaluates technical depth (P2)

**Goal**: Projects index and detail pages with diagrams.
**Independent Test**: `/projects/` lists 3 cards; each `/projects/<slug>/` shows all six sections and a repo link or private note.

- [X] T022 [P] [US2] Create SVG diagrams `content/diagrams/order-api.svg`, `ingest-pipeline.svg`, `edge-gateway.svg` (`role="img"`, `<title>`, `<desc>`, colours via `currentColor`/CSS vars)
- [X] T023 [US2] Create `templates/projects.html` and `templates/project.html` (Problem, Architecture with inline SVG + text, Trade-offs, Stack, Outcomes, repo/private note, sample notice)
- [X] T024 [US2] Render `/projects/` and one detail page per project in `portfolio/build.py`, inlining the diagram SVG
- [X] T025 [US2] Add tests in `tests/test_build.py`: a detail page per slug, all section headings present, a diagram has `role="img"`, the private note shows when there is no repo

## Phase 5: User Story 4 – Owner updates content (P2)

**Goal**: Content-only updates; clear errors on bad data.
**Independent Test**: add a 4th project to YAML and rebuild; card and page appear.

- [X] T026 [US4] Add `tests/test_content.py`: adding a project generates its page; > 3 featured caps at 3 with a warning; 0 featured falls back; a missing `problem` exits 1 with a message naming the slug and field
- [X] T027 [US4] Add a `tests/test_build.py::test_base_url` check that every internal `href`/`src` starts with `/web-portfolio/` when built with that base
- [X] T028 [P] [US4] Write `README.md`: setup, build, serve, how to add/replace a project, add a CV, run checks, deploy

## Phase 6: User Story 3 – Background and contact (P3)

**Goal**: About and full Contact pages.
**Independent Test**: `/about/` shows grouped skills and a newest-first timeline; `/contact/` has mailto, GitHub and LinkedIn links.

- [X] T029 [P] [US3] Create `content/about.yaml` with background, skills in 5 areas, and 3 placeholder experience entries
- [X] T030 [US3] Create `templates/about.html` (background, skills groups, `<ol>` timeline with `<time>`, CV link only if `site.cv`) and render it
- [X] T031 [US3] Complete `templates/contact.html` (mailto, GitHub, LinkedIn, location)
- [X] T032 [US3] Add tests: About ordering, CV link absent by default and present when configured, contact links

## Phase 7: Polish & Quality Gates

- [X] T033 [P] Create `.htmlvalidate.json`, `.pa11yci.json` (all routes, WCAG2AA, axe runner), `lighthouserc.json` (all categories ≥ 0.95, staticDistDir `dist`)
- [X] T034 [P] Create `static/og-image.png` (1200×630, small file size)
- [X] T035 Create `.github/workflows/ci.yml`: `check` job (Python 3.12, pip install, pytest, build with base `/${{ github.event.repository.name }}/`, Node 22, `npm ci`, html/links/a11y/lighthouse); `deploy` job (needs check, main only, upload-pages-artifact + deploy-pages)
- [X] T036 Run quickstart.md scenarios 1–7 locally and fix issues; run `npm run check` if Node tooling is installed

## Dependencies

- Setup → Foundational → US1 (MVP) → US2 → US4 → US3 → Polish
- US2 depends on the project card from US1. US3 and US4 depend only on Foundational, though US4's tests use US2 pages.

## Parallel Opportunities

- Phase 1: T002–T005 together.
- Phase 2: T010–T015 in parallel once T006–T009 exist.
- US1: T016, T018, T019, T020 together. US2: T022 alongside T023.
- Polish: T033 and T034 together.

## Implementation Strategy

MVP = Phases 1–3 (a deployable home page). Then add US2 (strongest technical evidence), US4
(maintainability), US3, and finally the CI gates. Each phase ends with a passing `pytest` and a build.
