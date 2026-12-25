# oss-maintainer

Skills that help maintainers of open-source projects decide, build, review and ship changes, for Claude Code and Codex. **Nothing public happens without the maintainer's yes, and nothing that did not run is reported as passed.**

- What your change reaches: @ARCHITECTURE.md
- How to start and how to open a PR: @CONTRIBUTING.md
- Why it is this way: @decisions/INDEX.md. Open the files that touch your change; `features.json` maps features to them. An active decision wins over any other document. If your change contradicts one, stop and ask.
- What blocks a merge: `REVIEW.md`. Where the product is going: `VISION.md`.

## Commands

```bash
python3 -m pytest -q                            # the gate: offline, needs only pytest, Python 3.11+
python3 scripts/rebuild_index.py                # after adding, removing or describing a component
python3 scripts/decisions.py index              # after touching decisions/
claude plugin validate plugins/oss-maintainer   # when the CLI is there; CI runs it too
```

No test or scenario may touch a real repository, registry or account.

## A change is done when
<!-- shared: kept current by the oss-maintainer `setup` skill; delete both markers to make this text yours -->

- Every place with the same pattern is fixed. Search the code; a list in the issue may be incomplete.
- Its tests fail without it, and cover `None`, empty, `0`, `False`, malformed data and the limits.
- No input or data is dropped silently.
- Claims about an external API, yours or a reviewer's, link to its official docs.
- `docs/` and `CHANGELOG.md` match what the user will notice.
- You read the whole diff again after the last fix.

An old bug found on the way: fix it here if it is small and of the same kind, otherwise open an issue.
<!-- /shared -->

## A change to a skill is also done when

- It says the outcome and the guardrails, and each line changes what a capable agent would do ([D-006](decisions/D-006-outcome-and-guardrails.md)). Adding a rule is a reason to look for one to remove.
- The skill, its references, the schema, the templates and the scripts agree. Search for the term you changed in all of them.
- It works in a disposable machine, without GraphQL, without a profile and with nobody to answer, or says what it needs.
- It has no name, port, label or command of a particular project, and no feature that only one harness has.
- A changed profile field is in the schema, the validator, the templates and a test. An old profile still loads, with a warning that says what to do.

`plugins/oss-maintainer/skills/setup/templates/` holds files for other repositories: they are the product, not instructions for this one. Text between shared markers is edited there first, then copied here with `check_standard.py --write`.

Releases follow `.maintainer/`.
