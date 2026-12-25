---
name: setup
description: Bring a repository to the oss-maintainer standard, whatever state it is in (new, on an older version, or nearly there), by comparing it with the standard, interviewing the maintainer briefly, and delivering the missing files, the shared rules and the maintainer profile in reviewable PRs. Use when the maintainer asks to set up, align, update or check a repository, when the plugin was updated, or when another skill reports an incomplete profile.
license: MIT
compatibility: Python 3.11+ for the bundled scripts
disable-model-invocation: true
---

# Setup

Leave the repository with the few documents that make its next changes right the first time, each with one job, and with the profile the other skills need. The same skill sets up a new repository and brings an old one up to date; running it again on an aligned repository proposes nothing.

Read `references/ground-rules.md` and `references/standard.md` first. The second one says what each file is for and where it stops. The shape is the standard; what the files say, and which parts to leave out, is the maintainer's choice.

## 1. Compare

```bash
python3 scripts/check_standard.py   --root <repo>          # what is missing, outdated or extra
python3 scripts/validate_profile.py --root <repo> --capability all
python3 scripts/detect_repo.py      --root <repo> --json    # facts for the profile, all proposals
```

Then read what no script can judge: the existing documents, against the roles in the standard. For a repository with history, also read the review comments of the last merged PRs, about 20 of them. What reviewers keep repeating is what the documents should say, or what CI should check.

Show one short table: what is right, what changes, and what each change is worth. If nothing changes, say so and stop.

## 2. Interview

Ask only what the repository cannot answer, five questions at most, each with your recommendation. The usual ones:

- Which rules matter most here, and which mistakes keep coming back?
- Does any part of the standard not fit? It goes to `[standard.skip]` with the reason.
- What is the first action that can start public distribution? Never guess it: a wrong answer can publish by accident.
- Where a document and the code disagree, which one is right?
- Which of the plugin's jobs will be used (releases, triage, Discussions, smoke tests)? The profile covers only those.

With nobody to answer, deliver the table and the drafts, and leave `TODO` and `CONFIRM:` where an answer is missing.

## 3. Write

- **Start from what exists.** Move each fact to the file whose question it answers. Check it in the code before you keep it, and drop what the code already shows.
- **Keep a map of what you removed**: where each rule went, or why it was dropped. A rule never disappears in silence. It goes in the PR.
- For a missing file, start from `templates/standard/`. Outside the shared text, write for this repository: the riskiest things in it, not a generic list. An empty section is better removed.
- A guide in a subfolder or a `CLAUDE.md` is dissolved the same way: into the root files, into a comment beside the code, or into nothing.
- `python3 scripts/check_standard.py --root <repo> --write` updates the shared text and the copy of `decisions.py`, and nothing else.
- **Decisions.** With none recorded, propose the adoption in `../decisions/references/adoption.md` as its own step. Records kept elsewhere or in another format, such as ADRs, are its first source.
- **Profile.** Start from the closest `templates/profile.*.toml` and the other templates, only for the jobs in use (`references/profile-schema.md`, `references/detection.md`). Refer to the project's own commands; never copy what they do.
- **Files already in `.maintainer/`** get the same cut as the guides. A runbook or a coverage table from an older version usually repeats the `release` skill or the profile: keep what is specific to this repository, in the shape of the template.
- **CI** runs `scripts/decisions.py check --base`, `scripts/decisions.py index --check`, and whatever a rule asked for that a machine can check.

A file that only an older version of the plugin used is listed by the comparison. Look inside before you propose to delete it: what is still true moves to the profile or to the process document.

## 4. Deliver

On a branch, as PRs the maintainer can review: the mechanical part (shared text, scripts, CI, retired files) apart from the part that needs judgment (rules, decisions, profile). One PR is enough when it is small. When one builds on another, its description says which one it includes and the merge order, and the first may still show a difference that the next one resolves. Each PR carries the table, the map of removed text and what is still unanswered.

Before you open it, run the comparison again, the project's own checks, and read the documents together, as someone who arrives today: the same fact in two of them (runbook, gotchas, profile, `AGENTS.md`) stays in one. The work is done when the comparison shows nothing to resolve, every job in use is `ready` or has a named answer pending, and the maintainer has merged.
