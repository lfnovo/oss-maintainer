# Preset `maturity-ladder`

The state says how specified an issue is, not how urgent. `[labels]` maps these names to the repository's labels.

| State | Meaning | Triage assigns it |
|---|---|---|
| `needs-triage` | Intake. Triage always removes it | no |
| `needs-vision` | Waits for a product decision before any design | no |
| `needs-design` | A real request someone will build, with open design questions | yes |
| `ready` | A developer can build it without asking anything | yes |
| `awaiting-demand` | A valid idea with no concrete demand yet | no |
| closed | See below | yes |

**Close** when it is already implemented (verified in the code), a duplicate, replaced by a better issue, ruled out by an active decision, or speculative with no user behind it.

**`ready`** when it meets the bar in `CONTRIBUTING.md`: a problem anyone can reproduce or a use case, a settled design, criteria that can be checked, the search that finds every affected place, and docs for any external API. Without that file, use this list.

**`needs-design`** when a design question is open, approaches compete, several features share one issue, or it depends on an external capability nobody described. With no one to build it, propose a Discussion instead.

Triage does not move an issue back from a later state unless the maintainer asks for that issue.

A project extends this with `[triage].extra_states = { needs-info = "waiting for the reporter" }`, lists what triage may assign in `[triage].assignable`, and writes the criteria in `.maintainer/triage.md`.
