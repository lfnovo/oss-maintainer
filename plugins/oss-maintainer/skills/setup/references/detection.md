# Reading the detection

`scripts/detect_repo.py` reads the repository with regular expressions, without a YAML parser. Every value is a proposal and enters the profile as `CONFIRM: <value>` until the maintainer says yes. When the two disagree, the maintainer is right.

**Artifact.** An image that is pushed, a compose file or `docker-*` targets give `app-docker`, even when the project also publishes to PyPI, because the image is what users run. A `[project]` table with a publishing step gives `pypi-library`. `publishConfig` or `npm publish` gives `npm-package`. A release runbook alone gives `custom`.

**Distribution trigger.** The first of these that exists:

1. a release tool (release-please, semantic-release, changesets): distribution starts when its PR merges;
2. a publishing workflow on a tag: the make target that pushes the tag, or the `git push` of the tag;
3. a publishing workflow on a release: `gh release create`;
4. a publishing workflow started by hand: `gh workflow run`;
5. a publishing workflow on a push to a branch: the merge publishes;
6. a make target that publishes directly;
7. a make target that pushes a tag nobody listens to (low confidence).

**What it misses:** reusable workflows called with `uses:`, YAML anchors, and publishing done by a script it does not open. Open the workflow yourself before you propose the trigger. A low-confidence value needs an explicit answer.
