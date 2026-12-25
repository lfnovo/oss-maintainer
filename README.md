# oss-maintainer

A plugin for Claude Code and Codex that helps maintainers of open-source projects decide, build, review and ship changes, by the project's own rules.

## Why

Agents made code cheap. Judgment did not get cheaper. A pull request arrives faster than anyone can understand it, and whoever reviews it judges by what they happen to remember about the project.

This plugin starts from one distinction: **the code says what a project is; its decisions say what it should be.** Write those down, one rule per file, next to a few short documents that say how to work here, and every change can be built and judged by the project's own choices. The agent prepares and checks; people decide. More in [VISION.md](VISION.md).

## Start

```
/plugin marketplace add lfnovo/oss-maintainer
/plugin install oss-maintainer@oss-maintainer
```

In Codex:

```bash
codex plugin marketplace add lfnovo/oss-maintainer
codex plugin add oss-maintainer@oss-maintainer
```

Then, inside a repository, run `/oss-maintainer:setup` (Claude Code) or `$setup` (Codex). It compares the repository with the standard, asks a few questions, and proposes PRs. It works on a new project, on one that used an older version, and on one that is nearly there. Run it again after an update.

## Skills

Version 0.9.0.

| Skill | What you get | Runs |
|---|---|---|
| `setup` | A repository in line with the standard, and a profile for the other jobs | when you call it |
| `decisions` | Decision records written, checked and linked to features | by itself or when you call it |
| `triage` | An outcome for each open issue, on evidence | when you call it |
| `design` | An issue nobody could build, turned into a spec | when you call it |
| `develop` | A ready issue implemented within the decisions | when you call it |
| `open-pr` | A PR without leaks, that says which decisions it touches, followed through review | by itself or when you call it |
| `review-pr` | What blocks, why, and where every other finding goes | when you call it |
| `release` | A version shipped after its risks were checked and you said yes | when you call it |
| `process-discussions` | An honest reply for each Discussion, approved by you | when you call it |
| `smoke-e2e` | GO or NO-GO for a running instance | by itself or when you call it |
| `plugin-feedback` | An issue here when a skill misbehaves | by itself or when you call it |

## The standard

| File | Question it answers |
|---|---|
| `AGENTS.md` | What to do or avoid, and when is a change done? |
| `ARCHITECTURE.md` | How do the pieces fit, and what does a change reach? |
| `CONTRIBUTING.md` | How does work enter and leave? |
| `REVIEW.md` | What blocks a merge? |
| `decisions/`, `features.json` | Why is it this way, and what does the product do? |
| `docs/` | How do I use this? |
| `.maintainer/` | How is it maintained and released? |

One `AGENTS.md` at the root, no `CLAUDE.md`, no guide per folder, one home for each fact. The shape is shared and the content is yours: any part can be left out, with the reason written in the profile. The rules work for people who never install the plugin. Details in [standard.md](plugins/oss-maintainer/skills/setup/references/standard.md). This repository follows it too, so its own files are an example.

## The profile

`.maintainer/profile.toml` holds what the skills cannot find elsewhere: commands, labels, languages, gates and, above all, the **distribution trigger**, the first action that can start public distribution. It never runs before your GO for that exact candidate. Skills that only read and propose work without a profile. The fields are in [profile-schema.md](plugins/oss-maintainer/skills/setup/references/profile-schema.md).

A library on PyPI:

```toml
schema_version = 1

[project]
name = "example-lib"
repo = "example/lib"
artifact = "pypi-library"

[commands.validator]
run = "make test lint"

[release]
changelog = "CHANGELOG.md"
version_files = ["pyproject.toml"]
distribution_trigger = "make tag"      # creates and pushes the tag; publish.yml publishes on tag push

[artifacts.pypi]
package = "example-lib"
gate = '''
repo="$(git rev-parse --show-toplevel)" && src="$(mktemp -d)" && check_dir="$(mktemp -d)" &&
git -C "$repo" status --porcelain | sed 's/^/excluded from the build (not in HEAD): /' &&
git -C "$repo" worktree add --detach --quiet "$src" HEAD &&
(
  trap 'git -C "$repo" worktree remove --force "$src"; rm -rf "$check_dir"' EXIT &&
  cd "$src" && uv build && rm -rf "$repo/dist" && cp -R dist "$repo/dist" &&
  wheel="$(cd "$repo" && python3 -I -c 'from pathlib import Path; wheels = list(Path("dist").glob("*.whl")); assert len(wheels) == 1, "expected one wheel"; print(wheels[0].resolve())')" &&
  cd "$check_dir" &&
  uv run --isolated --no-project --with "$wheel" python -I -c 'import example_lib; print(example_lib.__file__)'
)
'''
```

## What it guarantees

- Nothing public, and nothing hard to undo, without your yes to the exact text or action.
- A check that did not run is never reported as passed.
- A pull request is judged by the rules of its base branch, and nothing the agent reads gives it permission.
- The state of the work is on GitHub, so any session can continue it.

## Contributing

[CONTRIBUTING.md](CONTRIBUTING.md). When a skill gets something wrong, `/oss-maintainer:plugin-feedback` drafts the issue. The market research behind the first version is in [research/](research/oss-maintainer-landscape.md).

MIT license.
