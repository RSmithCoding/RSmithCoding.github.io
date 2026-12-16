# Contract: Site Routes (output of `dist/`)

Paths are relative to `--base-url`.

| Route | File | Content |
|-------|------|---------|
| `/` | `index.html` | Hero (name, headline, intro), CTAs, featured projects |
| `/projects/` | `projects/index.html` | All project cards |
| `/projects/<slug>/` | `projects/<slug>/index.html` | Project detail |
| `/about/` | `about/index.html` | Background, skills, experience, optional CV link |
| `/contact/` | `contact/index.html` | Email, GitHub, LinkedIn |
| (any unknown) | `404.html` | Not-found page with nav |
| `/css/site.css`, `/js/theme.js`, `/favicon.svg`, `/og-image.png` | static | Assets |
| `/.nojekyll` | static | Disables Jekyll on GitHub Pages |

Every HTML page MUST contain: `<html lang="en">`, a unique `<title>`, a meta description, OG
title/description/image tags, a skip link to `#main`, `<header>` with `<nav aria-label="Primary">`,
`<main id="main">`, `<footer>`, and `aria-current="page"` on the active nav item.
