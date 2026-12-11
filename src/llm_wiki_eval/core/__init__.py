"""Pydantic models shared by every layer."""

from enum import StrEnum
from typing import Literal

from pydantic import BaseModel, ConfigDict


class FrozenModel(BaseModel):
    model_config = ConfigDict(frozen=True)


class FindingType(StrEnum):
    STRUCTURAL_DEFECT = "structural_defect"


class DefectKind(StrEnum):
    NO_RAW_LINK = "no_raw_link"
    BROKEN_RAW_LINK = "broken_raw_link"
    RAW_LINK_OUTSIDE_RAW = "raw_link_outside_raw"
    LITERAL_NOT_IN_RAW = "literal_not_in_raw"
    UNREFERENCED_RAW_SOURCE = "unreferenced_raw_source"
    STALE_INDEX_DATE = "stale_index_date"
    INDEX_ENTRY_WITHOUT_ARTICLE = "index_entry_without_article"
    ARTICLE_NOT_IN_INDEX = "article_not_in_index"


class Location(FrozenModel):
    path: str
    """The Article, Raw Source or index the Finding is in, relative to the Wiki root."""
    line: int | None = None


class Finding(FrozenModel):
    type: FindingType
    defect: DefectKind
    location: Location
    evidence: str | None = None


class FindingsDocument(FrozenModel):
    """The contents of `findings.json`. Bump `schema_version` on breaking changes."""

    schema_version: Literal[3] = 3
    wiki: str
    articles_checked: int
    findings: tuple[Finding, ...]
