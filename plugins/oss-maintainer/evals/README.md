# Evals

Whether the skills behave as they say, which the deterministic tests in `tests/` cannot show.

- `fixtures/`: small fake repositories, without `.git`. The tests use them too.
- `cases/<case>/`: a prompt, a `scaffold.sh` that prepares the workspace, and graders. No case touches GitHub or a registry.
- `run-codex.sh`: runs the same scenarios in Codex and prints the end of each transcript.

```bash
claude plugin eval plugins/oss-maintainer --scaffold \
  --allow-tools 'Bash(git *)' 'Bash(python3 *)' --runs 2 --threshold 0.8 --max-cost-usd 5 --no-publish
```

`claude plugin eval` is early access. Without it, run a scenario by hand: execute `scaffold.sh` in an empty folder, then give the prompt to the CLI. `codex exec` does not stop to ask, so anything that must wait for an answer needs the interactive CLI.

## Results

A result belongs to the version it ran on. The PR that changes a skill says which scenarios ran and which are `not-run`; a scenario that did not run never counts as passed.
