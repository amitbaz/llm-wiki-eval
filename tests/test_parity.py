"""`check` finds what upstream's evidence checker finds, on a Wiki that follows the skill's layout.

See tests/upstream/README.md. Index drift is ours alone, so it is left out of the comparison.
"""

import json
import re
import subprocess
import sys
from pathlib import Path

from llm_wiki_eval.cli import check
from llm_wiki_eval.core import StructuralDefect

TESTS = Path(__file__).parent
WIKI = TESTS / "fixtures/skill-wiki"
UPSTREAM = TESTS / "upstream/check_evidence.py"

# What each upstream report line is, by our DefectKind.
_ERRORS = {
    "article has no Raw field": "no_raw_link",
    "unresolvable Raw link: ": "broken_raw_link",
    "Raw link escapes raw/: ": "raw_link_outside_raw",
}
_SECTIONS = {
    "Fidelity suspects": "literal_not_in_raw",
    "Unreferenced raw files": "unreferenced_raw_source",
}

Comparable = set[tuple[str, str, str | None]]
"""(defect, path, evidence) triples."""


def upstream_findings() -> Comparable:
    report = subprocess.run(
        [sys.executable, str(UPSTREAM), str(WIKI)],
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    found: Comparable = set()
    section = path = ""
    for line in report.splitlines():
        if line.startswith("## "):
            section = line[3:]
        elif line.startswith("wiki/"):
            path = line
        elif line.startswith("- ") and section == "Evidence errors":
            message = line[2:]
            [(prefix, defect)] = [(p, d) for p, d in _ERRORS.items() if message.startswith(p)]
            found.add((defect, path, message.removeprefix(prefix) or None))
        elif line.startswith("- ") and section == "Unreferenced raw files":
            found.add((_SECTIONS[section], line[2:], None))
        elif line.startswith("- ") and section in _SECTIONS:
            found.add((_SECTIONS[section], path, line[2:]))
    return found


def our_findings(tmp_path: Path) -> Comparable:
    check(WIKI, output_dir=tmp_path)
    findings = json.loads((tmp_path / "findings.json").read_text(encoding="utf-8"))["findings"]
    return {
        (f["defect"], f["location"]["path"], f["evidence"])
        for f in findings
        if not re.search("index", f["defect"])
    }


def test_finds_what_upstream_finds(tmp_path: Path) -> None:
    upstream = upstream_findings()

    assert our_findings(tmp_path) == upstream
    # Every kind upstream reports is exercised, so the comparison is not vacuous.
    assert {defect for defect, _, _ in upstream} == {*_ERRORS.values(), *_SECTIONS.values()}


def test_finds_no_index_drift_on_the_shared_wiki(tmp_path: Path) -> None:
    document = check(WIKI, output_dir=tmp_path)

    assert not [
        f for f in document.findings if isinstance(f, StructuralDefect) and "index" in f.defect
    ]
