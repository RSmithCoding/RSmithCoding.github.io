"""Load, validate and derive site content from YAML files."""

from __future__ import annotations

import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Optional, Type, TypeVar

import yaml
from pydantic import BaseModel, ValidationError

from .models import SKILL_AREAS, About, Project, ProjectsFile, Site

M = TypeVar("M", bound=BaseModel)
MAX_FEATURED = 3


class ContentError(Exception):
    """Raised when content files are missing or invalid. One message per problem."""

    def __init__(self, problems: list[str]):
        self.problems = problems
        super().__init__("\n".join(problems))


@dataclass
class Content:
    site: Site
    projects: list[Project]
    about: About
    featured: list[Project]
    diagrams: dict[str, str] = field(default_factory=dict)  # slug -> SVG markup
    warnings: list[str] = field(default_factory=list)


def _entry_label(data: Any, loc: tuple) -> str:
    """Turn a pydantic error location into 'entry: field' using slugs where possible."""
    parts = list(loc)
    label = ""
    if len(parts) >= 2 and parts[0] in ("projects", "experience", "skills") and isinstance(parts[1], int):
        idx = parts[1]
        try:
            item = data[parts[0]][idx]
            name = item.get("slug") or item.get("role") or item.get("area") or f"#{idx + 1}"
        except Exception:
            name = f"#{idx + 1}"
        label = f"{parts[0]}[{name}]: "
        parts = parts[2:]
    fld = ".".join(str(p) for p in parts) or "(entry)"
    return f"{label}{fld}"


def _load(path: Path, model: Type[M], problems: list[str]) -> Optional[M]:
    rel = f"content/{path.name}"
    if not path.exists():
        problems.append(f"{rel}: file not found")
        return None
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    except yaml.YAMLError as exc:
        problems.append(f"{rel}: invalid YAML: {exc}")
        return None
    try:
        return model.model_validate(data)
    except ValidationError as exc:
        for err in exc.errors():
            problems.append(f"{rel}: {_entry_label(data, err['loc'])}: {err['msg']}")
        return None


def load_content(content_dir: Path, static_dir: Optional[Path] = None) -> Content:
    content_dir = Path(content_dir)
    static_dir = Path(static_dir) if static_dir else content_dir.parent / "static"
    problems: list[str] = []
    warnings: list[str] = []

    site = _load(content_dir / "site.yaml", Site, problems)
    projects_file = _load(content_dir / "projects.yaml", ProjectsFile, problems)
    about = _load(content_dir / "about.yaml", About, problems)

    diagrams: dict[str, str] = {}
    projects: list[Project] = []
    if projects_file:
        projects = sorted(projects_file.projects, key=lambda p: p.order)
        seen: set[str] = set()
        for p in projects:
            if p.slug in seen:
                problems.append(f"content/projects.yaml: projects[{p.slug}]: slug: duplicate slug")
            seen.add(p.slug)
            rel = p.architecture.diagram or f"diagrams/{p.slug}.svg"
            svg_path = content_dir / rel
            if svg_path.exists():
                diagrams[p.slug] = svg_path.read_text(encoding="utf-8")
            elif p.architecture.diagram:
                problems.append(
                    f"content/projects.yaml: projects[{p.slug}]: architecture.diagram: file not found: {rel}"
                )
            else:
                warnings.append(f"project '{p.slug}' has no diagram (looked for content/{rel})")

    if site and site.cv and not (static_dir / site.cv).exists():
        problems.append(f"content/site.yaml: cv: file not found: static/{site.cv}")

    if problems:
        raise ContentError(problems)

    assert site and about  # for type checkers; problems would have been raised

    featured = [p for p in projects if p.featured]
    if len(featured) > MAX_FEATURED:
        warnings.append(
            f"{len(featured)} projects are featured; only the first {MAX_FEATURED} by order are shown on Home"
        )
    featured = featured[:MAX_FEATURED] or projects[:MAX_FEATURED]

    about.skills.sort(key=lambda g: SKILL_AREAS.index(g.area))
    about.experience.sort(key=lambda e: e.start, reverse=True)

    return Content(site=site, projects=projects, about=about, featured=featured,
                   diagrams=diagrams, warnings=warnings)


def print_warnings(content: Content) -> None:
    for w in content.warnings:
        print(f"warning: {w}", file=sys.stderr)
