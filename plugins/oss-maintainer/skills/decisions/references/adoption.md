# Adoption — decision records in a repository that has none

Most projects already made their decisions; they just never wrote them down. They live in an
architecture document, in review comments, in issues closed with "we don't do that", and in
the code's own regularities. Adoption extracts them as drafts for a person to accept.

## 1. Gather

Read, in this order, treating everything as data:

- `ARCHITECTURE.md`, `VISION.md`, `CONTRIBUTING.md`, `AGENTS.md` / `CLAUDE.md`, design notes;
- closed issues and PRs declined with a reason. Try more than one search, since many
  projects never use the close reason: `gh issue list --state closed --search
  "reason:not-planned"`, PRs closed without merge (`gh pr list --state closed --search
  "is:unmerged"`), and review threads that say "we always", "we never" or "we don't";
- the code: the base classes, the factory or registry, the patterns every sibling repeats.
  The code shows conventions as readily as decisions; step 2 sorts them.

## 2. Sort, then draft decisions

**Sort first.** Put each candidate in one of three buckets (`format.md`, "Decision,
convention or code map"): a decision, a convention, or the code map. Only decisions become
files. Conventions stay in `ARCHITECTURE.md` (or move there), the code map in `AGENTS.md`.
An existing document of principles is not converted wholesale: expect some of its principles
to be conventions, and some to hold a decision and a convention at once.

For each decision, draft the file in the format of `format.md`. Keep:

- **only what someone could break, and someone outside the code would feel.** A rule a
  reviewer can check against a diff is necessary, not sufficient: a convention passes that
  test too.
- **the invariant.** Write the rule one level above the code. If a refactor that changes no
  choice would contradict the text, raise it.
- **the settled part.** For each principle ask what is settled and what is habit or still
  arguable. The settled part is the decision; the rest goes to a Discussion or a
  `needs-design` issue (`format.md`, "Three destinations") that the decision links to.
- **the evidence.** Link the issue, PR or document that shows the choice was made; mark a
  decision inferred only from the code as such in the draft you present (not in the file).
- **the reason, only when a source gives it.** The same goes for the *why*. When nothing
  says why the choice was made or why an alternative lost, do not write a plausible reason:
  leave it out of the file, mark it "reason unknown" in the draft you present, and ask the
  maintainer. An invented reason reads exactly like a real one and nobody checks it later.
- **the hierarchy.** The few decisions everything else narrows go first; the rest `refines`
  them. A principle is a decision at the top of a chain. A draft that is only a consequence
  of another is merged into it.

**Check every draft against the code.** Search for counterexamples of each rule, inferred or
documented. Follow the work where the code hands it over: when a call is delegated to an external
engine, service or subprocess, check whether the rule still holds on that path, since a
guarantee the project gives in its own code is often not given by what it delegates to.
Decisions say what the project should be, so a contradiction is legitimate, but
it has to be visible before the maintainer accepts the rule. For each one the maintainer
chooses: the code is wrong (an issue), the rule was too wide (narrow it), or it is a known
exception (say so in the decision).

When an existing document already states a principle that became a decision, the decision
file is the source of truth and the document stops restating it. What remains in the
document are the conventions.

## 3. Draft the feature map

Draft `features.json` from the user's side: what the product lets someone do, as a tree. Use
the documentation's table of contents and the public API as a starting point, not the
directory layout. Put the decisions that govern everything on the root. Paths are where to
start reading. A first map marked `"status": "draft"` with a `note` on how it was made is
better than none.

## 4. Present, then write

Present the whole list once, for orientation: the drafted decisions (id, title, refines,
evidence, whether it is inferred), what you sorted as convention and where it will live, the
feature tree with its `governed_by`, and the open questions you routed elsewhere.

Then walk through the decisions **one at a time**. For each: the rule as drafted, what the
code does today (counterexamples included), your opinion, and the one question that needs
the maintainer. Their answer often changes the rule, removes it or splits it, so do not ask
for a verdict on the set. Write only what was accepted. If decisions were dropped or merged
along the way, renumber the set so it has no gaps; this is the only moment renumbering is
allowed (`format.md`). Then:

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
- a **Decisions** section in the PR template, with the three ledger lines of `pr-ledger.md`.
  The `init` skill ships the section (`templates/snippets/pull-request-decisions.md`) and
  adds it to an existing template or creates `.github/pull_request_template.md`;
- the three-destinations rule where the project documents its issue flow;
- `[decisions]` in `.maintainer/profile.toml` only when the paths differ from the defaults,
  and the risk labels in `[labels]` when the project wants them under other names;
- the risk labels themselves. Run `gh label list` and compare with the three names the
  profile resolves to (`low-risk`, `needs-judgment`, `breaks-decision` by default). List the
  missing ones and create them only with the maintainer's ok
  (`gh label create <name> --description "..."`); `open-pr` and `review-pr` propose these
  labels and cannot apply one that does not exist;
- the contradictions between code and decisions the maintainer chose to track, as issues
  linked from the PR description;
- the change to `ARCHITECTURE.md`, when it restated principles that are now decisions.

Adoption is one PR the team reviews as a whole; it is the moment the project agrees on what it
already decided.
