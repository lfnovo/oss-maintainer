# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.9.3] - 2026-12-25

What the review of podcast-creator found in the files that `setup` copies (#54). Repositories
that hold a copy of `decisions.py` or the Cubic template get the new version with `setup`.

### Fixed
- `decisions.py check` warns when a glob in the feature map finds nothing, such as `nope/**`.
  `[` in a path is literal, so folders named `[id]` work.
- `decisions.py check` reports a record without its Context or Decision section as an error.
- `decisions.py impact` reports broken links between records and features, and records without
  their Context or Decision, and exits 1.
- `decisions.py check --base` keeps superseded records too: removing one, or giving its number
  to another decision, is an error. Without a feature map, `check` still passes and says so.
- The Cubic template no longer ignores `CHANGELOG.md`, which `REVIEW.md` asks reviewers to
  check. `check_standard.py` marks a configuration that still ignores it as outdated.
- `decisions.py` passes a type check, so a repository that runs `mypy .` in CI can hold the copy.

## [0.9.2] - 2026-12-25

What the first real `setup`, on Content Core, left for the maintainer to notice.

### Added
- `check_standard.py` compares `.maintainer/release/` when it exists: a runbook of 5,000
  characters or more is marked for review, and a coverage table whose columns differ from the
  template is outdated. `[standard.skip]` accepts both files.
- `validate_profile.py` warns when the package or image gate only builds, such as `uv build`,
  because that does not check the declared surfaces. The release stays ready.

### Changed
- `setup` cuts the files already in `.maintainer/` like the guides, looks for the same fact in
  the runbook, the gotchas, the profile and `AGENTS.md`, and says the merge order of PRs that
  build on each other.
- The runbook template asks what counts as breaking, minor or a fix, and what the gate in the
  profile does not check.

## [0.9.1] - 2026-12-25

Repositories that hold a copy of `decisions.py` get this version with `setup`, or with
`check_standard.py --write`.

### Fixed
- `decisions.py impact` exits 1 when the records or the feature map have errors. It printed
  them and exited 0 (#51).
- `decisions.py check --base` reports a feature map that existed at the base and was removed.
  A repository that never had one still passes (#51).
- `decisions.py check --base` accepts superseding a decision whose status is quoted (#51).
- `decisions.py index` and `impact` say that the decisions folder does not exist and exit 2,
  instead of a traceback or "unknown id" (#51).
- The help of `decisions.py` points to the `README.md` of the decisions folder, which a copy
  has beside it, and says what each exit code means (#51).

## [0.9.0] - 2026-12-25

After updating, run `setup` in each repository: it shows what the new version changes there.

### Added
- **The standard**: a short set of files, each with one job (`AGENTS.md`, `ARCHITECTURE.md`,
  `CONTRIBUTING.md`, `REVIEW.md`, `decisions/`, `docs/`, `.maintainer/`). `setup` compares a
  repository with it, in any state, interviews the maintainer briefly and delivers the
  difference in PRs. Text shared by all repositories is marked and kept current; the rest is
  never touched. `[standard.skip]` in the profile records what a project leaves out and why.
- `check_standard.py` makes that comparison and can run in CI.
- `develop`, `open-pr` and `review-pr` read the repository's `REVIEW.md`.
- `[upstreams]` accepts `owner/name`, not only a local path.
- This repository follows its own standard, with 14 decision records.

### Changed
- **Breaking:** `init` is now `setup`. Claude Code already has an `/init` that writes a
  `CLAUDE.md`.
- Every skill was rewritten to say the outcome and the guardrails instead of the procedure;
  the text an agent can load is less than half of what it was.
- `decisions/INDEX.md` is a short list. Run `decisions.py index` once, or its `--check` fails.
- The coverage table, the evidence and the GO of a release live in its PR, or in a draft
  release when the project commits directly.

### Removed
- **Breaking:** the local run records in `.maintainer/state/`, `run_record.py` and the smoke
  report field `[smoke].report_path` (#49). Before deleting the folder, `setup` looks for
  anything still useful in it.
- **Breaking:** `.maintainer/profile.local.toml`. Move what is still needed to `profile.toml`;
  the validator warns while the file exists.
- `[project].commands_doc`, the maintenance log, `migrate_instructions.py` and
  `docs/profile-reference.md`, replaced by the standard and by `profile-schema.md`.
- `PRINCIPLES.md`: its rules are decision records now, and the rest is in `VISION.md`.

### Fixed
- `decisions.py impact` no longer hangs when a feature map has a cycle, and `check` reports it.
- `decisions.py check` reports a malformed feature map, or a file it cannot read, instead of
  stopping with a traceback.

## [0.8.0] - 2026-12-22

### Added
- `review-pr` proposes a destination for every finding that does not block the merge (#45):
  a quick fix on the PR branch, a follow-up issue, a discussion, or drop with a reason. The
  report carries a draft for each proposed issue or discussion (title, evidence with
  permalinks to the base or merge commit, suggestion), and problems the PR exposes but did
  not cause are reported as pre-existing findings. Applying the decision now includes filing
  the agreed follow-ups, opening the ones that depend on the merge after it, and linking
  their URLs on the PR, so nothing the review found stays only in the session.

### Fixed
- `decisions.py check --base` with a ref that is not a commit in the clone (a typo, or a
  shallow CI clone without the base) is an error. It used to pass silently, as if the
  decisions directory had not existed at the base, so no active decision was checked.
- `decisions.py check --base` reads an `Amends: D-NNN` line anywhere in a commit message,
  not only in git's trailer block, so a blank line before `Co-Authored-By:` no longer hides
  the declaration. The error for an undeclared edit names both ways to declare it, and a
  failure to read `base..HEAD` says the declarations were not read. `format.md` says which
  declaration the script reads and which the reviewer reads, and that the `needs-judgment`
  label and the maintainer's acceptance, not the declaration, are the guard (review of #44).

## [0.7.0] - 2026-12-22

### Added
- `decisions` distinguishes **amend** from **supersede** (#43). A decision whose choice stays
  but whose wording is calibrated (scope narrowed or clarified, an alternative or a
  consequence added) is edited in place and stays active, instead of being replaced by a new
  file. `decisions.py check --base` accepts the edit when a commit in `base..HEAD` carries an
  `Amends: D-NNN` trailer or `--amends D-NNN` is passed, reports it as a warning, and still
  errors on an undeclared edit or on an amended decision whose status changed. The PR ledger
  gains an **Amends** line (labelled `needs-judgment`), and `review-pr` judges whether a
  declared amendment is a calibration or a reversal in disguise, which must still be a
  supersede.

## [0.6.0] - 2026-12-21

### Added
- `init` proposes the **Decisions** section of the PR template when the repository has
  decision records or is getting the scaffold: it adds the section to an existing template
  and creates `.github/pull_request_template.md` when there is none. An existing profile is
  completed the same way. Until now the section was only a suggestion in the adoption flow.

## [0.5.0] - 2026-12-19

### Changed
- `release` reads the extras of a PyPI library from `[project.optional-dependencies]` in
  `pyproject.toml` instead of `[artifacts.pypi].extras`, so an extra added to the project is
  checked without a profile edit (#38). `[artifacts.pypi].extras` stays as an override for
  metadata that is not static PEP 621; new `[artifacts.pypi].extras_skip` excludes an extra
  with a reason. The validator lists the derived extras, warns when the profile restates or
  drops a declared extra, blocks on a listed extra the project does not declare, and warns
  when the project's own gate script never names an extra. `extras = []` in an existing
  profile now derives every extra, with a warning. `review-pr` checks that a new
  optional-dependency group is exercised by the project's gate.
- `decisions` skill says what a decision is and at what level it is written (#36). Three
  kinds of knowledge get three homes: a decision (a product principle) in `decisions/`, a
  code convention in `ARCHITECTURE.md`, the code map in `AGENTS.md`. A decision states the
  invariant, not the mechanism (no function names, file names or signatures), with a test:
  if a refactor that changes no choice would contradict the text, it describes mechanism.
  A decision does not enumerate features, holds one choice and only its settled part, and
  names a real alternative. The template example is now at the invariant level.
- Adoption sorts each candidate into decision, convention or code map before drafting, no
  longer converts a document of principles wholesale, checks every draft against the code
  and presents the counterexamples, and walks through the decisions with the maintainer one
  at a time (#36, #34). It suggests more than one search for declined work (#34).
- Adoption marks an unknown reason as unknown instead of writing a plausible one, follows
  delegated work (an external engine, service or subprocess) when it checks a draft against
  the code, and may renumber the set until the adoption PR merges. An adoption PR carries
  one **Adoption** line in place of the three ledger lines.
- Adoption and `init` check that the risk labels exist on GitHub and propose creating the
  missing ones; `init` on an existing profile proposes what is missing instead of treating
  only the fresh case (#34).
- `review-pr` reviews a decision file a PR adds as text: decision or convention, invariant or
  mechanism, contradicted by the code or not (#36).

### Fixed
- `plugin-feedback` reads the labels back after creating the issue and tells the reporter
  when `plugin-feedback` could not be applied, which is what GitHub does, silently, for
  accounts without write access (#35). An issue form applies the label for issues opened
  from the web.

## [0.4.0] - 2026-12-17

The plugin now covers the whole life of a change around one idea: the code says what the
project is, decision records say what it should be. Design, development and opening PRs move
in from the Supernova plugins, generalized, so every workflow judges against the same
decisions.

### Added
- `decisions` skill: the decision-record format (one immutable file per decision, links
  back only, `active`/`superseded`), the feature map (`features.json`, the only place
  decisions and features are linked), the three destinations of a design choice (decision
  file, Discussion, `needs-design` issue), the PR ledger (follows / contradicts / new) and the
  risk labels, plus adoption and audit flows.
- `decisions.py` (standard library): `check` validates format, links, the feature map and,
  with `--base`, that no active decision was edited or removed; `index` generates
  `decisions/INDEX.md`; `impact` walks from a decision to the features it governs or from a
  feature to every decision that applies to it.
- `design` skill: settles a `needs-design` issue with the maintainer and records the outcome
  as decision records and a spec.
- `develop` skill: implements a ready issue inside the decisions that govern it, stops at a
  choice nobody made, and hands over to `open-pr` with the ledger.
- `open-pr` skill: audits the staged diff for secrets and personal data, commits, opens the PR
  with the ledger and the risk label, follows the review; attribution follows
  `[comms].agent_attribution`.
- Profile: `[decisions].dir` and `[decisions].features`; `[labels].low_risk`,
  `[labels].needs_judgment` and `[labels].breaks_decision`.

### Changed
- `review-pr` checks the PR's decision ledger, answers the three questions (does each
  "follows" hold, what does it contradict without saying, what choice does no decision
  cover), verifies that cited decisions exist and runs `decisions.py check --base` on changes
  to the records; a recurring finding becomes a candidate decision.
- `triage` checks requests against the active decisions, closes what a decision rules out by
  linking it, and keeps open questions with no implementer out of `needs-design`.
- `process-discussions` answers needs that a decision already settles, and a thread that
  settles a choice ends as a decision record in the implementing PR.
- `init` detects `decisions/` and `features.json`, offers to scaffold them, and proposes the
  risk labels.
- The optional `.maintainer/decisions.md` template is now `maintenance-log.md`, so the log of
  maintenance choices does not collide with the decision records; existing files keep working.
- `VISION.md` widens the product boundary to design and implementation; `PRINCIPLES.md` adds
  a sixth principle, "Judgment is spent on what is new"; the README explains the philosophy.

## [0.3.0] - 2026-09-06

Simplifies the release and setup protocol after the first real release run with the plugin
(#25): the same guarantees, far less ceremony.

### Changed
- One release record, four commands. `run_record.py` is now `new`, `set`, `show`, `finish`
  (record schema 3). Approvals are recorded in the maintainer's words; only the publication
  approval binds mechanically to the exact candidate (commit, version, trigger, digests).
  No execution counting, reservations, limits or expiry bookkeeping (#25).
- One completion rule shared by `show` and `finish`: a mandatory check blocks until it is
  `passed` with evidence or waived by a recorded decision; optional checks and observations
  never block, and both commands name the same outstanding items (#25).
- Evidence reuse with a written rationale (`set --reuse-from`) when the tested inputs did not
  change; the original execution and its timestamp are preserved, never rewritten (#25).
- The fifteen release phases become six steps, and the executable test plan, the owner's
  checklist and the gate table become one coverage table with real probes, observable success
  and an environment preflight, produced with the first proposal and reused up to the GO (#25).
- `init` drafts from the evidence with `CONFIRM:`/`TODO` markers and presents the complete
  configuration and readiness once; check mode proposes all edits in one message (#25).
- Generated documents stop repeating policy: the runbook owns the release sequence and
  references the profile fields, the test-matrix template seeds the coverage table, and the
  `.maintainer` README says where each kind of fact lives (#25).
- The owner's manual checks gate is named `owner-checks`; `bucket-c` is still accepted as its
  legacy name.
- PRINCIPLES and VISION state that the record is a result of the work and never a condition
  for continuing it, that publication is the one gate that always asks, and that ceremony is
  judged by its total cost on a whole release.

### Fixed
- The `pypi-library` gate builds from a temporary worktree of the candidate commit, prints
  what the working tree would have added, copies the artifacts back to `dist/` and inspects
  sdist entries against tracked files, so an untracked file cannot enter a local artifact (#25).
- `release` resolves once which Python 3.11+ runs the bundled scripts and reuses it, and waits
  for the actual prerequisite before starting a dependent verification (#25).

### Compatibility
- Profile schema remains 1. Run-record schema 1 and 2 files are read without rewriting;
  phases are kept as history, checks and approvals are mapped conservatively, and the first
  `set` upgrades the file. The old `update`, `authorize`, `candidate`, `digest`, `latest`,
  `pending`, `revalidate`, `permissions` and `consume` subcommands are gone.

## [0.2.0] - 2026-09-05

### Added
- Optional reviewed migration from root/nested CLAUDE.md to canonical sibling AGENTS.md,
  preserving content, scope and references; conflicts and stale plans block application (#17).
- Record schema 2 with explicit source/artifact dependencies, atomic artifact gate registration,
  action-scoped approvals, execution limits and evidence revalidation events (#18, #19, #20).
- Project-selected PR/direct contribution paths and versioning conventions, custom triage,
  and independent reviewed-batch settings for review and Discussions (#22).
- Evergreen product vision and five design principles, plus regression scenarios for project
  agreements, instruction migration and evidence continuity.

### Fixed
- Preserve unaffected source evidence when artifact metadata is added, while invalidating
  checks for replaced artifacts and maintaining exact-candidate publication approval (#18).
- Reject malformed command records atomically, retain repeated commands and original execution
  provenance, and distinguish later revalidation from actual execution (#19).
- Keep merge/test permissions within their actual scope across candidate changes; track usage
  and expiry without transferring those permissions to publication (#20).
- Validate required delivery obligations before completion and keep optional retrospective
  work separate; old records remain readable without inferred delivery success (#21).
- Turn risk matrices into executable plans with discovered commands, resources, responsible
  actors, limits, timing and gate disposition; retain canonical and mandatory checks (#23).
- Reconcile workflow instructions with project governance and session resumption, and reject
  contradictory mandatory/nonblocking gate configuration (#22).

### Compatibility
- Profile schema remains 1; new settings are optional. Run-record schema 1 is read conservatively
  and upgraded additively on mutation. `finish --verdict GO` now validates delivery completion;
  publication permission is recorded separately with `authorize`.

## [0.1.1] - 2026-09-05

### Fixed
- Keep publishing merges, including release fix merges, behind candidate-scoped GO; require
  a verifiable pre-merge identity or report the workflow unsupported (#2).
- Reconcile Docker publication with the release gates: explicit RC staging approval,
  separate immutable prerelease references, and no reuse of distributed final versions (#3).
- Isolate PyPI wheel and registry smokes from the source checkout and inherited Python path (#4).
- Reject unresolved nested markers, empty required fields, missing shared identity and invalid
  consumed label/contribution settings in capability readiness reports (#5).
- Return structured diagnostics for invalid TOML field/container types, including temporal
  values in JSON output, instead of crashing the profile validator (#6).
- Bind release approvals to version, commit and digests; supersede old evidence and clear
  terminal status on candidate changes, keeping published observations separate (#7).
- Derive the workflow to watch from the selected publication trigger, exclude build-only
  Docker steps, and expose ambiguous/conditional workflow detection (#8).
- Paginate Discussion queues, comments and nested replies independently; report interrupted
  reads as incomplete before making facilitation decisions (#9).
- Remove the unsupported `--state all` argument from precedent searches (#10).
- Separate pre-GO manual checks from post-publication verification and collect credits from
  the candidate SHA without depending on a future release tag (#11).

## [0.1.0] - 2026-09-05

### Added
- First release of the `oss-maintainer` plugin for Claude Code and Codex: a generic engine
  for maintainers of open-source projects, driven by a per-repository `.maintainer/` profile.
  Skills: `init` (bootstrap and validate the profile), `triage`, `review-pr`, `release`
  (orchestration behind human gates, `app-docker` and `pypi-library` archetypes),
  `process-discussions`, `smoke-e2e` and `plugin-feedback` (files an issue on this repository);
  a Claude subagent adapter for `smoke-e2e`.
- Profile schema v1, deterministic profile validator and repository detection scripts,
  fixture repositories, scenario tests and eval cases.

### Changed
- Renamed from `open-notebook-mgmt` / `on-maintainer`: the Open Notebook specifics that lived
  inside the skills now belong to that repository's `.maintainer/` profile.
