"""Deterministic tests for skills/setup/scripts/validate_profile.py against the fixture repositories."""

from __future__ import annotations

import importlib.util
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from tests.conftest import FIXTURES, PLUGIN

SCRIPT = PLUGIN / "skills" / "setup" / "scripts" / "validate_profile.py"


def load_module():
    spec = importlib.util.spec_from_file_location("validate_profile", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


vp = load_module()


def run(fixture: str, *args: str) -> tuple[int, dict]:
    proc = subprocess.run(
        [
            sys.executable,
            str(SCRIPT),
            "--root",
            str(FIXTURES / fixture),
            "--json",
            *args,
        ],
        capture_output=True,
        text=True,
    )
    return proc.returncode, json.loads(proc.stdout)


def test_complete_profile_is_ready_everywhere():
    code, payload = run("app-docker")
    statuses = {name: cap["status"] for name, cap in payload["capabilities"].items()}
    assert statuses == {name: "ready" for name in vp.CAPABILITIES}, statuses
    assert code == 0
    assert payload["errors"] == []


def test_todo_trigger_blocks_release_and_absent_tables_are_not_applicable():
    code, payload = run("pypi-library")
    caps = payload["capabilities"]
    assert caps["release"]["status"] == "incomplete"
    assert "release.distribution_trigger" in caps["release"]["todos"]
    assert caps["smoke-e2e"]["status"] == "not-applicable"
    assert caps["process-discussions"]["status"] == "not-applicable"
    assert caps["triage"]["status"] == "ready"
    assert any("preset" in a for a in caps["triage"]["assumed"])
    assert caps["review-pr"]["status"] == "ready"
    assert code == 1


def test_missing_profile_reports_read_only_capabilities():
    code, payload = run("no-profile")
    assert code == 2
    assert payload["profile"] is None
    caps = payload["capabilities"]
    assert caps["review-pr"]["status"] == "ready"
    assert caps["triage"]["status"] == "ready"
    assert caps["release"]["status"] == "incomplete"
    assert ".maintainer/profile.toml" in caps["release"]["missing"]


def test_retired_fields_and_files_are_warnings(tmp_path):
    root = tmp_path / "repo"
    shutil.copytree(FIXTURES / "app-docker", root)
    profile = root / ".maintainer" / "profile.toml"
    clean, _, _ = vp.validate(root, vp.CAPABILITIES)
    assert clean.warnings == []
    profile.write_text(
        profile.read_text()
        .replace("[project]\n", '[project]\ncommands_doc = "AGENTS.md"\n')
        .replace("[smoke]\n", '[smoke]\nreport_path = "x.md"\n')
    )
    (root / ".maintainer" / "profile.local.toml").write_text('[release.gates]\nmandatory = []\n')
    (root / ".maintainer" / "state").mkdir()
    report, effective, code = vp.validate(root, vp.CAPABILITIES)
    assert code == 0
    assert effective["release"]["gates"]["mandatory"], "a local file changes nothing"
    for name in ("project.commands_doc", "smoke.report_path", "profile.local.toml", ".maintainer/state"):
        assert any(name in w for w in report.warnings), name


def test_upstreams_take_a_repository_or_an_existing_path(tmp_path):
    root = tmp_path / "repo"
    shutil.copytree(FIXTURES / "app-docker", root)
    with (root / ".maintainer" / "profile.toml").open("a") as handle:
        handle.write('\n[upstreams]\nlib = "example/lib"\nhere = "docs"\ngone = "../nowhere"\nbad = 3\n')
    report, _, _ = vp.validate(root, ["setup"])
    warnings = report.capabilities["setup"]["warnings"]
    assert [w.split(":")[0] for w in warnings] == ["upstreams.gone", "upstreams.bad"]


def test_single_capability_selection():
    code, payload = run("pypi-library", "--capability", "review-pr")
    assert list(payload["capabilities"]) == ["review-pr"]
    assert code == 0


@pytest.fixture
def scratch(tmp_path: Path) -> Path:
    shutil.copytree(FIXTURES / "app-docker", tmp_path / "repo")
    return tmp_path / "repo"


def rewrite(root: Path, old: str, new: str) -> None:
    profile = root / ".maintainer" / "profile.toml"
    text = profile.read_text()
    assert old in text
    profile.write_text(text.replace(old, new))


def test_unknown_schema_version_is_an_error(scratch: Path):
    rewrite(scratch, "schema_version = 1", "schema_version = 7")
    report, _, code = vp.validate(scratch, vp.CAPABILITIES)
    assert code == 1
    assert any("schema_version" in e for e in report.errors)


def test_confirm_marker_needs_confirmation(scratch: Path):
    rewrite(
        scratch,
        'distribution_trigger = "gh release create"',
        'distribution_trigger = "CONFIRM: gh release create"',
    )
    report, _, code = vp.validate(scratch, ["release"])
    cap = report.capabilities["release"]
    assert cap["status"] == "needs-confirmation"
    assert cap["confirm"] == ["release.distribution_trigger"]
    assert code == 1


def test_absolute_and_missing_paths_are_rejected(scratch: Path):
    rewrite(scratch, 'changelog = "CHANGELOG.md"', 'changelog = "/etc/CHANGELOG.md"')
    rewrite(
        scratch,
        'version_files = ["pyproject.toml"]',
        'version_files = ["pyproject.toml", "missing.toml"]',
    )
    report, _, _ = vp.validate(scratch, ["release"])
    missing = report.capabilities["release"]["missing"]
    assert any("absolute path" in m for m in missing)
    assert any("missing.toml" in m for m in missing)


def test_unknown_gate_and_bad_timeout_are_reported(scratch: Path):
    rewrite(
        scratch,
        'mandatory = ["validator", "image-gate", "owner-checks", "notes-approved"]',
        'mandatory = ["validator", "typo-gate"]',
    )
    rewrite(scratch, 'timeout = "20m"', 'timeout = "twenty"')
    report, _, _ = vp.validate(scratch, ["release"])
    missing = report.capabilities["release"]["missing"]
    assert any("typo-gate" in m for m in missing)
    assert any("timeout" in m for m in missing)


def test_unknown_archetype_value_is_rejected(scratch: Path):
    rewrite(scratch, 'artifact = "app-docker"', 'artifact = "app-kubernetes"')
    report, _, _ = vp.validate(scratch, ["release"])
    assert any(
        "project.artifact" in m for m in report.capabilities["release"]["missing"]
    )


def test_unparsable_profile_exits_2(scratch: Path):
    (scratch / ".maintainer" / "profile.toml").write_text(
        "schema_version = [unclosed\n"
    )
    report, profile, code = vp.validate(scratch, vp.CAPABILITIES)
    assert code == 2 and profile is None
    assert any("parsed" in e for e in report.errors)


def test_text_output_lists_every_capability():
    proc = subprocess.run(
        [sys.executable, str(SCRIPT), "--root", str(FIXTURES / "app-docker")],
        capture_output=True,
        text=True,
    )
    assert proc.returncode == 0
    for name in vp.CAPABILITIES:
        assert name in proc.stdout


def toml_value(value):
    if isinstance(value, dict):
        return (
            "{ "
            + ", ".join(f"{json.dumps(k)} = {toml_value(v)}" for k, v in value.items())
            + " }"
        )
    if isinstance(value, list):
        return "[" + ", ".join(toml_value(v) for v in value) + "]"
    return json.dumps(value)


def set_profile_value(root, dotted, value):
    profile_path = root / ".maintainer/profile.toml"
    profile, error = vp.load_toml(profile_path)
    assert error is None
    table = profile
    parts = dotted.split(".")
    for key in parts[:-1]:
        table = table[key]
    table[parts[-1]] = value
    profile_path.write_text(
        "\n".join(f"{key} = {toml_value(val)}" for key, val in profile.items()) + "\n"
    )


@pytest.mark.parametrize(
    "dotted,value,capability,expected,path",
    [
        (
            "artifacts.docker.registries",
            ["TODO registry/image"],
            "release",
            "incomplete",
            "artifacts.docker.registries[0]",
        ),
        (
            "discussions.categories",
            {"ideas": "CONFIRM: DIC_example"},
            "process-discussions",
            "needs-confirmation",
            "discussions.categories.ideas",
        ),
        (
            "labels.ready",
            "TODO choose existing label",
            "triage",
            "incomplete",
            "labels.ready",
        ),
        (
            "labels.ready",
            "TODO choose existing label",
            "setup",
            "incomplete",
            "labels.ready",
        ),
        (
            "contributing.conventions",
            "missing-contributing.md",
            "review-pr",
            "incomplete",
            "contributing.conventions",
        ),
        (
            "contributing.conventions",
            "missing-contributing.md",
            "triage",
            "incomplete",
            "contributing.conventions",
        ),
        (
            "contributing.conventions",
            "missing-contributing.md",
            "setup",
            "incomplete",
            "contributing.conventions",
        ),
        ("project.name", "", "release", "incomplete", "project.name"),
        (
            "commands.validator.run",
            "  ",
            "release",
            "incomplete",
            "commands.validator.run",
        ),
        (
            "release.distribution_trigger",
            "",
            "release",
            "incomplete",
            "release.distribution_trigger",
        ),
        ("artifacts.docker.gate", "", "release", "incomplete", "artifacts.docker.gate"),
        (
            "discussions.categories",
            {"ideas": " "},
            "process-discussions",
            "incomplete",
            "discussions.categories.ideas",
        ),
        (
            "release.version_files",
            ["CONFIRM: pyproject.toml"],
            "release",
            "needs-confirmation",
            "release.version_files[0]",
        ),
    ],
)
def test_unusable_consumed_fields_block(
    scratch, dotted, value, capability, expected, path
):
    set_profile_value(scratch, dotted, value)
    proc = subprocess.run(
        [
            sys.executable,
            str(SCRIPT),
            "--root",
            str(scratch),
            "--capability",
            capability,
            "--json",
        ],
        capture_output=True,
        text=True,
    )
    assert proc.returncode == 1, proc.stderr
    cap = json.loads(proc.stdout)["capabilities"][capability]
    assert cap["status"] == expected
    assert any(
        path in item for group in ("missing", "todos", "confirm") for item in cap[group]
    )


@pytest.mark.parametrize(
    "dotted,value",
    [
        ("project", "not-a-table"),
        ("comms", []),
        ("release", 1),
        ("release.gates", "bad"),
        ("artifacts", []),
        ("artifacts.docker", False),
        ("commands", "bad"),
        ("commands.validator", []),
        ("release.gates.mandatory", [{}]),
        ("release.gates.merge_own_prs", []),
        ("comms.agent_attribution", {}),
        ("smoke", 1),
        ("smoke.journey", {}),
        ("smoke.mandatory_surfaces", [{}]),
        ("discussions", False),
        ("discussions.close_on", [{}]),
        ("discussions.graduation", []),
        ("triage", True),
        ("triage.batch_approval", {}),
        ("review", 2),
        ("labels", 2),
        ("contributing", []),
    ],
)
@pytest.mark.parametrize("json_mode", [True, False])
def test_wrong_structural_types_return_diagnostics(scratch, dotted, value, json_mode):
    set_profile_value(scratch, dotted, value)
    args = [sys.executable, str(SCRIPT), "--root", str(scratch)] + (
        ["--json"] if json_mode else []
    )
    proc = subprocess.run(args, capture_output=True, text=True)
    assert proc.returncode == 1, proc.stderr
    assert not proc.stderr
    assert dotted in proc.stdout
    if json_mode:
        assert any(
            cap["status"] == "incomplete"
            for cap in json.loads(proc.stdout)["capabilities"].values()
        )


def test_single_capability_requires_shared_identity(scratch):
    (scratch / ".maintainer/profile.toml").write_text(
        "schema_version = 1\n[review]\nreviewers = []\n"
    )
    report, _, code = vp.validate(scratch, ["triage"])
    assert code == 1
    assert report.capabilities["triage"]["status"] == "incomplete"
    assert "project.repo" in report.capabilities["triage"]["missing"]


def test_unrelated_optional_fields_do_not_block_read_only(scratch):
    set_profile_value(scratch, "artifacts.docker.registries", ["TODO"])
    report, _, code = vp.validate(scratch, ["review-pr"])
    assert code == 0 and report.capabilities["review-pr"]["status"] == "ready"


@pytest.mark.parametrize(
    "dotted,capability",
    [
        ("release.lock_command", "release"),
        ("release.latest_promotion", "release"),
        ("discussions.regenerate", "process-discussions"),
        ("triage.extra_states.needs-info", "triage"),
    ],
)
def test_optional_consumed_values_also_require_confirmation(
    scratch, dotted, capability
):
    set_profile_value(scratch, dotted, "CONFIRM: configure this value")
    report, _, code = vp.validate(scratch, [capability])
    assert code == 1
    assert report.capabilities[capability]["status"] == "needs-confirmation"
    assert dotted in report.capabilities[capability]["confirm"]


@pytest.mark.parametrize("literal", ["2026-01-01", "12:00:00", "2026-01-01T12:00:00Z"])
def test_temporal_toml_types_keep_json_parseable(scratch, literal):
    rewrite(scratch, 'name = "example-app"', f"name = {literal}")
    proc = subprocess.run(
        [sys.executable, str(SCRIPT), "--root", str(scratch), "--json"],
        capture_output=True,
        text=True,
    )
    assert proc.returncode == 1 and not proc.stderr
    data = json.loads(proc.stdout)
    assert "project.name (expected string)" in data["capabilities"]["setup"]["missing"]


def test_pypi_optional_install_check_is_not_executable_until_confirmed(tmp_path):
    root = tmp_path / "repo"
    shutil.copytree(FIXTURES / "pypi-library", root)
    set_profile_value(root, "release.distribution_trigger", "make tag")
    set_profile_value(root, "artifacts.pypi.install_check", "TODO choose import")
    report, _, code = vp.validate(root, ["release"])
    assert code == 1
    assert "artifacts.pypi.install_check" in report.capabilities["release"]["todos"]


def test_project_delivery_policies_and_gate_conflicts():
    root = FIXTURES / "app-docker"
    import tomllib

    profile = tomllib.loads((root / ".maintainer/profile.toml").read_text())
    for choice in ["repository", "pr", "direct"]:
        profile["release"]["change_delivery"] = choice
        profile["release"]["gates"]["merge_own_prs"] = "ask-once-per-run"
        report = vp.Report(root)
        vp.validate_release(profile, report, root)
        assert not report.capabilities["release"]["missing"]
    profile["release"]["change_delivery"] = "bypass-protection"
    report = vp.Report(root)
    vp.validate_release(profile, report, root)
    assert any(
        "change_delivery" in s for s in report.capabilities["release"]["missing"]
    )
    profile["release"]["change_delivery"] = "direct"
    profile["release"]["gates"]["not_gates"] = ["validator"]
    report = vp.Report(root)
    vp.validate_release(profile, report, root)
    assert any(
        "cannot be not_gates" in s for s in report.capabilities["release"]["missing"]
    )


def test_custom_triage_requires_executable_policy_and_independent_batch_choices(
    tmp_path,
):
    profile = {"triage": {"preset": "made-up"}}
    report = vp.Report(tmp_path)
    vp.validate_triage(profile, report, tmp_path)
    assert any("preset" in s for s in report.capabilities["triage"]["missing"])
    (tmp_path / "rules.md").write_text(
        "confirmed: a verified report; blocked: needs reproduction"
    )
    profile = {
        "triage": {
            "preset": "custom",
            "rules": "rules.md",
            "assignable": ["confirmed"],
            "extra_states": {"confirmed": "verified report"},
        },
        "review": {"batch_approval": "allowed"},
        "discussions": {
            "categories": {"ideas": "D_fixture"},
            "batch_approval": "allowed",
        },
    }
    report = vp.Report(tmp_path)
    for validate in [vp.validate_triage, vp.validate_review, vp.validate_discussions]:
        validate(profile, report, tmp_path)
    assert all(not cap["missing"] for cap in report.capabilities.values())


def test_decisions_table_is_known_and_paths_are_checked(scratch: Path):
    profile = scratch / ".maintainer" / "profile.toml"
    profile.write_text(
        profile.read_text() + '\n[decisions]\ndir = "records/decisions"\nfeatures = "features.json"\n'
    )
    report, _, _ = vp.validate(scratch, ["review-pr"])
    assert not any("[decisions]" in w for w in report.warnings)
    missing = report.capabilities["review-pr"]["missing"]
    assert "decisions.dir: path does not exist (records/decisions)" in missing
    (scratch / "records" / "decisions").mkdir(parents=True)
    (scratch / "features.json").write_text("{}")
    report, _, _ = vp.validate(scratch, ["review-pr"])
    assert not any(m.startswith("decisions.") for m in report.capabilities["review-pr"]["missing"])


def pypi_repo(tmp_path, optional_dependencies=None, dynamic=False):
    root = tmp_path / "repo"
    shutil.copytree(FIXTURES / "pypi-library", root)
    set_profile_value(root, "release.distribution_trigger", "make tag")
    lines = ['[project]', 'name = "example-lib"', 'version = "2.3.0"']
    if dynamic:
        lines.append('dynamic = ["optional-dependencies"]')
    if optional_dependencies is not None:
        lines.append("[project.optional-dependencies]")
        lines += [f'{name} = ["dep-{name}"]' for name in optional_dependencies]
    (root / "pyproject.toml").write_text("\n".join(lines) + "\n")
    return root


def release_cap(root):
    report, _, _ = vp.validate(root, ["release"])
    return report.capabilities["release"]


def test_pypi_extras_are_derived_from_pyproject(tmp_path):
    root = pypi_repo(tmp_path, ["transformers", "validation"])
    cap = release_cap(root)
    assert cap["status"] == "ready", cap
    assert "artifacts.pypi.extras: derived from pyproject.toml (transformers, validation)" in cap["assumed"]
    assert not any("extras" in w for w in cap["warnings"])


def test_pypi_extras_skip_needs_a_reason_and_is_left_out(tmp_path):
    root = pypi_repo(tmp_path, ["cuda", "validation"])
    set_profile_value(root, "artifacts.pypi.extras_skip", {"cuda": "needs a GPU"})
    cap = release_cap(root)
    assert "artifacts.pypi.extras: derived from pyproject.toml (validation)" in cap["assumed"]
    set_profile_value(root, "artifacts.pypi.extras_skip", {"cuda": " "})
    assert "artifacts.pypi.extras_skip (expected table of extra = reason)" in release_cap(root)["missing"]


def test_pypi_extras_skip_naming_an_undeclared_extra_warns(tmp_path):
    root = pypi_repo(tmp_path, ["validation"])
    set_profile_value(root, "artifacts.pypi.extras_skip", {"gone": "removed"})
    assert any("does not declare: gone" in w for w in release_cap(root)["warnings"])


def test_pypi_extras_restating_pyproject_warns(tmp_path):
    root = pypi_repo(tmp_path, ["transformers", "validation"])
    set_profile_value(root, "artifacts.pypi.extras", ["transformers", "validation"])
    cap = release_cap(root)
    assert cap["status"] == "ready"
    assert any("restates pyproject.toml" in w for w in cap["warnings"])


def test_pypi_extras_override_that_drops_a_declared_extra_warns(tmp_path):
    root = pypi_repo(tmp_path, ["transformers", "validation"])
    set_profile_value(root, "artifacts.pypi.extras", ["transformers"])
    assert any("leaves out validation" in w for w in release_cap(root)["warnings"])


def test_pypi_extras_naming_an_undeclared_extra_blocks(tmp_path):
    root = pypi_repo(tmp_path, ["validation"])
    set_profile_value(root, "artifacts.pypi.extras", ["validation", "typo"])
    cap = release_cap(root)
    assert cap["status"] == "incomplete"
    assert "artifacts.pypi.extras: not declared in pyproject.toml: typo" in cap["missing"]


def test_pypi_empty_extras_list_now_derives_and_warns(tmp_path):
    root = pypi_repo(tmp_path, ["validation"])
    set_profile_value(root, "artifacts.pypi.extras", [])
    cap = release_cap(root)
    assert "artifacts.pypi.extras: derived from pyproject.toml (validation)" in cap["assumed"]
    assert any("no longer means no extras" in w for w in cap["warnings"])


def test_pypi_extras_without_pep621_metadata_use_the_profile(tmp_path):
    root = pypi_repo(tmp_path, dynamic=True)
    set_profile_value(root, "artifacts.pypi.extras", ["validation"])
    cap = release_cap(root)
    assert cap["status"] == "ready"
    assert any("the profile list" in a for a in cap["assumed"])


def test_pypi_gate_script_that_never_names_an_extra_warns(tmp_path):
    root = pypi_repo(tmp_path, ["transformers", "validation"])
    (root / "scripts").mkdir()
    (root / "scripts/gate.sh").write_text("pip install '.[validation]'\n")
    set_profile_value(root, "artifacts.pypi.gate", "bash scripts/gate.sh")
    warnings = release_cap(root)["warnings"]
    assert any("never names the extras transformers;" in w for w in warnings), warnings


@pytest.mark.parametrize(
    ("gate", "warns"),
    [
        ("uv build", True),
        ("uv build --wheel && uvx twine check dist/*", True),
        ("python -m build; twine check dist/*", True),
        ("uv build && bash scripts/gate.sh", False),
        ("uv build || ./recover.sh", False),
        ("uv build-and-check", False),
        ("make build", False),  # what a target does is not visible here
        ("make package-check", False),
        ("CONFIRM: uv build", False),
    ],
)
def test_pypi_gate_that_only_builds_warns(tmp_path, gate, warns):
    root = pypi_repo(tmp_path, [])
    set_profile_value(root, "artifacts.pypi.surfaces", ["library", "cli"])
    set_profile_value(root, "artifacts.pypi.gate", gate)
    cap = release_cap(root)
    found = [w for w in cap["warnings"] if "only builds" in w]
    assert bool(found) is warns, cap
    if warns:
        assert "the surfaces (library, cli)" in found[0]
        assert cap["status"] == "ready"


@pytest.mark.parametrize("gate, warns", [("docker build -t app .", True), ("make release-test", False)])
def test_docker_gate_that_only_builds_warns(scratch, gate, warns):
    set_profile_value(scratch, "artifacts.docker.gate", gate)
    assert any("only builds" in w for w in release_cap(scratch)["warnings"]) is warns
