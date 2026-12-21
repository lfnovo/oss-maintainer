# oss-maintainer

Maintenance workflows for open-source projects, as a plugin for Claude Code and Codex: decisions, triage, design, development, review, release and community facilitation, sharing one context.

## Why

Agents made code cheap. Judgment did not get cheaper. A pull request now arrives faster than anyone can understand it, and the reviewer, human or agent, is left to judge it against whatever they happen to remember about the project. Choices get argued again in every review, contradictions surface after merge, and the people who knew why things are the way they are become the bottleneck, or stop being consulted at all.

`oss-maintainer` starts from one distinction: **the code says what the project is; the decisions say what it should be.** Write the decisions down, one rule per file, linked to the features they govern, and every workflow can judge against the project's own choices instead of taste:

- **triage** closes a request a decision rules out by linking the decision, and routes an open question to where it belongs;
- **design** settles what someone is about to build, with the maintainer deciding, and writes the decision down;
- **develop** reads the decisions that govern what it touches, and stops at a choice nobody made;
- every change carries a **ledger**: the decisions it follows, the ones it contradicts, the choices it adds;
- **review** checks the ledger and looks for what it missed, and a **risk label** tells the maintainer where judgment is actually needed.

Understanding comes before throughput. The agent drafts and checks; people decide.

## Product philosophy

The maintainer defines the project's direction and commitments. The plugin makes those choices easier to execute, verify and carry forward. Six principles guide its development:

- **The process belongs to the project.** Respect its philosophy, stack, governance and strategy; offer useful defaults where needed.
- **Autonomy operates within a clear agreement.** Carry authorized work through and ask when a new decision is needed.
- **Trust is built on evidence.** Verify premises and delivered results; keep uncertainty and accepted risk visible.
- **Knowledge accumulates in the project.** Preserve canonical decisions and run history so work can continue across sessions.
- **Attention follows risk.** Match investigation, testing and coordination to the impact of the work.
- **Judgment is spent on what is new.** Settled choices are written down so review concentrates on the choices nobody has made yet.

The plugin requires honest evidence and respect for authority, recommends maintenance practices, and lets the repository define its policies. Read [PRINCIPLES.md](PRINCIPLES.md) for that distinction and how it should adapt to different projects. [VISION.md](VISION.md) describes the product's purpose, intended experience and architectural direction; the original market research is in [research/](research/oss-maintainer-landscape.md).

## Decision records in one minute

```
decisions/
  D-001-provider-parity.md        one settled decision: a rule, its reasons, what it refines
  D-004-hot-swap-defaults.md      refines: [D-001]
  INDEX.md                        generated; never edited by hand
features.json                     what the product does, as a tree; governed_by links decisions
```

- A decision is written **in the PR that makes the choice**, and is **immutable once active**: changing your mind is a new file that `supersedes` the old one.
- Links point back only, and decisions and features are linked in one place (`features.json`), so nothing goes stale on one side.
- An open question is **not** a decision. It lives in a Discussion while nobody will build it, and in a `needs-design` issue once someone will.
- How would you notice it was lost? A feature disappears from the list of things the product does; a decision breaks only in a concrete case.

`decisions.py check` validates the format, the links and the feature map, and with `--base` refuses an edit to an active decision; `index` regenerates the index; `impact` walks from a decision to the features it governs, or from a feature to every decision that applies to it. Standard library only, no CLI to install. The format is in [skills/decisions/references/format.md](plugins/oss-maintainer/skills/decisions/references/format.md), and `decisions` can draft the first records of a project that has none.

## Status

Version 0.6.0. Skills:

| Skill | Purpose | Invocation |
|---|---|---|
| `init` | Bootstrap, check and upgrade `.maintainer/`; scaffold `decisions/`; readiness per capability | explicit only |
| `decisions` | Read, write, supersede and check decision records and the feature map; adoption and audit flows | model or explicit |
| `triage` | Classify open issues into the project's outcomes against its decisions, one confirmed verdict at a time | explicit only |
| `design` | Settle a `needs-design` issue with the maintainer, record the decisions, rewrite it as a spec | explicit only |
| `develop` | Implement a ready issue inside the decisions that govern it, with the ledger filled | explicit only |
| `open-pr` | Audit the staged diff, commit, open the PR with the ledger and the risk label, follow its review | model or explicit |
| `review-pr` | Review a pull request against the project's decisions and rules; the maintainer decides what to post | explicit only |
| `release` | Orchestrate a release behind human gates (`app-docker`, `pypi-library`, `custom` archetypes) | explicit only |
| `process-discussions` | Facilitate the GitHub Discussions queue; every reply approved before posting | explicit only |
| `smoke-e2e` | Run the product journey on a running instance and give a GO / NO-GO verdict | model or explicit |
| `plugin-feedback` | Open an issue on this repository about a skill, never editing the installed plugin | model or explicit |

"Explicit only" means the model never auto-selects the skill: `disable-model-invocation` in
Claude Code and `policy.allow_implicit_invocation: false` in Codex. `smoke-e2e` also ships as a
Claude Code subagent so `release` can delegate the gate; Codex runs the skill directly.

## Install

Claude Code:

```
/plugin marketplace add lfnovo/oss-maintainer
/plugin install oss-maintainer@oss-maintainer
```

Codex:

```bash
codex plugin marketplace add lfnovo/oss-maintainer
codex plugin add oss-maintainer@oss-maintainer
```

Skills are invoked as `/oss-maintainer:<skill>` in Claude Code and as `$<skill>` in Codex. Every skill that changes public state runs only on explicit invocation.

## Using it in a repository

Run `init` inside a checkout. It reads the `Makefile`, the workflows, `AGENTS.md`, the changelog and the package manifests, proposes a `.maintainer/` profile with `TODO` markers for what it could not derive, and reports which capabilities are ready. Skills that only read (for example `review-pr`) work without a profile; anything that mutates public state requires one.

When the repository has no `decisions/`, `init` offers to scaffold it, and `decisions` drafts the first records from the architecture documents, closed issues and the code, for the maintainer to accept one by one. Everything else works without them; the ledger and the risk label simply say the repository has no decision records yet.

Optional canonical instruction migration is available through `init`: preview root and nested changes, resolve conflicts, then apply the reviewed plan. Ordinary adoption preserves existing instruction structure.

The profile format is documented in [docs/profile-reference.md](docs/profile-reference.md), with the rationale in [VISION.md](VISION.md#a-shared-engine-and-a-repository-owned-profile). Only `profile.toml` is mandatory; skills that only read work without a profile and say which policies they assumed.

## How it works

1. **Profile, not prompts.** `init` reads what the repository already declares (Makefile, workflows, `AGENTS.md`, changelog, package manifests) and proposes `.maintainer/profile.toml` with the archetype, the canonical commands, the gates and, above all, the *distribution trigger*: the first action that can start public distribution. Anything it cannot derive stays `TODO`; anything it derived but you have not confirmed stays `CONFIRM:`.
2. **Invariants in the engine, policies in the profile.** Checking premises against the code, showing evidence, respecting authorization and verifying results in the external system are the shared guarantees. The profile declares supported project choices: triage states, Discussion outcomes, release gates and public language. Release changes can follow the repository process, require PRs or use authorized direct commits; guarantees and project choices are described in [PRINCIPLES.md](PRINCIPLES.md#what-we-require-recommend-and-leave-to-the-repository).
3. **Human gates with scope.** Every check ends as `passed`, `failed`, `not-run` or `not-applicable`; a gate is GO only when every mandatory check passed. A GO names the candidate (commit, digests) and lapses when it changes. The distribution trigger runs only after the GO, never before, even when it is a `make tag` that pushes.
4. **Decisions before diffs.** Design, development and review read the decisions that govern the touched features (`decisions.py impact`), every PR states what it follows, contradicts or adds, and the risk label (`low-risk`, `needs-judgment`, `breaks-decision`, renamable in `[labels]`) follows from that ledger. Contradicting a decision blocks the change until the decision is superseded, openly, in a file of its own.
5. **Resumable runs, without ceremony.** Releases and smoke runs write one record under `.maintainer/state/runs/` as the work happens and consult external results on resumption. The record is a result of the work, never a condition for continuing it: four commands (`new`, `set`, `show`, `finish`) cover a release, approvals are kept in the maintainer's words, only the publication approval binds mechanically to the exact candidate, and evidence is reused with a written rationale when its inputs did not change. `show` and `finish` apply one completion rule and name the same outstanding items. Older records remain readable without fabricated history.

A minimal profile for a PyPI library:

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

## Layout

```
.claude-plugin/marketplace.json     Claude Code catalog
.agents/plugins/marketplace.json    Codex catalog
.agent-smith/index.json             component graph, adapters, accepted gaps
plugins/oss-maintainer/
  .claude-plugin/plugin.json        Claude manifest
  .codex-plugin/plugin.json         Codex manifest (skills: ./skills/)
  skills/<name>/SKILL.md            canonical skills, shared by both harnesses
  agents/smoke-e2e.md               Claude subagent adapter
  evals/                            fixtures, eval cases, Codex parity checklist and runner
docs/profile-reference.md           generated profile documentation
PRINCIPLES.md                       product values and repository autonomy
VISION.md                          workflow design and implementation direction
scripts/bump.py                     the only way the version changes (four files)
scripts/rebuild_index.py            regenerates the agent-smith index from disk
scripts/render_docs.py              regenerates docs/profile-reference.md
tests/                              deterministic tests (pytest, Python 3.11+)
```

## Maintaining

- Edit skills under `plugins/oss-maintainer/skills/` only; there are no copies to keep in sync.
- Bump the version with `python3 scripts/bump.py <version>`; CI fails when the four version fields disagree.
- Rebuild the index with `python3 scripts/rebuild_index.py` after adding or removing components.
- Validate: `python3 -m pytest`, `claude plugin validate .`, and the agent-smith validator (`validate_repository.py .`). Scenario evals: `claude plugin eval plugins/oss-maintainer --scaffold` (early access); Codex parity: `plugins/oss-maintainer/evals/parity/run-codex.sh`.
- Releases are tagged `oss-maintainer--v<version>` with `claude plugin tag --push`, so marketplaces can pin by `ref`.

## Feedback

Something misbehaved or could be better? Run `/oss-maintainer:plugin-feedback` (Claude Code) or `$plugin-feedback` (Codex): it drafts an issue for this repository with the skill, the harness, the readiness table and redacted evidence, and files it after your approval.

## Boundaries

`oss-maintainer` covers the life of a change on GitHub: decisions, intake, design, development, pull requests, review, release, community and the smoke gate. Project management, roadmaps, other issue trackers and organization-specific conventions belong to complementary plugins, which can build on this one; `oss-maintainer` depends on no other plugin.

## License

MIT.
