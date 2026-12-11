"""The sample Wiki's Raw Sources, fetched through `fetch_sample` with a fake HTTP client."""

import json
from collections.abc import Callable
from datetime import date
from pathlib import Path

from fetch_sample import SampleSource, fetch_sample

REPO = "https://raw.githubusercontent.com/surveyjs/survey-library"
API = "https://api.github.com/repos/surveyjs/survey-library"
V2 = SampleSource(branch="V2", commit="abc1234def", path="how-to-store-survey-results.md")

LICENSE = """MIT License

Copyright (c) 2015-2025 Devsoft Baltic OÜ - http://surveyjs.io/

Permission is hereby granted, free of charge, to any person obtaining a copy
"""

DOC = """---
title: How to Store Survey Results | SurveyJS
description: Store results.
---

# Store Survey Results

Survey results are JSON objects.
"""


def commits(day: str) -> bytes:
    return json.dumps([{"commit": {"committer": {"date": f"{day}T13:06:06Z"}}}]).encode()


def fake_web(pages: dict[str, bytes]) -> Callable[[str], bytes]:
    def get(url: str) -> bytes:
        return pages[url]

    return get


def web_for(source: SampleSource, doc: str, published: str) -> dict[str, bytes]:
    return {
        f"{REPO}/{source.commit}/docs/{source.path}": doc.encode(),
        f"{REPO}/{source.commit}/LICENSE": LICENSE.encode(),
        f"{API}/commits?path=docs/{source.path}&sha={source.commit}&per_page=1": commits(published),
    }


def test_writes_a_raw_source_in_the_skill_format_with_branch_and_licence(tmp_path: Path) -> None:
    raw = tmp_path / "raw"

    written = fetch_sample(
        raw,
        sources=[V2],
        get=fake_web(web_for(V2, DOC, "2026-02-12")),
        today=date(2026, 12, 11),
    )

    path = raw / "surveyjs" / "2026-02-12-store-survey-results-v2.md"
    assert written == [path]
    assert path.read_text(encoding="utf-8") == (
        "# Store Survey Results\n"
        "\n"
        "> Source: https://github.com/surveyjs/survey-library/blob/abc1234def/docs/"
        "how-to-store-survey-results.md\n"
        "> Collected: 2026-12-11\n"
        "> Published: 2026-02-12\n"
        "> Branch: V2 (commit abc1234def)\n"
        "> Licence: MIT License, Copyright (c) 2015-2025 Devsoft Baltic OÜ - "
        "http://surveyjs.io/\n"
        "\n"
        "Survey results are JSON objects.\n"
    )


def test_keeps_each_branch_of_a_doc_as_its_own_raw_source(tmp_path: Path) -> None:
    v1 = SampleSource(branch="V1", commit="0ld0ld", path=V2.path)

    written = fetch_sample(
        tmp_path,
        sources=[v1, V2],
        get=fake_web(web_for(v1, DOC, "2024-08-20") | web_for(V2, DOC, "2026-02-12")),
        today=date(2026, 12, 11),
    )

    assert [path.name for path in written] == [
        "2024-08-20-store-survey-results-v1.md",
        "2026-02-12-store-survey-results-v2.md",
    ]
    assert "> Branch: V1 (commit 0ld0ld)" in written[0].read_text(encoding="utf-8")


def test_a_rerun_removes_raw_sources_no_longer_fetched(tmp_path: Path) -> None:
    stale = tmp_path / "surveyjs" / "2020-01-01-dropped-doc-v1.md"
    stale.parent.mkdir(parents=True)
    stale.write_text("# Dropped\n", encoding="utf-8")

    fetch_sample(
        tmp_path,
        sources=[V2],
        get=fake_web(web_for(V2, DOC, "2026-02-12")),
        today=date(2026, 12, 11),
    )

    assert [path.name for path in (tmp_path / "surveyjs").iterdir()] == [
        "2026-02-12-store-survey-results-v2.md"
    ]


def test_a_rerun_keeps_the_collected_date_so_the_files_do_not_change(tmp_path: Path) -> None:
    web = fake_web(web_for(V2, DOC, "2026-02-12"))
    [path] = fetch_sample(tmp_path, sources=[V2], get=web, today=date(2026, 12, 11))
    first = path.read_text(encoding="utf-8")

    fetch_sample(tmp_path, sources=[V2], get=web, today=date(2027, 1, 5))

    assert path.read_text(encoding="utf-8") == first
