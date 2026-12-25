# Release runbook

The plugin is served from `main`: the marketplaces read the manifests there, so **a merge that changes the version is what publishes it**.

- **Version.** `python3 scripts/bump.py <version>` writes the four manifests; update the version in the README and date the changelog. The bump may travel in the PR that makes the change.
- **Gate.** CI on the PR, plus the scenarios of `plugins/oss-maintainer/evals/` that the change touches, by hand while `claude plugin eval` is early access. Say which ran.
- **Publish.** The maintainer merges the PR.
- **Tag.** On the merged commit: `claude plugin tag --push`, which creates `oss-maintainer--v<version>`, so a marketplace can pin it by `ref`.
- **Verify.** In a clean session, `/plugin marketplace update oss-maintainer`, then check that the installed version is the new one and that one skill loads. In Codex, install it again.
