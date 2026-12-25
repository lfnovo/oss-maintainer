---
id: D-005
title: "The state of the work lives in git and on GitHub, never only on the machine"
status: active
---

# D-005: The state of the work lives in git and on GitHub, never only on the machine

## Context

The plugin kept run records in an ignored local folder so that a session could resume. Sessions now run in cloud machines and temporary clones, where nobody reads that folder again ([#49](https://github.com/lfnovo/oss-maintainer/issues/49)), and keeping the record cost more than it gave ([#25](https://github.com/lfnovo/oss-maintainer/issues/25)).

## Decision

What the next session or another maintainer needs is left where they will find it: the PR, the issue, the release, a tag or a committed file. A session resumes by reading those and the registry. Local files are scratch.

## Alternatives considered

- **Keep the local record as a fallback.** Two places to look, and the local one is stale or missing when it matters.
- **A service or a state file of our own.** More to maintain, for facts GitHub already holds.

## Consequences

- The record of a release is public in a public repository, so secrets, budgets and private names stay out of it.
- There is no private configuration per machine; what a project needs is committed.
