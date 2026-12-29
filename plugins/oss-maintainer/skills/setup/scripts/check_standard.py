#!/usr/bin/env python3
"""Compare a repository with the standard (../references/standard.md).

Usage: check_standard.py [--root PATH] [--write] [--json]

Prints one line per part of the standard:
  ok         as the standard says
  missing    the file or section does not exist
  outdated   shared text or a copied script differs from the plugin's version
  extra      something the standard retired, or a second guide for agents
  review     exists, and a person or agent has to judge it (size, a TODO left behind)
  skipped    the profile leaves it out in [standard.skip], with the reason

--write updates only what has one right answer: the text between shared markers and the
copied scripts/decisions.py. Everything else is a proposal for the maintainer.

Exit: 0 when every part is ok or skipped, 1 when something differs, 2 when the repository
or its profile cannot be read. Python 3.11+, standard library only.
"""

from __future__ import annotations

import argparse
import fnmatch
import json
import re
import subprocess
import sys
from pathlib import Path

if sys.version_info < (3, 11):  # pragma: no cover
    sys.stderr.write("check_standard.py needs Python 3.11 or newer (tomllib).\n")
    sys.exit(2)

import tomllib

SKILLS = Path(__file__).resolve().parents[2]
TEMPLATES = SKILLS / "setup" / "templates" / "standard"
SCRIPT = SKILLS / "decisions" / "scripts" / "decisions.py"
SHARED = re.compile(r"(<!-- shared\b[^>]*-->\n)(.*?)(<!-- /shared -->)", re.S)
HEADING = re.compile(r"^#{1,6} +(.+?)\s*$", re.M)
# Characters. The first three are guidance; past the last one, a review bot stops reading.
SIZES = {"AGENTS.md": 4_000, "ARCHITECTURE.md": 9_000, "CONTRIBUTING.md": 7_000, "REVIEW.md": 10_000}
# The runbook is guidance too: past it, the file usually repeats the profile or the `release` skill.
RUNBOOK, RUNBOOK_SIZE = ".maintainer/release/runbook.md", 5_000
MATRIX = ".maintainer/release/test-matrix.md"
RETIRED = {
    ".maintainer/profile.local.toml": "no longer read; move what is still needed to profile.toml",
    ".maintainer/state": "no longer written; release evidence lives on the release PR",
}


class Unreadable(Exception):
    pass


def read(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        raise Unreadable(f"{path}: {exc}") from exc


def tracked(root: Path) -> list[str]:
    """Tracked and new files, without what git ignores."""
    proc = subprocess.run(
        ["git", "-C", str(root), "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
        capture_output=True,
        text=True,
    )
    if proc.returncode != 0:
        raise Unreadable(f"{root} is not a git repository")
    return sorted({f for f in proc.stdout.split("\0") if f and (root / f).exists()})


def shared_blocks(text: str) -> dict[str, tuple[int, int, str]]:
    """Heading above each shared block -> (start, end, text) of the block's content."""
    blocks = {}
    for match in SHARED.finditer(text):
        headings = HEADING.findall(text[: match.start()])
        blocks[headings[-1] if headings else ""] = (*match.span(2), match.group(2))
    return blocks


def table_headers(text: str) -> list[list[str]]:
    """The header cells of every table in the text, in lower case."""
    lines = [line.strip() for line in text.splitlines()]
    return [
        [cell.strip().lower() for cell in head.strip("|").split("|")]
        for head, rule in zip(lines, lines[1:])
        if head.startswith("|") and re.fullmatch(r"\|(\s*:?-+:?\s*\|)+", rule)
    ]


class Check:
    def __init__(self, root: Path, write: bool) -> None:
        self.root, self.write = root, write
        self.files = tracked(root)
        self.profile = self.load_profile()
        skip = self.profile.get("standard", {})
        skip = skip.get("skip", {}) if isinstance(skip, dict) else None
        if not isinstance(skip, dict) or not all(isinstance(v, str) and v.strip() for v in skip.values()):
            raise Unreadable(".maintainer/profile.toml: [standard.skip] must be a table of path = reason")
        self.skip = skip
        self.items: list[dict] = []

    def load_profile(self) -> dict:
        path = self.root / ".maintainer" / "profile.toml"
        if not path.exists():
            return {}
        try:
            return tomllib.loads(read(path))
        except tomllib.TOMLDecodeError as exc:
            raise Unreadable(f".maintainer/profile.toml: {exc}") from exc

    def table(self, name: str) -> dict:
        value = self.profile.get(name, {})
        return value if isinstance(value, dict) else {}

    def reason(self, part: str) -> str | None:
        path = part.split("#", 1)[0]
        return next((why for key, why in self.skip.items() if part == key or fnmatch.fnmatch(path, key)), None)

    def add(self, part: str, status: str, note: str = "") -> None:
        why = self.reason(part)
        if why is not None and status != "ok":
            status, note = "skipped", why
        self.items.append({"part": part, "status": status, "note": note})

    def find(self, *names: str) -> str | None:
        """The first name that exists, in either letter case."""
        by_lower = {f.lower(): f for f in self.files}
        return next((by_lower[n.lower()] for n in names if n.lower() in by_lower), None)

    # --- parts ---------------------------------------------------------------

    def documents(self) -> None:
        for name, limit in SIZES.items():
            path = self.find(name, f".github/{name}", f"docs/{name}")
            if path is None:
                self.add(name, "missing")
                continue
            text = read(self.root / path)
            problems = []
            if len(text) >= limit:
                problems.append(f"{len(text):,} characters; the standard keeps it under {limit:,}")
            if re.search(r"\bTODO\b", text):
                problems.append("has a TODO")
            self.add(name, "review" if problems else "ok", "; ".join(problems))
            self.shared(name, path, text)

    def shared(self, name: str, path: str, text: str) -> None:
        mine = shared_blocks(text)
        headings = set(HEADING.findall(text))
        edits = []
        for heading, (_, _, wanted) in shared_blocks(read(TEMPLATES / name)).items():
            part = f"{name}#{heading}"
            if heading in mine:
                start, end, current = mine[heading]
                if current == wanted:
                    self.add(part, "ok")
                elif self.write and self.reason(part) is None:
                    edits.append((start, end, wanted))
                    self.add(part, "ok", "updated")
                else:
                    self.add(part, "outdated", "shared text differs")
            elif heading in headings:
                self.add(part, "ok", "the repository's own text")
            else:
                self.add(part, "missing", "shared section")
        for start, end, wanted in sorted(edits, reverse=True):
            text = text[:start] + wanted + text[end:]
        if edits:
            (self.root / path).write_text(text, encoding="utf-8")

    def guides(self) -> None:
        for path in self.files:
            name = path.rsplit("/", 1)[-1]
            if name == "CLAUDE.md":
                self.add(path, "extra", "agents read AGENTS.md; move what is unique and delete this")
            elif name == "AGENTS.md" and path != name:
                self.add(path, "extra", "one guide, at the root; move what is unique and delete this")
        root_guide = self.root / "AGENTS.md"
        if root_guide.exists():
            text = read(root_guide)
            index = f"{self.decisions_dir()}/INDEX.md"
            for target in ("ARCHITECTURE.md", "CONTRIBUTING.md", index):
                if f"@{target}" not in text and f"@./{target}" not in text:
                    self.add(f"AGENTS.md@{target}", "missing", f"import it with @{target}")

    def reviewer(self) -> None:
        reviewers = self.table("review").get("reviewers", [])
        path = self.find("cubic.yaml", "cubic.yml")
        if path is None:
            if isinstance(reviewers, list) and any("cubic" in str(r).lower() for r in reviewers):
                self.add("cubic.yaml", "missing", "Cubic reviews here and does not find REVIEW.md by itself")
        elif "REVIEW.md" not in read(self.root / path):
            self.add("cubic.yaml", "outdated", "does not point to REVIEW.md")
        elif re.search(r"^\s*-\s*['\"]?CHANGELOG\.md\b", read(self.root / path), re.M):
            self.add("cubic.yaml", "outdated", "ignores CHANGELOG.md, which REVIEW.md asks reviewers to check")
        else:
            self.add("cubic.yaml", "ok")

    def decisions_dir(self) -> str:
        value = self.table("decisions").get("dir", "decisions")
        return value.strip("/") if isinstance(value, str) else "decisions"

    def decisions(self) -> None:
        folder = self.decisions_dir()
        features = self.table("decisions").get("features", "features.json")
        records = [f for f in self.files if re.match(rf"{re.escape(folder)}/D-\d+", f)]
        self.add("decisions/", "ok" if records else "missing", f"{len(records)} records" if records else "")
        if not records:
            return
        for part in (f"{folder}/README.md", f"{folder}/INDEX.md", str(features)):
            self.add(part, "ok" if part in self.files else "missing")
        copy = self.root / "scripts" / "decisions.py"
        wanted = read(SCRIPT)
        if not copy.exists():
            self.add("scripts/decisions.py", "missing", "copy it from the `decisions` skill, so CI can run it")
        elif read(copy) == wanted:
            self.add("scripts/decisions.py", "ok")
        elif self.write and self.reason("scripts/decisions.py") is None:
            copy.write_text(wanted, encoding="utf-8")
            self.add("scripts/decisions.py", "ok", "updated; run `decisions.py index` and `check`")
        else:
            self.add("scripts/decisions.py", "outdated", "differs from the plugin's copy")
        flows = [f for f in self.files if re.match(r"\.github/workflows/[^/]+\.ya?ml$", f)]
        in_ci = any(re.search(r"decisions\.py.*\bcheck\b", read(self.root / f)) for f in flows)
        self.add("CI: decisions.py check", "ok" if in_ci else "missing")

    def pull_requests(self) -> None:
        name = "pull_request_template.md"
        templates = [f for f in self.files if f.lower() in {name, f".github/{name}", f"docs/{name}"}]
        templates += [f for f in self.files if f.lower().startswith(".github/pull_request_template/")]
        if not templates:
            self.add("PR template", "missing", "with a Decisions section")
        for path in templates:
            has = re.search(r"^#+\s*Decisions\b", read(self.root / path), re.M | re.I)
            self.add("PR template", "ok" if has else "outdated", "" if has else f"{path} has no Decisions section")

    def maintainer(self) -> None:
        self.add(".maintainer/profile.toml", "ok" if self.profile else "missing")
        self.release_files()
        ignored = self.root / ".gitignore"
        ignore_text = read(ignored) if ignored.exists() else ""
        for path, why in RETIRED.items():
            present = any(f == path or f.startswith(path + "/") for f in self.files)
            if present or (self.root / path).exists():
                self.add(path, "extra", why)
            elif path in ignore_text:
                self.add(f".gitignore: {path}", "extra", "nothing writes it any more")

    def release_files(self) -> None:
        """Only when they exist: a repository creates them if it uses the `release` skill."""
        if RUNBOOK in self.files:
            size = len(read(self.root / RUNBOOK))
            note = f"{size:,} characters; keep only what the profile and the `release` skill do not say"
            self.add(RUNBOOK, *(("review", note) if size >= RUNBOOK_SIZE else ("ok",)))
        if MATRIX in self.files:
            wanted = table_headers(read(TEMPLATES.parent / "release" / "test-matrix.md"))[0]
            same = wanted in table_headers(read(self.root / MATRIX))
            self.add(MATRIX, *(("ok",) if same else ("outdated", f"columns differ from: {', '.join(wanted)}")))

    def run(self) -> list[dict]:
        for step in (self.documents, self.guides, self.reviewer, self.decisions, self.pull_requests, self.maintainer):
            step()
        return self.items


def repo_root(explicit: str | None) -> Path:
    if explicit:
        return Path(explicit).resolve()
    proc = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True)
    return Path(proc.stdout.strip() or ".").resolve()


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--root", help="repository root (default: the current repository)")
    parser.add_argument("--write", action="store_true", help="update shared text and scripts/decisions.py")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    try:
        items = Check(repo_root(args.root), args.write).run()
    except Unreadable as exc:
        print(f"cannot check: {exc}", file=sys.stderr)
        return 2
    differs = [i for i in items if i["status"] not in {"ok", "skipped"}]
    if args.json:
        print(json.dumps({"items": items, "differences": len(differs)}, indent=2, ensure_ascii=False))
    else:
        for item in items:
            print(f"{item['status']:9} {item['part']}" + (f"  ({item['note']})" if item["note"] else ""))
        print(f"\n{len(differs)} to resolve" if differs else "\nin line with the standard")
    return 1 if differs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
