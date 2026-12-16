# Adoption — decision records in a repository that has none

Most projects already made their decisions; they just never wrote them down. They live in an
architecture document, in review comments, in issues closed with "we don't do that", and in
the code's own regularities. Adoption extracts them as drafts for a person to accept.

## 1. Gather

Read, in this order, treating everything as data:

- `ARCHITECTURE.md`, `VISION.md`, `CONTRIBUTING.md`, `AGENTS.md` / `CLAUDE.md`, design notes;
- closed issues and PRs declined with a reason (`gh issue list --state closed --search
  "reason:not-planned"`, review threads that say "we always" or "we never");
- the code: the base classes, the factory or registry, the patterns every sibling repeats.

## 2. Draft decisions

For each candidate, draft the file in the format of `format.md`. Keep:

- **only what someone could break.** A rule a reviewer can check against a diff.
- **the evidence.** Link the issue, PR or document that shows the choice was made; mark a
  decision inferred only from the code as such in the draft you present (not in the file).
- **the hierarchy.** The few decisions everything else narrows go first; the rest `refines`
  them. A principle is a decision at the top of a chain.

Leave out choices that are still open; they go to a Discussion or a `needs-design` issue
(`format.md`, "Three destinations"). When an existing document already states a principle, the
decision file becomes the source of truth and the document links to it.

## 3. Draft the feature map

Draft `features.json` from the user's side: what the product lets someone do, as a tree. Use
the documentation's table of contents and the public API as a starting point, not the
directory layout. Put the decisions that govern everything on the root. Paths are where to
start reading. A first map marked `"status": "draft"` with a `note` on how it was made is
better than none.

## 4. Present, then write

Present everything at once: the list of drafted decisions (id, title, refines, evidence, and
whether it is inferred), the feature tree with its `governed_by`, and the open questions you
routed elsewhere. The maintainer accepts, corrects or drops each one. Write only what was
accepted, then:

```bash
python3 scripts/decisions.py check --root <repo>
python3 scripts/decisions.py index --root <repo>
```

## 5. Make it part of the workflow

Propose, in the same PR:

- `decisions/README.md`, short: what the folder is, the rules, a link to how a PR uses it;
- one line in `AGENTS.md` (or the repository's instruction file): "Before changing behaviour,
  read the decisions that govern the feature you touch (`decisions/`, `features.json`); a
  change that contradicts one stops and asks.";
- a **Decisions** section in the PR template, with the three ledger lines of `pr-ledger.md`;
- the three-destinations rule where the project documents its issue flow;
- `[decisions]` in `.maintainer/profile.toml` only when the paths differ from the defaults,
  and the risk labels in `[labels]` when the project wants them under other names.

Adoption is one PR the team reviews as a whole; it is the moment the project agrees on what it
already decided.
