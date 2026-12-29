"""Deterministic tests for skills/decisions/scripts/decisions.py."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

from tests.conftest import PLUGIN

SCRIPT = PLUGIN / "skills" / "decisions" / "scripts" / "decisions.py"


def decision(
    number: int,
    slug: str,
    title: str,
    *,
    status: str = "active",
    refines: list[str] | None = None,
    supersedes: list[str] | None = None,
    body: str = "",
) -> tuple[str, str]:
    did = f"D-{number:03d}"
    lines = ["---", f"id: {did}", f'title: "{title}"', f"status: {status}"]
    if refines:
        lines.append(f"refines: [{', '.join(refines)}]")
    if supersedes:
        lines.append("supersedes:")
        lines.extend(f"  - {s}" for s in supersedes)
    lines += ["---", "", f"# {did}: {title}", "", "## Context", "A problem.", ""]
    lines += ["## Decision", body or "A rule.", ""]
    return f"{did}-{slug}.md", "\n".join(lines)


def write_repo(tmp: Path, files: list[tuple[str, str]], features: dict | None = None) -> Path:
    directory = tmp / "decisions"
    directory.mkdir(parents=True, exist_ok=True)
    for name, text in files:
        (directory / name).write_text(text, encoding="utf-8")
    if features is not None:
        (tmp / "features.json").write_text(json.dumps(features), encoding="utf-8")
    return tmp


def base_features(governed_root: list[str], children: list[dict] | None = None) -> dict:
    return {
        "root": {"id": "product", "governed_by": governed_root, "paths": []},
        "features": children or [],
        "edges": [],
    }


def run(root: Path, *args: str) -> tuple[int, str]:
    proc = subprocess.run(
        [sys.executable, str(SCRIPT), *args, "--root", str(root)],
        capture_output=True,
        text=True,
    )
    return proc.returncode, proc.stdout + proc.stderr


def check(root: Path, *extra: str) -> tuple[int, dict]:
    code, out = run(root, "check", "--json", *extra)
    return code, json.loads(out)


def commit_all(root: Path) -> None:
    git(root, "init", "-q")
    git(root, "add", "-A")
    git(root, "commit", "-qm", "base")


@pytest.fixture
def clean(tmp_path: Path) -> Path:
    files = [
        decision(1, "parity", "Parity"),
        decision(
            2,
            "errors",
            "Clear errors",
            refines=["D-001"],
            body="Follows [D-001](D-001-parity.md).",
        ),
    ]
    children = [
        {"id": "chat", "parent": "product", "governed_by": ["D-002"], "paths": ["src/**"]},
        {"id": "chat.stream", "parent": "chat", "governed_by": [], "paths": []},
    ]
    return write_repo(tmp_path, files, base_features(["D-001"], children))


def test_clean_repository_passes(clean: Path) -> None:
    code, result = check(clean)
    assert code == 0, result
    assert result["decisions"] == 2
    assert result["errors"] == []


def test_forward_link_is_an_error(tmp_path: Path) -> None:
    root = write_repo(
        tmp_path,
        [decision(1, "a", "A", refines=["D-002"]), decision(2, "b", "B")],
        base_features(["D-001", "D-002"]),
    )
    code, result = check(root)
    assert code == 1
    assert any("points forward at D-002" in e for e in result["errors"])


def test_missing_target_and_unknown_field(tmp_path: Path) -> None:
    name, text = decision(2, "b", "B", refines=["D-009"])
    text = text.replace("status: active", "status: active\nkind: principle")
    root = write_repo(tmp_path, [decision(1, "a", "A"), (name, text)], base_features(["D-001", "D-002"]))
    code, result = check(root)
    assert code == 1
    assert any("D-009, which does not exist" in e for e in result["errors"])
    assert any("unknown front matter field(s): kind" in e for e in result["errors"])


def test_supersede_must_flip_status(tmp_path: Path) -> None:
    root = write_repo(
        tmp_path,
        [decision(1, "a", "A"), decision(2, "b", "B", supersedes=["D-001"])],
        base_features(["D-002"]),
    )
    code, result = check(root)
    assert code == 1
    assert any("superseded by D-002 but status is active" in e for e in result["errors"])


def test_superseded_without_replacement(tmp_path: Path) -> None:
    root = write_repo(tmp_path, [decision(1, "a", "A", status="superseded")], base_features([]))
    code, result = check(root)
    assert code == 1
    assert any("no decision lists it in supersedes" in e for e in result["errors"])


def test_feature_map_references(tmp_path: Path) -> None:
    features = base_features(
        ["D-001", "D-007"],
        [{"id": "x", "parent": "ghost", "governed_by": [], "paths": []}],
    )
    features["edges"] = [{"from": "x", "to": "nowhere", "type": "spans"}]
    root = write_repo(tmp_path, [decision(1, "a", "A")], features)
    code, result = check(root)
    assert code == 1
    errors = "\n".join(result["errors"])
    assert "governed_by D-007, which does not exist" in errors
    assert "parent ghost does not exist" in errors
    assert "to does not exist" in errors


def test_governed_by_superseded_is_an_error(tmp_path: Path) -> None:
    root = write_repo(
        tmp_path,
        [decision(1, "a", "A", status="superseded"), decision(2, "b", "B", supersedes=["D-001"])],
        base_features(["D-001", "D-002"]),
    )
    code, result = check(root)
    assert code == 1
    assert any("D-001, which is superseded" in e for e in result["errors"])


def test_unlinked_mention_and_orphan_are_warnings(tmp_path: Path) -> None:
    root = write_repo(
        tmp_path,
        [decision(1, "a", "A"), decision(2, "b", "B", body="As D-001 says.")],
        base_features(["D-001"]),
    )
    code, result = check(root)
    assert code == 0
    warnings = "\n".join(result["warnings"])
    assert "mentions D-001 without a link" in warnings
    assert "D-002 governs no feature" in warnings


def test_bad_file_name(tmp_path: Path) -> None:
    root = write_repo(tmp_path, [("D-1-Bad.md", "---\nid: D-1\n---\n")], base_features([]))
    code, result = check(root)
    assert code == 1
    assert any("file name must be" in e for e in result["errors"])


def test_index_generate_and_stale(clean: Path) -> None:
    code, out = run(clean, "index", "--check")
    assert code == 1
    code, out = run(clean, "index")
    assert code == 0, out
    text = (clean / "decisions" / "INDEX.md").read_text()
    assert "\n- [D-002](D-002-errors.md): Clear errors\n" in text
    assert "Superseded" not in text
    assert run(clean, "index", "--check")[0] == 0
    assert check(clean)[0] == 0
    decision_file = clean / "decisions" / "D-002-errors.md"
    decision_file.write_text(decision_file.read_text().replace("Clear errors", "Clearer errors"))
    code, result = check(clean)
    assert code == 1
    assert any("INDEX.md: stale" in e for e in result["errors"])


def test_impact_decision_and_feature(clean: Path) -> None:
    code, out = run(clean, "impact", "D-001", "chat.stream", "--json")
    assert code == 0, out
    results = {r["id"]: r for r in json.loads(out)["results"]}
    assert results["D-001"]["refined_by"] == ["D-002"]
    assert results["D-001"]["features"] == ["product"]
    assert set(results["D-001"]["inherited_by"]) == {"chat", "chat.stream"}
    inherited = {(i["decision"], i["from"]) for i in results["chat.stream"]["inherited"]}
    assert inherited == {("D-002", "chat"), ("D-001", "product")}
    assert run(clean, "impact", "D-404")[0] == 1


def git(root: Path, *args: str) -> None:
    subprocess.run(
        ["git", "-C", str(root), "-c", "user.name=t", "-c", "user.email=t@t", *args],
        check=True,
        capture_output=True,
    )


def test_immutability_against_base(clean: Path) -> None:
    git(clean, "init", "-q")
    git(clean, "add", ".")
    git(clean, "commit", "-qm", "base")
    assert check(clean, "--base", "HEAD")[0] == 0

    target = clean / "decisions" / "D-002-errors.md"
    original = target.read_text()
    target.write_text(original.replace("Follows", "Extends"))
    code, result = check(clean, "--base", "HEAD")
    assert code == 1
    assert any("active at HEAD and edited" in e for e in result["errors"])

    # superseding is the one change allowed
    target.write_text(original.replace("status: active", "status: superseded"))
    name, text = decision(3, "errors-v2", "Clear errors v2", refines=["D-001"], supersedes=["D-002"])
    (clean / "decisions" / name).write_text(text)
    features = json.loads((clean / "features.json").read_text())
    features["features"][0]["governed_by"] = ["D-003"]
    (clean / "features.json").write_text(json.dumps(features))
    code, result = check(clean, "--base", "HEAD")
    assert code == 0, result

    target.unlink()
    code, result = check(clean, "--base", "HEAD")
    assert code == 1
    assert any("removed or renamed" in e for e in result["errors"])


def test_amend_in_place_when_declared(clean: Path) -> None:
    git(clean, "init", "-q")
    git(clean, "add", ".")
    git(clean, "commit", "-qm", "base")
    git(clean, "branch", "base")

    target = clean / "decisions" / "D-002-errors.md"
    original = target.read_text()
    target.write_text(original.replace("Follows", "Follows, for errors a caller can act on,"))

    # undeclared: still an error
    code, result = check(clean, "--base", "base")
    assert code == 1
    assert any("active at base and edited" in e for e in result["errors"])

    # declared on the command line
    code, result = check(clean, "--base", "base", "--amends", "D-002")
    assert code == 0, result
    assert any("amended in place" in w for w in result["warnings"])

    # declared through a commit trailer
    git(clean, "commit", "-qam", "docs: narrow D-002\n\nAmends: D-002")
    code, result = check(clean, "--base", "base")
    assert code == 0, result
    assert any("D-002-errors.md: active at base and amended in place" in w for w in result["warnings"])

    # a declaration for a decision that was not edited is a warning
    code, result = check(clean, "--base", "base", "--amends", "D-001")
    assert code == 0, result
    assert any("D-001 is declared as amended" in w for w in result["warnings"])


def test_amend_keeps_the_decision_active(clean: Path) -> None:
    git(clean, "init", "-q")
    git(clean, "add", ".")
    git(clean, "commit", "-qm", "base")

    target = clean / "decisions" / "D-002-errors.md"
    edited = target.read_text().replace("Follows", "Extends").replace("status: active", "status: superseded")
    target.write_text(edited)
    name, text = decision(3, "errors-v2", "Clear errors v2", refines=["D-001"], supersedes=["D-002"])
    (clean / "decisions" / name).write_text(text)
    features = json.loads((clean / "features.json").read_text())
    features["features"][0]["governed_by"] = ["D-003"]
    (clean / "features.json").write_text(json.dumps(features))
    code, result = check(clean, "--base", "HEAD", "--amends", "D-002")
    assert code == 1
    assert any("an amended decision stays active" in e for e in result["errors"])


def test_amends_line_outside_the_trailer_block(clean: Path) -> None:
    git(clean, "init", "-q")
    git(clean, "add", ".")
    git(clean, "commit", "-qm", "base")
    git(clean, "branch", "base")
    target = clean / "decisions" / "D-002-errors.md"
    target.write_text(target.read_text().replace("Follows", "Follows, for errors a caller can act on,"))
    # a blank line separates Amends from the trailer block, so git's trailer parser misses it
    git(clean, "commit", "-qam", "docs: narrow D-002\n\nAmends: D-002\n\nCo-Authored-By: someone <s@x>")
    code, result = check(clean, "--base", "base")
    assert code == 0, result
    assert any("amended in place" in w for w in result["warnings"])


def test_unreadable_base_and_amends_without_base(clean: Path) -> None:
    git(clean, "init", "-q")
    git(clean, "add", ".")
    git(clean, "commit", "-qm", "base")
    # an unknown base is an error, never a silent pass
    code, result = check(clean, "--base", "no-such-ref")
    assert code == 1
    assert any("no-such-ref is not a commit here" in e for e in result["errors"])

    # the base exists but base..HEAD cannot be read (HEAD has no commit yet): the files are
    # still compared, and the warning says the declarations were not read
    git(clean, "branch", "base")
    git(clean, "checkout", "-q", "--orphan", "other")
    code, result = check(clean, "--base", "base")
    assert code == 0, result
    assert any("`Amends:` lines were not read" in w for w in result["warnings"])

    code, result = check(clean, "--amends", "D-002")
    assert code == 0, result
    assert any("has no effect without --base" in w for w in result["warnings"])


def test_index_lists_superseded_decisions_apart(tmp_path: Path) -> None:
    root = write_repo(
        tmp_path,
        [
            decision(1, "old", "Old rule", status="superseded"),
            decision(2, "new", "New rule", supersedes=["D-001"]),
        ],
    )
    assert run(root, "index")[0] == 0
    active, old = (root / "decisions" / "INDEX.md").read_text().split("Superseded")
    assert "New rule" in active and "D-001" not in active
    assert "- [D-001](D-001-old.md), replaced by D-002" in old


@pytest.mark.parametrize("loop", [["a", "a"], ["a", "b", "a"], ["a", "b", "c", "b"]])
def test_parent_cycle_is_an_error_and_impact_ends(tmp_path: Path, loop: list[str]) -> None:
    children = [
        {"id": child, "parent": parent, "governed_by": ["D-001"] if child == "a" else []}
        for child, parent in zip(loop, loop[1:])
    ]
    root = write_repo(tmp_path, [decision(1, "parity", "Parity")], base_features([], children))
    code, result = check(root)
    assert code == 1
    assert len([e for e in result["errors"] if "parent cycle" in e]) == 1
    for target in ("D-001", "a"):
        proc = subprocess.run(
            [sys.executable, str(SCRIPT), "impact", target, "--root", str(root)],
            capture_output=True,
            text=True,
            timeout=20,
        )
        assert proc.returncode == 1  # it answers, and says the map is broken


@pytest.mark.parametrize(
    "change",
    [
        {"features": 5},
        {"features": [5]},
        {"features": [{"name": "no id"}]},
        {"features": [{"id": ["x"]}]},
        {"root": "product"},
        {"edges": 5},
        {"edges": ["a"]},
        {"edges": [{"from": ["a"], "to": "product"}]},
        {"root": {"id": "product", "governed_by": [["x"]]}},
        {"root": {"id": "product", "governed_by": "D-001"}},
        {"root": {"id": "product", "paths": [1]}},
        {"root": {"id": "product", "docs": {"a": 1}}},
        {"features": [{"id": "chat", "parent": ["product"]}]},
    ],
)
def test_malformed_feature_map_is_reported_without_a_traceback(tmp_path: Path, change: dict) -> None:
    root = write_repo(
        tmp_path, [decision(1, "parity", "Parity")], {**base_features(["D-001"]), **change}
    )
    code, result = check(root)
    assert code == 1
    assert any(e.startswith("features.json: ") for e in result["errors"])
    assert "Traceback" not in run(root, "impact", "D-001")[1]


def test_empty_values_in_the_feature_map_are_fine(tmp_path: Path) -> None:
    features = {"root": {"id": "product", "governed_by": ["D-001"], "paths": None, "docs": None}, "features": None}
    root = write_repo(tmp_path, [decision(1, "parity", "Parity")], features)
    assert check(root) == (0, {"decisions": 1, "active": 1, "features": 1, "errors": [], "warnings": []})


@pytest.mark.parametrize("name", ["features.json", "decisions/D-001-parity.md", "decisions/INDEX.md"])
def test_file_that_is_not_utf8_exits_2(clean: Path, name: str) -> None:
    (clean / name).write_bytes(b"\xff\xfe\x00")
    code, out = run(clean, "check")
    assert code == 2, out
    assert "cannot read" in out and "Traceback" not in out


def test_impact_fails_when_the_records_have_errors(clean: Path) -> None:
    assert run(clean, "impact", "D-002")[0] == 0
    record = clean / "decisions" / "D-001-parity.md"
    record.write_text(record.read_text().replace("status: active", "status: banana"))
    code, out = run(clean, "impact", "D-002")
    assert code == 1
    assert "ERROR" in out and "banana" in out
    assert "D-002 (active)" in out  # what could be read is still shown


def test_impact_fails_when_the_links_are_broken(clean: Path) -> None:
    write_repo(clean, [], base_features(["D-001", "D-099"]))
    code, out = run(clean, "impact", "D-002")
    assert code == 1
    assert "ERROR" in out and "D-099" in out
    assert "D-002 (active)" in out


@pytest.mark.parametrize("section", ["Context", "Decision"])
def test_a_record_needs_its_problem_and_its_rule(tmp_path: Path, section: str) -> None:
    name, text = decision(1, "a", "A")
    root = write_repo(tmp_path, [(name, text)], base_features(["D-001"]))
    assert check(root)[0] == 0
    (root / "decisions" / name).write_text(text.replace(f"## {section}", "### Notes"))
    code, result = check(root)
    assert code == 1 and any(f"'## {section}'" in line for line in result["errors"])


@pytest.mark.parametrize(
    ("path", "found"),
    [
        ("src/app/**", True),
        ("src/app/*.py", True),
        ("src/app/[id]/page.tsx", True),
        ("src/app/[id]/**", True),
        ("src/*/[id]/*.tsx", True),
        ("src/nope/**", False),
        ("src/app/*.go", False),
        ("src/app/[no]/*", False),
        ("/etc/*", False),
        ("", True),
    ],
)
def test_a_path_that_finds_nothing_is_a_warning(tmp_path: Path, path: str, found: bool) -> None:
    features = base_features(["D-001"])
    features["root"]["paths"] = [path]
    root = write_repo(tmp_path, [decision(1, "a", "A")], features)
    folder = root / "src" / "app" / "[id]"
    folder.mkdir(parents=True)
    (folder / "page.tsx").touch()
    (folder.parent / "main.py").touch()
    code, result = check(root)
    assert code == 0
    assert any("does not exist" in line for line in result["warnings"]) is not found


@pytest.mark.parametrize("quote", ['"', "'"])
@pytest.mark.parametrize("keeps_quotes", [True, False])
def test_quoted_status_can_be_superseded(tmp_path: Path, quote: str, keeps_quotes: bool) -> None:
    name, text = decision(1, "a", "A", body="status: active")
    text = text.replace("status: active", f"status: {quote}active{quote}  # settled", 1)
    root = write_repo(tmp_path, [(name, text)], base_features(["D-001"]))
    commit_all(root)
    new = f"{quote}superseded{quote}" if keeps_quotes else "superseded"
    flipped = text.replace(f"{quote}active{quote}", new)
    write_repo(root, [(name, flipped), decision(2, "b", "B", supersedes=["D-001"])], base_features(["D-002"]))
    run(root, "index")
    code, result = check(root, "--base", "HEAD")
    assert code == 0, result
    # the same change with an edit in the body is still an edit
    write_repo(root, [(name, flipped.replace("## Decision", "## Decision\nMore."))])
    code, result = check(root, "--base", "HEAD")
    assert code == 1
    assert any("active at HEAD and edited" in e for e in result["errors"])


@pytest.mark.parametrize(
    "command", [["check"], ["index"], ["index", "--check"], ["index", "--stdout"], ["impact", "D-001"]]
)
def test_missing_folder_exits_2(clean: Path, command: list[str]) -> None:
    code, out = run(clean, *command, "--dir", "nope")
    assert code == 2
    assert "no decisions directory" in out and "Traceback" not in out


def test_a_superseded_record_is_kept_too(tmp_path: Path) -> None:
    write_repo(
        tmp_path,
        [
            decision(1, "old", "Old", status="superseded"),
            decision(2, "new", "New", supersedes=["D-001"]),
        ],
        base_features(["D-002"]),
    )
    commit_all(tmp_path)
    assert check(tmp_path, "--base", "HEAD")[0] == 0
    (tmp_path / "decisions" / "D-001-old.md").unlink()
    name, text = decision(1, "another", "Another", status="superseded")
    (tmp_path / "decisions" / name).write_text(text, encoding="utf-8")
    code, result = check(tmp_path, "--base", "HEAD")
    assert code == 1
    assert any(e.startswith("D-001-old.md: existed at HEAD") for e in result["errors"])


def test_impact_reports_a_record_without_its_rule(tmp_path: Path) -> None:
    name, text = decision(1, "one", "One")
    write_repo(tmp_path, [(name, text.split("## Decision")[0])], base_features(["D-001"]))
    code, out = run(tmp_path, "impact", "D-001")
    assert code == 1
    assert "ERROR D-001-one.md" in out


def test_removed_feature_map_is_an_error_against_base(clean: Path) -> None:
    commit_all(clean)
    (clean / "features.json").unlink()
    code, result = check(clean, "--base", "HEAD")
    assert code == 1
    assert any(e.startswith("features.json: existed at HEAD and is gone") for e in result["errors"])


def test_a_repository_without_a_feature_map_passes(tmp_path: Path) -> None:
    root = write_repo(tmp_path, [decision(1, "a", "A")])
    commit_all(root)
    code, result = check(root, "--base", "HEAD")
    assert code == 0, result
    assert any("no feature map" in w for w in result["warnings"])


def test_the_script_points_only_to_files_a_copy_has() -> None:
    assert "../" not in SCRIPT.read_text(encoding="utf-8").split('"""')[1]
