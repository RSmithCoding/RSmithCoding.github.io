"""Pydantic models for portfolio content. See specs/001-portfolio-site/data-model.md."""

from __future__ import annotations

import re
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field, HttpUrl, field_validator, model_validator

SKILL_AREAS = ("Languages", "Frameworks", "Data", "Infrastructure", "Practices")
_YEAR_MONTH = re.compile(r"^\d{4}-(0[1-9]|1[0-2])$")


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class Site(_Strict):
    name: str = Field(min_length=1)
    headline: str = Field(min_length=1, max_length=120)
    intro: str = Field(min_length=1, max_length=600)
    location: Optional[str] = None
    email: str
    github: HttpUrl
    linkedin: HttpUrl
    cv: Optional[str] = None
    banner: Optional[str] = None  # ASCII-art name for the Home hero
    description: str = Field(min_length=1, max_length=160)

    @field_validator("email")
    @classmethod
    def _email(cls, v: str) -> str:
        if "@" not in v or v.startswith("@") or v.endswith("@"):
            raise ValueError("must be an email address")
        return v


class Architecture(_Strict):
    description: str = Field(min_length=1)
    diagram: Optional[str] = None


class Tradeoff(_Strict):
    decision: str = Field(min_length=1)
    rationale: str = Field(min_length=1)


class Outcome(_Strict):
    text: str = Field(min_length=1)
    metric: Optional[str] = None


class Project(_Strict):
    slug: str = Field(pattern=r"^[a-z0-9-]+$")
    title: str = Field(min_length=1)
    summary: str = Field(min_length=1, max_length=160)
    sample: bool = False
    featured: bool = False
    status: Literal["complete", "in progress"] = "complete"
    order: int
    problem: str = Field(min_length=1)
    architecture: Architecture
    tradeoffs: list[Tradeoff] = Field(min_length=1)
    stack: list[str] = Field(min_length=1)
    outcomes: list[Outcome] = Field(min_length=1)
    learned: list[str] = Field(default_factory=list)
    repo: Optional[HttpUrl] = None
    private_note: Optional[str] = None

    @model_validator(mode="after")
    def _repo_xor_private(self) -> "Project":
        if (self.repo is None) == (self.private_note is None):
            raise ValueError("exactly one of 'repo' or 'private_note' must be set")
        return self


class SkillGroup(_Strict):
    area: Literal["Languages", "Frameworks", "Data", "Infrastructure", "Practices"]
    items: list[str] = Field(min_length=1)


class Experience(_Strict):
    role: str = Field(min_length=1)
    org: str = Field(min_length=1)
    start: str
    end: Optional[str] = None
    highlights: list[str] = Field(min_length=1, max_length=3)

    @field_validator("start", "end")
    @classmethod
    def _ym(cls, v: Optional[str]) -> Optional[str]:
        if v is not None and not _YEAR_MONTH.match(v):
            raise ValueError("must be in YYYY-MM format")
        return v

    @model_validator(mode="after")
    def _order(self) -> "Experience":
        if self.end is not None and self.end < self.start:
            raise ValueError("'end' must not be before 'start'")
        return self


class About(_Strict):
    background: list[str] = Field(min_length=1)
    skills: list[SkillGroup] = Field(min_length=1)
    experience: list[Experience] = Field(min_length=1)

    @model_validator(mode="after")
    def _unique_areas(self) -> "About":
        areas = [g.area for g in self.skills]
        dupes = sorted({a for a in areas if areas.count(a) > 1})
        if dupes:
            raise ValueError(f"duplicate skill areas: {', '.join(dupes)}")
        return self


class ProjectsFile(_Strict):
    projects: list[Project] = Field(min_length=1)
