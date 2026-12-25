# TODO project name

TODO: what the project is, in one or two sentences, and **the one promise a change must not break**.

- What your change reaches: @ARCHITECTURE.md
- How to start and how to open a PR: @CONTRIBUTING.md
- Why it is this way: @decisions/INDEX.md. Open the files that touch your change; `features.json` maps features to them. An active decision wins over any other document. If your change contradicts one, stop and ask.
- What blocks a merge: `REVIEW.md`.

## Commands

```bash
TODO   # the gate: what CI runs, and what it needs
```

TODO: what must never be run, and why (paid APIs, production, slow downloads).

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

## TODO a change of the most common kind here is also done when

- TODO: what a capable agent gets wrong here after reading only the code.

Release, triage and discussions follow `.maintainer/`.
