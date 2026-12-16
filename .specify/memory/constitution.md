<!--
Sync Impact Report
- Version change: (template) → 1.0.0
- Modified principles: placeholders → I. Static-First Simplicity; II. Content as Data;
  III. Performance & Accessibility; IV. Showcase Backend Craft; V. Automated Quality Gates
- Added sections: Technology & Hosting Constraints; Development Workflow & Quality Gates; Governance
- Removed sections: none
- Deferred TODOs: none
-->

# Web Portfolio Constitution

## Core Principles

### I. Static-First Simplicity

The site MUST be delivered as pre-built static files (HTML, CSS, assets) with no server
runtime, database, or serverless functions in production. Plain HTML/CSS is the default;
a static site generator or build step MAY be introduced only when it removes real duplication
(e.g. rendering project data into pages), and the justification MUST be recorded in the plan.
Client-side JavaScript MUST be optional enhancement only — no page may depend on it to render
content or navigate.

**Rationale**: Static output is free to host, has no attack surface to maintain, and keeps the
project small enough for one person to own indefinitely.

### II. Content as Data

Projects, experience, skills, and contact details MUST live in structured data files
(e.g. YAML/JSON/TOML) separate from templates and styles. Adding, editing, or removing a
project MUST be achievable by changing data only, with no template or CSS edits. The data
format MUST be validated by a schema or check that fails the build on missing required fields.

**Rationale**: The portfolio's content changes far more often than its design; separating them
makes updates fast and safe.

### III. Performance & Accessibility

Every page MUST:
- Score ≥ 95 in all Lighthouse categories (Performance, Accessibility, Best Practices, SEO).
- Meet WCAG 2.1 AA: semantic HTML landmarks, logical heading order, sufficient colour contrast,
  visible focus states, meaningful alt text, and full keyboard operability.
- Render correctly and fully without JavaScript.
- Be responsive from 320px wide upward with no horizontal scrolling.
- Respect `prefers-color-scheme` and `prefers-reduced-motion`.

Third-party scripts, trackers, and web fonts that block rendering are prohibited unless
justified in the plan.

**Rationale**: For a developer portfolio, the site itself is a work sample; speed and
accessibility are visible evidence of engineering care.

### IV. Showcase Backend Craft

Each featured project MUST present: the problem, the architecture (a diagram or concise
description of components and data flow), key technical trade-offs, the stack, and at least
one concrete outcome or metric where available. Each project MUST link to its source
repository or explain why the code is private. Content MUST emphasise backend concerns —
APIs, data modelling, reliability, performance, testing, and operations — with Python as the
primary language showcased.

**Rationale**: A backend developer's work is largely invisible; the portfolio must make design
thinking and results legible to reviewers and hiring managers.

### V. Automated Quality Gates

CI MUST run on every push and pull request and MUST block deployment on failure. Required
checks: content data validation, HTML validation, internal and external link checking, and
automated accessibility checks (e.g. axe or pa11y). Deployment to production MUST happen only
from CI on the `main` branch, never by manual upload.

**Rationale**: Automated gates keep a rarely-touched site from silently rotting with broken
links or regressions.

## Technology & Hosting Constraints

- Hosting: free static hosting (GitHub Pages or Netlify); the output MUST work from a plain
  static file server.
- Local tooling: Python 3 is the preferred build and scripting language; Node.js v22 MAY be used
  for quality tooling (e.g. HTML validators, axe/pa11y, Lighthouse CI) where Python
  equivalents are weaker.
- Dependencies MUST be pinned to exact versions, and the full build MUST be reproducible from
  a clean checkout with documented commands.
- No secrets are required to build the site; any deploy credentials live only in CI secrets.

## Development Workflow & Quality Gates

- Work follows the Spec Kit flow: specify → (clarify) → plan → tasks → implement.
- Every change lands via a branch and pull request into `main`; CI checks from Principle V MUST
  pass before merge.
- Plans MUST include a Constitution Check confirming compliance with each principle, and MUST
  record any justified exception under complexity tracking.
- A README MUST document how to add a project, run the site locally, and run all checks.

## Governance

This constitution supersedes other project practices. Amendments are made by editing this file
via a pull request that states the change and its rationale, with a Sync Impact Report.

Versioning follows semantic versioning:
- MAJOR: removal or backward-incompatible redefinition of a principle.
- MINOR: a new principle or section, or materially expanded guidance.
- PATCH: clarifications and wording fixes with no change in meaning.

Compliance is verified at plan time (Constitution Check) and at review time for every pull
request. Unjustified deviations MUST be fixed before merge.

**Version**: 1.0.0 | **Ratified**: 2026-11-08 | **Last Amended**: 2026-11-08
