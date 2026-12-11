"""Pydantic models shared by every layer."""

from enum import StrEnum
from typing import Literal

from pydantic import BaseModel, ConfigDict


class FrozenModel(BaseModel):
    model_config = ConfigDict(frozen=True)


class FindingType(StrEnum):
    STRUCTURAL_DEFECT = "structural_defect"


class DefectKind(StrEnum):
    MISSING_RAW_FIELD = "missing_raw_field"
    BROKEN_RAW_LINK = "broken_raw_link"


class Location(FrozenModel):
    article: str
    """Path of the Article, relative to the Wiki root."""
    line: int | None = None


class Finding(FrozenModel):
    type: FindingType
    defect: DefectKind
    location: Location
    evidence: str | None = None


class FindingsDocument(FrozenModel):
    """The contents of `findings.json`. Bump `schema_version` on breaking changes."""

    schema_version: Literal[1] = 1
    wiki: str
    articles_checked: int
    findings: tuple[Finding, ...]
