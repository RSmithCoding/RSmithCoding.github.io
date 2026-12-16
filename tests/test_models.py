import pytest
from pydantic import ValidationError

from portfolio.models import About, Experience, Project, Site


def test_valid_project(project_data):
    p = Project.model_validate(project_data)
    assert p.sample is False and p.featured is False


@pytest.mark.parametrize("field", ["problem", "tradeoffs", "stack", "outcomes", "architecture"])
def test_missing_required_field(project_data, field):
    del project_data[field]
    with pytest.raises(ValidationError):
        Project.model_validate(project_data)


def test_unknown_field_rejected(project_data):
    project_data["titel"] = "typo"
    with pytest.raises(ValidationError, match="titel"):
        Project.model_validate(project_data)


def test_repo_and_private_note_both_rejected(project_data):
    project_data["private_note"] = "secret"
    with pytest.raises(ValidationError, match="exactly one"):
        Project.model_validate(project_data)


def test_neither_repo_nor_private_note_rejected(project_data):
    del project_data["repo"]
    with pytest.raises(ValidationError, match="exactly one"):
        Project.model_validate(project_data)


@pytest.mark.parametrize("slug", ["Has Caps", "under_score", "", "spaces here"])
def test_bad_slug(project_data, slug):
    project_data["slug"] = slug
    with pytest.raises(ValidationError):
        Project.model_validate(project_data)


def test_summary_length_limit(project_data):
    project_data["summary"] = "x" * 161
    with pytest.raises(ValidationError):
        Project.model_validate(project_data)


def test_experience_dates():
    base = {"role": "Dev", "org": "Co", "highlights": ["Did things"]}
    Experience.model_validate({**base, "start": "2020-01", "end": "2021-06"})
    with pytest.raises(ValidationError, match="before"):
        Experience.model_validate({**base, "start": "2021-06", "end": "2020-01"})
    with pytest.raises(ValidationError, match="YYYY-MM"):
        Experience.model_validate({**base, "start": "2020/01"})
    with pytest.raises(ValidationError):
        Experience.model_validate({**base, "start": "2020-01", "highlights": ["a", "b", "c", "d"]})


def test_duplicate_skill_areas():
    data = {
        "background": ["Hi"],
        "skills": [{"area": "Languages", "items": ["Python"]}, {"area": "Languages", "items": ["SQL"]}],
        "experience": [{"role": "Dev", "org": "Co", "start": "2020-01", "highlights": ["x"]}],
    }
    with pytest.raises(ValidationError, match="duplicate"):
        About.model_validate(data)


def test_unknown_skill_area():
    data = {
        "background": ["Hi"],
        "skills": [{"area": "Cooking", "items": ["Pasta"]}],
        "experience": [{"role": "Dev", "org": "Co", "start": "2020-01", "highlights": ["x"]}],
    }
    with pytest.raises(ValidationError):
        About.model_validate(data)


def test_site_email_and_headline():
    base = {"name": "R", "headline": "h", "intro": "i", "email": "a@b.co",
            "github": "https://github.com/x", "linkedin": "https://linkedin.com/in/x", "description": "d"}
    Site.model_validate(base)
    with pytest.raises(ValidationError):
        Site.model_validate({**base, "email": "not-an-email"})
    with pytest.raises(ValidationError):
        Site.model_validate({**base, "headline": "x" * 121})


def test_status_must_be_known(project_data):
    import pytest
    from pydantic import ValidationError
    from portfolio.models import Project
    with pytest.raises(ValidationError):
        Project(**{**project_data, "status": "wip"})
    assert Project(**project_data).status == "complete"
