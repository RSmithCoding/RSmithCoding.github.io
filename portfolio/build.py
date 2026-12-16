"""Render the static site from validated content."""

from __future__ import annotations

import hashlib
import shutil
from datetime import date
from pathlib import Path
from typing import Optional

from jinja2 import Environment, FileSystemLoader, StrictUndefined, select_autoescape
from markupsafe import Markup

from .content import Content, load_content

ROOT = Path(__file__).resolve().parent.parent
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


def normalise_base(base: str) -> str:
    base = (base or "/").strip()
    if not base.startswith("/"):
        base = "/" + base
    if not base.endswith("/"):
        base += "/"
    return base


def format_ym(value: Optional[str]) -> str:
    if not value:
        return "Present"
    year, month = value.split("-")
    return f"{MONTHS[int(month) - 1]} {year}"


class Builder:
    def __init__(self, content: Content, out: Path, base_url: str = "/", site_url: str = "",
                 templates: Path = ROOT / "templates", static: Path = ROOT / "static"):
        self.content = content
        self.out = Path(out)
        self.base = normalise_base(base_url)
        self.site_url = site_url.rstrip("/")
        self.static = Path(static)
        self.env = Environment(
            loader=FileSystemLoader(str(templates)),
            autoescape=select_autoescape(["html"]),
            undefined=StrictUndefined,
            trim_blocks=True,
            lstrip_blocks=True,
        )
        self.env.globals.update(
            url=self.url,
            asset=self.asset,
            abs_url=self.abs_url,
            site=content.site,
            all_projects=content.projects,
            year=date.today().year,
            has_site_url=bool(self.site_url),
            handle=content.site.name.split()[0].lower(),
        )
        self.env.filters["ym"] = format_ym
        self.env.filters["shorthash"] = lambda v: hashlib.sha1(str(v).encode()).hexdigest()[:7]

    def url(self, path: str = "") -> str:
        """Internal URL honouring the base path. url('projects/') -> '/base/projects/'."""
        return self.base + path.lstrip("/")

    def asset(self, path: str) -> str:
        """URL of a static file with a content hash, so browsers fetch it again when it changes.
        asset('css/site.css') -> '/css/site.css?v=1a2b3c4d'."""
        digest = hashlib.sha1((self.static / path).read_bytes()).hexdigest()[:8]
        return f"{self.url(path)}?v={digest}"

    def abs_url(self, path: str = "") -> str:
        return f"{self.site_url}{self.url(path)}"

    def render(self, template: str, route: str, **ctx) -> Path:
        """Render template to <route>/index.html (or to route itself if it ends in .html)."""
        html = self.env.get_template(template).render(route=route, **ctx)
        target = self.out / (route if route.endswith(".html") else f"{route}index.html")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(html, encoding="utf-8")
        return target

    def build(self) -> list[Path]:
        if self.out.exists():
            shutil.rmtree(self.out)
        shutil.copytree(self.static, self.out)
        (self.out / ".nojekyll").write_text("", encoding="utf-8")

        c = self.content
        pages = [
            self.render("index.html", "", projects=c.featured),
            self.render("projects.html", "projects/", projects=c.projects),
            self.render("about.html", "about/", about=c.about),
            self.render("contact.html", "contact/"),
            self.render("404.html", "404.html"),
        ]
        for p in c.projects:
            svg = c.diagrams.get(p.slug)
            pages.append(self.render("project.html", f"projects/{p.slug}/", project=p,
                                     diagram=Markup(svg) if svg else None))
        return pages


def build_site(content_dir: Path, out: Path, base_url: str = "/", site_url: str = "") -> Content:
    content = load_content(Path(content_dir), ROOT / "static")
    Builder(content, out, base_url=base_url, site_url=site_url).build()
    return content
