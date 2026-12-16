# Data Model: Portfolio Site

All models reject unknown fields. URLs are validated as http(s) URLs, and the email field as an email address.

## Site (`content/site.yaml`)
| Field | Type | Rules |
|-------|------|-------|
| name | str | required, non-empty |
| headline | str | required, ≤ 120 chars |
| intro | str | required, 2–4 sentences (≤ 600 chars) |
| location | str? | optional |
| email | str | required, contains `@` |
| github | URL | required |
| linkedin | URL | required |
| cv | str? | optional path relative to `static/`; when set, the file must exist |
| banner | str? | optional multi-line ASCII art shown as the Home heading; falls back to `name` |
| description | str | required, ≤ 160 chars (meta description default) |

## Project (`content/projects.yaml` → `projects: [...]`)
| Field | Type | Rules |
|-------|------|-------|
| slug | str | required, `^[a-z0-9-]+$`, unique |
| title | str | required |
| summary | str | required, ≤ 160 chars |
| sample | bool | default `false`; shows a "Sample project" badge |
| featured | bool | default `false` |
| status | `complete` \| `in progress` | default `complete`; `in progress` shows a badge on the card and page |
| order | int | required; ascending sort |
| problem | str | required |
| architecture.description | str | required (text equivalent of the diagram) |
| architecture.diagram | str? | optional; defaults to `diagrams/<slug>.svg` if that file exists |
| tradeoffs | list[{decision, rationale}] | ≥ 1 item |
| stack | list[str] | ≥ 1 item |
| outcomes | list[{text, metric?}] | ≥ 1 item |
| learned | list[str] | optional; shown as a "What I learned" section |
| repo | URL? | exactly one of `repo` or `private_note` must be set |
| private_note | str? | see above |

**Derived**: `featured_projects` = featured projects sorted by `order`, first 3. If there are more than 3, the build logs a warning. If none are featured, it falls back to the first 3 by `order`.

## About (`content/about.yaml`)
| Field | Type | Rules |
|-------|------|-------|
| background | list[str] | ≥ 1 paragraph |
| skills | list[{area, items: list[str]}] | `area` ∈ {Languages, Frameworks, Data, Infrastructure, Practices}; each area appears at most once; output follows that fixed order |
| experience | list[{role, org, start, end?, highlights}] | `start`/`end` as `YYYY-MM`; `end` absent means "Present"; `end` ≥ `start`; highlights 1–3; rendered newest first by `start` |

## Relationships
- Site 1 — * Project (rendered on Home and Projects, with one detail page each)
- Site 1 — 1 About
