# Feature Specification: Portfolio Site

**Feature Branch**: `001-portfolio-site`

**Created**: 2026-11-08

**Status**: Draft

**Input**: User description: "Personal portfolio website for Russell Smith, a Python backend developer. Audience: hiring managers, recruiters, and engineers evaluating him. Pages: Home, Projects index, a detail page per project, About, Contact. Seed with 3 clearly-marked placeholder sample projects. Light/dark mode, works without JS, accessible, easy to update by editing data files. Optional downloadable CV link."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Recruiter gets the 30-second picture (Priority: P1)

A recruiter or hiring manager lands on the home page from a CV or LinkedIn link. Within seconds
they see who Russell is ("Russell Smith — Python backend developer — APIs, data pipelines, and
systems that stay up"), a short intro, a handful of featured projects, and a clear way to get in
touch or see more work.

**Why this priority**: Most visitors spend under a minute. If the home page alone communicates
role, strengths, and how to make contact, the site has already done its main job.

**Independent Test**: Publish only the home page with featured projects and contact links;
a first-time viewer can state Russell's role and find his email within 30 seconds.

**Acceptance Scenarios**:

1. **Given** a visitor opens the home page, **When** it loads, **Then** they see the name, headline, a 2–4 sentence intro, and up to 3 featured projects above or near the first scroll.
2. **Given** a visitor is on the home page, **When** they look for next steps, **Then** a primary "View projects" action and a secondary "Get in touch" action are visible.
3. **Given** a visitor on any page, **When** they use the site navigation, **Then** they can reach Home, Projects, About, and Contact in one click.

---

### User Story 2 - Engineer evaluates technical depth (Priority: P2)

An engineer on a hiring panel opens the Projects page, scans project cards by stack, and opens a
project to understand the problem, architecture, trade-offs, and results, then follows the link to
the source code.

**Why this priority**: Technical reviewers decide on depth; detail pages are the strongest evidence
of backend skill, but they matter only after the home page has earned the click.

**Independent Test**: With the Projects index and one detail page published, a reviewer can explain
the project's architecture and one trade-off, and reach its repository.

**Acceptance Scenarios**:

1. **Given** a visitor opens Projects, **When** it loads, **Then** every project appears as a card with title, one-line summary, and stack tags, linking to its detail page.
2. **Given** a visitor opens a project detail page, **When** they read it, **Then** it presents Problem, Architecture (with a simple diagram and text description), Key trade-offs, Stack, Outcomes, and a repository link (or a note explaining why the code is private).
3. **Given** a project is a placeholder sample, **When** it is displayed anywhere, **Then** it is visibly labelled as a sample.

---

### User Story 3 - Visitor learns background and makes contact (Priority: P3)

A visitor wants more context: they read About for background, grouped skills, and an experience
timeline, optionally download a CV, then go to Contact and email Russell or open his GitHub or
LinkedIn profile.

**Why this priority**: Supports the decision after interest is established; valuable but secondary
to first impression and technical proof.

**Independent Test**: With About and Contact published, a visitor can list Russell's skill areas,
his most recent role, and open an email to him.

**Acceptance Scenarios**:

1. **Given** a visitor opens About, **When** it loads, **Then** they see a background paragraph, skills grouped into Languages, Frameworks, Data, Infrastructure, and Practices, and an experience timeline in reverse chronological order.
2. **Given** a CV file is configured, **When** the visitor views About, **Then** a "Download CV" link is shown; **Given** none is configured, **Then** no CV link appears.
3. **Given** a visitor opens Contact, **When** they activate the email link, **Then** their mail client opens addressed to Russell; GitHub and LinkedIn links open the correct profiles.

---

### User Story 4 - Owner updates content (Priority: P2)

Russell replaces a sample project with a real one, or adds a new role to his experience, by editing
content data only, and the change appears on every relevant page after publishing.

**Why this priority**: The site will only stay current if updating it is trivial; this is a
constitution requirement (Content as Data).

**Independent Test**: Add a fourth project entry to the content data and rebuild; it appears on the
Projects index with its own detail page, without touching layout or styling files.

**Acceptance Scenarios**:

1. **Given** a new project entry is added to content data, **When** the site is rebuilt, **Then** a card appears on Projects and a detail page is generated.
2. **Given** a project entry is marked featured, **When** rebuilt, **Then** it appears on the home page (maximum 3 featured, in configured order).
3. **Given** a project entry is missing a required field, **When** the site is built, **Then** the build fails with a message naming the entry and the missing field.

---

### Edge Cases

- A project has no public repository → detail page shows "Source is private" with an explanatory note instead of a broken link.
- A project has no metrics → Outcomes section shows qualitative outcomes; section is never empty.
- More than 3 projects marked featured → only the first 3 by configured order show on Home; build emits a warning.
- Zero projects featured → Home shows the 3 most recent projects instead.
- Visitor has JavaScript disabled → all content and navigation work; theme follows system preference.
- Visitor's system prefers dark mode → site renders in dark theme on first load with no flash of light theme.
- Very narrow screen (320px) or 200% zoom → no horizontal scrolling; diagrams scale or remain readable.
- Visitor requests a page that doesn't exist → a friendly "not found" page with navigation back.
- Long project titles or many stack tags → cards wrap cleanly without overflow.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Site MUST provide Home, Projects, About, and Contact pages, plus one detail page per project and a not-found page.
- **FR-002**: Every page MUST include consistent navigation to Home, Projects, About, and Contact, and a footer with contact links.
- **FR-003**: Home MUST show name, headline, short intro, up to 3 featured projects, a primary "View projects" action, and a secondary "Get in touch" action.
- **FR-004**: Projects index MUST list all projects as cards with title, summary, stack tags, and a sample label where applicable, ordered by configured order.
- **FR-005**: Each project detail page MUST include Problem, Architecture (diagram plus text equivalent), Key trade-offs (at least one), Stack, Outcomes, and either a repository link or a private-source note.
- **FR-006**: About MUST show background, skills grouped by Languages, Frameworks, Data, Infrastructure, Practices, and an experience timeline (role, organisation, dates, 1–3 highlights) newest first.
- **FR-007**: About MUST show a "Download CV" link only when a CV file is configured.
- **FR-008**: Contact MUST provide an email link, GitHub link, and LinkedIn link; there MUST be no form.
- **FR-009**: All content (profile, projects, skills, experience, contact) MUST come from editable content data, separate from layout and styling.
- **FR-010**: Building the site MUST fail with a clear message when required content fields are missing or malformed.
- **FR-011**: Site MUST seed three sample projects, each visibly labelled as a sample: (1) an order-processing API with a relational database and asynchronous task queue; (2) an event-driven data ingestion pipeline with idempotent consumers; (3) a rate-limiting / observability gateway.
- **FR-012**: Site MUST support light and dark themes, defaulting to the visitor's system preference; a manual toggle MAY be offered as an enhancement, and its choice MUST persist across pages.
- **FR-013**: All content and navigation MUST work with JavaScript disabled.
- **FR-014**: Site MUST meet WCAG 2.1 AA, including a skip-to-content link, visible focus styles, and text alternatives for diagrams.
- **FR-015**: Each page MUST have a unique title and description, and share-preview metadata (title, description, image).
- **FR-016**: Site MUST honour reduced-motion preferences by disabling non-essential animation.

### Key Entities

- **Profile**: The site owner — name, headline, intro, location (optional), email, GitHub URL, LinkedIn URL, optional CV file.
- **Project**: Slug, title, summary, sample flag, featured flag, order, problem, architecture (diagram + text description), trade-offs (list of decision/rationale pairs), stack (list of tags), outcomes (list, metric optional), repository URL or private note.
- **Skill group**: Area name (Languages, Frameworks, Data, Infrastructure, Practices) and list of skills.
- **Experience entry**: Role, organisation, start date, end date or "present", highlights (1–3).

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A first-time visitor can identify Russell's role and find a way to contact him within 30 seconds of landing on Home.
- **SC-002**: Any project detail page is reachable from Home in at most 2 clicks.
- **SC-003**: Pages are visually complete in under 1.5 seconds on a typical mobile connection, and each page weighs under 200 KB excluding the optional CV.
- **SC-004**: Every page scores at least 95 in all four Lighthouse categories.
- **SC-005**: Automated accessibility checks report zero violations on every page.
- **SC-006**: The owner can add or replace a project, end-to-end, in under 10 minutes by editing content data only.
- **SC-007**: Zero broken internal links on the published site.

## Assumptions

- Contact details (email, GitHub, LinkedIn) are placeholders until Russell supplies real ones; the sample email uses a reserved example domain.
- Sample projects are illustrative and exist to show the content structure; Russell will replace them.
- Experience timeline and skills are seeded with plausible placeholder entries, clearly replaceable.
- No blog, search, analytics, or comments in v1.
- English only; single author.
- The site is hosted at a root domain or project path; links must work in either case.
- No CV file is configured initially, so the CV link is hidden until one is added.
