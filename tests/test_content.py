import pytest

from portfolio.__main__ import main
from portfolio.content import ContentError, load_content


def test_real_content_loads(content_dir):
    c = load_content(content_dir)
    assert c.site.name == "Russell Smith"
    assert [p.slug for p in c.featured] == ["order-api", "ingest-pipeline", "edge-gateway"]
    assert set(c.diagrams) == {"order-api", "ingest-pipeline", "edge-gateway"}


def test_adding_project_generates_page(content_dir, edit_yaml, built, project_data):
    edit_yaml(content_dir / "projects.yaml", lambda d: d["projects"].append({**project_data, "order": 9}))
    out, _ = built()
    assert (out / "projects" / "demo" / "index.html").exists()
    assert 'href="/projects/demo/"' in (out / "projects" / "index.html").read_text()


def test_more_than_three_featured_caps_and_warns(content_dir, edit_yaml, project_data):
    edit_yaml(content_dir / "projects.yaml",
              lambda d: d["projects"].append({**project_data, "featured": True, "order": 0}))
    c = load_content(content_dir)
    assert len(c.featured) == 3
    assert c.featured[0].slug == "demo"
    assert any("4 projects are featured" in w for w in c.warnings)


def test_zero_featured_falls_back_to_first_three(content_dir, edit_yaml):
    def unfeature(d):
        for p in d["projects"]:
            p["featured"] = False
    edit_yaml(content_dir / "projects.yaml", unfeature)
    c = load_content(content_dir)
    assert [p.slug for p in c.featured] == ["order-api", "ingest-pipeline", "edge-gateway"]


def test_missing_field_error_names_entry_and_field(content_dir, edit_yaml):
    edit_yaml(content_dir / "projects.yaml", lambda d: d["projects"][1].pop("problem"))
    with pytest.raises(ContentError) as exc:
        load_content(content_dir)
    assert "content/projects.yaml: projects[ingest-pipeline]: problem: Field required" in exc.value.problems


def test_cli_exits_1_on_bad_content(content_dir, edit_yaml, tmp_path, capsys):
    edit_yaml(content_dir / "projects.yaml", lambda d: d["projects"][0].pop("problem"))
    code = main(["build", "--content", str(content_dir), "--out", str(tmp_path / "out")])
    assert code == 1
    assert "projects[order-api]: problem" in capsys.readouterr().err


def test_duplicate_slug_rejected(content_dir, edit_yaml, project_data):
    edit_yaml(content_dir / "projects.yaml",
              lambda d: d["projects"].append({**project_data, "slug": "order-api"}))
    with pytest.raises(ContentError, match="duplicate slug"):
        load_content(content_dir)


def test_missing_cv_file_rejected(content_dir, edit_yaml):
    edit_yaml(content_dir / "site.yaml", lambda d: d.update(cv="nope.pdf"))
    with pytest.raises(ContentError, match="cv: file not found"):
        load_content(content_dir)


def test_experience_sorted_newest_first(content_dir):
    c = load_content(content_dir)
    starts = [e.start for e in c.about.experience]
    assert starts == sorted(starts, reverse=True)
    assert [g.area for g in c.about.skills] == ["Languages", "Frameworks", "Data", "Infrastructure", "Practices"]
