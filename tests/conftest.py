import shutil
from pathlib import Path

import pytest
import yaml

from portfolio.build import build_site

ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture
def content_dir(tmp_path: Path) -> Path:
    """A writable copy of the fixture content (the original sample site), so tests
    don't change whenever the real content/ is edited."""
    dst = tmp_path / "content"
    shutil.copytree(ROOT / "tests" / "fixtures" / "content", dst)
    return dst


@pytest.fixture
def edit_yaml():
    def _edit(path: Path, fn):
        data = yaml.safe_load(path.read_text())
        fn(data)
        path.write_text(yaml.safe_dump(data, sort_keys=False))
    return _edit


@pytest.fixture
def built(content_dir: Path, tmp_path: Path):
    """Build the site from a content copy; returns (out_dir, content)."""
    def _build(base_url: str = "/"):
        out = tmp_path / "dist"
        content = build_site(content_dir, out, base_url=base_url)
        return out, content
    return _build


@pytest.fixture
def project_data() -> dict:
    return {
        "slug": "demo",
        "title": "Demo",
        "summary": "A demo project.",
        "order": 1,
        "problem": "Something was slow.",
        "architecture": {"description": "A box talks to another box."},
        "tradeoffs": [{"decision": "Use X", "rationale": "Because Y"}],
        "stack": ["Python"],
        "outcomes": [{"text": "It got faster."}],
        "repo": "https://github.com/example/demo",
    }
