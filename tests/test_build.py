import hashlib
import re
from pathlib import Path

import portfolio.build as build_mod

ROUTES = [
    "index.html", "projects/index.html", "about/index.html", "contact/index.html", "404.html",
    "projects/order-api/index.html", "projects/ingest-pipeline/index.html",
    "projects/edge-gateway/index.html",
]


def read(out: Path, route: str) -> str:
    return (out / route).read_text()


def test_all_routes_and_landmarks(built):
    out, _ = built()
    titles = set()
    for route in ROUTES:
        html = read(out, route)
        assert '<html lang="en">' in html
        assert 'href="#main"' in html and '<main id="main"' in html
        assert '<nav aria-label="Primary">' in html and "<footer" in html
        assert 'name="description"' in html and 'property="og:image"' in html
        titles.add(re.search(r"<title>(.*?)</title>", html).group(1))
    assert len(titles) == len(ROUTES), "every page needs a unique title"
    assert (out / ".nojekyll").exists()


def test_home(built):
    out, _ = built()
    html = read(out, "index.html")
    assert '<h1 id="hero-title"><span class="visually-hidden">Russell Smith</span>' in html
    assert 'class="ascii" aria-hidden="true">' in html
    assert "Python backend developer" in html
    assert html.count('class="card"') == 3
    assert html.count("Sample project") == 3
    assert 'href="/projects/">View projects' in html
    assert 'href="/contact/">Get in touch' in html
    assert 'href="/" aria-current="page">Home' in html


def test_project_detail_sections(built):
    out, content = built()
    for p in content.projects:
        html = read(out, f"projects/{p.slug}/index.html")
        for heading in ["Problem", "Architecture", "Key trade-offs", "Stack", "Outcomes", "Source"]:
            assert f">{heading}</h2>" in html, (p.slug, heading)
        assert 'role="img"' in html
        assert "<figcaption>" in html


def test_repo_link_or_private_note(built):
    out, _ = built()
    assert "https://github.com/russellsmith/order-api" in read(out, "projects/order-api/index.html")
    gateway = read(out, "projects/edge-gateway/index.html")
    assert "Source is private." in gateway
    assert "View the repository" not in gateway


def test_base_url_prefixes_internal_links(built):
    out, _ = built("/web-portfolio/")
    for route in ROUTES:
        html = read(out, route)
        for attr in re.findall(r'(?:href|src)="([^"]+)"', html):
            if attr.startswith(("http", "mailto:", "#")):
                continue
            assert attr.startswith("/web-portfolio/"), f"{route}: {attr}"


def test_about(built):
    out, _ = built()
    html = read(out, "about/index.html")
    positions = [html.index(f"<h3>{a}</h3>") for a in
                 ["Languages", "Frameworks", "Data", "Infrastructure", "Practices"]]
    assert positions == sorted(positions)
    assert html.index("Senior Backend Engineer") < html.index("Junior Python Developer")
    assert "Present" in html
    assert "Download CV" not in html


def test_cv_link_when_configured(built, content_dir, edit_yaml, tmp_path, monkeypatch):
    import portfolio.build as build_mod
    static = tmp_path / "static"
    import shutil
    shutil.copytree(build_mod.ROOT / "static", static)
    (static / "cv.pdf").write_bytes(b"%PDF-1.4")
    edit_yaml(content_dir / "site.yaml", lambda d: d.update(cv="cv.pdf"))

    from portfolio.build import Builder
    from portfolio.content import load_content
    out = tmp_path / "out"
    Builder(load_content(content_dir, static), out, static=static).build()
    assert 'href="/cv.pdf" download>Download CV' in read(out, "about/index.html")


def test_contact(built):
    out, _ = built()
    html = read(out, "contact/index.html")
    assert 'href="mailto:russell@example.com"' in html
    assert 'href="https://github.com/russellsmith"' in html
    assert 'href="https://www.linkedin.com/in/russellsmith"' in html
    assert "<form" not in html


def test_page_weight_budget(built):
    out, _ = built()
    css = (out / "css" / "site.css").stat().st_size
    js = (out / "js" / "theme.js").stat().st_size
    for route in ROUTES:
        assert (out / route).stat().st_size + css + js < 200_000, route


def test_home_without_banner_shows_plain_name(built, content_dir, edit_yaml):
    edit_yaml(content_dir / "site.yaml", lambda d: d.pop("banner"))
    out, _ = built()
    assert '<h1 id="hero-title">Russell Smith</h1>' in read(out, "index.html")


def test_boot_log_lists_every_project(built):
    out, _ = built()
    html = read(out, "about/index.html")
    assert '<template id="boot-log">' in html
    for slug in ("order-api", "ingest-pipeline", "edge-gateway"):
        assert f"Started {slug}.service" in html
    assert re.search(r'src="/js/boot\.js\?v=[0-9a-f]{8}" defer', html)


def test_real_content_builds(tmp_path):
    """The owner's real content/ must always validate and build."""
    from portfolio.build import build_site
    content = build_site(build_mod.ROOT / "content", tmp_path / "dist")
    assert content.projects and (tmp_path / "dist" / "index.html").exists()


def test_in_progress_badge_and_learned_section(built, content_dir, edit_yaml):
    def change(d):
        d["projects"][0]["status"] = "in progress"
        d["projects"][0]["learned"] = ["Outbox pattern"]
    edit_yaml(content_dir / "projects.yaml", change)
    out, _ = built()
    page = read(out, "projects/order-api/index.html")
    assert 'class="badge badge-wip">In progress' in page
    assert "What I learned" in page and "Outbox pattern" in page
    other = read(out, "projects/ingest-pipeline/index.html")
    assert "In progress" not in other and "What I learned" not in other


def test_asset_urls_change_when_the_file_changes(built, tmp_path):
    """CSS/JS URLs carry a content hash, so returning visitors never get a stale cached copy."""
    out, _ = built()
    first = re.search(r'href="(/css/site\.css\?v=[0-9a-f]{8})"', read(out, "index.html")).group(1)
    css = build_mod.ROOT / "static" / "css" / "site.css"
    assert first.endswith(hashlib.sha1(css.read_bytes()).hexdigest()[:8])
