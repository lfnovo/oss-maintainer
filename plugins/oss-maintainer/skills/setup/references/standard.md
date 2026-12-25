# The standard

What every repository has, what each file answers and where it stops. The shape is the same everywhere; the content and the policies belong to the repository.

| File | Question it answers | Limit |
|---|---|---|
| `AGENTS.md` | What to do or avoid, and when is a change done? | One, at the root, about 3 KB. No `CLAUDE.md`, no guide in a subfolder. Imports ARCHITECTURE, CONTRIBUTING and the decision index with `@` |
| `ARCHITECTURE.md` | How do the pieces fit, and what does a change reach? | About 7 KB. Nothing that ages fast: no list of files, classes or features |
| `CONTRIBUTING.md` | How does work enter and leave? | Includes what makes an issue `ready` |
| `REVIEW.md` | What blocks a merge? | Under 10,000 characters, so a review bot reads all of it. `cubic.yaml` points to it when Cubic reviews the repository |
| `decisions/`, `features.json` | Why is it this way, and what does the product do? | One rule per file; `INDEX.md` is generated and checked in CI |
| `docs/` | How do I use this? | For users of the product, not for people changing it |
| `.maintainer/` | How is it maintained and released? | Committed files only, and only what no other file, the profile or a skill says. The runbook stays under 5,000 characters |

## What belongs in them

- **One home per fact.** Another file links to it.
- **A rule stays only if a capable agent, reading the code alone, would get it wrong.** Remove what the code shows, what the model already knows, and how-to steps where the expected result is enough.
- **What a machine can check goes to CI**, not to a document.
- **A trap that belongs to one file is a comment in that file.** That is what replaces a guide per folder.
- **Say the lasting rule and the command that prints the current state**, instead of a list that someone must update.
- **Nothing essential depends on this plugin.** People who contribute from outside do not have it.
- Where a rule comes from a decision, link the decision instead of repeating its reasons.

## Shared text

Some text is the same in every repository: when a change is done, when an issue is ready, what a PR needs, how severe a finding is. It lives in `../templates/standard/`, between `<!-- shared: … -->` and `<!-- /shared -->`. `setup` keeps it current and never touches what is outside the markers. A repository that wants its own wording deletes the markers, and the text becomes its own.

## Exceptions

The maintainer may leave a part out. Write it in the profile with its reason, so nobody proposes it again:

```toml
[standard.skip]
"cubic.yaml" = "reviews run on another tool"
"tests/fixtures/*" = "guides inside test data"      # a path or a pattern
```

## Tools that read these files

- Claude Code reads `AGENTS.md`, with its `@` imports, when no `CLAUDE.md` exists in that folder or above it, [since 2.1.277](https://code.claude.com/docs/en/memory#agents-md). An older version reads nothing without a `CLAUDE.md`: a team that still uses one keeps a one-line `CLAUDE.md` with `@AGENTS.md`, as an exception in the profile.
- Codex reads `AGENTS.md`, up to 32 KB in all. Do not count on it to follow `@`: that is why each import says what the file answers.
- Cubic does not find `REVIEW.md` by itself; `cubic.yaml` lists it.
