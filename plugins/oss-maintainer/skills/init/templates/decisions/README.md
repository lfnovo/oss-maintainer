# Decisions

What this project should be, one settled decision per file. The code says what the
project is; these files say what it should be, and why.

- `D-NNN-slug.md`: one decision. Front matter `id`, `title`, `status` (`active` or
  `superseded`), and optionally `refines`, `pairs_with`, `supersedes`. Body: Context,
  Decision, Alternatives considered, Consequences.
- `INDEX.md`: generated, never edited by hand.
- `../features.json`: what the product does, as a tree; each feature lists the decisions
  that govern it in `governed_by`. It is the only place decisions and features are linked.

Rules: a decision is written in the PR that makes the choice; once active its choice is never
edited (a new file supersedes it, and the old one only flips its status), and its wording is
only calibrated in place when the PR declares it amends it (an `Amends: D-NNN` commit
trailer); links point back
to decisions that already exist; files stay true for as long as they are active.

A decision is a product principle, written as the invariant: no function names, file names
or signatures. How code is written here (idioms, the shape of a module) is a convention and
lives in `ARCHITECTURE.md`, not in this folder.

An open question is not a file: it lives in a Discussion while nobody will build it, and in
an issue labelled `needs-design` once someone will.

A pull request lists the decisions it **follows**, **contradicts** (blocked until the
decision changes first) and the **new** choices it makes that no decision covers.
