# Research: Portfolio Site

No NEEDS CLARIFICATION items remained in Technical Context. Each decision below records why it was chosen.

## 1. Build approach
- **Decision**: A custom Python script of about 200 lines (Jinja2 + PyYAML + Pydantic).
- **Rationale**: Python is the owner's showcase language, and a small, typed, tested generator is itself a portfolio artefact. It needs no framework upgrades.
- **Alternatives**: Plain HTML (duplicated layout, breaks Content-as-Data); Pelican/MkDocs (blog-oriented, more config than code); Astro/Hugo (non-Python, heavier toolchain).

## 2. Content validation
- **Decision**: Pydantic v2 models with `extra="forbid"`. Validation errors are re-raised as `ContentError` with the file, entry slug and field path.
- **Rationale**: Meets FR-010. A typo in a field name fails loudly instead of being silently dropped.
- **Alternatives**: JSON Schema (more verbose, weaker error messages); no validation (violates the constitution).

## 3. Theming without flash
- **Decision**: CSS custom properties. Dark values apply under `@media (prefers-color-scheme: dark)` unless `html[data-theme="light"]` is set, and `html[data-theme="dark"]` forces dark. A 3-line inline script in `<head>` applies the saved choice before first paint. `theme.js` (deferred) adds the toggle button, which is hidden when JS is off.
- **Rationale**: With no JS the system preference is respected (FR-012/013), and there is no flash for returning visitors.
- **Alternatives**: Toggle only via a CSS checkbox hack (does not persist); server-side detection (impossible on a static host).

## 4. Base path
- **Decision**: `--base-url` CLI flag (default `/`). Templates build every internal URL with a `url()` helper, and canonical/OG URLs use `--site-url`. Pages are emitted as `path/index.html` for clean URLs.
- **Rationale**: A GitHub Pages project site serves from `/web-portfolio/`, while a custom domain serves from `/`. Absolute-with-base links also keep `404.html` working at any depth.
- **Alternatives**: Relative links (break in 404.html, which GitHub Pages serves at arbitrary paths).

## 5. Diagrams
- **Decision**: Hand-authored inline SVG per project in `content/diagrams/<slug>.svg`. Colours use `currentColor` and CSS variables, the SVG gets `role="img"` plus `<title>`/`<desc>`, and the text description renders below it.
- **Rationale**: Theme-aware, crisp, adds no extra request, and accessible (FR-014).
- **Alternatives**: Mermaid (needs JS at runtime); PNG (not theme-aware, heavier).

## 6. Quality tooling
- **Decision**: `html-validate` (pure Node, no Java needed, unlike vnu), `linkinator` (checks internal and external links, with retries and skip patterns for rate-limited hosts such as linkedin.com), `pa11y-ci` (axe runner), `@lhci/cli` (assert every category ≥ 0.95).
- **Rationale**: All install with `npm ci` and run against `dist/` through a local static server.
- **Alternatives**: lychee (Rust binary, an extra install step in CI); vnu.jar (needs a JRE).

## 7. Deployment
- **Decision**: GitHub Actions with jobs `check` → `deploy` (`actions/upload-pages-artifact` + `actions/deploy-pages`), where deploy runs only on push to `main`.
- **Rationale**: Native GitHub Pages flow, no secrets, and deploy is gated by checks (Principle V).
- **Alternatives**: Netlify (equally valid; can be swapped in later with no code changes).

## 8. Fonts and assets
- **Decision**: System font stack; one SVG favicon; one small OG image.
- **Rationale**: No web-font cost, which supports Lighthouse ≥ 95 and the < 200 KB page budget.

## 9. Visual design (revised 2026-11-08)
- **Decision**: A retro terminal theme. Dark is a CRT look (phosphor green #5cff7f and amber #ffb43d on near-black); light is a line-printer look (dark ink on cream). Everything is set in the system monospace stack. Decorative shell syntax (`$`, `##`, `./`, `[ ]`) is added through CSS pseudo-content with empty alt text (`content: "x" / ""`), so screen readers skip it. Home shows an optional ASCII-art banner (`site.banner`). Experience renders as a `git log --graph`, and the footer is a tmux-style status bar.
- **Rationale**: The owner asked for a distinctive, console-themed look instead of the generic first version. It fits a backend developer, needs no web fonts or images, and keeps Lighthouse at 100.
- **Accessibility notes**: The banner is `aria-hidden`, and the real name sits in a visually hidden span inside `<h1>`. pa11y skips `.ascii` and the diagram SVGs because axe can't measure glowing or SVG text; their colours are covered by `tests/test_contrast.py`.

## 10. Boot sequence (added 2026-11-08)
- **Decision**: A fake boot log plays on the first page of a browser session. The lines come from a `<template>` rendered from content, which includes one `[ OK ] Started <slug>.service` line per project. A tiny inline head script sets `html.boot-pending` before first paint, so the page never flashes underneath. A CSS failsafe removes that cover after 3 s if JS fails. Any input skips the log, and it exits with a CRT "power-off" squash.
- **Accessibility**: The overlay is `aria-hidden` and never shown with `prefers-reduced-motion`, and focus is never trapped: Tab both skips it and reaches the skip link. The exit animates only `transform`, never opacity, so text never passes through low contrast. An opacity fade dropped Lighthouse accessibility to 95. pa11y hides `.boot-screen`, since it would otherwise cover the page during the test.
- **Alternatives**: Pure CSS animation (can't play once per session, and would replay on every navigation); Home only (deep links to a project would miss it).

## 11. Boot sound and asset caching (added 2026-12-16)
- **Decision**: The boot waits on a "power on" screen, and the key press or click that dismisses it also unlocks Web Audio. Sounds are synthesised (oscillators and filtered noise), so there are no audio files. BIOS lines type out with key clicks, `[ OK ]` lines print whole with one click each, and the login is typed at human speed. Esc skips straight to the site.
- **Rationale**: Browser autoplay policies block audio until a user gesture, so a sound on page load alone is impossible. The owner previewed both options and chose the gate.
- **Caching**: CSS and JS are linked with a content hash (`asset()` in `portfolio/build.py`, e.g. `boot.js?v=5dae7b7b`), so returning visitors never run a stale cached script after a deploy.
