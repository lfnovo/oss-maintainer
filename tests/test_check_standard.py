"""Deterministic tests for skills/setup/scripts/check_standard.py."""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from tests.conftest import PLUGIN, ROOT

SCRIPT = PLUGIN / "skills" / "setup" / "scripts" / "check_standard.py"
TEMPLATES = PLUGIN / "skills" / "setup" / "templates"
DECISIONS = PLUGIN / "skills" / "decisions" / "scripts" / "decisions.py"
RECORD = '---\nid: D-001\ntitle: "Parity"\nstatus: active\n---\n\n# D-001: Parity\n'


def run(root: Path, *args: str) -> tuple[int, str]:
    proc = subprocess.run(
        [sys.executable, str(SCRIPT), "--root", str(root), *args], capture_output=True, text=True
    )
    return proc.returncode, proc.stdout + proc.stderr


def check(root: Path, *args: str) -> tuple[int, dict[str, dict]]:
    code, out = run(root, "--json", *args)
    return code, {i["part"]: i for i in json.loads(out)["items"]}


def put(root: Path, name: str, text: str) -> Path:
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


@pytest.fixture
def empty(tmp_path: Path) -> Path:
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    return tmp_path


@pytest.fixture
def standard(empty: Path) -> Path:
    """A repository in line: the templates with every TODO filled in."""
    for template in (TEMPLATES / "standard").iterdir():
        put(empty, template.name, template.read_text().replace("TODO", "Done"))
    put(empty, "decisions/D-001-parity.md", RECORD)
    put(empty, "decisions/README.md", "# Decisions\n")
    put(empty, "decisions/INDEX.md", "# Decision index\n")
    put(empty, "features.json", "{}")
    shutil.copy(DECISIONS, put(empty, "scripts/decisions.py", ""))
    put(empty, ".github/workflows/ci.yml", "run: python3 scripts/decisions.py check\n")
    put(empty, ".github/pull_request_template.md", "## Decisions\n")
    put(empty, ".maintainer/profile.toml", '[review]\nreviewers = ["cubic"]\n')
    return empty


def test_repository_in_line_has_nothing_to_resolve(standard: Path) -> None:
    code, out = run(standard)
    assert code == 0, out
    assert "in line with the standard" in out


def test_empty_repository_lists_every_part_as_missing(empty: Path) -> None:
    code, items = check(empty)
    assert code == 1
    assert {i["status"] for i in items.values()} == {"missing"}
    for part in ("AGENTS.md", "ARCHITECTURE.md", "CONTRIBUTING.md", "REVIEW.md", "decisions/", "PR template"):
        assert part in items
    assert "cubic.yaml" not in items, "a reviewer the repository does not use is not proposed"


@pytest.mark.parametrize("path", ["CLAUDE.md", "src/CLAUDE.md", "src/AGENTS.md"])
def test_second_guide_is_extra(standard: Path, path: str) -> None:
    put(standard, path, "@AGENTS.md\n")
    code, items = check(standard)
    assert code == 1 and items[path]["status"] == "extra"


def test_ignored_files_are_not_guides(standard: Path) -> None:
    put(standard, ".gitignore", "vendor/\n")
    put(standard, "vendor/AGENTS.md", "x\n")
    assert check(standard)[0] == 0


def test_shared_text_is_updated_and_the_rest_is_kept(standard: Path) -> None:
    review = standard / "REVIEW.md"
    original = review.read_text()
    changed = original.replace("One comment per root cause", "Many comments") + "\nOur own rule.\n"
    review.write_text(changed)
    code, items = check(standard)
    assert code == 1 and items["REVIEW.md#Severity"]["status"] == "outdated"
    assert review.read_text() == changed, "checking writes nothing"
    assert check(standard, "--write")[0] == 0
    assert review.read_text() == original + "\nOur own rule.\n"
    assert check(standard)[0] == 0


def test_two_shared_blocks_in_one_file_are_updated(standard: Path) -> None:
    path = standard / "CONTRIBUTING.md"
    original = path.read_text()
    path.write_text(original.replace("| A question | Open a discussion |\n", "").replace("One subject per PR", "Any"))
    assert check(standard, "--write")[0] == 0
    assert path.read_text() == original


def test_text_without_markers_belongs_to_the_repository(standard: Path) -> None:
    path = standard / "REVIEW.md"
    lines = [line for line in path.read_text().splitlines() if "shared" not in line]
    path.write_text("\n".join(lines).replace("P3, optional", "Nit") + "\n")
    before = path.read_text()
    assert check(standard, "--write")[0] == 0
    assert path.read_text() == before


def test_copied_script_is_updated_only_with_write(standard: Path) -> None:
    copy = standard / "scripts" / "decisions.py"
    copy.write_text("# old\n")
    assert check(standard)[1]["scripts/decisions.py"]["status"] == "outdated"
    assert copy.read_text() == "# old\n"
    assert check(standard, "--write")[0] == 0
    assert copy.read_text() == DECISIONS.read_text()


def test_exceptions_carry_a_reason_and_are_never_written(standard: Path) -> None:
    put(standard, "CLAUDE.md", "@AGENTS.md\n")
    put(standard, "tests/data/AGENTS.md", "x\n")
    copy = put(standard, "scripts/decisions.py", "# ours\n")
    put(
        standard,
        ".maintainer/profile.toml",
        '[standard.skip]\n"CLAUDE.md" = "older clients"\n"tests/data/*" = "test data"\n'
        '"scripts/decisions.py" = "our fork"\n',
    )
    code, items = check(standard, "--write")
    assert code == 0
    assert items["CLAUDE.md"] == {"part": "CLAUDE.md", "status": "skipped", "note": "older clients"}
    assert items["tests/data/AGENTS.md"]["status"] == "skipped"
    assert copy.read_text() == "# ours\n"


@pytest.mark.parametrize(
    "profile", ["not toml", '[standard.skip]\n"a" = ""\n', "[standard]\nskip = 1\n", "standard = 1\n"]
)
def test_unusable_profile_exits_2(standard: Path, profile: str) -> None:
    put(standard, ".maintainer/profile.toml", profile)
    code, out = run(standard)
    assert code == 2 and "Traceback" not in out


def test_outside_git_and_binary_files_exit_2(tmp_path: Path, standard: Path) -> None:
    (standard / "AGENTS.md").write_bytes(b"\xff\xfe\x00")
    code, out = run(standard)
    assert code == 2 and "Traceback" not in out


@pytest.mark.parametrize(
    ("name", "text", "part", "status"),
    [
        ("AGENTS.md", "# X\n\n" + "a" * 4_000, "AGENTS.md", "review"),
        ("REVIEW.md", "# Review\n\nTODO\n", "REVIEW.md", "review"),
        ("AGENTS.md", "# X\n", "AGENTS.md@ARCHITECTURE.md", "missing"),
        ("cubic.yaml", "version: 1\n", "cubic.yaml", "outdated"),
        ("cubic.yaml", "# REVIEW.md\nfiles:\n  - 'CHANGELOG.md'\n", "cubic.yaml", "outdated"),
        (".github/pull_request_template.md", "## What\n", "PR template", "outdated"),
        (".github/workflows/ci.yml", "run: pytest\n", "CI: decisions.py check", "missing"),
        (".gitignore", ".maintainer/state/\n", ".gitignore: .maintainer/state", "extra"),
        (".maintainer/profile.local.toml", "", ".maintainer/profile.local.toml", "extra"),
        (".maintainer/state/runs/x.json", "{}", ".maintainer/state", "extra"),
    ],
)
def test_each_difference_is_named(standard: Path, name: str, text: str, part: str, status: str) -> None:
    put(standard, name, text)
    code, items = check(standard)
    assert code == 1 and items[part]["status"] == status


def test_missing_cubic_configuration_is_reported_where_cubic_reviews(standard: Path) -> None:
    (standard / "cubic.yaml").unlink()
    assert check(standard)[1]["cubic.yaml"]["status"] == "missing"


def test_decision_records_may_live_elsewhere(standard: Path) -> None:
    (standard / "docs").mkdir(exist_ok=True)
    (standard / "decisions").rename(standard / "docs" / "decisions")
    put(standard, ".maintainer/profile.toml", '[decisions]\ndir = "docs/decisions"\n')
    guide = standard / "AGENTS.md"
    guide.write_text(guide.read_text().replace("@decisions/", "@docs/decisions/"))
    code, items = check(standard)
    assert code == 0, items


RUNBOOK, MATRIX = ".maintainer/release/runbook.md", ".maintainer/release/test-matrix.md"


def test_release_files_are_compared_only_when_they_exist(standard: Path) -> None:
    items = check(standard)[1]
    assert RUNBOOK not in items and MATRIX not in items


def test_long_runbook_is_reported_and_the_template_is_not(standard: Path) -> None:
    template = (TEMPLATES / "release" / "runbook.md").read_text()
    for text, status in ((template, "ok"), ("x" * 4_999, "ok"), ("x" * 5_000, "review")):
        put(standard, RUNBOOK, text)
        assert check(standard)[1][RUNBOOK]["status"] == status
    put(standard, ".maintainer/profile.toml", f'[standard.skip]\n"{RUNBOOK}" = "one page for auditors"\n')
    assert check(standard)[1][RUNBOOK]["status"] == "skipped"


@pytest.mark.parametrize(
    ("change", "status"),
    [
        (lambda t: t, "ok"),
        (lambda t: "| Note | Date |\n|---|---|\n| a | b |\n\n" + t, "ok"),
        (lambda t: t.replace("| Check | Risk |", "| check |  RISK |").replace("|---|", "|:--|", 1), "ok"),
        (lambda t: t.replace("| Check | Risk |", "| Bucket / risk | Command |"), "outdated"),
        (lambda t: "# Coverage table\n\nNo table yet.\n", "outdated"),
        (lambda t: "", "outdated"),
    ],
)
def test_coverage_table_has_the_standard_columns(standard: Path, change, status: str) -> None:
    put(standard, MATRIX, change((TEMPLATES / "release" / "test-matrix.md").read_text()))
    assert check(standard)[1][MATRIX]["status"] == status


def test_this_repository_follows_its_own_standard() -> None:
    code, out = run(ROOT)
    assert code == 0, out
