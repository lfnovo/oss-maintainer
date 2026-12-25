---
id: D-002
title: "The shape of a repository is standard; its content and policies are its own"
status: active
refines: [D-001]
---

# D-002: The shape of a repository is standard; its content and policies are its own

## Context

The same reviews found the same gaps in several repositories: rules spread over many files, copied from the code, or in nobody's hands. Common files with one job each fix that. But a project has its own stack, governance and mistakes, and a required process blocks adoption ([#22](https://github.com/lfnovo/oss-maintainer/issues/22)).

## Decision

Every repository gets the same few documents, each answering one question and stopping where the next one starts. What they say belongs to the repository. The maintainer may leave out or rewrite any part, and the plugin records the reason and does not propose it again.

## Alternatives considered

- **Only recommend, with no common shape.** Every session then has to discover where each kind of rule lives.
- **Require all of it.** It turns the practices of the repositories where the plugin was born into a condition for using it.

## Consequences

- Shared text can be updated by a tool, because it is marked; the rest is never touched.
- Setting up a new repository and aligning an old one are the same job.
