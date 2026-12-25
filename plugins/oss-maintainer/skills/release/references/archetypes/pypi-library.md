# Archetype `pypi-library`

Users install a wheel or an sdist. A package that imports can still ship a broken command or a missing template, and the publishing workflow usually runs no tests, so the package gate is the check that matters most.

## Package gate (steps 2 and 3)

`[artifacts.pypi].gate` proves the artifact in a clean environment, with no checkout on the path. When the project has no gate of its own, use this one, with its import name in place of `example_lib`:

```bash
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
```

It builds from the commit, not from the working tree; `git archive` would not do, because it honours `export-ignore`. The printed path must be in the installed environment, not in the checkout.

The gate also covers:

- **Contents.** The version equals `[release].version_files`. Every template, prompt or data file the runtime needs is in the wheel, and every file in the sdist is tracked or made by the builder; anything else is a leak.
- **Bare install.** It imports without extras.
- **Surfaces** in `[artifacts.pypi].surfaces`: `library` imports and makes one call; `cli` answers `--help` and does one real task; `mcp` starts and answers `initialize`.
- **Extras.** Every extra in `[project.optional-dependencies]` installs. Read them from `pyproject.toml`, except those in `[artifacts.pypi].extras_skip`, whose reasons go in the record.
- `[artifacts.pypi].install_check`, when set.

**Identity:** the sha256 of the wheel and the sdist. When the workflow builds again before the upload, say that the gate ran on another build; step 6 checks the published one.

## Checks

- The default suite reaches no network. Look for calls that are not mocked in the tests of new code.
- Tests that call paid APIs are run by the maintainer: whatever changed, plus one baseline for each kind of service that did not. Afterwards `git status` must be clean.

## Publishing

Any path that pushes the tag publishes, when the workflow listens to tags: a make target, `gh release create`, a workflow that creates tags. Take the tag from the version files. A version on the index is final, so never push a version tag to test something.

## Verify (step 6)

```bash
(
  check_dir="$(mktemp -d)" &&
  trap 'rm -rf "$check_dir"' EXIT &&
  cd "$check_dir" &&
  uv run --isolated --no-project --with "<package>==<version>" python -I -c "import <module>; print(<module>.__file__)"
)
```

Repeat the surface checks on this install.
