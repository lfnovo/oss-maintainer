# Architecture

How the pieces fit today, and what a change in one reaches. The reasons are in [`decisions/`](decisions/), one rule per file; an active decision wins over this page.

## From a request to a result

```
marketplace catalogs -> plugin manifests -> skills/<name>/SKILL.md      what the agent loads
                                              -> references/            read only when the step needs it
                                              -> scripts/               facts: validate, detect, compare, check links
the repository's own files: profile.toml, AGENTS, REVIEW, decisions/ -> what to do here
GitHub, git and the registry                                         -> the state, and where results go
```

| Layer | Owns |
|---|---|
| `SKILL.md` | The outcome, the steps that need judgment, what must never happen |
| `references/` | Detail for one situation: an artifact, a format, a preset |
| `scripts/` | What has one right answer ([D-012](decisions/D-012-scripts-check-people-judge.md)), with the standard library only ([D-013](decisions/D-013-scripts-need-only-python.md)) |
| `setup/templates/` | What is written into other repositories |
| The repository | Its policies and names ([D-008](decisions/D-008-project-values-in-profile.md)) |

One tree serves both harnesses ([D-009](decisions/D-009-one-source-two-harnesses.md)). `agents/openai.yaml` in a skill is its Codex adapter; `plugins/oss-maintainer/agents/` has the Claude Code subagent.

## What a skill may assume

- **Paths in a skill are relative to the skill's folder.** The harness decides where that is, so a skill never builds an absolute path or uses a variable of one harness.
- **A description is the only part that is always loaded.** It says what the skill does and when to use it. Everything else is read on demand.
- **Common rules are in `setup/references/ground-rules.md`.** Each skill opens with a one-line summary and the link, so the rule that matters survives if the file is not read.
- **Invocation.** A skill that changes public state is explicit only, in its front matter and in its `openai.yaml`.

## The profile

`profile-schema.md` explains the fields, `validate_profile.py` enforces them, `templates/profile.*.toml` start them, `detect_repo.py` proposes values. A detected value stays marked until the maintainer confirms it, and blocks only the job that needs it. Retired fields are warnings, never errors.

## Two kinds of shared file

- **Shared text** inside `templates/standard/` reaches every aligned repository, this one included. A change there is a change in all their rules.
- **`decisions.py`** is copied into repositories for their CI. `scripts/decisions.py` here is one of those copies.

`check_standard.py` compares both, and is the only thing that writes them.

## What your change reaches

- **A rule in one skill** often has siblings: the same moment appears in `develop`, `open-pr` and `review-pr`; the ordering of a release appears in the skill, in `publishing.md` and in each archetype.
- **A script's output or exit code** is read by skills, by tests and by the CI of other repositories.
- **A renamed or removed skill, field or file** needs a row in what `setup` recognizes as old, so existing repositories are told.
- **Descriptions** feed `.agent-smith/index.json`, which is generated.
- **The version** is in four manifests, which `scripts/bump.py` writes together.

## Tests

`tests/` checks the scripts, the layout, and the recipes that skills quote, by running them. How a skill behaves is not covered there: that is `plugins/oss-maintainer/evals/`, which runs only by hand for now.
