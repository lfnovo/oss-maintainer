# Profile schema, version 1

`.maintainer/profile.toml` holds the choices the skills need and cannot find elsewhere. `scripts/validate_profile.py` enforces this page.

- Paths are relative to the repository root, `.maintainer/` included.
- `TODO…` means unknown. `CONFIRM: <value>` is a detected value waiting for a yes. Both block the job that needs the field, and only that one.
- Refer to a command (`make test`); do not copy what it does.
- Unknown tables and fields are warnings, so other tools may keep data here.

**Status per job:** `ready`, `needs-confirmation`, `incomplete`, `not-applicable`.

| Job | Needs |
|---|---|
| `setup` | `schema_version`, `[project].name`, `[project].repo` |
| `release` | `[project].artifact`, `[commands.validator]`, changelog, `version_files`, `distribution_trigger`, the table of its artifact |
| `triage`, `review-pr` | nothing; without a profile they only propose |
| `process-discussions` | `[discussions].categories`; without the table it does not apply |
| `smoke-e2e` | `[smoke].api_url` and the journey; without the table it does not apply |

## Shared

| Field | Default | Meaning |
|---|---|---|
| `schema_version` | | `1` |
| `[project].name`, `.repo` | | name, and `owner/name` |
| `[project].artifact` | `unknown` | `app-docker`, `pypi-library`, `npm-package`, `custom`, `unknown` |
| `[commands.<name>].run`, `.cwd`, `.timeout` | `.`, `10m` | a command; `validator` is the main check |
| `[contributing].conventions` | `CONTRIBUTING.md` | where the PR conventions are |
| `[decisions].dir`, `.features` | `decisions`, `features.json` | where the records and the feature map are |
| `[standard.skip]` | `{}` | path or pattern = reason, for parts of the standard left out |
| `[comms].owner_language`, `.public_language` | `en` | language with the maintainer, and in public |
| `[comms].agent_attribution` | `none` | `none` or `disclaimer` |
| `[labels].<name>` | the name itself | real label for `needs_triage`, `needs_vision`, `needs_design`, `awaiting_demand`, `ready`, `released`, `bug`, `low_risk`, `needs_judgment`, `breaks_decision` |
| `[upstreams].<name>` | | `owner/name`, or a path in the repository, of a library the project depends on |

## Release

| Field | Default | Meaning |
|---|---|---|
| `[release].distribution_trigger` | | **the first action that can start distribution**, confirmed by the maintainer |
| `[release].version_files` | | every file that carries the version |
| `[release].changelog` | | usually `CHANGELOG.md` |
| `[release].versioning` | `semver` | `semver`, or `repository`, which needs `process_doc` |
| `[release].change_delivery` | `repository` | `repository` (what the project does), `pr`, `direct` |
| `[release].process_doc`, `.publish_workflow`, `.notes_source` | | paths |
| `[release].lock_command`, `.latest_promotion` | | command; how the rolling tag moves |
| `[release].consumer_surfaces` | | what a breaking change can break: exports, flags, tools, config keys |
| `[release.gates].mandatory`, `.optional` | `["validator"]`, `[]` | names from `[commands.*]`, or `image-gate`, `package-gate`, `owner-checks`, `notes-approved`, `security-alerts` |
| `[release.gates].not_gates` | `[]` | checks that inform and never block |
| `[release.gates].alerts_policy` | | which security alerts block |
| `[release.gates].merge_own_prs` | `ask-once-per-session` | also `ask-once-per-run`, `always-ask`, `never`. It never covers a merge that publishes |
| `[channels].announce` | `[]` | where the maintainer posts the announcement |
| `[artifacts.docker].registries`, `.gate` | | required for `app-docker` |
| `[artifacts.docker].variants`, `.platforms`, `.dev_tag`, `.identity` | `[""]`, , , `manifest-digest` | tag suffixes, architectures, the testers' rolling tag, what identifies the image |
| `[artifacts.pypi].package`, `.gate` | | required for `pypi-library`. A gate that only builds is a warning: it does not prove the surfaces |
| `[artifacts.pypi].surfaces` | `["library"]` | `library`, `cli`, `mcp` |
| `[artifacts.pypi].extras`, `.extras_skip` | from `pyproject.toml`, `{}` | set `extras` only when the metadata is not static; `extras_skip` is extra = reason |
| `[artifacts.pypi].install_check`, `.identity` | , `sha256` | proof that a bare install works; what identifies the files |
| `[artifacts.npm].package` | | required for `npm-package` |

## Triage, review, Discussions, smoke

| Field | Default | Meaning |
|---|---|---|
| `[triage].preset` | `maturity-ladder` | or `custom`, which needs `rules` and `assignable` |
| `[triage].assignable` | `["close", "needs-design", "ready"]` | what triage may assign |
| `[triage].extra_states` | `{}` | name = meaning |
| `[triage].rules` | `.maintainer/triage.md` | the project's own rules |
| `[triage]`, `[review]`, `[discussions]` `.batch_approval` | `one-at-a-time` | `allowed` lets one yes cover several texts, all shown |
| `[review].docs` | | documents to read besides the standard ones |
| `[review].reviewers` | `[]` | review bots, read as hypotheses |
| `[discussions].categories` | | name = id |
| `[discussions].regenerate` | | command that lists the ids again |
| `[discussions].public_anchors`, `.never_cite` | | what a reply may cite, and what it never may |
| `[discussions].graduation` | `pull` | `pull`: an issue is born when someone will build it; `push`: when a proposal is accepted |
| `[discussions].close_on` | `["answer", "graduated-work-landed"]` | or `never` |
| `[smoke].api_url`, `.frontend_url` | | where the instance runs |
| `[smoke].journey` | `.maintainer/smoke/journey.md` | |
| `[smoke].mandatory_surfaces` | `["api"]` | `api`, `ui`, `db`; one that cannot run blocks GO |
| `[smoke].poll_interval`, `.step_timeout` | `5s`, `5m` | |

## The other files in `.maintainer/`

Create only the ones a job in use needs: `PROFILE.md` (scope, tone, what is never cited), `triage.md`, `gotchas.md` (fragile areas), `release/runbook.md` (what the fields cannot say), `release/test-matrix.md` (risks checked at every release), `smoke/journey.md`. Everything is committed.

## Retired in 0.9

`profile.local.toml`, `state/`, `maintenance-log.md`, `[smoke].report_path` and `[project].commands_doc`. The validator and the comparison point them out.
