# Profile reference

Generated from the plugin's schema reference (`plugins/oss-maintainer/skills/init/references/profile-schema.md`) and readiness reference. Edit those files, then run `python3 scripts/render_docs.py`.


The single specification of the per-repository profile read by every `oss-maintainer`
skill. `skills/init/scripts/validate_profile.py` enforces it; this file explains it.

## Contents

- [Conventions](#conventions)
- [Tables and fields](#tables-and-fields)
- [Capabilities and what they require](#capabilities-and-what-they-require)
- [Local overlay](#local-overlay)
- [Companion files](#companion-files)

## Conventions

- `schema_version = 1` at the root. The engine refuses other values; `init` proposes upgrades.
- **Every path is relative to the repository root**, including paths into `.maintainer/`
  (write `.maintainer/triage.md`, never `triage.md`). Absolute paths are errors.
- **Markers.** A string value equal to or starting with `TODO` means "not known yet" and
  blocks the capability that needs the field. A value starting with `CONFIRM:` carries a
  detected proposal (for example `distribution_trigger = "CONFIRM: make tag"`); skills use
  the value after the colon only for analysis and ask for confirmation before any mutation.
  Markers inside consumed lists/tables also block their dependent capability and are
  reported by leaf path. Required strings and path values cannot be empty or whitespace.
  Every selected capability validates shared project identity and communication settings;
  unrelated optional capabilities do not block a read-only operation.
- **References, not copies.** Invoking a canonical target (`make test`, `npm run build`) in
  `[commands.*]` is a reference. Copying what the target does is duplication; keep the
  implementation in the `Makefile` or `AGENTS.md`, and point to it with `commands_doc`.
- **Policies live here; preferences live in the overlay.** Gates, states, close criteria,
  graduation rules and public language are shared policy. URLs, local checkouts and the
  interaction language are preferences (see [Local overlay](#local-overlay)).
- Unknown tables and fields are warnings, never errors, so a profile can carry data for
  tools other than this plugin.

## Tables and fields

| Table.field | Type | Required by | Preset / default | Validation |
|---|---|---|---|---|
| `schema_version` | int | all | 1 | must be 1 |
| `[project].name` | str | all | | non-empty |
| `[project].repo` | str | all | | `owner/name` |
| `[project].artifact` | enum | release | `unknown` | `app-docker`, `pypi-library`, `npm-package`, `custom`, `unknown`; `unknown` leaves release incomplete |
| `[project].commands_doc` | path | init (informational) | `AGENTS.md` when present | exists |
| `[commands.<name>].run` | str | release (`validator` required) | | non-empty |
| `[commands.<name>].cwd` | path | | `.` | directory exists |
| `[commands.<name>].timeout` | duration | | `10m` | `^\d+[smh]$` |
| `[contributing].conventions` | path | PR-opening flows | `CONTRIBUTING.md` when present, else engine fallback | exists when set |
| `[release].process_doc` | path | release (optional) | | exists when set |
| `[release].change_delivery` | enum | release (optional) | `repository` | `repository` (discover process, PR fallback), `pr`, `direct`; never overrides protections or publication GO |
| `[release].versioning` | enum | release (optional) | `semver` | `semver`, `repository` (requires process_doc) |
| `[release].changelog` | path | release | `CHANGELOG.md` | exists |
| `[release].version_files` | paths | release | | non-empty, every file exists |
| `[release].lock_command` | str | release (optional) | | |
| `[release].distribution_trigger` | str | release | | non-empty, no `TODO`; the first action that can start public distribution, confirmed by the maintainer |
| `[release].publish_workflow` | path | release (optional) | | exists when set |
| `[release].latest_promotion` | str | release (optional) | | free text: how the rolling channel moves |
| `[release].notes_source` | path | release (optional) | | exists when set |
| `[release].consumer_surfaces` | list | release (optional) | | what a breaking change can break: public exports, CLI flags, MCP tools, config keys |
| `[release.gates].mandatory` | list | release | `["validator"]` | each name is a `[commands.*]` key or one of `image-gate`, `package-gate`, `owner-checks` (the owner's manual checks; `bucket-c` is the legacy name), `notes-approved`, `security-alerts` |
| `[release.gates].optional` | list | release | `[]` | same resolution; reported with a status, never skipped silently |
| `[release.gates].not_gates` | list | release (optional) | `[]` | checks that produce signal but never block; cannot overlap mandatory |
| `[release.gates].alerts_policy` | str | release (optional) | | free text |
| `[release.gates].merge_own_prs` | enum | release | `ask-once-per-session` | `ask-once-per-session`, `ask-once-per-run`, `always-ask`, `never` |
| `[artifacts.docker].registries` | list | release if `app-docker` | | non-empty |
| `[artifacts.docker].variants` | list | | `[""]` | image name suffixes |
| `[artifacts.docker].platforms` | list | | | expected architectures |
| `[artifacts.docker].dev_tag` | str | | | rolling tag testers use |
| `[artifacts.docker].gate` | str | release if `app-docker` | | the fresh + upgrade image gate command |
| `[artifacts.docker].identity` | str | | `manifest-digest` | what is recorded and compared per registry and variant |
| `[artifacts.pypi].package` | str | release if `pypi-library` | | distribution name on the index |
| `[artifacts.pypi].gate` | str | release if `pypi-library` | | build + clean-room install command |
| `[artifacts.pypi].surfaces` | list | | `["library"]` | `library`, `cli`, `mcp` |
| `[artifacts.pypi].extras` | list | | derived from `pyproject.toml` | override for metadata that is not static PEP 621 (Poetry, a dynamic `setup.py`); when `[project.optional-dependencies]` exists, leave it out so every extra is checked |
| `[artifacts.pypi].extras_skip` | table | | `{}` | extra → reason, for extras the release machine cannot or should not install (dev-only, GPU, platform-locked); the reason goes in the run record |
| `[artifacts.pypi].install_check` | str | | | import or command that proves a bare install works |
| `[artifacts.pypi].identity` | str | | `sha256` | of the wheel and sdist |
| `[artifacts.npm].package` | str | release if `npm-package` | | placeholder archetype in v1 |
| `[labels].needs_triage` … `[labels].bug` | str | triage, release | same names as the keys | canonical → real label names; existence checked live |
| `[labels].low_risk`, `[labels].needs_judgment`, `[labels].breaks_decision` | str | review-pr, open-pr (optional) | `low-risk`, `needs-judgment`, `breaks-decision` | the risk labels the decision ledger implies |
| `[triage].preset` | enum | triage | `maturity-ladder` | `maturity-ladder`, `custom`; custom requires rules and explicit assignable states |
| `[triage].assignable` | list | triage | `["close", "needs-design", "ready"]` | subset of the preset states plus `extra_states` |
| `[triage].extra_states` | table | triage | `{}` | name → meaning, for states the preset lacks |
| `[triage].rules` | path | triage | `.maintainer/triage.md` | exists when set |
| `[triage].batch_approval` | enum | triage | `one-at-a-time` | `one-at-a-time`, `allowed` |
| `[review].batch_approval` | enum | review-pr (optional) | `one-at-a-time` | `one-at-a-time`, `allowed`; every proposal and text must be visible |
| `[review].docs` | paths | review-pr (optional) | found by function | each exists |
| `[review].reviewers` | list | review-pr (optional) | `[]` | AI reviewers whose findings are read as hypotheses |
| `[decisions].dir` | path | review-pr, triage, design, develop (optional) | `decisions` | exists when set; the decision records |
| `[decisions].features` | path | same (optional) | `features.json` | exists when set; the feature map |
| `[discussions].batch_approval` | enum | process-discussions (optional) | legacy triage setting, then `one-at-a-time` | `one-at-a-time`, `allowed` |
| `[discussions].categories` | table | process-discussions | | name → GraphQL id, non-empty; absent table means the capability does not apply |
| `[discussions].regenerate` | str | process-discussions (optional) | | command that lists category ids again |
| `[discussions].public_anchors` | paths | process-discussions (optional) | | documents replies may cite |
| `[discussions].never_cite` | list | process-discussions (optional) | | paths or names that must never appear in public text |
| `[discussions].graduation` | enum | process-discussions | `pull` | `pull` (an Issue is born when someone will build), `push` |
| `[discussions].close_on` | list | process-discussions | `["answer", "graduated-work-landed"]` | subset of `answer`, `graduated-work-landed`, `never` |
| `[smoke].api_url` | str | smoke-e2e | | absent `[smoke]` table means the capability does not apply |
| `[smoke].frontend_url` | str | smoke-e2e (optional) | | |
| `[smoke].journey` | path | smoke-e2e | `.maintainer/smoke/journey.md` | exists |
| `[smoke].mandatory_surfaces` | list | smoke-e2e | `["api"]` | subset of `api`, `ui`, `db`; a mandatory surface that cannot run blocks GO |
| `[smoke].report_path` | path | smoke-e2e | `.maintainer/state/smoke-report.md` | |
| `[smoke].poll_interval`, `[smoke].step_timeout` | duration | smoke-e2e (optional) | `5s`, `5m` | |
| `[comms].owner_language` | str | all | `en` | language of the interaction |
| `[comms].public_language` | str | all | `en` | language of everything posted publicly |
| `[comms].agent_attribution` | enum | all | `none` | `none`, `disclaimer` |
| `[channels].announce` | list | release (optional) | `[]` | where the owner posts announcements; texts are delivered, never posted |
| `[upstreams].<name>` | path | optional | `{}` | local checkouts of libraries the project depends on; a missing path is a warning |

## Capabilities and what they require

| Capability | Required | Status when the profile is missing |
|---|---|---|
| `init` | `schema_version`, `[project].name`, `[project].repo` | incomplete |
| `release` | `[project].artifact` ≠ `unknown`, `[commands.validator]`, `[release].changelog`, `[release].version_files`, `[release].distribution_trigger`, the archetype table | incomplete |
| `triage` | nothing (presets); `[triage].rules` must exist when set | ready, read-only mode |
| `review-pr` | nothing | ready, read-only mode |
| `process-discussions` | `[discussions].categories` | incomplete; not applicable when the table is absent |
| `smoke-e2e` | `[smoke].api_url`, `[smoke].journey` | incomplete; not applicable when the table is absent |

Statuses: `ready`, `needs-confirmation` (a `CONFIRM:` value is pending), `incomplete`
(something required is missing, invalid or `TODO`), `not-applicable`.

## Local overlay

`.maintainer/profile.local.toml` is gitignored and exists for what differs between machines
and people. The engine merges it only into these fields and tables:

- `[smoke].api_url`, `[smoke].frontend_url`
- `[comms].owner_language`
- `[project].commands_doc`
- `[upstreams]` (whole table)
- `[channels]` (whole table)

Anything else in the overlay is reported and ignored: a local file never weakens a shared
policy silently. The effective profile, with the overlay differences, is printed at the start
of every run and stored in the run record.

## Companion files

| File | Purpose | Read by |
|---|---|---|
| `.maintainer/README.md` | what the directory is, for humans; distinct from a `MAINTAINERS` list | people |
| `.maintainer/PROFILE.md` | scope (own / do not own), tone, what must never be cited | every skill that writes public text |
| `.maintainer/gotchas.md` | fragile areas and known issues, fed by retros | release, review-pr |
| `.maintainer/triage.md` | repository-specific triage rules beyond the preset | triage |
| `.maintainer/release/runbook.md` | the release sequence and policy; commands stay referenced from the profile | release |
| `.maintainer/release/test-matrix.md` | the recurring risks, seed of each release's coverage table | release |
| `.maintainer/smoke/journey.md` | the product journey the smoke skill executes | smoke-e2e |
| `.maintainer/maintenance-log.md` | append-only log of maintenance decisions: release, labels, gates, Discussions policy (optional; older profiles call it `decisions.md`) | release, process-discussions |
| `.maintainer/state/` | gitignored run records and reports | every skill, on resumption |


---

# Readiness report


`init` ends every run, and every other skill starts, with a readiness report per capability.
It is produced by `scripts/validate_profile.py` (`--json` for machines, plain text for people).

## Format

```
capability             status               details
init                   ready
release                needs-confirmation   confirm release.distribution_trigger
triage                 ready                assumed triage: maturity-ladder preset, one-at-a-time approval
review-pr              ready                assumed review.docs: found by function
process-discussions    not-applicable
smoke-e2e              incomplete           missing smoke.api_url; TODO smoke.journey
```

## Statuses

| Status | Meaning | What a skill does |
|---|---|---|
| `ready` | every required field is present and valid | proceeds |
| `needs-confirmation` | a `CONFIRM:` value is pending | uses the proposal for analysis, asks before any mutation that depends on it |
| `incomplete` | a required field is missing, invalid or `TODO` | proceeds with analysis, stops before the mutation that needs the field, names it |
| `not-applicable` | the capability's table is absent by design (`[smoke]`, `[discussions]`) | says so and stops |

Details are prefixed: `missing`, `TODO`, `confirm`, `assumed` (a preset in use), `warning`.

## Without a profile

Skills that only read (`review-pr`, the analysis half of `triage`, the queue map of
`process-discussions`) run in **read-only mode**: engine presets, live reads of the
repository and GitHub, and an explicit list of assumed policies at the start of the reply.
Any mutation requires the profile; the skill says "run `init` to scaffold `.maintainer/`"
and stops before it.

## Exit codes of the validator

`0` every requested capability is ready or not applicable; `1` at least one is incomplete or
needs confirmation, or the profile has errors; `2` the profile is missing or cannot be parsed.
